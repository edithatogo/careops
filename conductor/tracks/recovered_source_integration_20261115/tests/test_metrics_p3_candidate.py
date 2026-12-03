# Copyright (c) 2026 CareOps contributors.
# SPDX-License-Identifier: Apache-2.0
"""Fictional P3 metric identity, binding and rate negative qualification."""
from __future__ import annotations

import copy
import importlib.util
import sys
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('p3_metrics_candidate', ROOT / 'tools' / 'metrics_p3_candidate.py')
assert SPEC and SPEC.loader
M = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = M
SPEC.loader.exec_module(M)


def metric(key='incidentsRate') -> dict:
    return {'metricKey': key, 'title': 'Fictional incidence rate',
            'ownerRole': 'unassigned', 'custodianModule': 'careops-incidents',
            'definition': 'Fictional finalised incident count per bed-day',
            'population': 'Fictional occupied bed-days for same site and period',
            'unit': 'reports per 1000 bed days', 'grain': ['site', 'period'],
            'sourceBinding': {'kind': 'path', 'reference': 'portfolio/fictional-source.json'},
            'unknowns': ['owner-role', 'bed-days-denominator-contract']}


def binding(keys=None) -> dict:
    return {'bindingId': 'fictional-incidents-scorecard', 'consumerKind': 'scorecard',
            'consumerRef': {'kind': 'path', 'reference': 'portfolio/fictional-scorecard.json'},
            'metrics': list(keys or ['incidentsRate'])}


def bundle() -> tuple[dict, dict]:
    return ({'kind': 'careops.metrics.dictionary.v1', 'schemaVersion': '1.0.0',
             'metrics': [metric()]},
            {'bindings': [binding()]})


class DictionaryAndBindingTests(unittest.TestCase):
    def test_well_formed_fictional_bundle_has_owner_hold_not_acceptance(self) -> None:
        d, b = bundle()
        result = M.audit_bundle(d, b)
        self.assertEqual(result['errors'], [])
        self.assertIn('owner-unassigned:incidentsRate', result['holds'])
        self.assertFalse(result['source_admitted'])
        self.assertFalse(result['native_qualified'])

    def test_duplicate_metric_keys_casefold_are_rejected(self) -> None:
        d, b = bundle()
        d['metrics'].append(metric('incidentsrate'))
        self.assertIn('duplicate-metric-key', M.audit_bundle(d, b)['errors'])

    def test_unknown_metric_bindings_rejected(self) -> None:
        d, b = bundle()
        b['bindings'][0]['metrics'].append('futureMetric')
        self.assertIn('unknown-metric-key', M.audit_bundle(d, b)['errors'])

    def test_unbound_dictionary_metrics_detected(self) -> None:
        d, b = bundle()
        d['metrics'].append(metric('unboundMetric'))
        self.assertIn('metric-without-consumer', M.audit_bundle(d, b)['errors'])

    def test_duplicate_consumer_ids_rejected(self) -> None:
        d, b = bundle()
        b['bindings'].append(copy.deepcopy(b['bindings'][0]))
        self.assertIn('duplicate-binding-id', M.audit_bundle(d, b)['errors'])

    def test_empty_and_duplicate_grain_rejected(self) -> None:
        for fields in ([], ['site', 'site'], ['site', 'Site'], ['site', '']):
            with self.subTest(fields=fields):
                d, b = bundle()
                d['metrics'][0]['grain'] = fields
                self.assertIn('invalid-metric-grain', M.audit_bundle(d, b)['errors'])

    def test_bad_metric_shape_fails_closed(self) -> None:
        for invalid in (None, [], 1, {'metrics': [None]}):
            with self.subTest(value=str(invalid)):
                self.assertTrue(M.audit_bundle(invalid, {'bindings': []})['errors'])

    def test_missing_population_and_invalid_unit_rejected(self) -> None:
        d, b = bundle()
        del d['metrics'][0]['population']
        self.assertIn('missing-metric-field', M.audit_bundle(d, b)['errors'])
        d, b = bundle()
        d['metrics'][0]['unit'] = ' '
        self.assertIn('invalid-metric-unit', M.audit_bundle(d, b)['errors'])

    def test_invalid_source_path_and_kind_rejected(self) -> None:
        for src in ({'kind': 'path', 'reference': '../secrets'},
                    {'kind': 'path', 'reference': '/private'},
                    {'kind': 'none', 'reference': 'secret'},
                    {'kind': 'shell', 'reference': 'script.sh'}):
            with self.subTest(src=src):
                d, b = bundle()
                d['metrics'][0]['sourceBinding'] = src
                self.assertIn('invalid-source-binding', M.audit_bundle(d, b)['errors'])

    def test_unknown_owner_must_be_declared(self) -> None:
        d, b = bundle()
        d['metrics'][0]['unknowns'] = []
        self.assertIn('unacknowledged-owner-unknown', M.audit_bundle(d, b)['errors'])

    def test_holders_do_not_imply_metric_activation(self) -> None:
        d, b = bundle()
        d['metrics'][0]['ownerRole'] = 'approved-steward-role'
        d['metrics'][0]['unknowns'] = []
        result = M.audit_bundle(d, b)
        self.assertEqual(result['errors'], [])
        self.assertFalse(result['operationally_accepted'])

    def test_binding_path_traversal_and_empty_metrics_rejected(self) -> None:
        d, b = bundle()
        b['bindings'][0]['consumerRef']['reference'] = 'a/../b'
        self.assertIn('invalid-consumer-ref', M.audit_bundle(d, b)['errors'])
        d, b = bundle()
        b['bindings'][0]['metrics'] = []
        self.assertIn('invalid-binding-metrics', M.audit_bundle(d, b)['errors'])

    def test_malformed_nested_types_refused_as_errors_not_exceptions(self) -> None:
        mutants = (
            ("sourceKindList", lambda d, b: d["metrics"][0].update({"sourceBinding": {"kind": []}})),
            ("bindingKindList", lambda d, b: b["bindings"][0].update({"consumerKind": []})),
            ("unknownsNone", lambda d, b: d["metrics"][0].update({"unknowns": None})),
            ("badNameList", lambda d, b: b["bindings"][0].update({"bindingId": []})),
            ("unknownsNested", lambda d, b: d["metrics"][0].update({"unknowns": [0]})),
        )
        for name, mutate in mutants:
            with self.subTest(name=name):
                d, b = bundle()
                mutate(d, b)
                self.assertTrue(M.audit_bundle(d, b)["errors"])

    def test_exact_manifest_bindings_cannot_be_inferred_from_substrings(self) -> None:
        d, b = bundle()
        self.assertEqual(M.audit_consumer_manifest(b['bindings'][0], {'title': 'incidentsRate'}),
                         ['metric-not-explicit-in-consumer'])
        self.assertEqual(M.audit_consumer_manifest(b['bindings'][0],
                         {'metricKeys': ['incidentsRate']}), [])
        self.assertEqual(M.audit_consumer_manifest(b['bindings'][0],
                         {'metricKeys': ['incidentsRateExtended']}),
                         ['metric-not-explicit-in-consumer'])


