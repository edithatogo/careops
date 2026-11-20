import sys,unittest,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from research_observatory import needs
from test_observatory_tier1 import NOW

def ds(unit='DALYs',values=(70,30)):
 return {'dataset_id':'synthetic','version':'1','geography':'FNQ-test','population':'all ages test','period_start':2020,'period_end':2025,'unit':unit,'standardisation':'crude','crosswalk_version':'fictional-v1','source_url':'https://example.org/fixture','observed_at':NOW,'rows':[{'topic':'A','value':values[0]},{'topic':'B','value':values[1]}],'missing_topics':[],'counting':'exclusive','denominator_value':sum(values)}

class NeedTests(unittest.TestCase):
 def test_share_comparison_not_causal_priority(self):
  a=needs.align(ds(),ds('publications',(20,80)));self.assertAlmostEqual(a['rows'][0]['share_gap'],.5);self.assertIsNone(a['investment_priority_score'])
 def test_different_geography_rejected(self):
  a=ds();b=ds('publications');b['geography']='Other'
  with self.assertRaises(ValueError):needs.align(a,b)
 def test_different_period_rejected(self):
  a=ds();b=ds('publications');b['period_start']=2019
  with self.assertRaises(ValueError):needs.align(a,b)
 def test_missing_need_not_zero(self):
  a=ds();a['missing_topics']=['C']
  with self.assertRaises(ValueError):needs.align(a,ds('publications'))
 def test_double_counting_and_unapproved_crosswalk(self):
  a=ds();a['counting']='full_overlap'
  with self.assertRaises(ValueError):needs.align(a,ds('publications'))
  a=ds();a['crosswalk_version']='other'
  with self.assertRaises(ValueError):needs.align(a,ds('publications'))
 def test_declared_denominator_must_reconcile(self):
  a=ds();a['denominator_value']=200
  with self.assertRaises(ValueError):needs.align(a,ds('publications'))
 def test_negative_and_nonfinite_fail(self):
  for value in [-1,float('nan'),True]:
   a=ds();a['rows'][0]['value']=value
   with self.assertRaises(ValueError):needs.align(a,ds('publications'))
 def test_patient_records_not_accepted(self):
  a=ds();a['patient_ids']=['not-for-this-tool']
  with self.assertRaises(ValueError):needs.align(a,ds('publications'))
 def test_zero_need_ratio_undefined(self):
  a=needs.align(ds(values=(0,100)),ds('publications'))
  self.assertIsNone(a['rows'][0]['research_to_need_ratio'])

if __name__=='__main__':unittest.main()
