"""Fictional Milestone B failure/coexistence checks; no service or policy reads."""
import copy
import hashlib
import io
import tempfile
import unittest
from pathlib import Path
import zipfile

try:
    from scripts.ppg_external_catalogue import changes, validate
except ModuleNotFoundError as error:
    if error.name not in {'bs4', 'jsonschema', 'referencing'}:
        raise
    raise unittest.SkipTest('Requires the qualified repo-local Python 3.15.1 external-catalogue library profile') from error
from scripts.ppg_external_acquisition import validate_representation_bytes
from scripts.ppg_external_recovery import build_package, reconstruct_package


class CaptureAcceptance(unittest.TestCase):
    def test_silent_same_url_replacement_preserves_both_originals_without_edition_promotion(self):
        from tests.test_external_catalogue import ExternalCatalogue
        bundle=ExternalCatalogue().fixture();pub=bundle['records'][0]
        source='https://www.safetyandquality.gov.au/fictional.pdf'
        originals=[b'%PDF-1.7\nfictional old\n%%EOF', b'%PDF-1.7\nfictional changed\n%%EOF']
        hashes=[hashlib.sha256(b).hexdigest() for b in originals]
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            for raw,sha in zip(originals,hashes):
                name=sha+'.pdf';(root/name).write_bytes(raw)
                record=copy.deepcopy(pub);record.update(key='capture:'+sha,kind='Capture',editionKey=None,
                    data={'file':name,'sha256':sha,'bytes':len(raw),'sourceURL':source,'editionResolution':'unverified'})
                bundle['records'].append(record)
            before=copy.deepcopy(bundle);validate(bundle,capture_root=root)
            delta=changes({'resource':{'sourceURL':source,'sha256':hashes[0]}},
                          {'resource':{'sourceURL':source,'sha256':hashes[1]}})
            self.assertEqual(delta[0]['state'],'changed_review_required')
            self.assertFalse(delta[0]['baselinePromoted']);self.assertEqual(bundle,before)
            package=build_package({sha+'.pdf':raw for sha,raw in zip(hashes,originals)}, {'fictional':True})
            reconstruct_package(package,hashlib.sha256(package).hexdigest(),root/'recovered')
            for raw,sha in zip(originals,hashes):
                self.assertEqual((root/(sha+'.pdf')).read_bytes(),raw)
                self.assertEqual((root/'recovered'/(sha+'.pdf')).read_bytes(),raw)
            self.assertTrue(all(r['editionKey'] is None for r in bundle['records'] if r['kind']=='Capture'))

    def test_access_failure_preserves_previous_observation_and_creates_no_acceptance(self):
        old={'resource':{'sourceURL':'https://www.safetyandquality.gov.au/fictional.pdf','sha256':'a'*64}}
        before=copy.deepcopy(old)
        result=changes(old,{'resource':{'error':'HTTP403','sourceURL':old['resource']['sourceURL']}})
        self.assertEqual(old,before);self.assertEqual(result[0]['state'],'retrieval_failed_baseline_held')
        self.assertFalse(result[0]['baselinePromoted']);self.assertFalse(result[0]['applicabilityAccepted'])

    def test_empty_word_extraction_is_not_success_and_original_is_preserved(self):
        stream=io.BytesIO()
        with zipfile.ZipFile(stream,'w') as z:
            z.writestr('[Content_Types].xml','<Types><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
            z.writestr('word/document.xml','<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body/></w:document>')
        raw=stream.getvalue()
        with tempfile.TemporaryDirectory() as directory:
            original=Path(directory)/'fictional.docx.bin';original.write_bytes(raw)
            with self.assertRaisesRegex(ValueError,'Readable Word'):
                validate_representation_bytes(original.read_bytes(),'application/vnd.openxmlformats-officedocument.wordprocessingml.document')
            self.assertEqual(original.read_bytes(),raw)

    def test_html_error_pages_never_become_document_evidence(self):
        for heading in ['Sign in','Access denied','404 Not found','Just a moment']:
            with self.subTest(heading=heading),self.assertRaises(ValueError):
                validate_representation_bytes(('<html><h1>'+heading+'</h1></html>').encode(),'text/html')

    def test_unchanged_replay_and_validator_clock_changes_do_not_promote(self):
        source='https://www.safetyandquality.gov.au/fictional.pdf'
        old={'resource':{'sourceURL':source,'sha256':'a'*64,'observedAt':'2026-10-24T00:00:00Z','headers':{'ETag':'old'}}}
        new=copy.deepcopy(old);new['resource'].update(observedAt='2026-10-28T00:00:00Z',headers={'ETag':'new'})
        for candidate in [old,new]:
            result=changes(old,candidate)
            self.assertEqual(result[0]['state'],'unchanged');self.assertFalse(result[0]['baselinePromoted'])
