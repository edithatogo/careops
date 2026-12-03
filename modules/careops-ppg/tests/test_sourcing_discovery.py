import copy
import unittest
import tempfile
import contextlib
import io
import json
import hashlib
from pathlib import Path

from scripts.ppg_sourcing_discovery import reconcile, native_feed_snapshot, main, FEED_URL
from tests.test_source_discovery import sitemap, publication, rss, BASE, ORIGINS


def snapshot():
    index_url, child = BASE+'/maps', BASE+'/map-1'
    return {'rss': {'sourceURL': BASE+'/feed', 'raw': rss([('Old', 'Wed, 21 Oct 2020 10:00:00 GMT')])},
            'sitemap': {'sourceURL': index_url, 'raw': sitemap('sitemapindex', [child]),
                        'children': {child:sitemap('urlset', [BASE+'/publication', BASE+'/topic/map-only'])}},
            'indexes': [{'sourceURL':BASE+'/index','expectedTitle':'Fictional framework',
                         'raw':publication('<a href="/publication">Listed</a>')}]}


class DiscoveryMergeTests(unittest.TestCase):
    def test_cross_channel_replay_keeps_every_occurrence_without_duplicate_leads(self):
        s=snapshot(); a=reconcile(s,s,ORIGINS,['publication','topic']); b=reconcile(s,s,ORIGINS,['publication','topic'])
        self.assertEqual(a,b);self.assertEqual(a['uniqueLeadCount'],2)
        row=next(r for r in a['leads'] if r['fetchURL']==BASE+'/publication')
        self.assertEqual(row['channels'],['authoritative-index','rss','sitemap'])
        self.assertEqual(len({r['occurrenceKey'] for r in row['occurrences']}),3)
        self.assertEqual(a['rss']['comparisons'][0]['status'],'unchanged')

    def test_old_dated_edit_and_feed_truncation_do_not_lose_index_backstop(self):
        old=snapshot();new=copy.deepcopy(old)
        new['rss']['raw']=rss([('Edited', 'Wed, 21 Oct 2020 10:00:00 GMT')])
        a=reconcile(new,old,ORIGINS,['publication','topic'])
        self.assertEqual(a['rss']['comparisons'][0]['status'],'changed-observation')
        new['rss']['raw']=rss([]);b=reconcile(new,old,ORIGINS,['publication','topic'])
        self.assertEqual(b['uniqueLeadCount'],2)
        self.assertEqual(b['rss']['comparisons'][0]['status'],'not-observed-in-current-feed')
        self.assertFalse(b['removalDecisionsAllowed'])

    def test_failed_map_and_layout_hold_coverage_without_authorising_removal(self):
        old=snapshot();new=copy.deepcopy(old);new['sitemap']['children']={}
        new['indexes'][0]['raw']=b'<html>error as 200</html>'
        a=reconcile(new,old,ORIGINS,['publication','topic'])
        self.assertFalse(a['allDeclaredSitemapChildrenParsed']);self.assertEqual(len(a['indexFailures']),1)
        self.assertFalse(a['sitemapDelta']['declaredScopeInventoryComparable'])
        self.assertFalse(a['catalogueCoverageComplete']);self.assertFalse(a['removalDecisionsAllowed'])

    def test_unknown_prior_snapshot_does_not_become_unchanged_or_complete(self):
        a=reconcile(snapshot(),None,ORIGINS,['publication'])
        self.assertTrue(all(r['status']=='baseline-not-supplied' for r in a['sitemapDelta']['comparisons']))
        self.assertFalse(a['sitemapDelta']['declaredScopeInventoryComparable'])
        self.assertFalse(a['checkpointAdvanced'])

    def test_sources_scope_and_changed_bytes_bind_a_new_preserved_snapshot_key(self):
        old=snapshot();new=copy.deepcopy(old);new['indexes'][0]['raw']+=b' '
        a=reconcile(old,old,ORIGINS,['publication']);b=reconcile(new,old,ORIGINS,['publication'])
        self.assertNotEqual(a['snapshotKey'],b['snapshotKey'])
        self.assertEqual(old,snapshot())
        bad=copy.deepcopy(old);bad['indexes']*=2
        with self.assertRaises(ValueError):reconcile(bad,old,ORIGINS,['publication'])
        bad=copy.deepcopy(old);bad['rss']['sourceURL']=BASE+'/other'
        with self.assertRaises(ValueError):reconcile(bad,old,ORIGINS,['publication'])

    def test_reconciliation_key_binds_baseline_and_validation_outcome(self):
        current = snapshot()
        with_baseline = reconcile(current, current, ORIGINS, ['publication'])
        payload = {key: value for key, value in with_baseline.items() if key != 'reconciliationKey'}
        encoded = json.dumps(payload, sort_keys=True, ensure_ascii=False,
                             separators=(',', ':'), allow_nan=False).encode('utf-8')
        self.assertEqual(with_baseline['reconciliationKey'], hashlib.sha256(encoded).hexdigest())
        without_baseline = reconcile(current, None, ORIGINS, ['publication'])
        self.assertEqual(with_baseline['snapshotKey'], without_baseline['snapshotKey'])
        self.assertNotEqual(with_baseline['reconciliationKey'], without_baseline['reconciliationKey'])
        other = copy.deepcopy(current)
        other['indexes'][0]['expectedTitle'] = 'Different title'
        held = reconcile(other, current, ORIGINS, ['publication'])
        self.assertEqual(with_baseline['snapshotKey'], held['snapshotKey'])
        self.assertTrue(held['indexFailures'])
        self.assertNotEqual(with_baseline['reconciliationKey'], held['reconciliationKey'])


