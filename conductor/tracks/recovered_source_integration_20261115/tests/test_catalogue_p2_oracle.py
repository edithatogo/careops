# Copyright (c) 2026 CareOps contributors.
# SPDX-License-Identifier: Apache-2.0
"""Synthetic independent probes; no recovered or operational records."""
from __future__ import annotations

import copy
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

MODULE = Path(__file__).resolve().parents[1] / "tools" / "catalogue_p2_oracle.py"
SPEC = importlib.util.spec_from_file_location("careops_catalogue_p2_oracle", MODULE)
assert SPEC is not None and SPEC.loader is not None
oracle = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(oracle)

KINDS = (
    "clinical-registry", "operational-register", "research-dataset",
    "analysis-output", "reference-data", "other",
)


def conceptual(include_kind: bool = False) -> dict:
    return {
        "contractId": "careops.catalogue.metadata", "version": "1.1.0-proposed",
        "status": "design-not-native-deployment",
        "implementation": {
            "coreListNames": ["Catalogue_Datasets", "Catalogue_Resources"],
            "coreLibraryNames": ["Catalogue_Assets"],
            "noClinicalRawDataWithoutAuthority": True,
        },
        "domain": {"Dataset": {
            "id": "DatasetID", "authority": "Catalogue_Datasets",
            "fields": ["Title", "Description", "OwnerRole", "SourceQualifiedID",
                       "MetadataRevision", "AccessClass", "ClinicalDomainCode", "LifecycleStatus"]
            + (["DatasetKind"] if include_kind else []),
        }},
    }


def physical(include_kind: bool = True, *, version: str = "1.2.0-proposed") -> dict:
    columns = [
        {"name": "DatasetID", "type": "Text", "unique": True, "required": True},
        {"name": "Title", "type": "Text", "required": True},
        {"name": "OwnerRole", "type": "Text"},
    ]
    if include_kind:
        columns.insert(2, {"name": "DatasetKind", "type": "Choice", "options": list(KINDS),
                           "required": True, "default": "other"})
    return {
        "schemaVersion": version, "status": "design-not-provisioned",
        "core": {
            "lists": [
                {"name": "Catalogue_Datasets", "idColumn": "DatasetID",
                 "indexed": ["DatasetID"] + (["DatasetKind"] if include_kind else []),
                 "columns": columns},
                {"name": "Catalogue_Resources", "idColumn": "ResourceID",
                 "columns": [{"name": "ResourceID", "type": "Text"}]},
            ],
            "libraries": [{"name": "Catalogue_Assets", "columns": ["CAT_AssetID"]}],
            "sharedSiteColumns": [{"name": "CAT_AssetID", "type": "Text"}],
        },
    }


