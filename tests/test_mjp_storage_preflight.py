"""Fictional SharePoint layout preflight; no native readback or connector calls.

Source-only MJP-103 / JP-02.2 acceptance. These tests deliberately use the
maintained inventory on main, not unpublished legacy-field guesses.
"""
from __future__ import annotations

from copy import deepcopy
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "modules" / "careops-medical-job-planning"
SPEC = spec_from_file_location("mjp_synthetic_storage_preflight", MODULE / "storage_preflight.py")
assert SPEC is not None and SPEC.loader is not None
PREFLIGHT = module_from_spec(SPEC)
sys.modules[SPEC.name] = PREFLIGHT
SPEC.loader.exec_module(PREFLIGHT)


def contract() -> dict:
    return json.loads((MODULE / "storage-contract.json").read_text(encoding="utf-8"))


def fictional_readback(source: dict) -> dict:
    return {
        "fixture_kind": "fictional-mjp-sharepoint-layout-v1",
        "enumeration_complete": True,
        "lists": [
            {
                "name": item["name"],
                "columns": [item["key"]],
                "unique_key": True,
                "permission_scopes": 2,
                "logical_boundary": item["logical_boundary"],
            }
            for item in source["lists"]
        ],
        "libraries": [
            {
                "name": item["name"],
                "permission_scopes": 1,
                "logical_boundary": item["logical_boundary"],
            }
            for item in source["libraries"]
        ],
    }


class FictionalStorageAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.contract = contract()

    def test_complete_20_list_one_library_fixture_is_only_structural(self):
        result = PREFLIGHT.assess_layout(self.contract, fictional_readback(self.contract))
        self.assertEqual(result["status"], "synthetic_structural_match_only")
        self.assertEqual(result["findings"], [])
        self.assertFalse(result["native_authenticated"])
        self.assertFalse(result["permissions_qualified"])
        self.assertFalse(result["provisioning_authorised"])
        self.assertFalse(result["mail_enabled"])
        self.assertEqual(result["write_operations"], [])

    def test_incomplete_listing_is_unverified_not_empty_or_compliant(self):
        fixture = fictional_readback(self.contract)
        fixture["enumeration_complete"] = False
        fixture["lists"] = []
        result = PREFLIGHT.assess_layout(self.contract, fixture)
        self.assertEqual(result["status"], "unverified_incomplete")
        self.assertIn("incomplete_listing", {f["code"] for f in result["findings"]})
        self.assertFalse(result["provisioning_authorised"])

    def test_missing_or_unknown_objects_require_review_not_mutation(self):
        cases = [
            ("missing_list", lambda x: x["lists"].pop()),
            ("missing_library", lambda x: x["libraries"].clear()),
            ("unmanaged_list", lambda x: x["lists"].append({
                "name": "JP_Unmanaged", "columns": ["Key"],
                "unique_key": True, "permission_scopes": 0,
                "logical_boundary": "admin-restricted",
            })),
        ]
        for finding, change in cases:
            with self.subTest(finding=finding):
                fixture = fictional_readback(self.contract)
                change(fixture)
                result = PREFLIGHT.assess_layout(self.contract, fixture)
                self.assertEqual(result["status"], "blocked")
                self.assertIn(finding, {f["code"] for f in result["findings"]})
                self.assertEqual(result["write_operations"], [])

    def test_key_missing_or_uniqueness_unverified_blocks(self):
        for change, expected in [
            (lambda x: x["lists"][0]["columns"].clear(), "key_field_missing"),
            (lambda x: x["lists"][0].update(unique_key=False), "key_uniqueness_unverified"),
        ]:
            with self.subTest(expected=expected):
                fixture = fictional_readback(self.contract)
                change(fixture)
                result = PREFLIGHT.assess_layout(self.contract, fixture)
                self.assertEqual(result["status"], "blocked")
                self.assertIn(expected, {f["code"] for f in result["findings"]})

    def test_permission_scope_review_threshold_is_not_security_approval(self):
        fixture = fictional_readback(self.contract)
        fixture["lists"][0]["permission_scopes"] = 5000
        result = PREFLIGHT.assess_layout(self.contract, fixture)
        self.assertEqual(result["status"], "blocked")
        self.assertIn("permission_scope_review", {f["code"] for f in result["findings"]})
        self.assertFalse(result["permissions_qualified"])

    def test_logical_security_cohort_mismatch_blocks(self):
        fixture = fictional_readback(self.contract)
        fixture["lists"][0]["logical_boundary"] = "admin-restricted"
        result = PREFLIGHT.assess_layout(self.contract, fixture)
        self.assertIn("boundary_mismatch", {f["code"] for f in result["findings"]})
        self.assertFalse(result["permissions_qualified"])

    def test_case_colliding_duplicates_and_wrong_types_fail_closed(self):
        cases = [
            lambda x: x["lists"].append(deepcopy(x["lists"][0])),
            lambda x: x["lists"][0].update(unique_key="true"),
            lambda x: x["libraries"][0].update(permission_scopes=-1),
            lambda x: x["lists"][0].update(name="jp_planheads"),
        ]
        for change in cases:
            with self.subTest(change=repr(change)):
                fixture = fictional_readback(self.contract)
                change(fixture)
                with self.assertRaises(PREFLIGHT.PreflightError):
                    PREFLIGHT.assess_layout(self.contract, fixture)

    def test_untrusted_tenant_fields_or_live_readback_are_rejected(self):
        fixture = fictional_readback(self.contract)
        fixture["tenant_url"] = "https://example.invalid/private"
        with self.assertRaises(PREFLIGHT.PreflightError):
            PREFLIGHT.assess_layout(self.contract, fixture)
        fixture = fictional_readback(self.contract)
        fixture["fixture_kind"] = "live-readback"
        with self.assertRaises(PREFLIGHT.PreflightError):
            PREFLIGHT.assess_layout(self.contract, fixture)

    def test_inventory_authority_and_send_hold_are_preserved(self):
        self.assertEqual(len(self.contract["lists"]), 20)
        self.assertEqual(len(self.contract["libraries"]), 1)
        self.assertTrue(all(item["provisioning"] == "not-authorised"
                            for item in self.contract["lists"] + self.contract["libraries"]))
        self.assertEqual(self.contract["delivery"]["email_delivery"], "off")
        self.assertEqual(self.contract["source"]["path"], "config/data-model.json")


if __name__ == "__main__":
    unittest.main()
