import copy
import unittest
from scripts.ppg_sourcing_rss_flow import API, URL, build, validate

REF={'id':API,'connectionName':'fictional-public-RSS','source':'Embedded'}


class RSSFlowTests(unittest.TestCase):
    def test_only_fixed_feed_manual_no_date_filter_no_retry(self):
        f=build(REF);self.assertEqual(validate(f,REF),[])
        d=f['properties']['definition'];self.assertEqual(d['triggers']['manual']['kind'],'Button')
        a=d['actions']['Read_selected_feed'];self.assertEqual(a['inputs']['parameters'],{'feedUrl':URL})
        self.assertEqual(a['inputs']['retryPolicy'],{'type':'none'})
        self.assertFalse(d['actions']['Report_feed']['inputs']['checkpointAdvanced'])

    def test_changed_feed_reference_since_and_delivery_refuse(self):
        for kind in ('url','since','reference','trigger','alerts'):
            f=build(REF)
            if kind=='url':f['properties']['definition']['actions']['Read_selected_feed']['inputs']['parameters']['feedUrl']='https://other.example/feed'
            elif kind=='since':f['properties']['definition']['actions']['Read_selected_feed']['inputs']['parameters']['since']='2026-01-01'
            elif kind=='reference':f['properties']['connectionReferences']['shared_rss']['connectionName']='other'
            elif kind=='trigger':f['properties']['definition']['triggers']['manual']['type']='Recurrence'
            else:f['properties']['flowFailureAlertSubscribed']=True
            with self.subTest(kind=kind):self.assertTrue(validate(f,REF))

    def test_invalid_and_invoker_reference_refused_without_changing_input(self):
        old=copy.deepcopy(REF);build(REF);self.assertEqual(REF,old)
        for ref in (None,{},dict(REF,source='Invoker')):
            with self.assertRaises(ValueError):build(ref)
        self.assertTrue(validate({},REF))


if __name__=='__main__':unittest.main()
