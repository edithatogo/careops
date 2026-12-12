"""Fictional visible metadata only; no policy/network/native operations."""
import copy
from functools import partial
import hashlib
import json
import unittest
from scripts.ppg_qh_collection_inventory import (
    DEFAULTS, HEADERS, directory_inventory as read_directory, policy_inventory as read_policy,
    reconcile_policy_tables as reconcile_tables,
)

ROOT = 'https://policy.example/system-governance/policies-standards'
INDEX = ROOT + '/doh-policy'
directory_inventory = partial(read_directory, directory_url=ROOT)
policy_inventory = partial(read_policy, directory_url=ROOT)
reconcile_policy_tables = partial(reconcile_tables, directory_url=ROOT)


def table(scopes=('HHS', 'DoH')):
    return {'url':INDEX,'title':'Department of Health policies','evidenceKind':'browser-visible-DOM-index-not-HTTP-body','observedAt':'2026-10-28T00:00:00Z','headers':HEADERS,'pageLength':'-1','tableSearch':'','displayedCount':f'Showing: 1-{len(scopes)} of {len(scopes)} entries','visibleSelects':[{'id':'','selectedLabel':k,'value':''} for k in sorted(DEFAULTS)]+[{'id':'dt-length-0','value':'-1','selectedLabel':'All'}],'rows':[{'cells':['Fictional domain','Fictional subdomain','Policy',s,'Same fictional title','QH-FIX-'+str(i)],'links':[{'label':'Fictional','url':'https://policy.example/fictional-not-retrieved','rawHref':'/fictional-not-retrieved'}]} for i,s in enumerate(scopes)]}


def parse(data, function=policy_inventory):
    raw=json.dumps(data).encode();return function(raw,hashlib.sha256(raw).hexdigest())


class PolicyCollection(unittest.TestCase):
    def test_every_row_and_field_accounted_without_identity_or_capture_promotion(self):
        result=parse(table());self.assertEqual(result['rowCount'],2);self.assertEqual(result['fieldObservationCount'],12)
        self.assertEqual(sum(result['counts'].values()),2)
        self.assertEqual(result,parse(table()))
        for row in result['observations']:
            self.assertIsNone(row['publicationKey']);self.assertIsNone(row['editionKey']);self.assertFalse(row['clinicalApplicabilityAccepted'])
        self.assertIsNone(result['HTTPStatus']);self.assertIsNone(result['rawHTTPBodySHA256'])

    def test_scope_is_literal_publisher_selection_not_local_applicability(self):
        result=parse(table(('HHS','HHS/DoH','DoH','Not HHS','Unknown')))
        self.assertEqual(result['counts']['selected-HHS-labelled-metadata-candidate'],2)
        self.assertEqual(result['counts']['held-reference-or-scope-evidence-needed'],3)

    def test_partial_filtered_and_changed_column_views_are_refused(self):
        for change in ['partial','search','dropdown','missing-control','headers','length']:
            d=table()
            if change=='partial':d['displayedCount']='Showing: 1-2 of 337 entries'
            if change=='search':d['tableSearch']='Fictional'
            if change=='dropdown':d['visibleSelects'][0]['value']='filtered'
            if change=='missing-control':d['visibleSelects'].pop(0)
            if change=='headers':d['headers']=d['headers'][::-1]
            if change=='length':d['pageLength']='25'
            with self.subTest(change=change),self.assertRaises(ValueError):parse(d)

    def test_duplicate_identifiers_are_held_and_titles_are_not_deduplicated(self):
        d=table(('HHS','HHS'));self.assertEqual(len(parse(d)['observations']),2)
        d['rows'][1]['cells'][5]=d['rows'][0]['cells'][5]
        result=parse(d);self.assertEqual(result['counts'],{'held-missing-or-duplicate-identifier':2})
        self.assertEqual(len({r['observationKey'] for r in result['observations']}),2)

    def test_missing_identifier_remains_a_held_row(self):
        d=table();d['rows'][0]['cells'][5]='';self.assertEqual(parse(d)['observations'][0]['disposition'],'held-missing-or-duplicate-identifier')

    def test_hash_heading_source_timezone_and_layout_changes_are_refused(self):
        for key,value in [('title','Access denied'),('url',INDEX+'/moved'),('observedAt','2026-10-28T00:00:00'),('evidenceKind','original-HTTP-body')]:
            d=table();d[key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):parse(d)
        d=table();d['rows'][0]['cells'].pop()
        with self.assertRaises(ValueError):parse(d)
        with self.assertRaises(ValueError):policy_inventory(json.dumps(table()).encode(),'0'*64)

    def test_337_is_not_treated_as_one_known_removal_from_an_old_338_count(self):
        aggregate=json.dumps({'publisherDeclaredTotal':338}).encode()
        current=json.dumps(table()).encode()
        with self.assertRaises(ValueError):
            reconcile_policy_tables(aggregate,hashlib.sha256(aggregate).hexdigest(),
                                    after_raw=current,after_hash=hashlib.sha256(current).hexdigest())


