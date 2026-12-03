"""Fictional tests of edition uncertainty, identity and unchanged acquisition scope."""
import copy
import unittest
from scripts.ppg_external_acquisition import validate_acquisition_matrix


class AcquisitionMatrix(unittest.TestCase):
    def fixture(self):
        url='https://www.safetyandquality.gov.au/resources/fictional'
        evidence={'sourceURL':url,'sourceSHA256':'a'*64,'locator':'main/download','observedAt':'2026-10-28T01:00:00Z'}
        pub={'key':'pub:fictional','kind':'Publication','assertions':[evidence],'data':{'sourceURL':url}}
        target={'targetKey':'target:one','publicationKey':pub['key'],'requestedSourceURL':url,
                'expectedRepresentation':'text/html','verification':['native bytes/readback/replay'],
                'targetEditionKey':None,'editionResolution':'unverified',
                'editionUncertainty':{'reason':'not-identified-in-inspected-publisher-evidence','scope':'Checked official publisher metadata','evidence':[evidence]},
                'publicationAssociation':{'publicationKey':pub['key'],'relationship':'official-landing-provenance','evidence':evidence,'observedTargetURL':url},
                'rights':{'state':'conditional-publisher-default-observed','intendedUse':'unchanged internal copy','limits':'honour exceptions','evidence':{'sha256':'b'*64}},
                'storage':{'owner':'existing owner','accessExpectation':'exact operator readback'}}
        matrix={'targets':[target],'sourceRows':[{'sourceEntryId':'held:one','acquisitionState':'held-no-retrieval-human-instruction','noRetrieval':True,'proposedTargetKeys':[]}],
                'storageQualification':dict.fromkeys(['exactLibraryVerified','versioningEnabled','addListItems','viewListItems','readbackEvidence'],True)}
        return matrix,[pub]

    def check(self,m,r):
        return validate_acquisition_matrix(m,r,expected_targets={'target:one'},no_retrieval_ids={'held:one'})

    def test_explicit_unknown_preserves_null_and_does_not_prove_capture_or_applicability(self):
        m,r=self.fixture();before=copy.deepcopy(m);result=self.check(m,r)
        self.assertEqual(m,before);self.assertEqual(result['editionExplicitlyUnverified'],1)
        self.assertFalse(result['completeSourceInventoryBound'])
        self.assertTrue(result['planningGatePassed']);self.assertFalse(result['captureVerificationProven']);self.assertFalse(result['applicabilityAccepted'])

    def test_known_edition_must_belong_to_publication(self):
        m,r=self.fixture();r.append({'key':'edition:one','kind':'Edition','editionKey':'edition:one','publicationKey':'pub:fictional'})
        m['targets'][0].update(targetEditionKey='edition:one',editionResolution='verified');self.assertEqual(self.check(m,r)['editionEvidenced'],1)
        r[-1]['publicationKey']='pub:other'
        with self.assertRaisesRegex(ValueError,'cross-publication'):self.check(m,r)

    def test_missing_reason_or_provenance_refused(self):
        for field in ['reason','evidence','scope']:
            m,r=self.fixture();m['targets'][0]['editionUncertainty'].pop(field)
            with self.assertRaises(ValueError):self.check(m,r)

    def test_unknown_edition_does_not_excuse_unknown_publication_or_wrong_link(self):
        for change in [{'publicationKey':'pub:absent'},{'requestedSourceURL':'https://www.safetyandquality.gov.au/resources/different'}]:
            m,r=self.fixture();m['targets'][0].update(change)
            with self.assertRaises(ValueError):self.check(m,r)

    def test_placeholder_edition_refused(self):
        m,r=self.fixture();r.append({'key':'edition:unknown','kind':'Edition','editionKey':'edition:unknown','publicationKey':'pub:fictional'})
        m['targets'][0].update(targetEditionKey='edition:unknown',editionResolution='verified')
        with self.assertRaisesRegex(ValueError,'Placeholder'):self.check(m,r)

    def test_no_retrieval_and_cohort_reduction_refused(self):
        m,r=self.fixture();m['sourceRows'][0]['proposedTargetKeys']=['target:one']
        with self.assertRaisesRegex(ValueError,'No-retrieval'):self.check(m,r)
        m,r=self.fixture();m['targets']=[]
        with self.assertRaisesRegex(ValueError,'cohort'):self.check(m,r)

    def test_rights_and_storage_still_required(self):
        m,r=self.fixture();m['targets'][0]['rights']={}
        with self.assertRaisesRegex(ValueError,'Rights'):self.check(m,r)
        m,r=self.fixture();m['storageQualification']['addListItems']=False
        with self.assertRaisesRegex(ValueError,'storage'):self.check(m,r)

    def test_multi_edition_landing_page_is_not_forced_into_one_edition(self):
        m,r=self.fixture();m["targets"][0]["editionUncertainty"]["reason"]="multiple-editions-in-source-page"
        self.assertEqual(self.check(m,r)["editionExplicitlyUnverified"],1)


