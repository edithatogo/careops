# SPDX-License-Identifier: Apache-2.0
import base64
import copy
import hashlib
import json
import unittest
from scripts.study_source_admission import prepare, validate, schema


def proof():
    raw=json.dumps({'protocolSection': {'identificationModule': {'nctId': 'NCT12345678', 'briefTitle': 'Fictional trial'}}}).encode()
    return {'raw_base64':base64.b64encode(raw).decode(),'manifest':{'complete':True,'count':1,'source':'clinicaltrials.gov','requested_ids':['NCT12345678'],'captured_utc':'2026-11-06T00:00:00Z','files':[{'name':'NCT12345678.json','http':200,'source_url':'https://clinicaltrials.gov/api/v2/studies/NCT12345678','bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}]}}


class StudyAdmissionTests(unittest.TestCase):
    def plan(self):return prepare(proof(),'https://example.sharepoint.com/personal/example_operator/Documents/Fictional%20archive')

    def test_exact_original_body_and_source_owned_fields(self):
        p=self.plan();self.assertEqual(validate(p),p)
        envelope=json.loads(base64.b64decode(p['archive']['base64']))
        self.assertEqual(envelope['response']['body'],json.loads(base64.b64decode(p['proof']['raw_base64'])))
        self.assertEqual(p['after']['SourceKey'],'clinicaltrials.gov:NCT12345678')
        self.assertNotIn('OperatorNotes',p['after'])
        self.assertNotIn('Reviewed',p['after'])

    def test_forged_hash_status_scope_and_record_refused(self):
        for field,value in [('sha256','0'*64),('http',403),('bytes',1),('source_url','https://example.org')]:
            p=proof();p['manifest']['files'][0][field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):prepare(p,'https://example.org/folder')
        p=proof();p['manifest']['requested_ids']=['NCT87654321']
        with self.assertRaises(ValueError):prepare(p,'https://example.org/folder')

    def test_no_plan_or_archive_tampering(self):
        for mutate in [lambda p:p['after'].update(OperatorNotes='overwrite'),lambda p:p.update(operation='update'),lambda p:p['archive'].update(sha256='0'*64)]:
            p=copy.deepcopy(self.plan());mutate(p)
            with self.assertRaises(ValueError):validate(p)

    def test_original_capture_unchanged(self):
        p=proof();old=copy.deepcopy(p);prepare(p,'https://example.org/folder');self.assertEqual(old,p)

    def test_schema_requires_plain_fields_and_unique_key(self):
        p=self.plan(); notes={'FullStudyTitle','OfficialTitle','LeadSponsor','StartDateSource','CompletionDateSource','LastUpdateSource','ArchiveFileURL'}
        f=[{'InternalName':k,'TypeAsString':'Note' if k in notes else 'Text','ReadOnlyField':False,'Indexed':k=='SourceKey','EnforceUniqueValues':k=='SourceKey'} for k in p['after']]
        self.assertEqual(schema(f),{'schema':'pass'})
        f[0]['ReadOnlyField']=True
        with self.assertRaises(ValueError):schema(f)
