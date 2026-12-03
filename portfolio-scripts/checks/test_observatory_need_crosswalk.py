"""Never equate mismatched population-health and research categories by title."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from research_observatory import needs


class CrosswalkTests(unittest.TestCase):
    def test_explicit_fractional_crosswalk_conserves_measures(self):
        rows=[{'code':'A','value':60},{'code':'B','value':40}]
        mappings=[{'code':'A','topic':'infectious','weight':.5},
                  {'code':'A','topic':'emergency','weight':.5},
                  {'code':'B','topic':'emergency','weight':1.0}]
        p=needs.project_topics(rows,mappings,crosswalk_version='v2',mapping_review='pending')
        self.assertEqual(p['rows'],[{'topic':'emergency','value':70.0},{'topic':'infectious','value':30.0}])
        self.assertEqual(p['source_total'],100)
        self.assertFalse(p['authoritatively_adjudicated'])
    def test_partial_mappings_cannot_fabricate_zero_need(self):
        rows=[{'code':'A','value':60},{'code':'B','value':40}]
        mappings=[{'code':'A','topic':'infectious','weight':1}]
        with self.assertRaises(ValueError):needs.project_topics(rows,mappings,crosswalk_version='v1',mapping_review='pending')
    def test_multiplicity_weights_must_sum_one(self):
        rows=[{'code':'A','value':30}]
        for weights in ([.5,.6],[.3,.6]):
            with self.assertRaises(ValueError):
                needs.project_topics(rows,[{'code':'A','topic':'infectious','weight':weights[0]},
                                          {'code':'A','topic':'emergency','weight':weights[1]}],
                                     crosswalk_version='v1',mapping_review='pending')
    def test_duplicates_and_unknown_measure_are_blocked(self):
        with self.assertRaises(ValueError):needs.project_topics([{'code':'A','value':3},{'code':'A','value':2}],
           [{'code':'A','topic':'infectious','weight':1}],crosswalk_version='v1',mapping_review='pending')
        with self.assertRaises(ValueError):needs.project_topics([{'code':'A','value':None}],
           [{'code':'A','topic':'infectious','weight':1}],crosswalk_version='v1',mapping_review='pending')

if __name__=='__main__':unittest.main()
