"""Offline qualification of private reference-payload preparation."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

try:
    from scripts import ppg_prepare_reference_navigation as prepare
    from tests import test_external_catalogue as fixtures
except ModuleNotFoundError as error:
    if error.name not in {'bs4', 'jsonschema', 'referencing'}:
        raise
    raise unittest.SkipTest('Run the qualified external-catalogue Python 3.15.1 profile') from error


class PrivateReferencePreparation(unittest.TestCase):
    def inputs(self, root):
        bundle = fixtures.ExternalCatalogue().fixture()
        values = {
            'native-snapshot': {'exportVersion': 1, 'bundle': bundle},
            'local-references': {'nativeWrites': 0, 'clinicalApplicabilityAccepted': False,
                                 'occurrences': [], 'occurrenceCount': 0, 'identityLedger': []},
            'exact-candidates': {'summary': {'nativeWrites': 0,
                                 'clinicalApplicabilityAccepted': False}, 'occurrences': []},
            'local-catalogue': {'meta': {'Id': 'fictional-list', 'EnableVersioning': True}, 'rows': []},
        }
        args = []
        for key, value in values.items():
            path = root / (key + '.json')
            path.write_text(json.dumps(value))
            args += ['--' + key, str(path)]
        args += ['--local-catalogue-list-id', 'fictional-list',
                 '--local-catalogue-url', 'https://example.test/local',
                 '--external-catalogue-url', 'https://example.test/external',
                 '--output-dir', str(root / 'prepared')]
        return args, bundle

    def test_private_output_preserves_sources_and_explicit_nonacceptance(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            args, bundle = self.inputs(root)
            before = {p.name: p.read_bytes() for p in root.iterdir()}
            with contextlib.redirect_stdout(io.StringIO()):
                prepare.main(args)
            self.assertEqual(before, {p.name: p.read_bytes() for p in root.iterdir() if p.is_file()})
            output = root / 'prepared'
            self.assertEqual(json.loads((output / 'candidate-bundle.json').read_text())['records'], bundle['records'])
            summary = json.loads((output / 'summary.json').read_text())
            self.assertEqual(summary['nativeWrites'], 0)
            self.assertFalse(summary['humanResolutionAccepted'])
            self.assertFalse(summary['clinicalApplicabilityAccepted'])
            self.assertEqual(output.stat().st_mode & 0o777, 0o700)
            for path in output.iterdir():
                self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            manifest = json.loads((output / 'manifest.json').read_text())
            self.assertEqual(manifest['candidateBundleSHA256'], prepare.digest((output / 'candidate-bundle.json').read_bytes()))
            with self.assertRaisesRegex(ValueError, 'New private output'):
                prepare.main(args)

    def test_wrong_catalogue_binding_refused_without_output(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            args, _ = self.inputs(root)
            args[args.index('--local-catalogue-list-id') + 1] = 'another-list'
            with self.assertRaisesRegex(ValueError, 'binding differs'):
                prepare.main(args)
            self.assertFalse((root / 'prepared').exists())

    def test_private_write_cannot_replace_existing_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'retained.json'
            prepare.write_private(path, b'original')
            with self.assertRaises(FileExistsError):
                prepare.write_private(path, b'replacement')
            self.assertEqual(path.read_bytes(), b'original')
