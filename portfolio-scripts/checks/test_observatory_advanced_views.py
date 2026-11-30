"""Validated annotated frontier figure families, including honest model limits."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from research_observatory import views


def fig(kind,rows,status='observed'):
    return {'figure_id':'frontier-'+kind,'type':kind,'title':'Research evidence',
        'cohort_id':'external-candidate','source_snapshots':['OpenAlex 2026-11-13'],
        'numerator_definition':'source-derived observation counts',
        'denominator_definition':'eligible external records',
        'unit':'works','interpretation':'Exploratory, not an institutional census.',
        'limitations':['No independent attribution','Missing observations are not zero'],
        'status':status,'data':rows,'missing_count':0,'provisional_periods':[]}


class AdvancedViewTests(unittest.TestCase):
    def test_themes_alluvial_renders_observed_weighted_flows(self):
        r=fig('theme_evolution',[
            {'source_period':2010,'target_period':2020,'source_theme':'Tropical infection','target_theme':'Infectious disease','value':7},
            {'source_period':2010,'target_period':2020,'source_theme':'Tropical infection','target_theme':'Public health','value':3},
            {'source_period':2010,'target_period':2020,'source_theme':'Surgery','target_theme':'Surgery','value':2}])
        h=views.render([r]);self.assertIn('theme-flow',h);self.assertIn('Tropical infection',h)
    def test_themes_reject_implicit_fictitious_links(self):
        r=fig('theme_evolution',[{'source_period':2022,'target_period':2018,'source_theme':'A','target_theme':'B','value':5}])
        with self.assertRaises(ValueError):views.render([r])
    def test_themes_require_single_explicit_transition(self):
        r=fig('theme_evolution',[{'source_period':2010,'target_period':2020,'source_theme':'A','target_theme':'B','value':3},
                                  {'source_period':2015,'target_period':2025,'source_theme':'A','target_theme':'C','value':3}])
        with self.assertRaises(ValueError):views.render([r])
    def test_needs_alignment_renders_percentage_dumbbells(self):
        r=fig('needs_alignment',[{'topic':'Infectious disease','need_share':.6,'research_share':.4},
                                 {'topic':'Emergency','need_share':.4,'research_share':.6}])
        h=views.render([r]);self.assertIn('need-marker',h);self.assertIn('research-marker',h)
    def test_needs_alignment_rejects_incomplete_composition(self):
        r=fig('needs_alignment',[{'topic':'Tropical','need_share':.6,'research_share':.9}])
        with self.assertRaises(ValueError):views.render([r])
    def test_translation_links_are_counts_not_causal_impacts(self):
        r=fig('translation',[{'label':'Trial result papers','value':12},{'label':'Grant linked outputs','value':7}])
        self.assertIn('Trial result papers',views.render([r]))
        r['data'][0]['value']=1.5
        with self.assertRaises(ValueError):views.render([r])
    def test_forecast_fan_renders_nesting_and_uncertainty(self):
        r=fig('forecast_fan',[{'year':2027,'median':100,'lo80':80,'hi80':120,'lo95':70,'hi95':130},
                               {'year':2028,'median':108,'lo80':86,'hi80':125,'lo95':75,'hi95':140}],status='exploratory_model')
        r['provisional_periods']=[2027,2028]
        h=views.render([r]);self.assertIn('uncertainty-band-95',h);self.assertIn('uncertainty-band-80',h)
    def test_forecast_fan_rejects_unordered_quantiles(self):
        r=fig('forecast_fan',[{'year':2027,'median':100,'lo80':115,'hi80':120,'lo95':70,'hi95':130}],status='exploratory_model')
        with self.assertRaises(ValueError):views.render([r])
    def test_forecast_fan_rejects_unqualified_observed_state(self):
        r=fig('forecast_fan',[{'year':2027,'median':100,'lo80':90,'hi80':110,'lo95':80,'hi95':120}])
        with self.assertRaises(ValueError):views.render([r])

if __name__=='__main__':unittest.main()