def native_report():
    return {'kind':'ppg-native-rss-observations-v1','sourceURL':FEED_URL,
            'workflowId':'fictional-flow','runId':'fictional-run','sinceFilterApplied':False,
            'sourceHistoryComplete':False,'publicationIdentityAssigned':False,'checkpointAdvanced':False,
            'catalogueWrites':0,'scheduledOperationEnabled':False,'clinicalApplicabilityAccepted':False,
            'items':[{'id':'fictional-GUID','title':'Fictional standard',
                      'primaryLink':'https://www.safetyandquality.gov.au/fictional',
                      'links':['https://www.safetyandquality.gov.au/fictional'],
                      'updatedOn':'0001-01-01 00:00:00Z','publishDate':'2020-01-01 00:00:00Z',
                      'summary':'Fictional text','copyright':'','categories':[]}]}


class NativeFeedSnapshotTests(unittest.TestCase):
    def test_native_replay_key_excludes_run_and_keeps_raw_projection(self):
        a=native_report();b=copy.deepcopy(a);b['runId']='second-fictional-run'
        first=native_feed_snapshot(a);second=native_feed_snapshot(b)
        self.assertEqual(first,second)
        self.assertEqual(first['observations'][0]['raw'],a['items'][0])
        self.assertFalse(first['nativeProvenanceAuthenticated'])

    def test_changed_old_dated_summary_and_conflicting_guid_are_preserved(self):
        a=native_report();old=native_feed_snapshot(a);a['items'][0]['summary']='Edited'
        edited=native_feed_snapshot(a);self.assertNotEqual(old['snapshotKey'],edited['snapshotKey'])
        a['items'].append(copy.deepcopy(a['items'][0]));a['items'][1]['summary']='Conflicting text'
        conflict=native_feed_snapshot(a);self.assertTrue(conflict['GUIDGroups'][0]['conflictingProjections'])
        self.assertEqual(len(conflict['observations']),2)
        self.assertFalse(conflict['publicationIdentityAssigned'])

    def test_foreign_url_acceptance_flags_and_unknown_projection_fields_refuse(self):
        for kind in ('link','source','field','flag','boolean-count'):
            a=native_report()
            if kind=='link':a['items'][0]['primaryLink']='https://www.safetyandquality.gov.au.evil.example/fictional'
            elif kind=='source':a['sourceURL']='https://other.example/rss.xml'
            elif kind=='field':a['items'][0]['unobserved']='value'
            elif kind=='boolean-count':a['catalogueWrites']=False
            else:a['checkpointAdvanced']=True
            with self.subTest(kind=kind),self.assertRaises(ValueError):native_feed_snapshot(a)

    def test_cli_output_is_create_only_and_duplicate_json_keys_refuse(self):
        with tempfile.TemporaryDirectory() as d:
            source=Path(d)/'input.json';output=Path(d)/'snapshot.json';source.write_text(json.dumps(native_report()))
            with contextlib.redirect_stdout(io.StringIO()):self.assertEqual(main(['--native-feed-report',str(source),'--output',str(output)]),0)
            before=output.read_bytes()
            with self.assertRaises(FileExistsError):main(['--native-feed-report',str(source),'--output',str(output)])
            self.assertEqual(output.read_bytes(),before)
            source.write_text('{"sourceURL":"one","sourceURL":"two"}')
            with self.assertRaises(ValueError):main(['--native-feed-report',str(source),'--output',str(Path(d)/'other.json')])


if __name__=='__main__':unittest.main()
