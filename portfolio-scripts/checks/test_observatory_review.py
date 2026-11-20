"""Adverse-input regressions from the final author review."""
import copy,json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from research_observatory import adapters,cohort,harvest,model,reconcile,transport,views
from test_observatory_tier1 import obs,NOW
from test_observatory_tier3 import fig

class ReviewTests(unittest.TestCase):
 def test_unknown_selector_secret_rejected_without_receipt(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'run'
   with self.assertRaises(ValueError):harvest.run('crossref',{'doi':'10.1234/a','api_key':'synthetic-secret-value'},p)
   self.assertFalse(p.exists())
 def test_competing_openalex_query_modes_rejected(self):
  with self.assertRaises(ValueError):harvest.request('openalex',{'institution':'I123','openalex':'W1'},{'OPENALEX_API_KEY':'synthetic'})
 def test_icite_duplicate_ids_rejected(self):
  with self.assertRaises(ValueError):harvest.request('icite',{'pmids':['123','123']})
 def test_malformed_xml_is_explicit_failed_run(self):
  with tempfile.TemporaryDirectory() as t:
   c=transport.Client(fetch=lambda u,h:(200,{},b'<broken'),sleep=lambda s:None)
   result=harvest.run('pubmed',{'pmids':['123']},Path(t)/'run',client=c)
   self.assertFalse(result['complete']);self.assertEqual(result['stop_reason'],'invalid_source')
 def test_empty_explicit_cohort_is_not_default_permission(self):
  with self.assertRaises(ValueError):cohort.select(reconcile.resolve([obs()])['works'],[],allowed_states=set())
 def test_same_instant_timezone_representation_cannot_hide_conflict(self):
  a=obs();b=copy.deepcopy(a);b['observed_at']='2026-11-19T13:30:00+10:00';b['identifiers']['doi']='10.1234/different'
  with self.assertRaises(ValueError):reconcile.resolve([a,b])
 def test_wrong_nested_types_and_metadata_keys_rejected(self):
  a=obs();a['authorships']='not-a-list'
  with self.assertRaises(ValueError):model.validate(a)
  a=obs();a['metrics']=[{'name':'count','value':1,'definition':'test','private_token':'x'}]
  with self.assertRaises(ValueError):model.validate(a)
 def test_invalid_provisional_annotations_rejected(self):
  a=fig();a['provisional_periods']='2026'
  with self.assertRaises(ValueError):views.validate_figure(a)
 def test_unknown_missingness_is_not_displayed_as_zero(self):
  a=fig();a['missing_count']=None
  text=views.render([a]);self.assertIn('not assessed',text);self.assertNotIn('<b>Missing:</b> 0',text)
 def test_two_networks_use_distinct_svg_marker_ids(self):
  a=fig('network');a['data']=[{'record_type':'node','id':'x'},{'record_type':'node','id':'y'},{'record_type':'edge','source':'x','target':'y'}]
  b=copy.deepcopy(a);b['figure_id']='second'
  text=views.render([a,b]);self.assertNotIn('id="arrow"',text);self.assertIn('id="arrow-0"',text);self.assertIn('id="arrow-1"',text)

if __name__=='__main__':unittest.main()
