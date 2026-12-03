# Copyright (c) 2026 CareOps contributors.
# SPDX-License-Identifier: Apache-2.0
"""Original synthetic-only regression probes for the P4 fatigue boundary."""
from __future__ import annotations

import copy
import importlib.util
import unittest
from decimal import Decimal
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / 'tools' / 'fatigue_p4_candidate.py'
spec = importlib.util.spec_from_file_location('careops_p4_fatigue', SOURCE)
assert spec and spec.loader
candidate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(candidate)


def observed(person='test:worker:a', period='2026-08', *, hours='40', missing=()):
    return {
        'practitionerKey': person,
        'period': period,
        'hoursClassification': 'observed',
        'sourceSystem': 'test:fixture:hours',
        'decomposedHours': {
            'onCall': '0', 'directClinical': hours, 'admin': '0',
            'teaching': '0', 'other': '0',
        },
        'knownMissingCategories': list(missing),
    }


class RefusalTests(unittest.TestCase):
    def assert_hold(self, code, action, *args, **kwargs):
        with self.assertRaises(candidate.FatigueHold) as got:
            action(*args, **kwargs)
        self.assertEqual(str(got.exception), code)

    def test_real_source_is_always_inert_irrespective_of_caller_status(self):
        for status in (None, '', ' ', 'assigned', 'approved', 'unassigned', True, 123, {}):
            with self.subTest(status=status):
                self.assert_hold('real-source-not-admitted', candidate.run_reference,
                                 [observed()], synthetic=False, owner_policy_status=status)

    def test_caller_synthetic_flag_without_pinned_fixture_is_not_provenance(self):
        self.assert_hold('unqualified-fixture', candidate.run_reference,
                         [observed()], synthetic=True, fixture_id='test:fictional:unknown')

    def test_bad_fixture_digest_is_refused_even_with_correct_id(self):
        changed = copy.deepcopy(candidate.FICTIONAL_FIXTURE)
        changed[0]['decomposedHours']['directClinical'] = '999'
        self.assert_hold('fixture-content-mismatch', candidate.run_reference,
                         changed, synthetic=True, fixture_id='test:fixture:hours:v1')

    def test_fixture_does_not_grant_real_source_approval(self):
        self.assert_hold('real-source-not-admitted', candidate.run_reference,
                         candidate.FICTIONAL_FIXTURE, synthetic=False,
                         fixture_id='test:fixture:hours:v1', owner_policy_status='approved')

    def test_missing_required_month_is_rejected(self):
        row = observed()
        del row['period']
        self.assert_hold('invalid-period', candidate.validate_fictional_rows, [row])

    def test_month_invalid_and_rejects_february_13(self):
        for period in ('2026-00','2026-13','2026-1','2026-01-01','2026-2a', 202608, None):
            with self.subTest(period=period):
                self.assert_hold('invalid-period', candidate.validate_fictional_rows,
                                 [observed(period=period)])

    def test_rejects_unknown_classification(self):
        for klass in ('actual','',None,True):
            row = observed(); row['hoursClassification']=klass
            self.assert_hold('invalid-classification',candidate.validate_fictional_rows,[row])

    def test_missing_category_is_not_imputed_as_zero(self):
        row = observed(); del row['decomposedHours']['admin']
        self.assert_hold('invalid-hours-breakdown',candidate.validate_fictional_rows,[row])

    def test_duplicate_observed_period_is_not_last_write_wins(self):
        row=observed(); self.assert_hold('duplicate-month-classification',candidate.validate_fictional_rows,[row,copy.deepcopy(row)])

    def test_malformed_collections_rejected_not_crash(self):
        for rows in (None,{},'x',[None],[1],['x']):
            with self.subTest(rows=rows):
                self.assert_hold('invalid-observations', candidate.validate_fictional_rows,rows)

    def test_real_looking_or_claimed_synthetic_identity_is_not_enough(self):
        for person in ('AHPRA:MED0000000000','person', '',None):
            self.assert_hold('unqualified-identity',candidate.validate_fictional_rows,[observed(person=person)])
        row=observed(); row['sourceSystem']='hr-roster-export'
        self.assert_hold('unqualified-fixture-source',candidate.validate_fictional_rows,[row])

    def test_negative_nan_infinity_boolean_float_hours_rejected(self):
        for value in ('NaN','Infinity','-0.1','nan',True,23.1,None,{},[],'1e1000000'):
            with self.subTest(value=value):
                row=observed(); row['decomposedHours']['directClinical']=value
                self.assert_hold('invalid-hours',candidate.validate_fictional_rows,[row])

    def test_empty_or_invalid_missing_categories_rejected(self):
        for missing in ('private',None,[''],['x','X'],[True],['x',1]):
            with self.subTest(missing=missing):
                row=observed(); row['knownMissingCategories']=missing
                self.assert_hold('invalid-missing-categories',candidate.validate_fictional_rows,[row])

    def test_extra_hours_key_is_rejected(self):
        row=observed(); row['decomposedHours']['unknown']='5'
        self.assert_hold('invalid-hours-breakdown',candidate.validate_fictional_rows,[row])

    def test_thresholds_unqualified_not_accepted(self):
        self.assert_hold('threshold-authority-unqualified',candidate.run_reference,
                         candidate.FICTIONAL_FIXTURE, synthetic=True,
                         fixture_id='test:fixture:hours:v1', threshold_hours_weekly=(40,48,60))


