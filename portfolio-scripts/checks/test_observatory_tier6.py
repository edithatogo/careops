import sys,unittest,tempfile,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from research_observatory import release,cohort
from test_observatory_tier1 import obs,NOW
from research_observatory.reconcile import resolve

class ReleaseTests(unittest.TestCase):
 def test_files_hash_reproducibly(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t);(p/'a.txt').write_text('a');(p/'b.txt').write_text('b')
   self.assertEqual(release.file_manifest(p,['b.txt','a.txt']),release.file_manifest(p,['a.txt','b.txt']))
 def test_traversal_and_symlink_refused(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)
   with self.assertRaises(ValueError):release.file_manifest(p,['../outside'])
   (p/'linked').symlink_to('/etc/hosts')
   with self.assertRaises(ValueError):release.file_manifest(p,['linked'])
 def test_missing_acceptance_blocks_archiving(self):
  r=release.evaluate({},runtime_version='3.13.5',expected_runtime='3.15.1',code_digest='a'*64)
  self.assertFalse(r['archive_eligible']);self.assertIn('runtime_version',r['blockers'])
 def test_boolean_claim_does_not_count_as_evidence(self):
  r=release.evaluate({'tests':True},runtime_version='3.15.1',expected_runtime='3.15.1',code_digest='a'*64)
  self.assertFalse(r['archive_eligible'])
 def test_stale_code_receipt_blocked(self):
  checks={k:{'status':'passed','code_digest':'b'*64,'artifact_sha256':'c'*64,'authority':'external-verifier','evidence_uri':'https://example.org/receipt'} for k in release.REQUIRED}
  r=release.evaluate(checks,runtime_version='3.15.1',expected_runtime='3.15.1',code_digest='a'*64)
  self.assertIn('tests',r['blockers']);self.assertFalse(r['archive_eligible'])
 def test_scopes_not_silently_released(self):
  checks={k:{'status':'passed','code_digest':'a'*64,'artifact_sha256':'c'*64,'authority':'external-verifier','evidence_uri':'https://example.org/receipt'} for k in release.REQUIRED}
  r=release.evaluate(checks,runtime_version='3.15.1',expected_runtime='3.15.1',code_digest='a'*64)
  self.assertTrue(r['source_gate_passed']);self.assertFalse(r['archive_eligible']);self.assertIn('independent_acceptance',r['blockers']);self.assertFalse(r['native_deployed']);self.assertIn('does not authenticate',r['limitation'])
 def test_source_only_rule_has_explicit_boundary(self):
  r=release.evaluate({},runtime_version='3.15.1',expected_runtime='3.15.1',code_digest='a'*64)
  self.assertEqual(r['scope'],'source_only');self.assertFalse(r['dataset_validated'])

 def test_source_delivery_can_finish_before_scientific_review(self):
  digest = 'a' * 64
  receipt = {'status': 'passed', 'code_digest': digest, 'artifact_sha256': 'b' * 64,
             'authority': 'CI', 'evidence_uri': 'https://example.org/check'}
  checks = {name: receipt for name in ('tests', 'contracts', 'privacy', 'security', 'parent_ci', 'source_rights')}
  result = release.evaluate(checks, runtime_version='3.15.1', expected_runtime='3.15.1', code_digest=digest)
  self.assertTrue(result['source_gate_passed'])
  self.assertEqual(result['source_blockers'], [])
  self.assertIn('cohort_validation', result['blockers'])
  self.assertFalse(result['archive_eligible'])
  del checks['privacy']
  result = release.evaluate(checks, runtime_version='3.15.1', expected_runtime='3.15.1', code_digest=digest)
  self.assertFalse(result['source_gate_passed'])
  self.assertEqual(result['source_blockers'], ['privacy'])

class CohortTests(unittest.TestCase):
 def test_no_review_default_candidates_only(self):
  w=resolve([obs()])['works'];r=cohort.select(w,[],allowed_states={'source_supported'})
  self.assertEqual(r['selected'],[]);self.assertEqual(r['held_count'],1)
 def test_human_verified_needs_authority_evidence(self):
  w=resolve([obs()])['works'];d={'decision_id':'d1','work_id':w[0]['work_id'],'status':'human_verified','reason':'source check','policy_version':'v1','evidence_ids':[],'reviewed_by':None,'reviewed_at':None}
  with self.assertRaises(ValueError):cohort.select(w,[d],allowed_states={'human_verified'})
 def test_no_unknown_work_decisions(self):
  w=resolve([obs()])['works'];d={'decision_id':'d1','work_id':'doi:10.1234/unknown','status':'excluded','reason':'bad match','policy_version':'v1','evidence_ids':['e'],'reviewed_by':None,'reviewed_at':None}
  with self.assertRaises(ValueError):cohort.select(w,[d])
 def test_exclusions_take_effect(self):
  w=resolve([obs()])['works'];d={'decision_id':'d1','work_id':w[0]['work_id'],'status':'excluded','reason':'nonlocal','policy_version':'v1','evidence_ids':['source:a'],'reviewed_by':None,'reviewed_at':None}
  r=cohort.select(w,[d],allowed_states={'candidate'});self.assertEqual(r['selected'],[]);self.assertEqual(r['excluded_count'],1)
if __name__=='__main__':unittest.main()
