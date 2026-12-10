import sys,json,unittest,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'sync'))
from build_flow import build,C,SP,DV
B=json.loads((ROOT/'sync/binding.example.json').read_text())
def walk(actions):
 for name,a in actions.items():
  yield name,a
  if 'actions' in a:yield from walk(a['actions'])
  if 'else' in a:yield from walk(a['else']['actions'])
class FlowDrafts(unittest.TestCase):
 def test_each_draft_is_off_by_creation_and_has_only_approved_connector_operations(self):
  for k in C['projections']:
   with self.subTest(k=k):
    p=build(B,k); self.assertEqual(p['category'],5); self.assertNotIn('statecode',p)
    cd=json.loads(p['clientdata']); a=cd['properties']['definition']['actions']; flat=dict(walk(a))
    self.assertEqual(set(cd['properties']['connectionReferences']),{SP} if k=='migration-queue' else {SP,DV})
    self.assertEqual(flat['Off_exit']['runAfter'],{'Check_single_control':['Succeeded']})
    self.assertEqual(flat['Observe_exit']['runAfter'],{'Observe_summary':['Succeeded']})
    self.assertEqual(flat['Publish_rows']['runtimeConfiguration']['concurrency']['repetitions'],1)
    for name,act in flat.items():
     if act['type']=='OpenApiConnection':
      inp=act['inputs']; op=inp['host']['operationId']; self.assertIn(op,{'HttpRequest','ListRecords'})
      if op=='ListRecords':self.assertEqual(inp['host']['connectionName'],DV);self.assertNotIn('jmow_worker',inp['parameters']['$select']); self.assertNotIn('jmow_title',inp['parameters']['$select'])
      if op=='HttpRequest' and inp['parameters']['parameters/method']!='GET':self.assertIn(name,{'Create_item','Merge_item'}); self.assertEqual(inp['host']['connectionName'],SP)
    self.assertEqual(flat['Merge_item']['inputs']['parameters']['parameters/headers']['IF-MATCH'],"@items('Publish_rows')?['etag']")
    self.assertEqual(flat['Create_item']['inputs']['retryPolicy']['type'],'none')
    self.assertIn('Recheck_control',flat);self.assertIn('Check_live_switch',flat)
    self.assertNotIn('jmow_SubmitIntake',p['clientdata']);self.assertNotIn('jmow_ApplyCaseAction',p['clientdata'])
 def test_reject_invalid_binding(self):
  for x in ({'row_cap':1001},{'target_site':'https://unapproved.example.com/sites/x'},{'target_list':B['source_list']},{'approval_ref':''},{'epoch':True},{'approved_states':[' ']},{'sharepoint_connection_ref':'../invalid'}):
   with self.subTest(x=x), self.assertRaises(ValueError):build({**B,**x},'migration-queue')
  with self.assertRaises(ValueError):build({**B,'approved_kinds':'not-a-list'},'mirror-tasks')
 def test_binding_checks_survive_python_optimisation(self):
  probe="import json,sys; from build_flow import build; build(json.load(sys.stdin),'migration-queue')"
  for changes in ({},{'row_cap':1001},{'target_site':'https://unapproved.example.com/sites/x'},{'target_list':B['source_list']},{'approval_ref':''}):
   with self.subTest(changes=changes):
    result=subprocess.run([sys.executable,'-O','-c',probe],input=json.dumps({**B,**changes}),text=True,capture_output=True,cwd=ROOT/'sync',check=False)
    self.assertEqual(result.returncode==0,not changes,result.stderr)
if __name__=='__main__':unittest.main()
