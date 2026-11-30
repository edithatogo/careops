"""Fictional producer-owned claim guards; no native mutations."""
import base64
import copy
import json
import unittest
from scripts.ppg_cloud_observation import build
from scripts.ppg_processing_claim import append_processing_claim
from scripts.ppg_page_integrated_acquisition import _run_after_scope_errors
from tests.test_cloud_observation import fixture, persistence_actions, evaluate


class ProcessingClaim(unittest.TestCase):
    def flow(self):
        p,r,b=fixture();original=build(p,r,b)
        return original,append_processing_claim(original,b),b

    def test_immutable_source_claim_and_graph_preserved_with_separate_create_only_claim(self):
        old,new,b=self.flow();a=persistence_actions(new)
        self.assertEqual(a['Read_capture_claim'],persistence_actions(old)['Read_capture_claim'])
        self.assertNotIn('Processing_claim_record',persistence_actions(old))
        self.assertEqual(a['Read_observation_before']['runAfter'],{'Report_processing_claim':['Succeeded']})
        create=a['Create_processing_claim_if_missing']['actions']['Create_processing_claim']['inputs']
        self.assertIn('overwrite=false',create['parameters']['parameters/uri'])
        self.assertIn('/source-processing-',a['Read_processing_claim_before']['inputs']['parameters']['parameters/uri'])
        self.assertEqual(create['retryPolicy'],{'type':'none'})
        self.assertEqual(_run_after_scope_errors(new['properties']['definition']['actions']),[])

    def test_resume_accepts_exact_owner_and_refuses_changed_owner_bytes_version_or_pin(self):
        _,flow,b=self.flow();a=persistence_actions(flow);record=copy.deepcopy(a['Processing_claim_record']['inputs']);record['originRunId']='fictional-original-run'
        raw=json.dumps(record,separators=(',',':'),ensure_ascii=False).encode()
        pin={'UniqueId':'fictional-claim','ETag':'"1"','Length':str(len(raw)),'UIVersionLabel':'1.0',
             'ServerRelativeUrl':b['folder']+'/source-processing-'+b['replayKey']+'.json'}
        bodies={'Read_processing_claim_before':copy.deepcopy(pin),'Read_processing_claim_pin':pin,'Read_processing_claim_after_content':copy.deepcopy(pin),
                'Read_processing_claim_content':{'$content':base64.b64encode(raw).decode()}}
        outputs={'Processing_claim_record':record,'Read_processing_claim_before':{'statusCode':200}}
        expression=a['Require_processing_claim']['expression']
        self.assertTrue(evaluate(expression,bodies,outputs))
        for case in ['owner','bytes','version','etag','identity','length','replacedAfterProbe']:
            with self.subTest(case=case):
                altered=copy.deepcopy(bodies);expected=copy.deepcopy(outputs)
                if case=='owner':expected['Processing_claim_record']['originRunId']='competing-run'
                if case=='bytes':altered['Read_processing_claim_content']['$content']=base64.b64encode(raw+b' ').decode()
                if case=='version':altered['Read_processing_claim_pin']['UIVersionLabel']='2.0'
                if case=='etag':altered['Read_processing_claim_after_content']['ETag']='"2"'
                if case=='replacedAfterProbe':
                    altered['Read_processing_claim_pin']['UniqueId']='replacement'
                    altered['Read_processing_claim_after_content']['UniqueId']='replacement'
                if case=='length':altered['Read_processing_claim_pin']['Length']=str(len(raw)+1)
                if case=='identity':altered['Read_processing_claim_after_content']['UniqueId']='replacement'
                self.assertFalse(evaluate(expression,altered,expected))

    def test_failed_or_lost_create_ack_is_read_before_any_new_observation(self):
        _,flow,_=self.flow();a=persistence_actions(flow)
        self.assertEqual(a['Read_processing_claim_pin']['runAfter'],{'Create_processing_claim_if_missing':['Succeeded','Failed','TimedOut']})
        self.assertEqual(a['Read_observation_before']['runAfter'],{'Report_processing_claim':['Succeeded']})
        self.assertFalse(a['Processing_claim_record']['inputs']['checkpointAdvanced'])

    def test_unreadable_response_never_enters_create_branch(self):
        _,flow,_=self.flow();expression=persistence_actions(flow)['Require_processing_claim_readable']['expression']
        for status in [200,404,403,500,None]:
            with self.subTest(status=status):self.assertEqual(evaluate(expression,{}, {'Read_processing_claim_before':{'statusCode':status},'Observation_resume_input':''}),status in (200,404))

    def test_double_installation_and_missing_capture_guard_refuse(self):
        _,flow,b=self.flow()
        with self.assertRaises(ValueError):append_processing_claim(flow,b)
        old,_,b=self.flow();persistence_actions(old)['Read_observation_before']['runAfter']={}
        with self.assertRaises(ValueError):append_processing_claim(old,b)

    def test_missing_resume_claim_cannot_be_fabricated_and_owned_claim_allows_missing_observation(self):
        _,flow,_=self.flow();a=persistence_actions(flow)
        self.assertFalse(evaluate(a['Require_processing_claim_readable']['expression'],{}, {'Read_processing_claim_before':{'statusCode':404},'Observation_resume_input':'invented-origin'}))
        outputs={'Read_observation_before':{'statusCode':404},'Observation_origin_run':'original','Report_processing_claim':{'claimVerified':True,'originRunId':'original'}}
        self.assertTrue(evaluate(a['Require_observation_readable']['expression'],{},outputs))
        outputs['Report_processing_claim']['originRunId']='other'
        self.assertFalse(evaluate(a['Require_observation_readable']['expression'],{},outputs))

    def test_maintained_integrated_builder_always_includes_processing_claim(self):
        from scripts.ppg_page_integrated_acquisition import build as integrated
        from tests.test_ppg_page_integrated_acquisition import matching_fixture, page_for
        p,r,b=matching_fixture();actions=persistence_actions(integrated(p,r,b,page_for(p)))
        self.assertIn('Create_processing_claim_if_missing',actions)
        self.assertEqual(actions['Read_observation_before']['runAfter'],{'Report_processing_claim':['Succeeded']})
        self.assertTrue(actions['Processing_claim_record']['inputs']['captureClaimRemainsReadOnly'])
