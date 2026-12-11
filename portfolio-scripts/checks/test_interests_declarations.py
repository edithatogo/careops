# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Validate the careops-interests declaration and recusal contract."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator, ValidationError

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / 'portfolio' / 'interests-declarations.schema.v1.json'
EXAMPLE_PATH = ROOT / 'portfolio' / 'interests-declarations.example.v1.json'


class InterestsDeclarationsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding='utf-8'))
        cls.validator = Draft202012Validator(cls.schema)
        cls.example = json.loads(EXAMPLE_PATH.read_text(encoding='utf-8'))

    def test_synthetic_declaration_example_conforms(self):
        self.validator.validate(self.example)
        self.assertTrue(self.example['restrictedList'])
        self.assertFalse(self.example['nativeWrites'])

    def test_conflict_without_management_plan_or_unrestricted_list_fails(self):
        unrestricted = copy.deepcopy(self.example)
        unrestricted['restrictedList'] = False
        with self.assertRaises(ValidationError):
            self.validator.validate(unrestricted)

        no_plan = copy.deepcopy(self.example)
        no_plan['declarations'][0]['hasConflict'] = True
        del no_plan['declarations'][0]['managementPlan']
        with self.assertRaises(ValidationError):
            self.validator.validate(no_plan)


if __name__ == '__main__':
    unittest.main()
