import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

try:
    from scripts.ppg_external_catalogue import (page_inventory, payloads, validate, snapshot,
        reconstruct, changes, filtered_list_url, prepare_reference_records,
        prepare_exact_candidate_records)
    from jsonschema import FormatChecker
    if not {'date-time', 'uri'} <= FormatChecker.checkers.keys():
        raise unittest.SkipTest('Optional external catalogue format profile is not installed; run its hash-locked Python 3.15.1 profile')
except ModuleNotFoundError as error:
    if error.name not in {'bs4', 'jsonschema', 'referencing'}:
        raise
    raise unittest.SkipTest('Optional external catalogue libraries are not installed; run its hash-locked Python 3.15.1 profile') from error


class ExternalCatalogue(unittest.TestCase):
    def fixture(self):
        assertion = dict(field='title', value='Fictional standard',
                         sourceURL='https://www.safetyandquality.gov.au/resources/fictional',
                         sourceSHA256='a'*64, locator='main/h1', observedAt='2026-10-24T01:00:00Z')
        publication = dict(key='pub:fictional', kind='Publication', title='Fictional standard',
                           issuer='Fictional issuer', publicationKey='pub:fictional', editionKey=None,
                           frameworkKeys=[], sourceStatus='Published', role='Normative',
                           requiredCapture=False, assertions=[assertion], data={})
        edition = dict(copy.deepcopy(publication), key='edition:fictional-1', kind='Edition',
                       editionKey='edition:fictional-1')
        return dict(schemaVersion=1, tranche='fictional', observedAt='2026-10-24T01:00:00Z',
                    scope='Fictional only', records=[publication, edition],
                    coverage=dict(collectionEntries=1,included=1,excluded=0,unresolved=0,
                                  referencesInspected=0,localTextGaps=None,fullCollectionComplete=False))

    def test_valid_payloads_do_not_mutate_input_or_accept_clinical_state(self):
        b=self.fixture();before=copy.deepcopy(b)
        rows=payloads(b)
        self.assertEqual(b,before)
        self.assertEqual(len(rows),2)
        self.assertTrue(all(r['ReviewState']=='Proposed' for r in rows))

    def test_duplicate_keys_refused(self):
        b=self.fixture();b['records'].append(copy.deepcopy(b['records'][0]))
        with self.assertRaisesRegex(ValueError,'Duplicate'):validate(b)

    def test_real_format_validation_is_enabled(self):
        from jsonschema import ValidationError
        b=self.fixture();b['observedAt']='not a timestamp'
        with self.assertRaises(ValidationError):validate(b)

    def test_unknown_framework_refused(self):
        b=self.fixture();b['records'][1]['frameworkKeys']=['unknown']
        with self.assertRaisesRegex(ValueError,'framework'):validate(b)

    def test_mismatched_publication_refused(self):
        b=self.fixture();b['records'][1]['publicationKey']='pub:unknown'
        with self.assertRaisesRegex(ValueError,'publication'):validate(b)

    def test_denominator_and_false_completeness_refused(self):
        b=self.fixture();b['coverage']['unresolved']=1
        with self.assertRaisesRegex(ValueError,'denominator'):validate(b)
        b['coverage']['collectionEntries']=2;b['coverage']['fullCollectionComplete']=True
        with self.assertRaisesRegex(ValueError,'Unresolved'):validate(b)

    def test_capture_hash_and_path_binding(self):
        b=self.fixture();raw=b'fictional source'
        c=dict(copy.deepcopy(b['records'][1]),kind='Capture',key='capture:fictional',
               data=dict(file='source.pdf',sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),
                         sourceURL='https://www.safetyandquality.gov.au/source.pdf'))
        b['records'].append(c)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'source.pdf';p.write_bytes(raw);validate(b,capture_root=d)
            p.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError,'bytes'):validate(b,capture_root=d)
            c['data']['file']='../outside.pdf'
            with self.assertRaisesRegex(ValueError,'regular file'):validate(b,capture_root=d)

    def test_source_and_clinical_promotion_refused(self):
        b=self.fixture();b['records'][0]['data']['clinicalApplicabilityAccepted']=True
        with self.assertRaisesRegex(ValueError,'clinical'):validate(b)
        b=self.fixture();b['records'][0]['assertions'][0]['sourceURL']='https://example.com/source'
        with self.assertRaisesRegex(ValueError,'Official'):validate(b)

    def test_library_html_parser_keeps_occurrences_without_minting_identity(self):
        raw=b'<main><h1>Fictional</h1><a href="/a//b">One<a href="/a//b">Two</main>'
        r=page_inventory(raw,'https://www.safetyandquality.gov.au/resources/fixture')
        self.assertEqual(len(r['occurrences']),2)
        self.assertTrue(all(x['url'].endswith('/a//b') for x in r['occurrences']))
        self.assertTrue(all('publicationKey' not in x for x in r['occurrences']))

    def test_missing_main_refused(self):
        with self.assertRaisesRegex(ValueError,'main'):page_inventory(b'<title>Sign in</title>',
            'https://www.safetyandquality.gov.au/resources/fixture')

    def test_native_snapshot_reconstruction_preserves_business_records(self):
        b=self.fixture();rows=payloads(b)
        with tempfile.TemporaryDirectory() as d:
            exported=snapshot(b,rows,d)
            self.assertEqual(reconstruct(exported,d),b)
            self.assertEqual(b,self.fixture())
            rows[0]['Title']='Human correction'
            with self.assertRaisesRegex(ValueError,'drift'):snapshot(b,rows,d)

    def test_recovery_rebinding_is_explicit_and_retains_original(self):
        b=self.fixture();b['records'][0]['data']['relatedRecordsURL']='https://example.sharepoint.com/sites/test/Lists/source/AllItems.aspx?FilterField1=PublicationKey&FilterValue1=pub%3Afictional'
        with tempfile.TemporaryDirectory() as d:
            exported=snapshot(b,payloads(b),d)
            result=reconstruct(exported,d,dict(folderURL='https://example.sharepoint.com/sites/test/recovery',listURL='https://example.sharepoint.com/sites/test/Lists/recovery/AllItems.aspx'))
            self.assertEqual(result['records'][0]['key'],b['records'][0]['key'])
            self.assertIn('/Lists/recovery/',result['records'][0]['data']['relatedRecordsURL'])
            self.assertIn('/Lists/source/',b['records'][0]['data']['relatedRecordsURL'])
            with self.assertRaisesRegex(ValueError,'SharePoint'):reconstruct(exported,d,dict(folderURL='https://example.com/recovery',listURL='https://example.com/list'))

    def test_observation_changes_never_promote_or_withdraw(self):
        result=changes({'a':{'sha':'old'},'b':{'sha':'old'},'c':{'sha':'old'}},
                       {'a':{'sha':'new'},'c':{'error':'timeout'},'d':{'sha':'new'}})
        self.assertEqual([x['state'] for x in result],['changed_review_required','not_observed','retrieval_failed_baseline_held','new_candidate'])
        self.assertTrue(all(not x['baselinePromoted'] and not x['applicabilityAccepted'] for x in result))

    def test_timestamps_or_headers_alone_are_not_policy_changes(self):
        self.assertEqual(changes({'a':{'sha256':'same','observedAt':'old','headers':{'etag':'old'}}},
                                 {'a':{'sha256':'same','observedAt':'new','headers':{'etag':'new'}}})[0]['state'],'unchanged')

    def test_link_injection_is_refused_before_native_payloads(self):
        b=self.fixture();b['records'][0]['data']['sourceURL']='https://example.org/pretend-official'
        with self.assertRaisesRegex(ValueError,'Official'):payloads(b)
        b=self.fixture();b['records'][0]['data']['nativeURL']='javascript:alert(1)'
        with self.assertRaisesRegex(ValueError,'SharePoint'):payloads(b)
        b=self.fixture();b['records'][0]['data']['relatedRecordsURL']='https://example.sharepoint.com/sites/test/redirect.aspx?url=https://example.org'
        with self.assertRaisesRegex(ValueError,'navigation'):payloads(b)

    def test_outside_scope_link_leads_are_accounted_without_fetching(self):
        value=page_inventory(b'<main><h1>Fictional</h1><a href="https://example.org/resource">External lead</a></main>',
                             'https://www.safetyandquality.gov.au/resources/fixture')
        self.assertEqual(value['occurrences'],[])
        self.assertEqual(len(value['outsideSelectedScope']),1)

    def test_local_reference_navigation_preserves_hash_provenance_without_edition_guess(self):
        uid='doc-1';original='a'*64;text_hash='b'*64
        local={'occurrenceCount':2,'occurrences':[
            {'key':'reference:'+'c'*64,'documentUID':uid,'sourceVersion':'v1',
             'originalSHA256':original,'textSHA256':text_hash,'start':2,'end':8,'page':1,'line':2,
             'literal':'NSQHS','context':'before NSQHS after','method':'literal-NSQHS-name',
             'candidatePublicationKeys':['pub:fictional'],'resolution':'publication-only',
             'editionKey':None,'editionResolution':'not-established-by-literal-match','versionConflict':False},
            {'key':'reference:'+'d'*64,'documentUID':uid,'sourceVersion':'v1',
             'originalSHA256':original,'textSHA256':text_hash,'start':9,'end':15,'page':1,'line':3,
             'literal':'external URL','context':'external URL nearby','method':'literal-official-URL',
             'candidatePublicationKeys':[],'resolution':'unresolved','editionKey':None,
             'editionResolution':'not-established-by-literal-match','versionConflict':False}]}
        local_rows=[{'ID':7,'DocumentUID':uid}]
        local_url='https://example.sharepoint.com/sites/test/Lists/PPG%20Catalogue/AllItems.aspx'
        ext_url='https://example.sharepoint.com/sites/test/Lists/External/AllItems.aspx'
        prepared=prepare_reference_records(local,local_rows,observed_at='2026-10-25T00:00:00Z',
            local_catalogue_url=local_url,external_catalogue_url=ext_url)
        self.assertEqual(prepared['summary'],{'occurrences':2,'publicationOnlyProposals':1,
            'unresolved':1,'exactEditionMatches':0,'nativeWrites':0,'clinicalApplicabilityAccepted':False})
        ref=prepared['records'][0]
        self.assertEqual(ref['publicationKey'],'pub:fictional');self.assertIsNone(ref['editionKey'])
        self.assertEqual(ref['data']['referringDocumentListItemId'],7)
        self.assertEqual(ref['assertions'][0]['sourceSHA256'],text_hash)
        self.assertEqual(ref['data']['resolutionState'],'Proposed')
        self.assertTrue(ref['data']['relatedRecordsURL'].endswith('FilterValue1=pub%3Afictional'))
        bundle=self.fixture();bundle['records'][0]['key']='pub:fictional';bundle['records'][0]['publicationKey']='pub:fictional'
        bundle['records'][1]['publicationKey']='pub:fictional'
        bundle['records'].extend(prepared['records'])
        validate(bundle)
        rows=payloads(bundle)
        reference_row=next(x for x in rows if x['RecordKind']=='Reference')
        self.assertEqual(reference_row['ReferringDocumentUID'],uid)
        self.assertIsNone(reference_row['OfficialURL'])
        self.assertIn('FilterField1=DocumentUID',reference_row['EvidenceURL'])

    def test_local_reference_navigation_rejects_unbound_or_duplicate_document_identity(self):
        with self.assertRaisesRegex(ValueError,'Stable SharePoint'):
            filtered_list_url('https://example.com/Lists/PPG/AllItems.aspx','DocumentUID','doc')
        with self.assertRaisesRegex(ValueError,'Unique native'):
            prepare_reference_records({'occurrenceCount':0,'occurrences':[]},
                [{'ID':1,'DocumentUID':'doc'},{'ID':2,'DocumentUID':'doc'}],
                observed_at='2026-10-25T00:00:00Z',local_catalogue_url='https://example.sharepoint.com/sites/test/Lists/PPG/AllItems.aspx',
                external_catalogue_url='https://example.sharepoint.com/sites/test/Lists/External/AllItems.aspx')

    def test_exact_local_candidates_keep_publication_edition_and_action_distinct(self):
        original='a'*64;text_hash='b'*64;uid='doc-1'
        local_refs={'occurrenceCount':1,'identityLedger':[{'documentUID':uid,'state':'all-retained-texts-inspected'}],
            'occurrences':[{'key':'reference:'+'c'*64,'documentUID':uid,'sourceVersion':'v1',
                'originalSHA256':original,'textSHA256':text_hash,'start':2,'end':20,'page':1,'line':2,
                'literal':'National Safety and Quality Health Service Standards', 'context':'exact title',
                'method':'literal-title','candidatePublicationKeys':['pub:fictional'],
                'resolution':'publication-only','editionKey':None,
                'editionResolution':'not-established-by-literal-match','versionConflict':False}]}
        local_rows=[{'ID':7,'DocumentUID':uid}]
        local_url='https://example.sharepoint.com/sites/test/Lists/PPG/AllItems.aspx'
        ext_url='https://example.sharepoint.com/sites/test/Lists/External/AllItems.aspx'
        base=prepare_reference_records(local_refs,local_rows,observed_at='2026-10-25T00:00:00Z',
            local_catalogue_url=local_url,external_catalogue_url=ext_url)['records']
        exact=[]
        for i,(target,edition,kind) in enumerate([
            ({'type':'Publication','key':'pub:fictional','title':'Fictional standard'},None,'exact_full_catalogue_title'),
            ({'type':'Publication','key':'pub:fictional','title':'Fictional standard'},
             {'editionKey':'edition:fictional-1','basis':'exact edition phrase'},'exact_full_catalogue_title'),
            ({'type':'Action','key':'nsqhs-2-2021-8.04','title':'Action 8.04'},None,'explicit_action_code')]):
            exact.append({'sourceDocumentUID':uid,'sourceVersion':'retained-sha256:'+original,
                'originalSHA256':original,'textSHA256':text_hash,'offsetStart':3+i*3,'offsetEnd':5+i*3,
                'lineNumber':2,'exactMatch':['NSQHS','NSQHS second edition','Action 8.04'][i],
                'context':'preserved exact context','matchKind':kind,'target':target,
                'status':'verified exact candidate','editionTarget':edition,'applicabilityAccepted':False})
        ledger={'occurrences':exact,'summary':{'resolvedExactPublicationTitleOccurrences':2,
            'advisoryCodePublicationMatches':0,'actionCodeRegisterMatches':1},
            'nativeWrites':0,'clinicalApplicabilityAccepted':False}
        bundle=self.fixture();bundle['records'][0]['key']='pub:fictional';bundle['records'][0]['publicationKey']='pub:fictional'
        bundle['records'][1]['publicationKey']='pub:fictional'
        result=prepare_exact_candidate_records(ledger,local_refs,local_rows,
            [*bundle['records'],*base],observed_at='2026-10-25T00:00:00Z',
            local_catalogue_url=local_url,external_catalogue_url=ext_url)
        self.assertEqual(result['summary']['existingReferenceMatches'],3)
        self.assertEqual(result['summary']['candidateSpansWithoutExistingReference'],0)
        self.assertEqual(result['summary']['publicationMatches'],1)
        self.assertEqual(result['summary']['editionMatches'],1)
        self.assertEqual(result['summary']['actionMatches'],1)
        bundle['records'].extend([*base,*result['references'],*result['resolutions']])
        validate(bundle)
        rows=payloads(bundle)
        resolution_rows=[r for r in rows if r['RecordKind']=='Resolution']
        self.assertTrue(all(r['ReviewState']=='Proposed' and r['OfficialURL'] is None
                            and r['ReferringDocumentUID']==uid for r in resolution_rows))
        self.assertEqual({json.loads(r['RecordJSON'])['data']['level'] for r in resolution_rows},
                         {'publication','edition','action'})

        for index, field_value in ((0, 'Action'), (1, 'Action'), (2, 'Publication')):
            tampered = copy.deepcopy(bundle)
            resolution_key = result['resolutions'][index]['key']
            next(r for r in tampered['records'] if r['key'] == resolution_key)['data']['targetType'] = field_value
            with self.assertRaisesRegex(ValueError, 'resolution|target'):
                validate(tampered)


if __name__=='__main__':unittest.main()
