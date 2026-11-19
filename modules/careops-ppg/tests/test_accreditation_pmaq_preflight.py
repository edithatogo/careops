import copy
import hashlib
from pathlib import Path
import tempfile
import unittest

from scripts.ppg_accreditation_pmaq_preflight import prepare


class PMAQPreflightTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        raw = b'Fictional source; not publisher normative text'
        (self.root/'candidate.pdf').write_bytes(raw)
        self.row = dict(file='candidate.pdf', publisher='Fictional publisher',
                        title='Fictional candidate', sourceRole='local_standard_candidate_conflicted',
                        url='https://example.org/candidate.pdf', httpStatus=200,
                        bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                        publisherIndexStatus='Awaiting approval', documentApprovalAssertion='Embedded approval',
                        statusDisposition='Hold for publisher resolution')
        self.manifest = dict(schemaVersion=1, nativeUpload=False, records=[self.row])

    def test_byte_integrity_does_not_qualify_conflicted_authority(self):
        before = copy.deepcopy(self.manifest)
        result = prepare(self.manifest, self.root)
        self.assertEqual(result['capturesVerified'], 1)
        self.assertFalse(result['normativeFixtureQualified'])
        self.assertFalse(result['records'][0]['normativeUseQualified'])
        self.assertFalse(result['approvalCurrentnessVerified'])
        self.assertEqual(self.manifest, before)

    def test_changed_or_missing_bytes_refused(self):
        (self.root/'candidate.pdf').write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'hash mismatch'):
            prepare(self.manifest, self.root)
        (self.root/'candidate.pdf').unlink()
        with self.assertRaises(ValueError):
            prepare(self.manifest, self.root)

    def test_conflict_assertions_and_role_cannot_be_discarded(self):
        for field in ('publisherIndexStatus', 'documentApprovalAssertion', 'statusDisposition'):
            row = copy.deepcopy(self.manifest)
            row['records'][0][field] = ''
            with self.subTest(field=field):
                with self.assertRaisesRegex(ValueError, 'retain both assertions'):
                    prepare(row, self.root)
        self.row['sourceRole'] = 'approved_standard'
        with self.assertRaisesRegex(ValueError, 'Unclassified'):
            prepare(self.manifest, self.root)

    def test_duplicates_traversal_and_symlinks_refused(self):
        self.manifest['records'].append(copy.deepcopy(self.row))
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            prepare(self.manifest, self.root)
        self.manifest['records'].pop()
        self.row['file'] = '../candidate.pdf'
        with self.assertRaises(ValueError):
            prepare(self.manifest, self.root)
        (self.root/'alias.pdf').symlink_to(self.root/'candidate.pdf')
        self.row['file'] = 'alias.pdf'
        with self.assertRaises(ValueError):
            prepare(self.manifest, self.root)

    def test_local_manifest_and_source_url_are_explicit(self):
        for field, value in (('schemaVersion', True), ('nativeUpload', True)):
            manifest = copy.deepcopy(self.manifest)
            manifest[field] = value
            with self.subTest(field=field):
                with self.assertRaises(ValueError):
                    prepare(manifest, self.root)
        self.row['url'] = 'https://user:password@example.org/source'
        with self.assertRaisesRegex(ValueError, 'HTTPS'):
            prepare(self.manifest, self.root)
