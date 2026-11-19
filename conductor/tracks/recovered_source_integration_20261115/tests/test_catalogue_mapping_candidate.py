# Copyright (c) 2026 CareOps contributors.
# SPDX-License-Identifier: Apache-2.0
"""Adversarial fictional records for the isolated P2 mapping candidate."""
from __future__ import annotations

import copy
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('p2_candidate', ROOT / 'tools' / 'catalogue_mapping_candidate.py')
assert SPEC and SPEC.loader
M = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = M
SPEC.loader.exec_module(M)

KINDS = ('clinical-registry', 'operational-register', 'research-dataset',
         'analysis-output', 'reference-data', 'other')


def record() -> dict:
    return {
        'DatasetID': '00000000-0000-4000-8000-000000000001',
        'Title': 'Fictional only', 'SourceQualifiedID': 'test:source:1',
        'AccessClass': 'restricted', 'LifecycleStatus': 'draft',
        'ApprovalStatus': 'not-approved', 'ProviderID': 'not-selected',
        'DataStage': 'bronze', 'UnknownFutureField': {'retained': True},
    }


class MappingCandidateTests(unittest.TestCase):
    def test_all_six_categories_roundtrip_losslessly(self) -> None:
        for kind in KINDS:
            with self.subTest(kind=kind):
                r = {**record(), 'DatasetKind': kind}
                snap = copy.deepcopy(r)
                encoded = M.encode(r)
                self.assertEqual(encoded['record']['DatasetKind'], kind)
                self.assertEqual(encoded['presence'], 'explicit')
                self.assertEqual(M.decode(encoded), snap)
                self.assertEqual(r, snap)

    def test_legacy_absence_is_not_explicit_other(self) -> None:
        old = record()
        new = {**record(), 'DatasetKind': 'other'}
        e_old, e_new = M.encode(old), M.encode(new)
        self.assertEqual(e_old['record']['DatasetKind'], 'other')
        self.assertEqual(e_new['record']['DatasetKind'], 'other')
        self.assertEqual(e_old['presence'], 'absent')
        self.assertEqual(e_new['presence'], 'explicit')
        self.assertEqual(M.decode(e_old), old)
        self.assertEqual(M.decode(e_new), new)
        self.assertNotEqual(e_old['source_sha256'], e_new['source_sha256'])

    def test_identity_and_authority_are_unchanged(self) -> None:
        for kind in KINDS:
            r = {**record(), 'DatasetKind': kind}
            e = M.encode(r)
            for k in ('DatasetID', 'SourceQualifiedID', 'AccessClass', 'LifecycleStatus',
                      'ApprovalStatus', 'ProviderID', 'DataStage', 'UnknownFutureField'):
                with self.subTest(kind=kind, field=k):
                    self.assertEqual(e['record'][k], r[k])
                    self.assertEqual(M.decode(e)[k], r[k])

    def test_invalid_or_future_kinds_rejected(self) -> None:
        for invalid in (None, '', ' ', 'OTHER', 'other ', 'future-unknown', False, 0, [], {}):
            with self.subTest(value=str(invalid)):
                with self.assertRaises(M.MappingHold):
                    M.encode({**record(), 'DatasetKind': invalid})

    def test_all_six_lossy_downgrades_refused(self) -> None:
        for kind in KINDS:
            with self.subTest(kind=kind):
                with self.assertRaisesRegex(M.MappingHold, 'lossy-downgrade'):
                    M.downgrade({**record(), 'DatasetKind': kind})
        self.assertEqual(M.downgrade(record()), record())

    def test_determinism_and_nonmutating_behaviour(self) -> None:
        r = {**record(), 'DatasetKind': 'reference-data'}
        before = copy.deepcopy(r)
        self.assertEqual(M.encode(r), M.encode(copy.deepcopy(r)))
        self.assertEqual(before, r)
        payload = M.encode(r)
        saved = copy.deepcopy(payload)
        M.decode(payload)
        self.assertEqual(payload, saved)

    def test_missing_or_extra_envelope_fields_refused(self) -> None:
        valid = M.encode(record())
        for edit in (lambda x: x.pop('presence'), lambda x: x.pop('source_sha256'),
                     lambda x: x.update({'newApproval': 'yes'}),
                     lambda x: x.update({'source_version': 'future'}),
                     lambda x: x.update({'physical_version': 'future'})):
            with self.subTest(edit=str(edit)):
                bad = copy.deepcopy(valid)
                edit(bad)
                with self.assertRaises(M.MappingHold):
                    M.decode(bad)

    def test_tampered_physical_value_or_hash_refused(self) -> None:
        e = M.encode(record())
        e['record']['DatasetKind'] = 'analysis-output'
        with self.assertRaises(M.MappingHold):
            M.decode(e)
        e = M.encode({**record(), 'DatasetKind': 'clinical-registry'})
        e['source_sha256'] = '0' * 64
        with self.assertRaises(M.MappingHold):
            M.decode(e)

    def test_absence_does_not_infer_permission_or_review(self) -> None:
        e = M.encode(record())
        self.assertEqual(e['record']['AccessClass'], 'restricted')
        self.assertEqual(e['record']['ApprovalStatus'], 'not-approved')
        self.assertEqual(e['record']['DataStage'], 'bronze')
        self.assertNotIn('DatasetKind', M.decode(e))

    def test_nonjson_and_nonfinite_values_refused(self) -> None:
        for value in (float('nan'), float('inf'), set([1])):
            with self.subTest(value=str(value)):
                with self.assertRaises(M.MappingHold):
                    M.encode({**record(), 'UnknownFutureField': value})

    def test_keys_must_be_strings_at_any_depth(self) -> None:
        for changed in ({**record(), 1: 'value'},
                        {**record(), 'UnknownFutureField': {1: 'value'}}):
            with self.subTest(record=repr(changed)):
                with self.assertRaises(M.MappingHold):
                    M.encode(changed)

    def test_json_array_type_is_not_silently_coerced(self) -> None:
        with self.assertRaises(M.MappingHold):
            M.encode({**record(), 'UnknownFutureField': ('tuple',)})

    def test_lost_record_field_is_detected(self) -> None:
        e = M.encode(record())
        del e['record']['SourceQualifiedID']
        with self.assertRaises(M.MappingHold):
            M.decode(e)

    def test_reference_adapter_passes_independent_oracle(self) -> None:
        ref_spec = importlib.util.spec_from_file_location(
            'p2_oracle', ROOT / 'tools' / 'catalogue_p2_oracle.py')
        assert ref_spec and ref_spec.loader
        oracle = importlib.util.module_from_spec(ref_spec)
        ref_spec.loader.exec_module(oracle)
        result = oracle.probe_roundtrip(M.encode, M.decode, M.downgrade, KINDS, record())
        self.assertEqual(result['status'], 'fictional-candidate-behaviour-observed')
        self.assertFalse(result['authoritative_mapping_accepted'])


if __name__ == '__main__':
    unittest.main()
