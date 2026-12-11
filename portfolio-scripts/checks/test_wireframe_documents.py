# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Fictional wireframe inventory and refusal tests."""
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'check_wireframe_documents.py'
SPEC = importlib.util.spec_from_file_location('check_wireframe_documents', SCRIPT)
CHECK = importlib.util.module_from_spec(SPEC)
sys.path.insert(0, str(SCRIPT.parent))
try:
    SPEC.loader.exec_module(CHECK)
finally:
    sys.path.pop(0)


class WireframeDocumentsTests(unittest.TestCase):
    def test_actual_inventory(self):
        self.assertEqual(CHECK.validate(), 11)

    def test_orphan_hash_and_unknown_field_are_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = CHECK.ROOT / CHECK.DIRECTORY
            target = root / CHECK.DIRECTORY
            shutil.copytree(source, target)
            manifest_path = target / 'manifest.json'
            manifest = json.loads(manifest_path.read_text())
            refs = {CHECK.PHYSICAL}
            for entry in manifest['screens']:
                refs.update(entry['authorityReferences'])
                refs.update(entry['workflowReferences'])
            for ref in refs:
                path = root / ref
                path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(CHECK.ROOT / ref, path)
            self.assertEqual(CHECK.validate(root), 11)
            extra = target / '99-extra.wireframe.md'
            extra.write_text('# Unexpected')
            with self.assertRaises(ValueError):
                CHECK.validate(root)
            extra.unlink()
            manifest['screens'][0]['registryFields'].append('UnknownField')
            manifest_path.write_text(json.dumps(manifest))
            with self.assertRaises(ValueError):
                CHECK.validate(root)
            manifest['screens'][0]['registryFields'].pop()
            manifest_path.write_text(json.dumps(manifest))
            first = target / manifest['screens'][0]['file']
            first.write_text(first.read_text() + '\nChanged')
            with self.assertRaises(ValueError):
                CHECK.validate(root)


if __name__ == '__main__':
    unittest.main()