class ConsumerDriftTests(unittest.TestCase):
    def test_verified_local_scorecard_requires_explicit_manifest_metric_keys(self):
        _d, bindings=bundle()
        record=M.audit_consumer_paths(bindings,
              ['portfolio/fictional-scorecard.json'],
              {'portfolio/fictional-scorecard.json': {'metricKeys':['incidentsRate']}})
        self.assertEqual(record['errors'],[])
        self.assertEqual(record['holds'],[])
        self.assertFalse(record['source_admitted'])
        self.assertFalse(record['native_qualified'])

    def test_missing_consumer_path_blocks_consumer_admission(self):
        _d, bindings=bundle()
        record=M.audit_consumer_paths(bindings,[],{})
        self.assertIn('missing-consumer-path:fictional-incidents-scorecard',record['holds'])
        self.assertFalse(record['native_qualified'])

    def test_present_manifest_path_without_readback_is_a_hold(self):
        _d, bindings=bundle()
        record=M.audit_consumer_paths(bindings,['portfolio/fictional-scorecard.json'],{})
        self.assertIn('missing-consumer-manifest:fictional-incidents-scorecard',record['holds'])

    def test_substring_in_unrelated_manifest_field_does_not_count(self):
        _d, bindings=bundle()
        record=M.audit_consumer_paths(bindings,['portfolio/fictional-scorecard.json'],
              {'portfolio/fictional-scorecard.json': {'description':'incidentsRate'}})
        self.assertIn('unqualified-consumer-metric-reference:fictional-incidents-scorecard',record['errors'])

    def test_malformed_manifest_rejected_without_crash(self):
        _d, bindings=bundle()
        for malformed in ([],None,1,'hello'):
            with self.subTest(malformed=malformed):
                record=M.audit_consumer_paths(bindings,['portfolio/fictional-scorecard.json'],
                    {'portfolio/fictional-scorecard.json': malformed})
                self.assertIn('unqualified-consumer-metric-reference:fictional-incidents-scorecard',record['errors'])

    def test_invalid_or_duplicate_available_paths_fail_closed(self):
        _d, bindings=bundle()
        for paths in (None,'portfolio/fictional-scorecard.json',
                      ['portfolio/fictional-scorecard.json']*2,
                      ['../secrets'],[123]):
            with self.subTest(paths=paths):
                record=M.audit_consumer_paths(bindings,paths,{})
                self.assertIn('invalid-available-paths',record['errors'])

    def test_malformed_consumer_kind_returns_error_not_exception(self):
        _d, bindings=bundle()
        for bad in (None, [], {}, 1, True):
            with self.subTest(bad=bad):
                b=copy.deepcopy(bindings)
                b['bindings'][0]['consumerKind']=bad
                report=M.audit_consumer_paths(b,['portfolio/fictional-scorecard.json'],{})
                self.assertIn('invalid-consumer-kind:fictional-incidents-scorecard',report['errors'])

    def test_non_manifest_consumer_only_requires_existence_not_fabricated_schema(self):
        _d, bindings=bundle()
        bindings['bindings'][0]['consumerKind']='contract'
        record=M.audit_consumer_paths(bindings,['portfolio/fictional-scorecard.json'],{})
        self.assertEqual(record['errors'],[])
        self.assertEqual(record['holds'],[])

    def test_owner_admission_not_inferred_from_paths_and_keys(self):
        _d, bindings=bundle()
        record=M.audit_consumer_paths(bindings,['portfolio/fictional-scorecard.json'],
              {'portfolio/fictional-scorecard.json': {'metricKeys':['incidentsRate']}})
        self.assertFalse(record['source_admitted'])
        self.assertFalse(record['native_qualified'])
        self.assertFalse(record['operationally_accepted'])


