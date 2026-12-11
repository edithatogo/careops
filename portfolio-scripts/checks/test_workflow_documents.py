# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Workflow source checks; no network or tenant operations."""
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'check_workflow_documents.py'
SPEC = importlib.util.spec_from_file_location('check_workflow_documents', SCRIPT)
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)


class WorkflowDocumentsTests(unittest.TestCase):
    def test_actual_document_inventory(self):
        self.assertEqual(CHECK.validate(), 17)

    def test_supported_graph_and_malformed_graphs(self):
        CHECK.check_flowchart('flowchart TD\nA[Start] --> B{Decision?}\nB -->|No| C[Stop]')
        for graph in ('flowchart TD\nA[Start] --> B', 'flowchart TD\nA[Start] --> B[End]\nclick A "https://example.invalid"', '%%{init: {}}%%\nflowchart TD\nA[Start] --> B[End]', 'flowchart TD\nA[Start] --> B[End]\nA[Changed] --> B'):
            with self.subTest(graph=graph), self.assertRaises(ValueError):
                CHECK.check_flowchart(graph)

    def test_manifest_changes_or_orphans_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            original = CHECK.ROOT / CHECK.DIRECTORY
            target = root / CHECK.DIRECTORY
            shutil.copytree(original, target)
            manifest = json.loads((target / 'manifest.json').read_text())
            for entry in manifest['workflows']:
                for ref in entry['authorityReferences']:
                    path = root / ref
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text('Fictional source reference', encoding='utf-8')
            self.assertEqual(CHECK.validate(root), 17)
            extra = target / '99-extra.mmd'
            extra.write_text('flowchart TD\nA[Start] --> B[End]', encoding='utf-8')
            with self.assertRaises(ValueError):
                CHECK.validate(root)
            extra.unlink()
            first = target / manifest['workflows'][0]['file']
            first.write_text(first.read_text() + '%% changed\n', encoding='utf-8')
            with self.assertRaises(ValueError):
                CHECK.validate(root)


if __name__ == '__main__':
    unittest.main()