class DescriptorTests(unittest.TestCase):
    def test_existing_conceptual_gap_is_explicitly_blocked(self):
        result = oracle.inspect_descriptors(conceptual(), physical(), physical(False, version="1.1.1-proposed"))
        self.assertIn("conceptual-DatasetKind-absent", result["blockers"])
        self.assertEqual(result["kind_values"], list(KINDS))
        self.assertFalse(result["consumer_mapping_qualified"])
        self.assertFalse(result["source_imports_admitted"])

    def test_corrected_conceptual_field_can_pass_static_alignment_but_not_prove_runtime(self):
        result = oracle.inspect_descriptors(conceptual(True), physical(), physical(False, version="1.1.1-proposed"))
        self.assertEqual(result["blockers"], [])
        self.assertEqual(result["status"], "static-alignment-only")
        self.assertFalse(result["consumer_mapping_qualified"])
        self.assertFalse(result["native_qualified"])

    def test_rejects_duplicate_named_core_lists_not_hidden_by_dict_overwrite(self):
        doc = physical()
        doc["core"]["lists"].append(copy.deepcopy(doc["core"]["lists"][1]))
        result = oracle.inspect_descriptors(conceptual(True), doc)
        self.assertIn("physical-core-topology", result["blockers"])

    def test_rejects_conceptual_fields_differing_only_in_case(self):
        source = conceptual(True)
        source["domain"]["Dataset"]["fields"].append("datasetkind")
        result = oracle.inspect_descriptors(source, physical())
        self.assertIn("duplicate-conceptual-field", result["blockers"])

    def test_rejects_casefold_duplicate_physical_columns(self):
        doc = physical()
        doc["core"]["lists"][0]["columns"].append({"name": "datasetkind", "type": "Text"})
        result = oracle.inspect_descriptors(conceptual(True), doc)
        self.assertIn("duplicate-Dataset-column", result["blockers"])

    def test_rejects_lossy_choice_vocabulary_and_default_change(self):
        cases = [
            ("options", ["other"]),
            ("options", list(KINDS) + ["Other"]),
            ("default", "clinical-registry"),
            ("required", False),
            ("type", "Text"),
        ]
        for name, value in cases:
            with self.subTest(name=name, value=value):
                doc = physical()
                col = doc["core"]["lists"][0]["columns"][2]
                col[name] = value
                result = oracle.inspect_descriptors(conceptual(True), doc)
                self.assertTrue(result["blockers"])

    def test_requires_two_lists_and_one_library(self):
        doc = physical()
        doc["core"]["libraries"].append({"name": "Premium_Extra", "columns": []})
        result = oracle.inspect_descriptors(conceptual(True), doc)
        self.assertIn("physical-core-topology", result["blockers"])

    def test_added_physical_field_must_not_change_existing_fields_or_asset_layout(self):
        prior = physical(False, version="1.1.1-proposed")
        current = physical()
        current["core"]["lists"][0]["columns"][0]["unique"] = False
        result = oracle.inspect_descriptors(conceptual(True), current, prior)
        self.assertIn("nonadditive-physical-field-drift", result["blockers"])

    def test_metadata_is_never_accepted_as_source_or_native_clearance(self):
        result = oracle.inspect_descriptors(conceptual(True), physical())
        self.assertFalse(result["source_imports_admitted"])
        self.assertFalse(result["native_qualified"])
        self.assertEqual(result["descriptor_versions_compared"], ["1.1.0-proposed", "1.2.0-proposed"])


SENTINELS = {
    "DatasetID": "test:dataset-1", "ResourceID": "test:resource-2",
    "AssetID": "test:asset-3", "SourceQualifiedID": "test:source-4",
    "AccessClass": "restricted", "OwnerRole": "steward",
    "LifecycleStatus": "draft", "ReviewStatus": "unreviewed",
    "ApprovalState": "pending", "Provider": "not-selected",
    "DataStage": "bronze", "MetadataRevision": "revision-7",
    "UnrecognizedField": {"retained": [1, 2, 3]},
}


class SyntheticCandidate:
    """Fictional transport only. It is not catalogue implementation code."""
    def encode(self, record: dict) -> dict:
        raw = copy.deepcopy(record)
        if "DatasetKind" in raw:
            if not isinstance(raw["DatasetKind"], str) or raw["DatasetKind"] not in KINDS:
                raise ValueError("invalid-dataset-kind")
            state = "explicit"
        else:
            state = "absent"
        return {"fixture-only-record": raw, "fixture-only-presence": state}

    def decode(self, encoded: dict) -> dict:
        return copy.deepcopy(encoded["fixture-only-record"])

    def to_old_target(self, row: dict) -> dict:
        if "DatasetKind" in row:
            raise ValueError("lossy-downgrade")
        return copy.deepcopy(row)


