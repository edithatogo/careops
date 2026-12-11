# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Validate the versioned read-only committee-packet intake contract."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator, ValidationError

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / 'portfolio' / 'committee-packet-intake.schema.v1.json'
EXAMPLE_PATH = ROOT / 'portfolio' / 'committee-packet-intake.example.v1.json'


class CommitteePacketIntakeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding='utf-8'))
        cls.validator = Draft202012Validator(cls.schema)
        cls.example = json.loads(EXAMPLE_PATH.read_text(encoding='utf-8'))

    def test_synthetic_example_conforms_to_schema(self):
        self.validator.validate(self.example)
        producers = {item['producerModule'] for item in self.example['items']}
        self.assertEqual(
            producers,
            {'careops-ppg', 'careops-incidents', 'careops-improvement', 'careops-rims', 'clinical-registry'},
        )
        self.assertTrue(self.example['readOnly'])
        self.assertFalse(self.example['nativeWrites'])

    def test_invalid_producer_or_missing_authority_fails_closed(self):
        bad_producer = copy.deepcopy(self.example)
        bad_producer['items'][0]['producerModule'] = 'unknown-module'
        with self.assertRaises(ValidationError):
            self.validator.validate(bad_producer)

        bad_write = copy.deepcopy(self.example)
        bad_write['nativeWrites'] = True
        with self.assertRaises(ValidationError):
            self.validator.validate(bad_write)

        missing_ref = copy.deepcopy(self.example)
        del missing_ref['items'][0]['sourceRecordId']
        with self.assertRaises(ValidationError):
            self.validator.validate(missing_ref)


if __name__ == '__main__':
    unittest.main()