class ArithmeticTests(unittest.TestCase):
    def test_valid_observed_month_total_is_exact_decimal(self):
        row=observed(hours='43.125')
        parsed=candidate.validate_fictional_rows([row])
        self.assertEqual(parsed[0]['monthlyTotal'],Decimal('43.125'))

    def test_missing_month_is_reported_and_breaks_consecutive_run(self):
        rows=[observed(person='test:worker:'+person,period=month)
              for person in 'abcde' for month in ('2026-08','2026-10')]
        parsed=candidate.validate_fictional_rows(rows)
        report=candidate.synthetic_summary(parsed,min_cell=5)
        self.assertEqual(report['observedMissingMonths'],5)
        self.assertFalse(report['consecutiveObservations'])

    def test_adjacent_december_january_are_consecutive(self):
        parsed=candidate.validate_fictional_rows(
            [observed(person='test:worker:'+person,period=month)
             for person in 'abcde' for month in ('2026-12','2027-01')])
        report=candidate.synthetic_summary(parsed,min_cell=5)
        self.assertTrue(report['consecutiveObservations'])
        self.assertEqual(report['observedMissingMonths'],0)

    def test_planned_hours_are_not_observed(self):
        row=observed();planned=observed(period='2026-09',hours='9999');planned['hoursClassification']='planned'
        p=candidate.validate_fictional_rows([row,planned]);s=candidate.synthetic_summary(p,min_cell=5)
        self.assertIsNone(s['observedRowCount'])
        self.assertIsNone(s['plannedRowCount'])
        self.assertEqual(s['observedTotalHours'],None)
        self.assertEqual(s['estimatedTotalHours'],None)

    def test_estimated_totals_separate_from_observed(self):
        rows=[]
        for person in 'abcde':
            rows.append(observed(person='test:worker:'+person,period='2026-08'))
            est=observed(person='test:worker:'+person,period='2026-09',hours='50')
            est['hoursClassification']='estimated'
            rows.append(est)
        s=candidate.synthetic_summary(candidate.validate_fictional_rows(rows),min_cell=5)
        self.assertEqual(s['observedTotalHours'],'200')
        self.assertEqual(s['estimatedTotalHours'],'250')

    def test_small_cells_are_suppressed_not_zero(self):
        s=candidate.synthetic_summary(candidate.validate_fictional_rows([observed()]),min_cell=5)
        self.assertIsNone(s['observedTotalHours']);self.assertTrue(s['suppressedObserved'])
        self.assertIsNone(s['observedRowCount'])
        self.assertIsNone(s['observedPartialPeriods'])
        self.assertIsNone(s['observedMissingMonths'])
        self.assertIsNone(s['consecutiveObservations'])

    def test_small_cell_bypass_is_not_an_executable_option(self):
        parsed=candidate.validate_fictional_rows([observed()])
        self.assert_hold('invalid-suppression-policy',candidate.synthetic_summary,
                         parsed,min_cell=1)

    def test_five_monthly_rows_of_one_worker_do_not_defeat_minimum_cell(self):
        rows=[observed(period=f'2026-{month:02d}') for month in range(1,6)]
        report=candidate.synthetic_summary(candidate.validate_fictional_rows(rows))
        self.assertIsNone(report['observedRowCount'])
        self.assertIsNone(report['observedTotalHours'])
        self.assertIsNone(report['consecutiveObservations'])
        self.assertTrue(report['suppressedObserved'])

    def test_partial_or_missing_month_counts_below_five_people_are_suppressed(self):
        rows=[observed(person='test:worker:'+person,period='2026-08') for person in 'abcde']
        rows[0]['knownMissingCategories']=['test:unobserved-input']
        rows.append(observed(person='test:worker:a',period='2026-10'))
        rows.extend(observed(person='test:worker:'+person,period='2026-09') for person in 'bcde')
        report=candidate.synthetic_summary(candidate.validate_fictional_rows(rows))
        self.assertIsNone(report['observedPartialPeriods'])
        self.assertIsNone(report['observedMissingMonths'])
        self.assertIsNone(report['consecutiveObservations'])
        self.assertIsNone(report['observedTotalHours'])

    def test_no_observations_must_not_claim_completeness(self):
        self.assert_hold('invalid-observations',candidate.validate_fictional_rows,[])

    def assert_hold(self, code, action, *args, **kwargs):
        with self.assertRaises(candidate.FatigueHold) as got:action(*args, **kwargs)
        self.assertEqual(str(got.exception),code)

    def test_fixed_fixture_produces_only_aggregate_context(self):
        result=candidate.run_reference(candidate.FICTIONAL_FIXTURE,synthetic=True,
                                       fixture_id='test:fixture:hours:v1')
        self.assertEqual(result['status'],'synthetic-context-only')
        self.assertFalse(result['activationMet'])
        self.assertNotIn('individualBands', result)
        self.assertNotIn('practitionerKey',str(result))
        self.assertNotIn('riskScore',result)
        self.assertIn('provisional',result['nonClaims'].lower())


if __name__ == '__main__':
    unittest.main()
