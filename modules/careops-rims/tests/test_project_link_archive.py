import copy
import json
import unittest
from scripts.prepare_project_link_archive import prepare_archive, validate_archive
from scripts.project_output_links import project_history


class ProjectLinkArchiveTests(unittest.TestCase):
    def packet(self):
        inventories = {k: [] for k in ['project','publication','award','dataset','software']}
        snapshot = {'journal':json.dumps(dict(history=[],inventories=inventories,complete=True)),
                    'projection':json.dumps(project_history([],inventories,complete=True))}
        rows = [{'[ActivityKey]':'activity:'+str(i),'[ProjectID]':str(i//2),'[ResourceID]':'resource',
                 '[SourceURL]':'https://example.invalid/'+str(i)} for i in range(4)]
        return snapshot, prepare_archive(snapshot,rows)

    def test_lossless_inventory_reference_and_candidate_boundary(self):
        snapshot,p = self.packet();j=json.loads(p['files']['journal.json']);r=json.loads(p['files']['projection.json'])
        self.assertTrue(validate_archive(j,r));self.assertEqual(j['legacy_field_preimages'],snapshot)
        self.assertEqual(len(r['records']),4);self.assertFalse(any(r['bridges'].values()))
        self.assertEqual(len(j['scopes']['dora-source']['journal']['inventory_snapshots']),1)
        self.assertTrue(all('inventories' not in e for e in j['scopes']['dora-source']['journal']['history']))

    def test_history_inventory_and_reporting_tampering_refused(self):
        _,p=self.packet();j=json.loads(p['files']['journal.json']);r=json.loads(p['files']['projection.json'])
        for mutate in [lambda x:x['scopes']['dora-source']['journal']['history'][0]['record'].update(status='reviewed'),
                       lambda x:next(iter(x['scopes']['dora-source']['journal']['inventory_snapshots'].values()))['project'].append('foreign')]:
            bad=copy.deepcopy(j);mutate(bad)
            with self.assertRaises(ValueError):validate_archive(bad,r)
        bad=copy.deepcopy(r);bad['records'].pop()
        with self.assertRaises(ValueError):validate_archive(j,bad)

    def test_duplicate_or_missing_literal_ids_refused(self):
        snapshot,_=self.packet();row={'[ActivityKey]':'a','[ProjectID]':'1','[ResourceID]':'r','[SourceURL]':'https://example.invalid'}
        with self.assertRaises(ValueError):prepare_archive(snapshot,[row,row])
        with self.assertRaises(ValueError):prepare_archive(snapshot,[{**row,'[ProjectID]':None}])
