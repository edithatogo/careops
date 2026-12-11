# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Verify RIMS module/portfolio boundary references and capability state."""
from __future__ import annotations

import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]


class RimsBoundaryOwnershipTests(unittest.TestCase):
    def test_rims_module_and_portfolio_contracts_exist(self):
        self.assertTrue((ROOT / 'modules' / 'careops-rims' / 'SOURCE_PROVENANCE.json').is_file())
        self.assertTrue((ROOT / 'portfolio' / 'rims' / 'existing-source-adoption.json').is_file())
        self.assertTrue((ROOT / 'portfolio' / 'rims-field-aliases.json').is_file())
        self.assertTrue((ROOT / 'portfolio' / 'rims-review-lists.schema.json').is_file())

    def test_rims_capability_and_intake_producer_registered(self):
        caps = json.loads((ROOT / 'portfolio' / 'module-capabilities.json').read_text(encoding='utf-8'))
        rims = next(m for m in caps['modules'] if m['id'] == 'careops-rims')
        self.assertEqual(rims['path'], 'modules/careops-rims')
        schema = json.loads((ROOT / 'portfolio' / 'committee-packet-intake.schema.v1.json').read_text(encoding='utf-8'))
        enum = schema['properties']['items']['items']['properties']['producerModule']['enum']
        self.assertIn('careops-rims', enum)


if __name__ == '__main__':
    unittest.main()
