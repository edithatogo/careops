"""Cross-provider metric agreement is paired, source-bound and never summed."""
import math
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from research_observatory import metrics


def work(k, a=None, b=None):
    observations=[]
    for provider,value in [('openalex',a),('crossref',b)]:
        if value is None:continue
        observations.append({'provider':provider,'observed_at':'2026-11-19T10:00:00+10:00',
                             'metrics':[{'name':'citation_count','value':value,'definition':provider+' citation index count'}]})
    return {'work_id':'work:'+str(k),'observations':observations}


class ConcordanceTests(unittest.TestCase):
    def test_agreement_uses_only_eligible_paired_works(self):
        works=[work(1,10,11),work(2,20,19),work(3,30,31),work(4,10,None),work(5,None,7)]
        r=metrics.paired_concordance(works,'openalex','crossref','citation_count','2026-11-19')
        self.assertEqual(r['denominator'],5)
        self.assertEqual(r['paired_eligible'],3)
        self.assertEqual(r['provider_eligible'],{'openalex':4,'crossref':4})
        self.assertAlmostEqual(r['mean_signed_difference_left_minus_right'],-1/3)
        self.assertAlmostEqual(r['spearman_rank_correlation'],1.0)
        self.assertIn('not',r['interpretation'].lower())

    def test_agreement_zero_correlation_unknown_when_constant(self):
        r=metrics.paired_concordance([work(1,4,3),work(2,4,2),work(3,4,1)],
                              'openalex','crossref','citation_count','2026-11-19')
        self.assertIsNone(r['spearman_rank_correlation'])

    def test_conflicting_provider_snapshot_fails_closed(self):
        w=work(1,5,8)
        w['observations'].append({'provider':'openalex','observed_at':'2026-11-19T09:10:00Z',
                                  'metrics':[{'name':'citation_count','value':12,'definition':'openalex citation index count'}]})
        with self.assertRaises(ValueError):
            metrics.paired_concordance([w],'openalex','crossref','citation_count','2026-11-19')

    def test_different_provider_ids_cannot_be_compared(self):
        with self.assertRaises(ValueError):
            metrics.paired_concordance([work(1,1,2)],'openalex','openalex','citation_count','2026-11-19')

    def test_no_pairs_is_reported_as_missing_not_zero_agreement(self):
        r=metrics.paired_concordance([work(1,4,None),work(2,None,8)],
                                  'openalex','crossref','citation_count','2026-11-19')
        self.assertEqual(r['paired_eligible'],0)
        self.assertIsNone(r['mean_signed_difference_left_minus_right'])
        self.assertIsNone(r['spearman_rank_correlation'])

if __name__=='__main__':unittest.main()