class RateCases(unittest.TestCase):
    def test_rate_uses_same_period_scope_and_scale(self) -> None:
        self.assertEqual(M.rate_per_1000(2, 200, '2026-10', '2026-10', 'test:site1',
                                         'test:site1', denominator_origin='observed'),
                         Decimal('10'))

    def test_missing_denominator_is_unknown_not_zero(self) -> None:
        self.assertIsNone(M.rate_per_1000(0, None, '2026-10', '2026-10',
                                         'test:site1', 'test:site1', denominator_origin='observed'))

    def test_zero_denominator_is_unknown_not_zero(self) -> None:
        self.assertIsNone(M.rate_per_1000(0, 0, '2026-10', '2026-10',
                                         'test:site1', 'test:site1', denominator_origin='observed'))

    def test_planned_denominator_never_counts_as_observed(self) -> None:
        with self.assertRaisesRegex(M.MetricHold, 'unqualified-denominator-origin'):
            M.rate_per_1000(2, 200, '2026-10', '2026-10',
                            'test:site1', 'test:site1', denominator_origin='planned')

    def test_incompatible_periods_or_sites_refused(self) -> None:
        for np, dp, ns, ds in (('2026-09','2026-10','test:site1','test:site1'),
                               ('2026-10','2026-10','test:site1','test:site2')):
            with self.subTest(period=np, site=ds):
                with self.assertRaises(M.MetricHold):
                    M.rate_per_1000(2, 200, np, dp, ns, ds, denominator_origin='observed')

    def test_bad_numeric_types_and_nonfinite_values_rejected(self) -> None:
        for value in (-1, True, float('nan'), float('inf'), 'nan', 'NaN', '-1', []):
            with self.subTest(value=str(value)):
                with self.assertRaises(M.MetricHold):
                    M.rate_per_1000(value, 200, '2026-10', '2026-10',
                                    'test:site1', 'test:site1', denominator_origin='observed')

    def test_bad_periods_rejected_even_for_missing_denominator(self) -> None:
        with self.assertRaises(M.MetricHold):
            M.rate_per_1000(0, None, '2026-13', '2026-13', 'test:site1',
                            'test:site1', denominator_origin='observed')

    def test_fractional_numerator_not_allowed_for_incident_counts(self) -> None:
        with self.assertRaisesRegex(M.MetricHold, 'invalid-numerator'):
            M.rate_per_1000('2.5', '200', '2026-10', '2026-10',
                            'test:site1', 'test:site1', denominator_origin='observed')

    def test_decimal_rate_is_deterministic(self) -> None:
        values=[M.rate_per_1000(2, 3, '2026-10','2026-10','test:site1','test:site1',
                                denominator_origin='observed') for _ in range(3)]
        self.assertTrue(all(x == values[0] for x in values))
        self.assertIsInstance(values[0], Decimal)


if __name__ == '__main__':
    unittest.main()
