import copy
import tempfile
import unittest

from tests import test_external_catalogue as catalogue_tests
from scripts.ppg_external_catalogue import payloads
from scripts.ppg_external_coverage import audit


class ExternalCoverage(unittest.TestCase):
    def fixture(self):
        bundle = catalogue_tests.ExternalCatalogue().fixture()
        collection = copy.deepcopy(bundle['records'][0])
        assertion = collection['assertions'][0]
        collection.update(key='collection:fictional', kind='Collection', publicationKey=None)
        collection['data'] = dict(occurrences=[dict(
            occurrence=0, label='Fictional standard', sourceURL=assertion['sourceURL'],
            sourceSHA256=assertion['sourceSHA256'], disposition='included', reason='Selected')])
        bundle['records'].append(collection)
        return bundle

    def test_audit_preserves_input_and_never_accepts_milestone(self):
        bundle = self.fixture()
        before = copy.deepcopy(bundle)
        result = audit(bundle)
        self.assertEqual(bundle, before)
        self.assertEqual(result['inventory']['included'], 1)
        self.assertFalse(result['milestoneAccepted'])
        self.assertFalse(result['references']['inspectionPerformed'])
        self.assertFalse(result['captures']['retainedBytesVerified'])

    def test_summary_cannot_hide_missing_or_duplicate_occurrences(self):
        bundle = self.fixture()
        bundle['records'][-1]['data']['occurrences'] = []
        with self.assertRaisesRegex(ValueError, 'summary differ'):
            audit(bundle)
        bundle = self.fixture()
        bundle['records'][-1]['data']['occurrences'] *= 2
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            audit(bundle)

    def test_pinned_source_and_disposition_required(self):
        for key, value, message in [('sourceSHA256', 'b'*64, 'pinned'),
                                     ('disposition', 'complete', 'disposition'),
                                     ('reason', '', 'reason')]:
            with self.subTest(key=key):
                bundle = self.fixture()
                bundle['records'][-1]['data']['occurrences'][0][key] = value
                with self.assertRaisesRegex(ValueError, message):
                    audit(bundle)

    def test_exact_edition_requires_exact_capture_and_native_drift_refused(self):
        bundle = self.fixture()
        bundle['records'][1]['requiredCapture'] = True
        self.assertEqual(audit(bundle)['captures']['missingIdentityTargets'], ['edition:fictional-1'])
        rows = payloads(bundle)
        with tempfile.TemporaryDirectory() as directory:
            self.assertTrue(audit(bundle, capture_root=directory, native_rows=rows)['nativeReadbackVerified'])
            rows[0]['Title'] = 'Human edit'
            with self.assertRaisesRegex(ValueError, 'drift'):
                audit(bundle, capture_root=directory, native_rows=rows)

    def test_unlinked_legacy_reason_gap_is_reported_without_rewriting(self):
        bundle = self.fixture()
        data = bundle['records'][-1]['data']
        entry = data.pop('occurrences')[0]
        entry.pop('reason')
        entry.pop('occurrence')
        data['nonlinkedEntries'] = [entry]
        result = audit(bundle)
        self.assertEqual(len(result['legacyOccurrencesWithoutReasons']), 1)
        self.assertNotIn('reason', entry)


if __name__ == '__main__':
    unittest.main()
