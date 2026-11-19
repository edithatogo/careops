import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from research_observatory import views

def fig(kind='timeseries'):
 return {'figure_id':'f1','type':kind,'title':'Observed works','cohort_id':'external-candidates','source_snapshots':['OpenAlex public snapshot 2026-11-13'],'numerator_definition':'works with explicit date','denominator_definition':'selected public source candidates','unit':'works','interpretation':'Descriptive, not a verified census.','limitations':['Affiliation unreviewed'],'status':'synthetic_demonstration','data':[{'year':2023,'value':3},{'year':2024,'value':4}],'missing_count':0,'provisional_periods':[]}

class ViewTests(unittest.TestCase):
 def test_missing_provenance_blocks_figure(self):
  x=fig();x['source_snapshots']=[]
  with self.assertRaises(ValueError):views.validate_figure(x)
 def test_invalid_count_rejected(self):
  x=fig();x['data'][0]['value']=-3
  with self.assertRaises(ValueError):views.render([x])
 def test_html_is_escaped_not_executable(self):
  x=fig();x['title']='</script><img src=x onerror=alert(1)>'
  html=views.render([x]);self.assertNotIn('<img src=x onerror=',html);self.assertIn('&lt;',html)
 def test_synthetic_label_visible(self):
  html=views.render([fig()]);self.assertIn('SYNTHETIC DEMONSTRATION',html);self.assertIn('<svg',html)
 def test_missing_impact_not_plotted_zero(self):
  x=fig('impact_distribution');x['data']=[];x['missing_count']=4
  html=views.render([x]);self.assertIn('No eligible observations',html)
 def test_observed_graph_has_explicit_endpoints(self):
  x=fig('network');x['data']=[{'record_type':'node','id':'a'},{'record_type':'edge','source':'a','target':'b'}]
  with self.assertRaises(ValueError):views.render([x])
 def test_planned_views_not_fabricated(self):
  x=fig();x['status']='planned';x['data']=[]
  self.assertNotIn('<svg',views.render([x]))
 def test_contract_annotation_and_accessibility(self):
  html=views.render([fig()]);self.assertIn('Denominator:',html);self.assertIn('role="img"',html);self.assertIn('OpenAlex public snapshot',html)
if __name__=='__main__':unittest.main()
