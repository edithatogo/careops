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
        self.assertTrue((ROOT / 'portfolio' / 'rims' / 'OWNERSHIP_BOUNDARY.md').is_file())
        self.assertTrue((ROOT / 'portfolio' / 'rims' / 'cross-module-links.schema.v1.json').is_file())
        self.assertTrue((ROOT / 'portfolio' / 'rims-field-aliases.json').is_file())
        self.assertTrue((ROOT / 'portfolio' / 'rims-review-lists.schema.json').is_file())

    def test_rims_cross_module_links_schema_validates_synthetic_payloads(self):
        import jsonschema

        schema = json.loads((ROOT / 'portfolio' / 'rims' / 'cross-module-links.schema.v1.json').read_text(encoding='utf-8'))
        valid = {
            'schemaVersion': 1,
            'sourceModule': 'careops-rims',
            'readOnly': True,
            'governanceCommitteeLinks': [
                {
                    'studyId': 'STUDY-001',
                    'targetModule': 'clinical-hub-core',
                    'committeeId': 'HREC-SYNTH-01',
                    'packetReference': 'PKT-2026-001',
                    'readOnly': True,
                }
            ],
            'affiliationLookups': [
                {
                    'researcherId': 'RES-001',
                    'targetModule': 'careops-workforce',
                    'affiliationCode': 'AFF-SYNTH-01',
                    'readOnly': True,
                }
            ],
        }
        jsonschema.validate(instance=valid, schema=schema)

        invalid = {**valid, 'readOnly': False}
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=invalid, schema=schema)

    def test_rims_capability_and_intake_producer_registered(self):
        caps = json.loads((ROOT / 'portfolio' / 'module-capabilities.json').read_text(encoding='utf-8'))
        rims = next(m for m in caps['modules'] if m['id'] == 'careops-rims')
        self.assertEqual(rims['path'], 'modules/careops-rims')
        schema = json.loads((ROOT / 'portfolio' / 'committee-packet-intake.schema.v1.json').read_text(encoding='utf-8'))
        enum = schema['properties']['items']['items']['properties']['producerModule']['enum']
        self.assertIn('careops-rims', enum)


if __name__ == '__main__':
    unittest.main()
