# Copyright (c) 2026 CareOps contributors.
# SPDX-License-Identifier: Apache-2.0
"""Fictional P6 regression tests; no source admissions or external I/O."""
from __future__ import annotations

import copy
import importlib.util
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("recovery_p6", ROOT / "tools" / "p6_reconciliation.py")
assert SPEC and SPEC.loader
m = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = m
SPEC.loader.exec_module(m)

SHA = "a" * 40
SHA2 = "b" * 40
SHA3 = "c" * 40
SHA256 = "d" * 64
MODES = {"main": "100644", "p304": "100644", "p305": "100644", "p313": "100644", "p314": "100644", "p334": "100644"}
REFS = {key: f"{i:x}" * 40 for i, key in enumerate(m.REQUIRED_REFS, start=1)}


def entry(path: str, packet: str, i: int) -> dict:
    source = f"{(i % 14) + 1:x}" * 40
    if source == SHA2:
        source = SHA3
    current = f"{(i % 14) + 1:x}" * 40 if i == 0 else SHA2
    return {
        "path": path,
        "packet": packet,
        "source": {"blob": source, "sha256": SHA256, "mode": "100755"},
        "main": None if i % 7 == 0 else {"blob": current, "mode": "100644"},
        "main_status": "absent" if i % 7 == 0 else "divergent",
        "source_import_admitted": False,
        "rights_evidence_ids": ["R001"],
    }


def fixture() -> tuple[dict, dict]:
    old = [entry(f"docs/p6-{i:02}.md", "P6-SHARED-RECORDS" if i < 23 else "P6-MAINTAINED-MODULES", i) for i in range(35)]
    # Individual rows have deliberately different IDs to catch an omitted record.
    old[0]["path"] = "README.md"
    p1 = {
        "source": {"commit": SHA},
        "public_main": {"commit": REFS["main"], "tree": SHA3},
        "paths": copy.deepcopy(old),
    }
    rows = []
    for x in old:
        obs = {}
        for k in REFS:
            obs[k] = copy.deepcopy(x["main"]) if k == "main" else {"blob": SHA3, "mode": MODES[k]}
        rows.append({
            "path": x["path"], "packet": x["packet"],
            "source": copy.deepcopy(x["source"]),
            "rights_evidence_ids": list(x["rights_evidence_ids"]),
            "observed": obs,
            "reviewDisposition": "retain-current-and-review",
            "sourceImportAdmitted": False, "nativeQualified": False,
        })
    rows.sort(key=lambda r:r["path"])
    record = {
        "schemaVersion": 1, "kind": "careops.recovery.p6.live-reconciliation",
        "basis": {"p1RecordSha256": m.PINNED_P1_SHA256, "sourceCommit": SHA, "mainTree": SHA3},
        "refs": copy.deepcopy(REFS), "rows": rows,
        "claims": {"sourceImportsAdmitted": False, "merged": False, "nativeQualified": False, "operationallyAccepted": False},
    }
    return p1, record


