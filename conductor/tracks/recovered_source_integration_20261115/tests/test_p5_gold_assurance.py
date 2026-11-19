# Copyright (c) 2026 CareOps contributors.
# SPDX-License-Identifier: Apache-2.0
"""New negative cases for P5 synthetic gold contracts; never deploys a collector."""
from __future__ import annotations
import copy
import importlib.util
import pathlib
import unittest
HERE=pathlib.Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location('p5_gold_assurance',HERE/'tools'/'p5_gold_assurance.py')
assert s is not None and s.loader is not None
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)

def equipment(**changes):
    x={'period':'2026-08','assetClassCode':'AC-THEATRE','serviceUnitCode':'SU-01','utilisedHours':412.5,'availableHours':550.0,'utilisationRatio':0.75,'maintenanceCostTotal':100}
    return {**x,**changes}

def consumer(**changes):
    x={'period':'2026-08','serviceUnitCode':'SU-01','complaintCategoryCode':'CC-ACCESS','resolutionBand':'0-7d','complaintCount':9,'suppressed':False}
    return {**x,**changes}

class EquipmentTests(unittest.TestCase):
    def test_valid_synthetic_rows_are_consistent_but_not_source_qualified(self):
        x=m.audit_equipment_gold([equipment(),equipment(period='2026-09',availableHours=None,utilisationRatio=None)])
        self.assertEqual(x['rows_checked'],2);self.assertEqual(x['status'],'HELD');self.assertFalse(x['source_qualified'])
    def test_unknown_denominator_cannot_have_zero_ratio(self):
        with self.assertRaises(m.GoldInvalid):m.audit_equipment_gold([equipment(availableHours=None,utilisationRatio=0)])
    def test_zero_denominator_cannot_have_numeric_ratio(self):
        with self.assertRaises(m.GoldInvalid):m.audit_equipment_gold([equipment(availableHours=0,utilisationRatio=0)])
    def test_zero_denominator_null_ratio_is_held(self):
        self.assertEqual(m.audit_equipment_gold([equipment(availableHours=0,utilisationRatio=None)])['status'],'HELD')
    def test_rounded_ratio_consistent(self):
        self.assertEqual(m.audit_equipment_gold([equipment(utilisedHours=389,availableHours=550,utilisationRatio=0.707)])['rows_checked'],1)
    def test_mismatched_ratio_fails(self):
        with self.assertRaises(m.GoldInvalid):m.audit_equipment_gold([equipment(utilisationRatio=0.9)])
    def test_unlisted_identifiers_are_rejected(self):
        with self.assertRaises(m.GoldInvalid):m.audit_equipment_gold([equipment(operatorId='U-123')])
    def test_serial_number_rejected_even_if_named_quirkily(self):
        with self.assertRaises(m.GoldInvalid):m.audit_equipment_gold([equipment(**{'Serial Number':'ABC'})])
    def test_duplicate_grain_rejected(self):
        with self.assertRaises(m.GoldInvalid):m.audit_equipment_gold([equipment(),equipment()])
    def test_bad_month_rejected(self):
        with self.assertRaises(m.GoldInvalid):m.audit_equipment_gold([equipment(period='2026-13')])
    def test_invalid_numeric_rejected(self):
        for bad in [False,float('inf'),float('nan'),-1,'10',None]:
            with self.subTest(bad=bad),self.assertRaises(m.GoldInvalid):m.audit_equipment_gold([equipment(utilisedHours=bad)])
    def test_missing_required_rejected(self):
        x=equipment();del x['availableHours']
        with self.assertRaises(m.GoldInvalid):m.audit_equipment_gold([x])
    def test_empty_rows_cannot_claim_coverage(self):
        self.assertEqual(m.audit_equipment_gold([])['status'],'UNKNOWN')

