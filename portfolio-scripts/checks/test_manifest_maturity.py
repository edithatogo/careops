# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Verify module-capabilities alignment with modules/ and the M0-M7 maturity matrix."""
from __future__ import annotations

import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]


class ManifestMaturityTests(unittest.TestCase):
    def test_all_on_disk_module_dirs_registered_with_paths(self):
        caps = json.loads((ROOT / 'portfolio' / 'module-capabilities.json').read_text(encoding='utf-8'))
        by_path = {m.get('path'): m for m in caps['modules'] if m.get('path')}
        on_disk = sorted(
            f'modules/{p.name}'
            for p in (ROOT / 'modules').iterdir()
            if p.is_dir() and not p.name.startswith('.')
        )
        for rel in on_disk:
            self.assertIn(rel, by_path, f'Unregistered module directory: {rel}')

    def test_maturity_matrix_covers_seven_roadmap_modules_without_false_m2_claims(self):
        matrix = json.loads((ROOT / 'portfolio' / 'maturity-matrix.v1.json').read_text(encoding='utf-8'))
        self.assertEqual(matrix['schemaVersion'], 1)
        expected = {
            'careops-approve',
            'careops-decisions',
            'careops-process',
            'careops-incidents',
            'careops-costing',
            'careops-finance',
            'careops-legacy-migration',
        }
        mods = {m['id']: m for m in matrix['modules']}
        self.assertEqual(set(mods), expected)
        for mid, entry in mods.items():
            for gate in ('M2', 'M3', 'M4', 'M5', 'M6', 'M7'):
                self.assertEqual(entry['gates'][gate], 'open', f'{mid} {gate} must remain open')


if __name__ == '__main__':
    unittest.main()