class AcquisitionSourceScope(unittest.TestCase):
    def fixture(self):
        m, records = AcquisitionMatrix().fixture()
        m['sourceRows'].extend([
            {'sourceEntryId': 'excluded:one', 'acquisitionState': 'excluded-by-frozen-inventory',
             'noRetrieval': False, 'proposedTargetKeys': [], 'reason': 'navigation'},
            {'sourceEntryId': 'supplementary:one', 'acquisitionState': 'unpromoted-observation',
             'noRetrieval': True, 'proposedTargetKeys': []},
        ])
        return m, copy.deepcopy(m), records

    def check(self, matrix, predecessor, records):
        from scripts.ppg_external_acquisition_scope import qualify_scope
        return qualify_scope(matrix, predecessor, records)

    def test_full_inventory_with_unknown_editions_is_preserved_without_mutation(self):
        m, previous, records = self.fixture()
        unchanged = copy.deepcopy((m, previous, records))
        result = self.check(m, previous, records)
        self.assertEqual((m, previous, records), unchanged)
        self.assertEqual(result['frozenSourceRowsVerified'], 3)
        self.assertEqual(result['allNoRetrievalFlagsPreserved'], 2)
        self.assertEqual(result['noRetrievalPreserved'], 1)
        self.assertTrue(result['completeSourceInventoryBound'])
        self.assertFalse(result['wholeTrackAccepted'])
        self.assertFalse(result['newScopeAccepted'])

    def test_dropping_excluded_row_cannot_hide_behind_unchanged_targets(self):
        m, previous, records = self.fixture()
        m['sourceRows'].pop(1)
        with self.assertRaisesRegex(ValueError, 'membership'):
            self.check(m, previous, records)

    def test_additional_source_row_requires_new_baseline(self):
        m, previous, records = self.fixture()
        m['sourceRows'].append({**m['sourceRows'][1], 'sourceEntryId': 'new:row'})
        with self.assertRaisesRegex(ValueError, 'membership'):
            self.check(m, previous, records)

    def test_row_order_is_not_identity(self):
        m, previous, records = self.fixture()
        m['sourceRows'].reverse()
        self.assertEqual(self.check(m, previous, records)['frozenSourceRowsVerified'], 3)

    def test_changed_decision_flag_type_or_reason_refused(self):
        for field, value in [('noRetrieval', True), ('noRetrieval', 0), ('reason', 'guessed')]:
            m, previous, records = self.fixture()
            m['sourceRows'][1][field] = value
            with self.subTest(field=field, value=value), self.assertRaisesRegex(ValueError, 'Frozen source row'):
                self.check(m, previous, records)

    def test_supplementary_hold_is_not_lost_when_81_style_hold_stays(self):
        m, previous, records = self.fixture()
        m['sourceRows'][-1]['noRetrieval'] = False
        with self.assertRaisesRegex(ValueError, 'Frozen source row'):
            self.check(m, previous, records)

    def test_duplicate_source_rows_refused(self):
        m, previous, records = self.fixture()
        m['sourceRows'].append(copy.deepcopy(m['sourceRows'][0]))
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            self.check(m, previous, records)

    def test_same_target_key_cannot_substitute_representation(self):
        for field, value in [('publicationKey', 'other'), ('requestedSourceURL', 'https://www.safetyandquality.gov.au/other'), ('expectedRepresentation', 'application/pdf')]:
            m, previous, records = self.fixture()
            m['targets'][0][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'selected publication or representation'):
                self.check(m, previous, records)

    def test_hidden_target_binding_in_unselected_row_refused(self):
        m, previous, records = self.fixture()
        for x in [m, previous]:
            x['sourceRows'][1]['proposedTargetKeys'] = ['target:absent']
        with self.assertRaisesRegex(ValueError, 'Unknown source-to-target'):
            self.check(m, previous, records)

    def test_edition_rights_and_verification_changes_require_new_baseline(self):
        for field, value in [('targetEditionKey', 'edition:invented'), ('rights', {}),
                             ('verification', ['unchecked']), ('applicability', 'accepted')]:
            m, previous, records = self.fixture()
            m['targets'][0][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'Frozen acquisition target'):
                self.check(m, previous, records)

    def test_truthy_storage_flags_do_not_qualify_permission(self):
        m, previous, records = self.fixture()
        m['storageQualification']['addListItems'] = 'true'
        with self.assertRaisesRegex(ValueError, 'storage booleans'):
            self.check(m, previous, records)

    def test_cli_requires_independent_predecessor_hash(self):
        import json
        from pathlib import Path
        import subprocess
        import sys
        import tempfile
        m, previous, records = self.fixture()
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            for filename, value in [('matrix.json', m), ('previous.json', previous), ('records.json', records)]:
                (folder / filename).write_text(json.dumps(value))
            result = subprocess.run([
                sys.executable, '-m', 'scripts.ppg_external_acquisition_scope',
                '--matrix', str(folder / 'matrix.json'), '--predecessor', str(folder / 'previous.json'),
                '--predecessor-sha256', '0' * 64, '--records', str(folder / 'records.json'),
                '--output', str(folder / 'receipt.json')],
                cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('Frozen predecessor hash differs', result.stderr)
            self.assertFalse((folder / 'receipt.json').exists())

    def test_cli_will_not_overwrite_an_existing_receipt(self):
        import hashlib
        import json
        from pathlib import Path
        import subprocess
        import sys
        import tempfile
        m, previous, records = self.fixture()
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            for filename, value in [('matrix.json', m), ('previous.json', previous), ('records.json', records)]:
                (folder / filename).write_text(json.dumps(value))
            (folder / 'receipt.json').write_text('preserved')
            result = subprocess.run([
                sys.executable, '-m', 'scripts.ppg_external_acquisition_scope',
                '--matrix', str(folder / 'matrix.json'), '--predecessor', str(folder / 'previous.json'),
                '--predecessor-sha256', hashlib.sha256((folder / 'previous.json').read_bytes()).hexdigest(),
                '--records', str(folder / 'records.json'), '--output', str(folder / 'receipt.json')],
                cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual((folder / 'receipt.json').read_text(), 'preserved')


class OriginalRepresentations(unittest.TestCase):
    def docx(self, extra=None):
        import io
        import zipfile
        stream=io.BytesIO()
        parts={'[Content_Types].xml':'<Types><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>',
               'word/document.xml':'<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>Fictional capture fixture</w:t></w:r></w:p></w:body></w:document>'}
        parts.update(extra or {})
        with zipfile.ZipFile(stream,'w') as z:
            for n,v in parts.items():z.writestr(n,v)
        return stream.getvalue()

    def test_valid_original_containers_and_bibliographic_metadata(self):
        from scripts.ppg_external_acquisition import validate_representation_bytes as verify
        self.assertEqual(verify(b'%PDF-1.7\nfictional', 'application/pdf')['format'],'PDF')
        self.assertEqual(verify(b'<html><title>Resource</title><h1>Publisher resource</h1></html>','text/html')['h1'],'Publisher resource')
        result=verify(self.docx(),'application/vnd.openxmlformats-officedocument.wordprocessingml.document')
        self.assertTrue(result['originalBytesPreserved']);self.assertEqual(result['leadingParagraphs'],['Fictional capture fixture'])

    def test_error_or_wrong_format_bodies_refused(self):
        from scripts.ppg_external_acquisition import validate_representation_bytes as verify
        for raw,kind in [(b'<html><h1>Sign in</h1></html>','text/html'),(b'<html>error</html>','application/pdf'),(b'<html>error</html>','application/vnd.openxmlformats-officedocument.wordprocessingml.document')]:
            with self.assertRaises(ValueError):verify(raw,kind)

    def test_macro_path_and_xml_entity_packages_refused(self):
        from scripts.ppg_external_acquisition import validate_representation_bytes as verify
        for parts in [{'word/vbaProject.bin':'not executed'},{'../escape':'not extracted'},{'word/document.xml':'<!DOCTYPE x [<!ENTITY a "bad">]><document/>'}]:
            with self.assertRaises(ValueError):verify(self.docx(parts),'application/vnd.openxmlformats-officedocument.wordprocessingml.document')


class CaptureReceipts(unittest.TestCase):
    def fixture(self):
        m, records = AcquisitionMatrix().fixture()
        t=m['targets'][0]
        from uuid import UUID
        pin={'UniqueId':str(UUID(int=1)),'ETag':'"1"','UIVersionLabel':'1.0','Length':'12','ServerRelativeUrl':'/sites/test/Evidence/file.html'}
        data={'sha256':'b'*64,'bytes':12,'mimeType':t['expectedRepresentation'],'sourceURL':t['requestedSourceURL'],'nativeURL':'https://example.sharepoint.com/sites/test/Evidence/file.html'}
        capture={'key':'capture:fixture','kind':'Capture','publicationKey':t['publicationKey'],'editionKey':None,'data':data}
        records.append(capture)
        receipt={'targetKey':t['targetKey'],'state':'verified-native-original','captureKey':capture['key'],'publicationKey':t['publicationKey'],'editionKey':None,'captureMetadataEditionKey':None,'editionResolution':t['editionResolution'],'editionUncertainty':t.get('editionUncertainty'),'sha256':data['sha256'],'bytes':12,'mimeType':data['mimeType'],'requestedSourceURL':data['sourceURL'],'finalURL':data['sourceURL'],'nativeURL':data['nativeURL'],'nativePin':pin,'rights':t['rights'],'verifiedAt':'2026-10-28T00:00:00Z','sourceCapturedAt':'2026-10-24T00:00:00Z'}
        return m,[receipt],records

    def test_complete_explicit_unknown_association(self):
        from scripts.ppg_external_acquisition import validate_capture_receipts
        self.assertEqual(validate_capture_receipts(*self.fixture())['verifiedTargets'],1)

    def test_missing_duplicate_or_changed_receipt_refused(self):
        from scripts.ppg_external_acquisition import validate_capture_receipts
        m,r,records=self.fixture()
        for invalid in [[],r+r]:
            with self.assertRaises(ValueError):validate_capture_receipts(m,invalid,records)
        for key,value in [('editionKey','edition:guessed'),('publicationKey','pub:other'),('sha256','c'*64),('bytes',13),('rights',{}),('editionUncertainty',None),('nativeURL','https://elsewhere.example/file')]:
            changed=copy.deepcopy(r);changed[0][key]=value
            with self.assertRaises(ValueError):validate_capture_receipts(m,changed,records)

    def test_native_target_and_clock_validation(self):
        from scripts.ppg_external_acquisition import validate_capture_receipts
        m,r,records=self.fixture()
        for options in [{'native_site':'https://different.sharepoint.com/sites/test'},{'native_folder':'/sites/test/Other'}]:
            with self.assertRaises(ValueError):validate_capture_receipts(m,r,records,**options)
        for clock in ['verifiedAt','sourceCapturedAt']:
            bad=copy.deepcopy(r);bad[0][clock]='2026-10-28'
            with self.assertRaises(ValueError):validate_capture_receipts(m,bad,records)