class ConsumerTests(unittest.TestCase):
    def test_unsuppressed_aggregated_row_is_held_not_public(self):
        x=m.audit_consumer_gold([consumer()]);self.assertEqual(x['status'],'HELD');self.assertFalse(x['publishable'])
    def test_suppressed_null_is_accepted_for_reference_not_published(self):
        x=m.audit_consumer_gold([consumer(complaintCount=None,suppressed=True)]);self.assertEqual(x['rows_checked'],1);self.assertFalse(x['publishable'])
    def test_small_unsuppressed_count_is_refused(self):
        with self.assertRaises(m.GoldInvalid):m.audit_consumer_gold([consumer(complaintCount=4)])
    def test_count_null_requires_suppression(self):
        with self.assertRaises(m.GoldInvalid):m.audit_consumer_gold([consumer(complaintCount=None,suppressed=False)])
    def test_suppressed_cannot_reveal_small_count(self):
        with self.assertRaises(m.GoldInvalid):m.audit_consumer_gold([consumer(complaintCount=3,suppressed=True)])
    def test_zero_not_a_placeholder(self):
        with self.assertRaises(m.GoldInvalid):m.audit_consumer_gold([consumer(complaintCount=0)])
    def test_bool_not_count(self):
        with self.assertRaises(m.GoldInvalid):m.audit_consumer_gold([consumer(complaintCount=True)])
    def test_invalid_or_exact_datetime_rejected(self):
        for bad in ['2026-08-01','2026-00','2026-13']:
            with self.subTest(bad=bad),self.assertRaises(m.GoldInvalid):m.audit_consumer_gold([consumer(period=bad)])
    def test_narrative_and_ids_rejected(self):
        for extra in ['narrative','consumerId','staffId','consumer name','exactResolutionTimestamp']:
            with self.subTest(extra=extra),self.assertRaises(m.GoldInvalid):m.audit_consumer_gold([consumer(**{extra:'sensitive'})])
    def test_unknown_category_not_automatically_created(self):
        with self.assertRaises(m.GoldInvalid):m.audit_consumer_gold([consumer(resolutionBand='1-2d')])
    def test_duplicate_grain_rejected(self):
        with self.assertRaises(m.GoldInvalid):m.audit_consumer_gold([consumer(),consumer()])
    def test_list_instead_of_resolution_band_rejected(self):
        with self.assertRaises(m.GoldInvalid):m.audit_consumer_gold([consumer(resolutionBand=['open'])])
    def test_unknown_schema_type_rejected(self):
        desc={'requiredFields':[{'name':'complaintCount','type':'future'}],'minimumCellSize':5}
        with self.assertRaises(m.GoldInvalid):m.detect_consumer_schema_conflicts(desc)
    def test_bad_threshold_cannot_lower_minimum(self):
        with self.assertRaises(m.GoldInvalid):m.audit_consumer_gold([consumer()],minimum_cell_size=1)
    def test_missing_cell_protection_cannot_be_inferred(self):
        x=consumer();del x['suppressed']
        with self.assertRaises(m.GoldInvalid):m.audit_consumer_gold([x])
    def test_empty_snapshot_unknown(self):
        self.assertEqual(m.audit_consumer_gold([])['status'],'UNKNOWN')
    def test_differencing_remains_unqualified(self):
        x=m.audit_consumer_gold([consumer(period='2026-08'),consumer(period='2026-09')]);self.assertIn('differencing',x['holds'])
    def test_schema_reports_integer_null_contradiction(self):
        desc={'requiredFields':[{'name':'complaintCount','type':'integer','required':True}],'minimumCellSize':5}
        self.assertIn('suppressed-count-null-vs-integer',m.detect_consumer_schema_conflicts(desc))
    def test_corrected_nullable_schema_has_no_integer_null_conflict(self):
        desc={'requiredFields':[{'name':'complaintCount','type':'integer or null','required':True}],'minimumCellSize':5}
        self.assertNotIn('suppressed-count-null-vs-integer',m.detect_consumer_schema_conflicts(desc))
    def test_schema_requires_min_cell_size(self):
        with self.assertRaises(m.GoldInvalid):m.detect_consumer_schema_conflicts({'requiredFields':[{'name':'complaintCount','type':'integer'}]})

if __name__=='__main__':unittest.main()
