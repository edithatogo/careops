import base64
import copy
import json
import subprocess
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from scripts.ppg_rss_resume_preflight import validate_resume, validate_claim_readback, validate_resume_readback
from scripts.ppg_rss_recovery_record import make_record


class RSSResumePreflightTests(unittest.TestCase):
    def setUp(self):
        self.now=datetime(2026,10,29,tzinfo=timezone.utc)
        self.record=make_record('{"items":[],"method":"native-FeedItem-canonical-JSON-v1","sourceURL":"https://www.safetyandquality.gov.au/rss.xml"}','run-1')
        self.run={'name':'run-1','id':'/providers/Microsoft.Flow/environments/env-1/flows/flow-1/runs/run-1','properties':{'status':'Cancelled','endTime':'2026-10-28T23:59:59Z'}}
        self.args={'environment':'env-1','flow':'flow-1','origin':'run-1','snapshot_key':self.record['snapshotKey'],'claim_record':self.record,'observed_at':self.now,'now':self.now}

    def test_terminal_bound_run_only_enables_further_checks(self):
        result=validate_resume(self.run,**self.args)
        self.assertTrue(result['eligibleForFurtherPreflight'])
        self.assertFalse(result['runAuthorized']);self.assertFalse(result['claimPinsVerified'])
        alternate=copy.deepcopy(self.run);alternate['id']=alternate['id'].replace('Microsoft.Flow','Microsoft.ProcessSimple')
        self.assertTrue(validate_resume(alternate,**self.args)['eligibleForFurtherPreflight'])
        for status in ('Running','Waiting','Canceling','Unknown'):
            changed=copy.deepcopy(self.run);changed['properties']['status']=status
            with self.subTest(status=status), self.assertRaises(ValueError):validate_resume(changed,**self.args)

    def test_wrong_target_missing_terminal_and_stale_read_hold(self):
        for key,value in [('name','another'),('id','/providers/Microsoft.Flow/environments/env-1/flows/other/runs/run-1')]:
            changed=copy.deepcopy(self.run);changed[key]=value
            with self.subTest(key=key), self.assertRaises(ValueError):validate_resume(changed,**self.args)
        for end in (None,'bad','2026-10-30T00:00:00Z','2026-10-28T23:59:59'):
            changed=copy.deepcopy(self.run);changed['properties']['endTime']=end
            with self.subTest(end=end),self.assertRaises(ValueError):validate_resume(changed,**self.args)
        for observed in (self.now-timedelta(seconds=301),self.now+timedelta(seconds=1),self.now.replace(tzinfo=None)):
            with self.subTest(observed=observed), self.assertRaises(ValueError):validate_resume(self.run,**{**self.args,'observed_at':observed})
        with self.assertRaises(ValueError):validate_resume(self.run,**{**self.args,'snapshot_key':'0'*64})


    def test_claim_readback_requires_exact_stable_pin_and_bytes(self):
        raw=json.dumps(self.record,ensure_ascii=False,separators=(',',':')).encode()
        path='/sites/example/Evidence/rss-claim-'+self.record['snapshotKey']+'.json'
        pin={'UniqueId':str(uuid.UUID(int=1)),'ETag':'"v1"',
             'Length':str(len(raw)),'UIVersionLabel':'1.0','ServerRelativeUrl':path}
        args={'expected_path':path,'snapshot_key':self.record['snapshotKey'],'origin':'run-1'}
        result=validate_claim_readback(raw,pin,copy.deepcopy(pin),**args)
        self.assertTrue(result['claimPinsVerified']);self.assertFalse(result['runAuthorized'])
        for field,value in [('ETag','changed'),('UniqueId',str(uuid.UUID(int=2))),('Length','1'),('UIVersionLabel','2.0'),('ServerRelativeUrl','/other')]:
            changed=copy.deepcopy(pin);changed[field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):validate_claim_readback(raw,pin,changed,**args)
        for invalid_length in (float(len(raw)) + 0.5, True, str(len(raw)) + '.0'):
            invalid={**pin,'Length':invalid_length}
            with self.subTest(length=invalid_length),self.assertRaises(ValueError):validate_claim_readback(raw,invalid,invalid,**args)
        invalid={**pin,'UniqueId':str(uuid.UUID(int=0))}
        with self.assertRaises(ValueError):validate_claim_readback(raw,invalid,invalid,**args)
        with self.assertRaises(ValueError):validate_claim_readback(raw+b' ',pin,pin,**args)
        with self.assertRaises(ValueError):validate_claim_readback(raw,pin,pin,**{**args,'origin':'other'})
        duplicate=raw[:-1]+b',"kind":"duplicate"}'
        duplicate_pin={**pin,'Length':str(len(duplicate))}
        with self.assertRaises(ValueError):validate_claim_readback(duplicate,duplicate_pin,duplicate_pin,**args)


    def test_combined_preflight_refuses_partial_or_mixed_evidence(self):
        raw=json.dumps(self.record,ensure_ascii=False,separators=(',',':')).encode()
        path='/sites/example/Evidence/rss-claim-'+self.record['snapshotKey']+'.json'
        pin={'UniqueId':str(uuid.UUID(int=1)),'ETag':'"v1"','Length':str(len(raw)),
             'UIVersionLabel':'1.0','ServerRelativeUrl':path}
        args={k:v for k,v in self.args.items() if k!='claim_record'}
        args.update(claim_bytes=raw,claim_before=pin,claim_after=copy.deepcopy(pin),expected_path=path)
        result=validate_resume_readback(self.run,**args)
        self.assertTrue(result['claimPinsVerified']);self.assertFalse(result['nativeReadAuthenticated'])
        self.assertFalse(result['destinationEffectsQualified']);self.assertFalse(result['runAuthorized'])
        changed=copy.deepcopy(self.run);changed['properties']['status']='Running'
        with self.assertRaises(ValueError):validate_resume_readback(changed,**args)
        with self.assertRaises(ValueError):validate_resume_readback(self.run,**{**args,'claim_after':{**pin,'ETag':'different'}})
        with self.assertRaises(ValueError):validate_resume_readback(self.run,**{**args,'origin':'wrong-run'})


    def test_private_stdin_operator_returns_only_sanitized_evidence(self):
        raw=json.dumps(self.record,ensure_ascii=False,separators=(',',':')).encode()
        path='/sites/example/Evidence/rss-claim-'+self.record['snapshotKey']+'.json'
        pin={'UniqueId':str(uuid.UUID(int=1)),'ETag':'"v1"','Length':str(len(raw)),
             'UIVersionLabel':'1.0','ServerRelativeUrl':path}
        payload={'run':self.run,'environment':'env-1','flow':'flow-1','origin':'run-1',
            'snapshotKey':self.record['snapshotKey'],'claimBase64':base64.b64encode(raw).decode(),
            'claimPin':pin,'expectedPath':path,'observedAt':self.now.isoformat(),'now':self.now.isoformat()}
        proc=subprocess.run([sys.executable,'-m','scripts.ppg_rss_resume_preflight'],input=json.dumps(payload),text=True,capture_output=True)
        self.assertEqual(proc.returncode,0);result=json.loads(proc.stdout)
        self.assertTrue(result['claimPinsVerified']);self.assertFalse(result['runAuthorized'])
        self.assertNotIn('contentJSON',proc.stdout);self.assertNotIn(path,proc.stdout)
        payload['claimPin']['ETag']=''
        proc=subprocess.run([sys.executable,'-m','scripts.ppg_rss_resume_preflight'],input=json.dumps(payload),text=True,capture_output=True)
        self.assertNotEqual(proc.returncode,0);self.assertNotIn(path,proc.stderr)

if __name__=='__main__':unittest.main()