class MappingOracleTests(unittest.TestCase):
    def setUp(self):
        self.candidate = SyntheticCandidate()

    def qualify(self, candidate=None):
        x = self.candidate if candidate is None else candidate
        return oracle.probe_roundtrip(x.encode, x.decode, x.to_old_target, KINDS, SENTINELS)

    def test_qualifies_only_synthetic_positive_candidate(self):
        self.assertEqual(self.qualify()["scenarios"], 6 + 2 + 7 + 6)

    def test_detects_silent_category_coercion(self):
        class Bad(SyntheticCandidate):
            def encode(self, record):
                if record.get("DatasetKind") == "reference-data":
                    record = {**record, "DatasetKind": "other"}
                return super().encode(record)
        with self.assertRaisesRegex(oracle.P2EvidenceError, "roundtrip-lossy"):
            self.qualify(Bad())

    def test_detects_legacy_absence_collapsed_into_explicit_other(self):
        class Bad(SyntheticCandidate):
            def decode(self, encoded):
                result = super().decode(encoded)
                result.setdefault("DatasetKind", "other")
                return result
        with self.assertRaisesRegex(oracle.P2EvidenceError, "legacy-absence-collapsed"):
            self.qualify(Bad())

    def test_detects_identity_or_authority_mutation(self):
        for key in ("DatasetID", "AssetID", "SourceQualifiedID", "AccessClass", "ApprovalState", "Provider", "DataStage"):
            with self.subTest(key=key):
                class Bad(SyntheticCandidate):
                    def decode(self, encoded):
                        result = super().decode(encoded)
                        result[key] = "forged"
                        return result
                with self.assertRaises(oracle.P2EvidenceError):
                    self.qualify(Bad())

    def test_detects_unknown_value_coercion(self):
        class Bad(SyntheticCandidate):
            def encode(self, record):
                if "DatasetKind" in record and record["DatasetKind"] not in KINDS:
                    record = {**record, "DatasetKind": "other"}
                return super().encode(record)
        with self.assertRaisesRegex(oracle.P2EvidenceError, "invalid-kind-accepted"):
            self.qualify(Bad())

    def test_detects_silent_downgrade(self):
        class Bad(SyntheticCandidate):
            def to_old_target(self, row):
                result = copy.deepcopy(row)
                result.pop("DatasetKind", None)
                return result
        with self.assertRaisesRegex(oracle.P2EvidenceError, "lossy-downgrade-accepted"):
            self.qualify(Bad())

    def test_rejects_downgrade_that_refuses_first_kind_but_loses_later_kind(self):
        class Bad(SyntheticCandidate):
            def to_old_target(self, row):
                if row.get("DatasetKind") == "clinical-registry":
                    raise ValueError("cannot-downgrade")
                result = copy.deepcopy(row)
                result.pop("DatasetKind", None)
                return result
        with self.assertRaisesRegex(oracle.P2EvidenceError, "lossy-downgrade-accepted"):
            self.qualify(Bad())

    def test_detects_candidate_mutating_its_encoded_evidence(self):
        class Bad(SyntheticCandidate):
            def decode(self, encoded):
                result = super().decode(encoded)
                encoded["fixture-only-presence"] = "tampered"
                return result
        with self.assertRaisesRegex(oracle.P2EvidenceError, "encoded-mutated"):
            self.qualify(Bad())

    def test_detects_nondeterminism(self):
        class Bad(SyntheticCandidate):
            n = 0
            def encode(self, record):
                self.n += 1
                x = super().encode(record)
                x["non-deterministic"] = self.n
                return x
        with self.assertRaisesRegex(oracle.P2EvidenceError, "non-deterministic"):
            self.qualify(Bad())

    def test_detects_mutation_of_caller_owned_input(self):
        class Bad(SyntheticCandidate):
            def encode(self, record):
                record["injected"] = "unsafe"
                return super().encode(record)
        with self.assertRaisesRegex(oracle.P2EvidenceError, "input-mutated"):
            self.qualify(Bad())

    def test_detects_loss_of_unrecognized_metadata(self):
        class Bad(SyntheticCandidate):
            def decode(self, encoded):
                result = super().decode(encoded)
                result.pop("UnrecognizedField", None)
                return result
        with self.assertRaisesRegex(oracle.P2EvidenceError, "roundtrip-lossy"):
            self.qualify(Bad())

    def test_rejects_empty_or_duplicate_qualification_vocabulary(self):
        for options in ((), ("other", "other"), ("other",), ("other", "Other")):
            with self.subTest(options=options):
                with self.assertRaises(oracle.P2EvidenceError):
                    oracle.probe_roundtrip(self.candidate.encode, self.candidate.decode,
                                           self.candidate.to_old_target, options, SENTINELS)

    def test_no_candidate_means_no_qualification(self):
        result = oracle.inspect_descriptors(conceptual(), physical())
        self.assertFalse(result["consumer_mapping_qualified"])


class SafeJsonTests(unittest.TestCase):
    def test_duplicate_json_keys_fail_closed(self):
        with tempfile.TemporaryDirectory() as name:
            path = Path(name) / "contract.json"
            path.write_text('{"domain": {}, "domain": {}}', encoding="utf-8")
            with self.assertRaisesRegex(oracle.P2EvidenceError, "duplicate-json-key"):
                oracle.load_json(path)

    def test_nonfinite_json_fails_closed(self):
        with tempfile.TemporaryDirectory() as name:
            path = Path(name) / "contract.json"
            path.write_text('{"value": NaN}', encoding="utf-8")
            with self.assertRaisesRegex(oracle.P2EvidenceError, "non-finite-json"):
                oracle.load_json(path)


if __name__ == "__main__":
    unittest.main()
