import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from research_observatory import metrics,graph,forecast,reconcile
from test_observatory_tier1 import obs,NOW

class MetricTests(unittest.TestCase):
    def test_missing_not_zero_and_provider_not_pooled(self):
        a=obs();a['metrics']=[{'name':'citation_count','value':0,'definition':'x'}]
        b=obs('openalex','W1');b['metrics']=[{'name':'citation_count','value':9,'definition':'y'}]
        c=obs(record_id='10.1234/b',doi='10.1234/b');c['metrics']=[{'name':'citation_count','value':None,'definition':'x'}]
        ws=reconcile.resolve([a,b,c])['works'];m=metrics.metric_summary(ws,'crossref','citation_count',NOW)
        self.assertEqual(m['eligible'],1);self.assertEqual(m['missing'],1);self.assertEqual(m['median'],0)
    def test_vintages_are_explicit(self):
        a=obs();a['metrics']=[{'name':'fwci','value':2,'definition':'x'}]
        w=reconcile.resolve([a])['works'];r=metrics.metric_summary(w,'crossref','fwci','2025-01-01T00:00:00Z')
        self.assertEqual(r['eligible'],0);self.assertIsNone(r['median'])
    def test_incompatible_definitions_fail(self):
        a=obs();b=obs(record_id='10.1234/b',doi='10.1234/b')
        a['metrics']=[{'name':'fwci','value':1,'definition':'one'}];b['metrics']=[{'name':'fwci','value':2,'definition':'other'}]
        with self.assertRaises(ValueError):metrics.metric_summary(reconcile.resolve([a,b])['works'],'crossref','fwci',NOW)
    def test_source_overlap_unique_not_additive(self):
        ws=reconcile.resolve([obs(),obs('openalex','W1')])['works'];m=metrics.source_overlap(ws)
        self.assertEqual(m['unique_works'],1);self.assertEqual(m['provider_memberships'],{'crossref':1,'openalex':1})
    def test_date_conflict_and_incomplete_year_visible(self):
        a=obs();a['dates'].append({'role':'publication','value':'2022','precision':'year'})
        b=obs(record_id='10.1234/b',doi='10.1234/b',year=2026)
        r=metrics.annual_series(reconcile.resolve([a,b])['works'],'crossref',complete_through=2025)
        self.assertEqual(r['ambiguous_date_works'],1);self.assertEqual(r['provisional_count'],1)

class GraphTests(unittest.TestCase):
    def test_external_reference_preserved(self):
        a=obs();a['references']=[{'scheme':'doi','id':'10.1234/outside'}]
        r=graph.reference_graph(reconcile.resolve([a])['works'],'crossref',NOW)
        self.assertEqual(r['external_nodes'],['doi:10.1234/outside']);self.assertFalse(r['edges'][0]['internal'])
    def test_direction_and_components(self):
        r=graph.audit(['a','b','c','d'],[('a','b'),('b','c')])
        self.assertEqual(r['isolated_nodes'],1);self.assertEqual(r['largest_weak_component'],3);self.assertEqual(r['in_degree']['b'],1)
    def test_duplicate_dangling_self_fail(self):
        for e in [[('a','a')],[('a','b'),('a','b')],[('a','x')]]:
            with self.assertRaises(ValueError):graph.audit(['a','b'],e)
    def test_coupling_and_cocitation_not_reversed(self):
        edges=[('a','x'),('a','y'),('b','x'),('b','y')]
        c=graph.projection(edges,'coupling',minimum=2);d=graph.projection(edges,'cocitation',minimum=2)
        self.assertEqual(c['pairs'][0]['a'],'a');self.assertEqual(c['pairs'][0]['weight'],2)
        self.assertEqual(d['pairs'][0]['a'],'x');self.assertAlmostEqual(c['pairs'][0]['cosine'],1)
    def test_pair_budget_fails_closed(self):
        with self.assertRaises(ValueError):graph.projection([(str(i),'x') for i in range(10)],'coupling',max_pair_operations=2)

class ForecastTests(unittest.TestCase):
    def test_future_counts_do_not_change_historic_predictions(self):
        d={y:y-2000 for y in range(2010,2027)}
        a=forecast.evaluate(d,complete_through=2025);d[2026]=9999;b=forecast.evaluate(d,complete_through=2025)
        self.assertEqual(a,b)
    def test_horizon_and_leakage(self):
        r=forecast.evaluate({y:2*(y-2000) for y in range(2010,2026)},complete_through=2025)
        for p in r['backtests']:self.assertLess(p['origin'],p['target']);self.assertEqual(p['target']-p['origin'],p['horizon'])
        self.assertAlmostEqual(r['scores']['1']['linear']['mae'],0)
    def test_missing_year_not_treated_as_zero(self):
        d={y:10 for y in range(2010,2026)};del d[2018]
        with self.assertRaises(ValueError):forecast.evaluate(d,complete_through=2025)
    def test_invalid_counts(self):
        for value in [-1,float('nan'),True]:
            d={y:10 for y in range(2010,2026)};d[2020]=value
            with self.assertRaises(ValueError):forecast.evaluate(d,complete_through=2025)
    def test_insufficient_interval_evidence_withheld(self):
        r=forecast.evaluate({y:10 for y in range(2018,2026)},complete_through=2025)
        self.assertIsNone(r['forecasts'][0]['interval'])
    def test_constant_counts_stay_constant(self):
        r=forecast.evaluate({y:10 for y in range(2000,2026)},complete_through=2025)
        self.assertTrue(all(x['prediction']==10 for x in r['forecasts']))

if __name__=='__main__':unittest.main()