class P6ReconciliationTests(unittest.TestCase):
    def test_full_35_path_comparison_is_held(self):
        p1, record = fixture()
        result = m.verify_reconciliation(p1, record)
        self.assertEqual(result["counts"]["total"], 35)
        self.assertEqual(result["counts"]["shared"], 23)
        self.assertEqual(result["counts"]["maintained"], 12)
        self.assertEqual(result["counts"]["admitted"], 0)
        self.assertFalse(result["sourceAdmissionQualified"])

    def test_boolean_schema_version_is_not_integer_schema(self):
        a,b=fixture();b["schemaVersion"]=True
        with self.assertRaises(m.P6Error):m.verify_reconciliation(a,b)

    def test_extra_basis_claim_rejected(self):
        a,b=fixture();b["basis"]["reviewed"]=True
        with self.assertRaises(m.P6Error):m.verify_reconciliation(a,b)

    def test_unqualified_native_on_row_rejected(self):
        a,b=fixture();b["rows"][0]["nativeQualified"]=True
        with self.assertRaises(m.P6Error):m.verify_reconciliation(a,b)

    def test_input_not_mutated(self):
        a, b = fixture(); before = copy.deepcopy((a,b))
        m.verify_reconciliation(a,b)
        self.assertEqual((a,b),before)

    def test_omit_a_path_fails_even_if_claimed_count_is_changed(self):
        a,b=fixture();b["rows"].pop()
        with self.assertRaises(m.P6Error): m.verify_reconciliation(a,b)

    def test_duplicate_path_fails(self):
        a,b=fixture(); b["rows"][1]["path"]=b["rows"][0]["path"]
        with self.assertRaises(m.P6Error): m.verify_reconciliation(a,b)

    def test_case_variant_path_duplicate_fails(self):
        a,b=fixture();b["rows"].append(copy.deepcopy(b["rows"][0]));b["rows"][-1]["path"]=b["rows"][0]["path"].upper()
        with self.assertRaises(m.P6Error): m.verify_reconciliation(a,b)

    def test_unapproved_source_admission_fails(self):
        a,b=fixture();b["rows"][0]["sourceImportAdmitted"]=True
        with self.assertRaises(m.P6Error): m.verify_reconciliation(a,b)

    def test_claimed_native_qualification_fails(self):
        a,b=fixture();b["claims"]["nativeQualified"]=True
        with self.assertRaises(m.P6Error): m.verify_reconciliation(a,b)

    def test_fake_merge_claim_fails(self):
        a,b=fixture();b["claims"]["merged"]=True
        with self.assertRaises(m.P6Error): m.verify_reconciliation(a,b)

    def test_modified_archive_source_blob_fails(self):
        a,b=fixture();b["rows"][0]["source"]["blob"]=SHA3
        with self.assertRaises(m.P6Error): m.verify_reconciliation(a,b)

    def test_replaced_archive_sha256_fails(self):
        a,b=fixture();b["rows"][0]["source"]["sha256"]="b"*64
        with self.assertRaises(m.P6Error): m.verify_reconciliation(a,b)

    def test_archive_mode_copy_fails(self):
        a,b=fixture();b["rows"][0]["source"]["mode"]="100644"
        with self.assertRaises(m.P6Error): m.verify_reconciliation(a,b)

    def test_rights_metadata_deletion_fails(self):
        a,b=fixture();b["rows"][0]["rights_evidence_ids"]=[]
        with self.assertRaises(m.P6Error): m.verify_reconciliation(a,b)

    def test_packet_type_substitution_fails(self):
        a,b=fixture();b["rows"][0]["packet"]="P6-MAINTAINED-MODULES"
        with self.assertRaises(m.P6Error): m.verify_reconciliation(a,b)

    def test_p1_source_status_has_to_be_held(self):
        a,b=fixture();a["paths"][0]["source_import_admitted"]=True
        with self.assertRaises(m.P6Error): m.verify_reconciliation(a,b)

    def test_owner_ref_missing_fails(self):
        a,b=fixture(); del b["refs"]["p334"]
        with self.assertRaises(m.P6Error): m.verify_reconciliation(a,b)

    def test_owner_ref_not_commit_oid_fails(self):
        a,b=fixture();b["refs"]["p334"]="main"
        with self.assertRaises(m.P6Error): m.verify_reconciliation(a,b)

    def test_main_ref_drift_fails(self):
        a,b=fixture();b["refs"]["main"]=SHA2
        with self.assertRaises(m.P6Error): m.verify_reconciliation(a,b)

    def test_absent_main_fabricated_as_present_fails(self):
        a,b=fixture();v=next(x for x in b["rows"] if x["observed"]["main"] is None);v["observed"]["main"]={"blob":SHA2,"mode":"100644"}
        with self.assertRaises(m.P6Error):m.verify_reconciliation(a,b)

    def test_main_content_substitution_fails(self):
        a,b=fixture();v=next(x for x in b["rows"] if x["observed"]["main"] is not None);v["observed"]["main"]["blob"]=SHA3
        with self.assertRaises(m.P6Error):m.verify_reconciliation(a,b)

    def test_main_mode_substitution_fails(self):
        a,b=fixture();v=next(x for x in b["rows"] if x["observed"]["main"] is not None);v["observed"]["main"]["mode"]="100755"
        with self.assertRaises(m.P6Error):m.verify_reconciliation(a,b)

    def test_fake_owner_blob_type_fails(self):
        a,b=fixture();b["rows"][0]["observed"]["p334"]={"blob":"f"*64,"mode":"100644"}
        with self.assertRaises(m.P6Error):m.verify_reconciliation(a,b)

    def test_owner_branch_omission_fails(self):
        a,b=fixture();del b["rows"][0]["observed"]["p313"]
        with self.assertRaises(m.P6Error):m.verify_reconciliation(a,b)

    def test_changed_baseline_root_fails(self):
        a,b=fixture();b["basis"]["mainTree"]=SHA2
        with self.assertRaises(m.P6Error):m.verify_reconciliation(a,b)

    def test_record_path_traversal_fails(self):
        a,b=fixture();b["rows"][0]["path"]="../README.md"
        with self.assertRaises(m.P6Error):m.verify_reconciliation(a,b)

    def test_unsupported_approval_field_fails(self):
        a,b=fixture();b["rows"][0]["sourceRightsCleared"]=True
        with self.assertRaises(m.P6Error):m.verify_reconciliation(a,b)

    def test_wrong_p1_digest_binding_fails(self):
        a,b=fixture();b["basis"]["p1RecordSha256"]=SHA256
        with self.assertRaises(m.P6Error):m.verify_reconciliation(a,b)

    def test_unsorted_record_fails(self):
        a,b=fixture();b["rows"][0],b["rows"][1]=b["rows"][1],b["rows"][0]
        with self.assertRaises(m.P6Error):m.verify_reconciliation(a,b)

    def test_unrecognized_tree_mode_fails(self):
        a,b=fixture();b["rows"][0]["observed"]["p304"]["mode"]="160000"
        with self.assertRaises(m.P6Error):m.verify_reconciliation(a,b)

    def test_record_cannot_be_labelled_divergent_when_equal_to_main(self):
        a,b=fixture();v=next(x for x in a["paths"] if x["main"] is not None)
        v["main"]["blob"]=v["source"]["blob"]
        row=next(x for x in b["rows"] if x["path"]==v["path"])
        row["observed"]["main"]["blob"]=v["source"]["blob"]
        with self.assertRaises(m.P6Error):m.verify_reconciliation(a,b)

    def test_unexpected_status_string_fails(self):
        a,b=fixture();b["rows"][0]["reviewDisposition"]="qualified"
        with self.assertRaises(m.P6Error):m.verify_reconciliation(a,b)

    def test_duplicated_owner_path_key_is_detected_through_full_set(self):
        a,b=fixture();b["rows"][4]["path"]=b["rows"][3]["path"]
        with self.assertRaises(m.P6Error):m.verify_reconciliation(a,b)


