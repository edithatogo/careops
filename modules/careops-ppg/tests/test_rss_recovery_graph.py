import base64
import copy
import json
import unittest
from scripts.ppg_rss_recovery_graph import build_recovery, _attach_recovery, bind_rss_workbook
from scripts.ppg_page_integrated_acquisition import _run_after_scope_errors
from scripts.ppg_sourcing_rss_persistence import build, validate
from tests.test_sourcing_rss_persistence import destination
from tests.test_sourcing_rss_flow import REF
from tests.test_integrated_acquisition import runtime
from tests.test_cloud_observation import evaluate


def shared():
    b=destination(); b.update(site='https://fictional.sharepoint.com/teams/review',
        libraryRoot='/teams/review/Evidence',folder='/teams/review/Evidence/rss',
        scriptFolder='/Fictional RSS snapshots')
    return b


class RSSRecoveryGraphTests(unittest.TestCase):
    def test_claim_guards_before_snapshot_and_explicit_origin(self):
        b=shared(); original=build(REF,runtime(),b); flow=build_recovery(REF,runtime(),b)
        self.assertNotIn('RSS_claim_record',original['properties']['definition']['actions'])
        a=flow['properties']['definition']['actions']
        self.assertEqual(_run_after_scope_errors(a),[])
        self.assertIn("equals(empty(outputs('RSS_resume_origin')),empty(outputs('Resume_key')))",a['RSS_require_safe_origin']['expression'])
        self.assertEqual(a['Snapshot_filename']['runAfter'],{'RSS_require_claim':['Succeeded']})
        self.assertIn('overwrite=false',a['RSS_create_claim_if_missing']['actions']['RSS_create_claim']['inputs']['parameters']['parameters/uri'])
        self.assertEqual(a['RSS_claim_pin']['runAfter'],{'RSS_create_claim_if_missing':['Succeeded','Failed','TimedOut']})
        self.assertIn("body('RSS_claim_content')?['$content']",a['RSS_require_claim']['expression'])
        self.assertIn("body('RSS_read_resume_pin')?['UniqueId']",a['RSS_require_claim']['expression'])
        self.assertNotIn('Read_retained_content',str(a))
        self.assertIn("outputs('RSS_resume_origin')",a['Require_snapshot_readable']['expression'])
        self.assertIn("equals(outputs('Read_snapshot_before')?['statusCode'],200)",a['Report_snapshot']['inputs']['resumedExistingSnapshot'])
        self.assertEqual(a['Report_snapshot']['inputs']['resumedFromClaim'],"@not(empty(outputs('RSS_resume_origin')))")
        self.assertTrue(validate(flow,REF,runtime(),b))  # candidate is not the legacy graph

    def test_binding_owner_and_missing_claim_hold(self):
        flow=build_recovery(REF,runtime(),shared());a=flow['properties']['definition']['actions']
        branch=a['Read_source']['else']['actions']
        self.assertIn("equals(outputs('RSS_read_resume_pin')?['statusCode'],200)",branch['RSS_require_resume_pin']['expression'])
        self.assertIn("equals(outputs('RSS_resume_record')?['originRunId'],outputs('RSS_origin'))",branch['RSS_require_resume_binding']['expression'])
        self.assertIn("empty(outputs('Resume_key'))",a['RSS_claim_readable']['expression'])
        self.assertIn("outputs('RSS_resume_record')?['contentJSON']",a['Fingerprint_request']['inputs']['content'])
        self.assertIn("equals(outputs('Resume_key'),outputs('Fingerprint')?['snapshotKey'])",a['Require_fingerprint']['expression'])

    def test_rebinds_only_rss_workbook_and_refuses_unqualified_bindings(self):
        from tests.test_sharepoint_retained_stage import SharePointHashWorkbook
        _,wb,_,site=SharePointHashWorkbook().fixture()
        b=shared();b.update(site=site,libraryRoot='/sites/pilot/Evidence',folder='/sites/pilot/Evidence/rss')
        r=runtime();flow=build_recovery(REF,r,b);original=copy.deepcopy(flow)
        old={k:r[k] for k in ('source','drive','file')}
        result,proof=bind_rss_workbook(flow,wb,old,site)
        file_url_only=copy.deepcopy(wb); file_url_only['fileURL']=file_url_only.pop('nativeURL')
        rebound,_=bind_rss_workbook(flow,file_url_only,old,site)
        self.assertEqual(rebound,result)
        self.assertEqual(flow,original);self.assertEqual(proof['workbookCallsRebound'],1)
        self.assertFalse(proof['runtimeQualified'])
        a=result['properties']['definition']['actions']['Fingerprint_feed']['inputs']['parameters']
        before=original['properties']['definition']['actions']['Fingerprint_feed']['inputs']['parameters']
        self.assertEqual(a,{**before,'source':site,'drive':wb['driveId'],'file':wb['fileId']})
        for key,value in [('quietEffectsReadAfterCreate',False),('source','https://other.sharepoint.com/sites/pilot')]:
            bad=copy.deepcopy(wb);bad[key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):bind_rss_workbook(flow,bad,old,site)
        bad=copy.deepcopy(flow);bad['properties']['definition']['actions']['extra']=copy.deepcopy(bad['properties']['definition']['actions']['Fingerprint_feed'])
        with self.assertRaises(ValueError):bind_rss_workbook(bad,wb,old,site)
        with self.assertRaises(ValueError):bind_rss_workbook(flow,wb,{**old,'file':'different'},site)

    def test_claim_predicate_reconciles_exact_bytes_and_rejects_conflicts(self):
        b=shared();a=build_recovery(REF,runtime(),b)['properties']['definition']['actions']
        record={'kind':'ppg-rss-recovery-record-v1','sourceURL':'https://www.safetyandquality.gov.au/rss.xml',
                'snapshotKey':'a'*64,'payloadBytes':10,'originRunId':'original','contentJSON':'café'}
        raw=json.dumps(record,separators=(',',':'),ensure_ascii=False).encode()
        name='rss-claim-'+record['snapshotKey']+'.json'
        pin={'UniqueId':'fictional-guid','ETag':'"version-1"','Length':str(len(raw)),
             'UIVersionLabel':'1.0','ServerRelativeUrl':b['folder']+'/'+name}
        bodies={'RSS_claim_before':copy.deepcopy(pin),'RSS_claim_pin':copy.deepcopy(pin),
                'RSS_claim_after':copy.deepcopy(pin),'RSS_read_resume_pin':copy.deepcopy(pin),
                'RSS_claim_content':{'$content':base64.b64encode(raw).decode()}}
        outputs={'RSS_claim_record':record,'RSS_claim_before':{'statusCode':200},
                 'RSS_resume_origin':'original','RSS_claim_name':name}
        expression=a['RSS_require_claim']['expression']
        self.assertTrue(evaluate(expression,bodies,outputs))
        for case in ('owner','bytes','version','etag','length','replacement','path'):
            changed=copy.deepcopy(bodies);values=copy.deepcopy(outputs)
            if case=='owner':values['RSS_claim_record']['originRunId']='other'
            if case=='bytes':changed['RSS_claim_content']['$content']=base64.b64encode(raw+b' ').decode()
            if case=='version':changed['RSS_claim_pin']['UIVersionLabel']='2.0'
            if case=='etag':changed['RSS_claim_after']['ETag']='changed'
            if case=='length':changed['RSS_claim_pin']['Length']=str(len(raw)+1)
            if case=='replacement':
                changed['RSS_claim_pin']['UniqueId']='replacement';changed['RSS_claim_after']['UniqueId']='replacement'
            if case=='path':changed['RSS_claim_after']['ServerRelativeUrl']='/other'
            with self.subTest(case=case):self.assertFalse(evaluate(expression,changed,values))
        for status in (200,404,403,500):
            with self.subTest(status=status):
                self.assertEqual(evaluate(a['RSS_claim_readable']['expression'],{},
                    {'RSS_claim_before':{'statusCode':status},'Resume_key':''}),status in (200,404))
        self.assertFalse(evaluate(a['RSS_claim_readable']['expression'],{},
            {'RSS_claim_before':{'statusCode':404},'Resume_key':'a'*64}))

    def test_refuses_legacy_and_duplicate_or_active_graphs(self):
        with self.assertRaises(ValueError):build_recovery(REF,runtime(),destination())
        b=shared();flow=build(REF,runtime(),b);candidate=build_recovery(REF,runtime(),b)
        with self.assertRaises(ValueError):_attach_recovery(candidate,b)
        changed=copy.deepcopy(flow);changed['properties']['state']='Started'
        with self.assertRaises(ValueError):_attach_recovery(changed,b)

if __name__ == '__main__': unittest.main()
