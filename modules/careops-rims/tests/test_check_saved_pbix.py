# SPDX-License-Identifier: Apache-2.0
"""Fictional saved-file checks; no private source audit is needed."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from check_saved_pbix import inspect, reference_model_digest


class SavedFileReferenceTests(unittest.TestCase):
    def test_exact_private_reference_preserves_original_model_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            original = b'fictional original model'
            audit = root / 'audit.json'
            audit.write_text(json.dumps({'original': {'entries': {'DataModel': {
                'sha256': hashlib.sha256(original).hexdigest()}}}}))
            digest = hashlib.sha256(audit.read_bytes()).hexdigest()
            pbix = root / 'fixture.pbix'
            with zipfile.ZipFile(pbix, 'w') as archive:
                archive.writestr('DataModel', original)
            self.assertEqual(reference_model_digest(audit, digest), hashlib.sha256(original).hexdigest())
            self.assertEqual(inspect(pbix, reference_audit=audit, reference_audit_sha256=digest)['status'], 'FAIL')
            with self.assertRaises(ValueError):
                inspect(pbix, reference_audit=audit, reference_audit_sha256='0' * 64)
            with self.assertRaises(ValueError):
                reference_model_digest(audit, 'not-a-digest')
            with zipfile.ZipFile(pbix, 'w') as archive:
                archive.writestr('DataModel', b'different fictional model')
            self.assertEqual(inspect(pbix, reference_audit=audit, reference_audit_sha256=digest)['status'],
                             'PASS_METADATA_GATE_ONLY')
            audit.write_text('{}')
            with self.assertRaises(ValueError):
                inspect(pbix, reference_audit=audit, reference_audit_sha256=digest)


if __name__ == '__main__':
    unittest.main()
