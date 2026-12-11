# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Validate offline legacy migration mapping and dry-run reconciliation helper."""
from __future__ import annotations

import copy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'portfolio-scripts'))

import legacy_migration_check as lm


VALID_PACKET = {
    'schemaVersion': 1,
    'fictional': True,
    'dryRun': True,
    'nativeWrites': False,
    'sourceFields': ['PractitionerKey', 'RegistrationStatus', 'ReviewDueDate'],
    'targetFields': ['PractitionerKey', 'RegistrationStatus', 'ReviewDueDate'],
    'fieldMapping': {
        'PractitionerKey': 'PractitionerKey',
        'RegistrationStatus': 'RegistrationStatus',
        'ReviewDueDate': 'ReviewDueDate',
    },
    'sourceCount': 12,
    'reconciledCount': 12,
}


class LegacyMigrationCheckTests(unittest.TestCase):
    def test_valid_dry_run_packet_passes(self):
        result = lm.validate_packet(VALID_PACKET)
        self.assertTrue(result['passed'])
        self.assertEqual(result['mappedCount'], 3)

    def test_native_writes_or_unmapped_field_or_count_mismatch_refused(self):
        for mutator in (
            lambda p: p.__setitem__('nativeWrites', True),
            lambda p: p.__setitem__('dryRun', False),
            lambda p: p['fieldMapping'].pop('ReviewDueDate'),
            lambda p: p.__setitem__('reconciledCount', 11),
            lambda p: (p.pop('sourceCount'), p.pop('reconciledCount')),
            lambda p: (p.__setitem__('sourceCount', -1), p.__setitem__('reconciledCount', -1)),
            lambda p: (p.__setitem__('sourceCount', '12'), p.__setitem__('reconciledCount', '12')),
            lambda p: (p.__setitem__('sourceCount', True), p.__setitem__('reconciledCount', True)),
        ):
            bad = copy.deepcopy(VALID_PACKET)
            mutator(bad)
            with self.assertRaises(ValueError):
                lm.validate_packet(bad)


if __name__ == '__main__':
    unittest.main()