class Directory(unittest.TestCase):
    def data(self):
        return {'url':ROOT,'title':'Policies and standards','evidenceKind':'browser-visible-DOM-directory-not-HTTP-body','observedAt':'2026-10-28T00:00:00Z','entries':[{'label':'Policies','url':INDEX},{'label':'CSCF','url':'https://policy.example/clinical-practice/fictional-cscf'},{'label':'Directives','url':ROOT+'/health-service-directives'}],'navigationLinks':[{'label':'CSCF','url':ROOT+'/fictional-cscf-alias'}]}

    def test_observed_alias_and_T2_link_do_not_become_new_T3_identities(self):
        d=self.data();before=copy.deepcopy(d);r=parse(d,directory_inventory)
        self.assertEqual(d,before);self.assertFalse(r['entries'][1]['alternativeURLIdentityAccepted'])
        self.assertEqual(r['entries'][2]['disposition'],'represented-by-T2-do-not-duplicate')
        self.assertIsNone(r['entries'][1]['editionKey'])

    def test_missing_selected_index_and_duplicate_directory_URLs_are_refused(self):
        d=self.data();d['entries']=d['entries'][1:]
        with self.assertRaises(ValueError):parse(d,directory_inventory)
        d=self.data();d['entries'].append(copy.deepcopy(d['entries'][0]))
        with self.assertRaises(ValueError):parse(d,directory_inventory)


class Reconciliation(unittest.TestCase):
    def compare(self, after):
        before_raw=json.dumps(table()).encode();after_raw=json.dumps(after).encode()
        return reconcile_policy_tables(before_raw,hashlib.sha256(before_raw).hexdigest(),after_raw=after_raw,after_hash=hashlib.sha256(after_raw).hexdigest())

    def test_unchanged_duplicate_and_timestamp_only_observations_do_not_write(self):
        d=table();d['observedAt']='2026-10-28T01:00:00Z';r=self.compare(d)
        self.assertEqual(r,self.compare(d));self.assertEqual(r['state'],'unchanged-visible-observations');self.assertFalse(r['baselineAdvanced'])

    def test_failure_missing_and_truncated_snapshots_hold_baseline(self):
        raw=json.dumps(table()).encode();digest=hashlib.sha256(raw).hexdigest()
        r=reconcile_policy_tables(raw,digest,retrieval_failure={'requestedURL':INDEX,'status':403})
        self.assertEqual(r['state'],'held-retrieval-failure')
        for current in [None,b'truncated',b'[]']:
            r=reconcile_policy_tables(raw,digest,after_raw=current,after_hash=hashlib.sha256(current).hexdigest() if current else None)
            self.assertEqual(r['state'],'held-invalid-or-incomplete-snapshot');self.assertFalse(r['baselineAdvanced'])

    def test_partial_view_parser_change_and_out_of_order_observations_hold_baseline(self):
        for field,value in [('displayedCount','Showing: 1-2 of 99 entries'),('headers',[]),('observedAt','2026-10-27T00:00:00Z')]:
            d=table();d[field]=value;r=self.compare(d)
            self.assertTrue(r['state'].startswith('held-'));self.assertFalse(r['baselineAdvanced'])

    def test_addition_and_apparent_removal_are_review_leads_not_publication_status(self):
        d=table(('HHS',));r=self.compare(d)
        self.assertEqual(r['reviewLeads'][0]['kind'],'missing-or-changed-observation-not-withdrawal');self.assertEqual(r['catalogueStatusChanges'],0)

    def test_changed_link_at_same_index_URL_is_not_an_edition_or_canonical_rewrite(self):
        d=table();d['rows'][0]['links'][0]['url']='https://policy.example/changed-fictional';r=self.compare(d)
        self.assertEqual(r['state'],'changed-observations-review-only');self.assertEqual(len(r['reviewLeads']),2);self.assertFalse(r['baselineAdvanced']);self.assertEqual(r['nativeWrites'],0)

    def test_identical_duplicate_occurrences_do_not_disappear_in_set_comparison(self):
        before=table(('HHS','HHS'));before['rows'][1]=copy.deepcopy(before['rows'][0]);after=table(('HHS',))
        raw=json.dumps(before).encode();current=json.dumps(after).encode()
        r=reconcile_policy_tables(raw,hashlib.sha256(raw).hexdigest(),after_raw=current,after_hash=hashlib.sha256(current).hexdigest())
        self.assertEqual(r['state'],'changed-observations-review-only');self.assertEqual(len(r['reviewLeads']),1)
        self.assertEqual(r['reviewLeads'][0]['kind'],'missing-or-changed-observation-not-withdrawal')
