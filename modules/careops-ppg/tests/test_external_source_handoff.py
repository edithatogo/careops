import copy
import hashlib
import tempfile
import unittest
from pathlib import Path

from tests import test_external_catalogue as catalogue_tests
from scripts.ppg_external_source_handoff import consume


class ExternalSourceHandoff(unittest.TestCase):
    def fixture(self):
        bundle = catalogue_tests.ExternalCatalogue().fixture()
        publication, edition = bundle['records']
        publication.update(key='acsqhc:nsqhs', publicationKey='acsqhc:nsqhs')
        edition.update(key='edition:nsqhs-2-2021', editionKey='edition:nsqhs-2-2021',
                       publicationKey='acsqhc:nsqhs')
        raw = b'Fictional retained PDF bytes'
        sha = hashlib.sha256(raw).hexdigest()
        capture = dict(copy.deepcopy(edition), key='capture:fictional', kind='Capture',
                       data=dict(file='source.pdf', sha256=sha, bytes=len(raw),
                                 sourceURL=publication['assertions'][0]['sourceURL']))
        bundle['records'].append(capture)
        transport = dict(fullAcquisitionQualified=False, state='Stopped', actualOwnerAlertsOff=True,
                         nativeRunStatus='Succeeded', independentByteParityVerified=True,
                         runProvenanceVerifiedThroughManagementAPIAndBoundSignedArtifacts=True,
                         independentSHA256=sha, independentStoredBytes=len(raw))
        integrity = dict(fullAcquisitionQualified=False, nativeState='Stopped', actualOwnerAlertsOff=True,
                         nativeSHA256Computed=True, nativeInputEqualsIndependentlyVerifiedOriginal=True,
                         actualSHA256=sha, bytes=len(raw))
        return bundle, transport, integrity, raw

    def test_existing_capture_reused_without_mutating_inputs_or_promoting_producer(self):
        bundle, transport, integrity, raw = self.fixture()
        before = copy.deepcopy([bundle, transport, integrity])
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory)/'source.pdf').write_bytes(raw)
            result = consume(bundle, transport, integrity, [], directory)
        self.assertEqual([bundle, transport, integrity], before)
        self.assertEqual(result['captureKey'], 'capture:fictional')
        self.assertEqual(result['catalogueWrites'], 0)
        self.assertFalse(result['fullAcquisitionQualified'])
        self.assertFalse(result['checkpointAdvanced'])

    def test_failed_or_mismatched_proofs_refused(self):
        for target, field, value in [('transport', 'independentSHA256', 'b'*64),
                                      ('integrity', 'nativeSHA256Computed', False),
                                      ('transport', 'actualOwnerAlertsOff', False),
                                      ('integrity', 'fullAcquisitionQualified', True)]:
            with self.subTest(field=field):
                bundle, transport, integrity, raw = self.fixture()
                (transport if target == 'transport' else integrity)[field] = value
                with tempfile.TemporaryDirectory() as directory:
                    (Path(directory)/'source.pdf').write_bytes(raw)
                    with self.assertRaises(ValueError):
                        consume(bundle, transport, integrity, [], directory)

    def test_other_edition_is_not_silently_matched_by_hash(self):
        bundle, transport, integrity, raw = self.fixture()
        bundle['records'][1].update(key='edition:historical', editionKey='edition:historical')
        bundle['records'][2]['editionKey'] = 'edition:historical'
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory)/'source.pdf').write_bytes(raw)
            with self.assertRaisesRegex(ValueError, 'exact-edition'):
                consume(bundle, transport, integrity, [], directory)


if __name__ == '__main__':
    unittest.main()
