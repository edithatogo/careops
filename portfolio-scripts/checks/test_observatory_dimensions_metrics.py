"""2026 Dimensions Metrics GET route: public transport, organisational terms gate."""
import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from research_observatory import adapters,harvest,transport


class DimensionsMetricsTests(unittest.TestCase):
    def test_terms_gate_blocks_unregistered_organisation(self):
        with self.assertRaises(transport.AccessBlocked):
            harvest.request('dimensions_metrics',{'doi':'10.1001/jama.2016.9797'},credentials={})

    def test_registered_noncommercial_route_is_https_exact_doi_only(self):
        plan=harvest.request('dimensions_metrics',{'doi':'10.1001/jama.2016.9797'},
                             {'DIMENSIONS_METRICS_REGISTERED':'true'})
        self.assertEqual(plan['url'],'https://metrics-api.dimensions.ai/doi/10.1001%2Fjama.2016.9797')
        self.assertNotIn('Authorization',plan['headers'])
        self.assertEqual(plan['expected_source_ids'],['10.1001/jama.2016.9797'])

    def test_missing_rcr_fcr_are_missing_not_zero(self):
        result=adapters.parse('dimensions_metrics',{'doi':'10.1001/jama.2016.9797',
                  'times_cited':0,'recent_citations':0,'relative_citation_ratio':None,
                  'field_citation_ratio':None,'license':'Use is subject to provider terms'},
                  '2026-11-19T03:00:00Z','https://metrics-api.dimensions.ai/doi/10.1001%2Fjama.2016.9797')
        self.assertEqual(result[0]['rights']['metadata_redistribution'],'restricted')
        values={m['name']:m['value'] for m in result[0]['metrics']}
        self.assertEqual(values['citation_count'],0)
        self.assertIsNone(values['rcr'])
        self.assertIsNone(values['fcr'])

    def test_negative_value_rejected(self):
        with self.assertRaises(ValueError):
            adapters.parse('dimensions_metrics',{'doi':'10.1001/jama.2016.9797','times_cited':-4},
                    '2026-11-19T03:00:00Z','https://metrics-api.dimensions.ai/doi/10.1001%2Fjama.2016.9797')

    def test_unauthorised_query_modes_rejected(self):
        with self.assertRaises(ValueError):
            harvest.request('dimensions_metrics',{'institution':'Cairns'}, {'DIMENSIONS_METRICS_REGISTERED':'true'})

if __name__=='__main__':unittest.main()