class P6InventoryTests(unittest.TestCase):
    def test_exact_additions_preview(self):
        v=m.audit_inventory_delta(["a.md","z.md"],["a.md","n.md","z.md"],["n.md"])
        self.assertEqual(v,{"additionalPaths":["n.md"],"removals":[],"sourceAdmissionQualified":False})

    def test_unexpected_addition_fails(self):
        with self.assertRaises(m.P6Error):m.audit_inventory_delta(["a.md"],["a.md","foo.py","bar.py"],["foo.py"])

    def test_deletion_fails(self):
        with self.assertRaises(m.P6Error):m.audit_inventory_delta(["a.md","z.md"],["a.md"],[])

    def test_duplicate_fails(self):
        with self.assertRaises(m.P6Error):m.audit_inventory_delta(["a.md"],["a.md","a.md"],[])

    def test_case_variant_fails(self):
        with self.assertRaises(m.P6Error):m.audit_inventory_delta(["a.md"],["a.md","A.md"],["A.md"])

    def test_path_traversal_fails(self):
        with self.assertRaises(m.P6Error):m.audit_inventory_delta(["a.md"],["a.md","../secret"],["../secret"])


class P6CiTests(unittest.TestCase):
    def valid(self):
        return {x:{"head":SHA,"state":"completed","conclusion":"success","executedSteps":4} for x in m.REQUIRED_CONTEXTS}

    def test_exact_head_and_six_required_executed_pass(self):
        x=m.audit_ci_receipt(self.valid(),SHA)
        self.assertEqual(x["executedRequiredContexts"],6)
        self.assertFalse(x["releaseAccepted"])

    def test_missing_required_job_fails(self):
        v=self.valid();del v[m.REQUIRED_CONTEXTS[0]]
        with self.assertRaises(m.P6Error):m.audit_ci_receipt(v,SHA)

    def test_queued_required_job_fails(self):
        v=self.valid();v[m.REQUIRED_CONTEXTS[0]]["state"]="queued"
        with self.assertRaises(m.P6Error):m.audit_ci_receipt(v,SHA)

    def test_skipped_required_job_fails(self):
        v=self.valid();v[m.REQUIRED_CONTEXTS[0]]["conclusion"]="skipped"
        with self.assertRaises(m.P6Error):m.audit_ci_receipt(v,SHA)

    def test_red_required_job_fails(self):
        v=self.valid();v[m.REQUIRED_CONTEXTS[0]]["conclusion"]="failure"
        with self.assertRaises(m.P6Error):m.audit_ci_receipt(v,SHA)

    def test_zero_executed_steps_not_qualified(self):
        v=self.valid();v[m.REQUIRED_CONTEXTS[0]]["executedSteps"]=0
        with self.assertRaises(m.P6Error):m.audit_ci_receipt(v,SHA)

    def test_stale_head_required_job_fails(self):
        v=self.valid();v[m.REQUIRED_CONTEXTS[0]]["head"]=SHA2
        with self.assertRaises(m.P6Error):m.audit_ci_receipt(v,SHA)

    def test_immutable_input(self):
        v=self.valid();before=copy.deepcopy(v);m.audit_ci_receipt(v,SHA);self.assertEqual(v,before)


if __name__ == "__main__":
    unittest.main()
