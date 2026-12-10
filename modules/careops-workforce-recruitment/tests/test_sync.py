import sys, unittest, json, uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'sync'))
from reconcile import plan
CASE_ID='a0000000-0000-4000-8000-000000000001'; SECOND_CASE_ID='a0000000-0000-4000-8000-000000000002'
SCOPE_ID='b0000000-0000-4000-8000-000000000001'
CFG=dict(mode='Observe',authority='Dataverse',scope_key=SCOPE_ID,epoch=1,facility='Test Hospital',service='TEST',term='2027-T1',year=2027,approval='TEST-ONLY',row_cap=100)
# Fictional projection inputs; the constants above are record IDs, not credentials.
ROW=dict(
 jmow_caseid=CASE_ID,
 jmow_facility='Test Hospital',
 jmow_service='TEST',
 jmow_term='2027-T1',
 jmow_state='Example',
 modifiedon='2026-11-30T00:00:00Z',
 **{'@odata.etag':'W/"1"'},
 jmow_title='must not copy',
 jmow_worker='private',
)
class SyncTests(unittest.TestCase):
 def p(self,rows=None,existing=None,**kw):
  cfg=kw.pop('cfg',CFG); kind=kw.pop('kind','mirror-cases')
  return plan(cfg,kind,[ROW] if rows is None else rows,[] if existing is None else existing,**dict(source_complete=True,target_complete=True,**kw))
 def test_off_has_no_actions(self):
  self.assertEqual(self.p(cfg={**CFG,'mode':'Off'})['status'],'Off')
  self.assertFalse(self.p(cfg={**CFG,'mode':'Off'})['writes'])
 def test_observe_never_writes_and_no_sensitive_fields(self):
  r=self.p(); self.assertEqual(r['status'],'Observe'); self.assertFalse(r['writes']); self.assertEqual(r['counts']['create'],1)
  r=self.p(cfg={**CFG,'mode':'Publish'}); self.assertEqual(r['status'],'Publish'); data=r['writes'][0]['fields']; self.assertEqual(data['jmow_key'],CASE_ID); self.assertNotIn('must not copy',str(data)); self.assertNotIn('private',str(data))
 def test_replay_and_update(self):
  c={**CFG,'mode':'Publish'}; first=self.p(cfg=c)['writes'][0]['fields']; old={**first,'ID':10,'etag':'"1"'}
  self.assertEqual(self.p(existing=[old],cfg=c)['counts']['unchanged'],1)
  new={**ROW,'jmow_state':'Next','modifiedon':'2026-12-01T00:00:00Z','@odata.etag':'W/"2"'}
  p=self.p(rows=[new],existing=[old],cfg=c); self.assertEqual(p['writes'][0]['action'],'update'); self.assertEqual(p['writes'][0]['if_match'],'"1"')
 def test_drift_and_stale_and_removed_hold(self):
  c={**CFG,'mode':'Publish'}; old={**self.p(cfg=c)['writes'][0]['fields'],'ID':10,'etag':'"1"'}
  for rows,ex in [([ROW],[{**old,'StateText':'altered'}]),([ROW],[{**old,'SourceModifiedUtc':'2026-12-01T00:00:00Z'}]),([],[old])]:
   result=self.p(rows=rows,existing=ex,cfg=c); self.assertEqual(result['status'],'Hold'); self.assertFalse(result['writes'])
 def test_scope_duplicates_and_cap_hold(self):
  for rows in [[{**ROW,'jmow_service':'Other'}],[ROW,ROW],[{**ROW,'@odata.etag':None}]]:
   self.assertEqual(self.p(rows=rows)['status'],'Hold')
  self.assertEqual(self.p(rows=[ROW, {**ROW,'jmow_caseid':SECOND_CASE_ID}],cfg={**CFG,'row_cap':1})['status'],'Hold')
 def test_incomplete_and_wrong_authority(self):
  self.assertEqual(plan(CFG,'mirror-cases',[ROW],[],source_complete=False,target_complete=True)['status'],'Hold')
  self.assertEqual(self.p(cfg={**CFG,'authority':'Lists'})['status'],'Hold')
  self.assertEqual(self.p(cfg={**CFG,'approval':''})['status'],'Hold')
 def test_invalid_keys_timestamps_and_fractional_fte_hold_before_any_writes(self):
  allocation={**ROW,'jmow_assignmentid':CASE_ID,'jmow_start':None,'jmow_end':None,'jmow_fte':500}
  bad_rows=[('mirror-cases',{**ROW,'jmow_caseid':'----'+'a'*32}),('mirror-cases',{**ROW,'modifiedon':'2027-01-01'}),('mirror-allocations',{**allocation,'jmow_fte':0.5}),('mirror-allocations',{**allocation,'jmow_fte':2147483648}),('mirror-allocations',{**allocation,'jmow_end':'not-a-date'})]
  for kind,row in bad_rows:
   with self.subTest(kind=kind,row=row):
    valid=allocation if kind=='mirror-allocations' else ROW
    id_field='jmow_assignmentid' if kind=='mirror-allocations' else 'jmow_caseid'
    result=self.p(rows=[{**valid,id_field:SECOND_CASE_ID},row],kind=kind,cfg={**CFG,'mode':'Publish'})
    self.assertEqual(result['status'],'Hold');self.assertFalse(result['writes'])
 def test_local_stage_is_not_a_dataverse_command(self):
  local=dict(jmow_key=CASE_ID,CandidateKey=SECOND_CASE_ID,Facility='Test Hospital',Service='TEST',ClinicalYear=2027,RecruitmentStage='Offer drafting',ID=1,Modified='2026-11-30T00:00:00Z',etag='"1"',GivenName='not allowed',MyHRRef='not allowed')
  c={**CFG,'authority':'Lists','mode':'Publish'}; r=self.p(rows=[local],cfg=c,kind='migration-queue'); self.assertEqual(r['status'],'Publish'); f=r['writes'][0]['fields']; self.assertEqual(f['CandidateKey'],SECOND_CASE_ID); self.assertEqual(f['StageText'],'Offer drafting'); self.assertEqual(f['SourceListItemId'],1); self.assertNotIn('not allowed',str(f)); self.assertNotIn('jmow_submit',f)
  self.assertEqual(self.p(rows=[{**local,'ClinicalYear':2028}],cfg=c,kind='migration-queue')['status'],'Hold')
 def test_generated_schema_and_mapping(self):
  m=json.loads((ROOT/'sync/sync-contract.json').read_text()); c=json.loads((ROOT/'reference/list-contract.json').read_text()); inv=json.loads((ROOT/'reference/dataverse-projection-schema.json').read_text()); li={l['id']:l for l in c['lists']}
  for name,t in m['projections'].items():
   fields={x['name'] for x in li[name]['fields']}; self.assertTrue(set(t['mapping'])<=fields)
   if t['authority']=='Dataverse': self.assertTrue(set(t['mapping'].values())<=set(inv['tables'][t['source']]['fields']))
  self.assertEqual(m['default_mode'],'Off')
if __name__=='__main__':unittest.main()
