"""Fictional, tenant-free source flow admission regression tests."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

source = Path(__file__).resolve().parents[1] / "rims_flow_admission.py"
spec = importlib.util.spec_from_file_location("rims_flow_admission", source)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


def flow(actions=None, connection=None):
    obj = {"properties": {"definition": {
        "triggers": {"start": {"type": "Request"}}, "actions": actions or {}
    }}}
    if connection:
        obj["properties"]["definition"]["actions"]["Native"] = {
            "type": "OpenApiConnection",
            "runAfter": {},
            "inputs": {"host": {
                "apiId": "/providers/Microsoft.PowerApps/apis/" + connection
            }},
        }
    return json.dumps(obj).encode("utf-8")


class FlowAdmissionTests(unittest.TestCase):
    def test_generated_report_matches_declared_schema_required_keys(self):
        contract_path = (
            Path(__file__).resolve().parents[2]
            / "conductor/tracks/rims_native_flow_quality_20261110"
            / "contracts/flow-admission.schema.json"
        )
        schema = json.loads(contract_path.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "synthetic.zip"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("Workflows/Fictional.json", flow())
            result = audit.audit_zip(path)
        self.assertEqual(
            set(schema["required"]), set(result)
        )
        self.assertEqual(
            set(schema["properties"]["flows"]["items"]["required"]),
            set(result["flows"][0]),
        )
        self.assertEqual(
            set(schema["properties"]["summary"]["required"]),
            set(result["summary"]),
        )

    def test_simple_valid_flow_has_no_errors(self):
        record = audit.audit_flow(
            flow({"Pass": {"type": "Compose", "runAfter": {}, "inputs": 1}}),
            "Fictional.json",
        )
        self.assertEqual(record["nested_actions"], 1)
        self.assertEqual(record["errors"], [])
        self.assertFalse(record["personal_path_candidate"])

    def test_inactive_http_branch_cannot_be_core(self):
        actions = {"IfTest": {
            "type": "If", "runAfter": {}, "expression": {"equals": [1, 0]},
            "actions": {"HTTP": {
                "type": "Http", "runAfter": {},
                "inputs": {"uri": "https://invalid.example"}
            }},
        }}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "fictional.zip"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("Workflows/Fictional.json", flow(actions))
            result = audit.audit_zip(path, core_flows=["Fictional"])
            self.assertIn(
                "UNQUALIFIED_CORE_DEPENDENCY", result["flows"][0]["errors"]
            )
            self.assertEqual(result["summary"]["invalid_flows"], 1)

    def test_runafter_cycles_and_dangling_links(self):
        actions = {
            "A": {"type": "Compose", "runAfter": {"B": ["Succeeded"]}},
            "B": {"type": "Compose", "runAfter": {"A": ["Succeeded"]}},
        }
        self.assertIn(
            "RUNAFTER_CYCLE", audit.audit_flow(flow(actions), "fake.json")["errors"]
        )
        actions["A"]["runAfter"] = {"absent": ["Succeeded"]}
        self.assertIn(
            "DANGLING_RUNAFTER", audit.audit_flow(flow(actions), "fake.json")["errors"]
        )

    def test_unused_declared_dataverse_is_still_premium(self):
        original = json.loads(flow())
        original["properties"]["connectionReferences"] = {
            "shared_commondataserviceforapps": {
                "api": {"name": "shared_commondataserviceforapps"}
            }
        }
        with tempfile.TemporaryDirectory() as folder:
            archive_path = Path(folder) / "sample.zip"
            with zipfile.ZipFile(archive_path, "w") as archive:
                archive.writestr("Workflows/Fictional.json", json.dumps(original))
            result = audit.audit_zip(archive_path, core_flows=["Fictional"])
            self.assertIn(
                "UNQUALIFIED_CORE_DEPENDENCY", result["flows"][0]["errors"]
            )
            self.assertIn(
                "CONNECTOR_shared_commondataserviceforapps",
                result["flows"][0]["premium_candidates"]
            )

    def test_unknown_connector_not_silently_approved(self):
        result = audit.audit_flow(
            flow(connection="shared_unqualified"), "fictional.json"
        )
        self.assertEqual(result["unqualified_connectors"], ["shared_unqualified"])

    def test_included_source_status_is_not_human_approval(self):
        actions = {"Insert": {
            "type": "OpenApiConnection", "runAfter": {},
            "inputs": {"parameters": {"item/field_17": "Included"}},
        }}
        result = audit.audit_flow(flow(actions), "f.json")
        self.assertEqual(result["source_included_writes"], 1)
        self.assertFalse(result["native_verified"])

    def test_personal_paths_are_redacted(self):
        actions = {"Save": {
            "type": "Compose", "runAfter": {},
            "inputs": "https://example-my.sharepoint.com/personal/fictional-user/private"
        }}
        result = audit.audit_flow(flow(actions), "f.json")
        self.assertTrue(result["personal_path_candidate"])
        self.assertNotIn("fictional-user", json.dumps(result))

    def test_excessive_flow_archive_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "oversize.zip"
            with zipfile.ZipFile(path, "w") as archive:
                for index in range(257):
                    archive.writestr(
                        f"Workflows/Synthetic{index}.json", flow()
                    )
            with self.assertRaises(audit.AdmissionError):
                audit.audit_zip(path)

    def test_duplicate_source_keys_refused(self):
        raw = b'{"properties":{"definition":{"triggers":{},"actions":{},"actions":{}}}}'
        with self.assertRaises(audit.AdmissionError):
            audit.audit_flow(raw, "bad.json")

    def test_nested_if_else_actions_count_once(self):
        actions = {"Condition": {
            "type": "If", "runAfter": {},
            "actions": {"Yes": {"type": "Compose", "runAfter": {}}},
            "else": {"actions": {"No": {"type": "Compose", "runAfter": {}}}},
        }}
        self.assertEqual(
            audit.audit_flow(flow(actions), "fake.json")["nested_actions"], 3
        )

    def test_invalid_action_object_and_status_refused(self):
        actions = {
            "broken": None,
            "valid": {"type": "Compose", "runAfter": {"broken": ["Unknown"]}},
        }
        report = audit.audit_flow(flow(actions), "fake.json")
        self.assertIn("INVALID_ACTION_OBJECT", report["errors"])
        self.assertIn("INVALID_RUNAFTER_STATUS", report["errors"])


    def test_flow_inventory_projection_preserves_source_failures_and_counts(self):
        import hashlib
        import csv
        import io
        from copy import deepcopy
        snapshot_path = source.with_name("rims_file_snapshot.py")
        snapshot_spec = importlib.util.spec_from_file_location("flow_inventory_snapshot", snapshot_path)
        snapshot = importlib.util.module_from_spec(snapshot_spec)
        snapshot_spec.loader.exec_module(snapshot)
        with tempfile.TemporaryDirectory() as folder:
            archive_path = Path(folder) / "synthetic.zip"
            with zipfile.ZipFile(archive_path, "w") as archive:
                archive.writestr("Workflows/Alpha.json", flow({
                    "First": {"type": "Compose", "runAfter": {}, "inputs": "fictional-source-only"}
                }))
                archive.writestr("Workflows/Beta.json", flow(connection="shared_commondataserviceforapps"))
            report = audit.audit_zip(archive_path, core_flows=["Beta"])
            digest = hashlib.sha256(archive_path.read_bytes()).hexdigest()
        before = deepcopy(report)
        args = {"expected_archive_sha256": digest, "run_id": "fixture-run",
                "captured_utc": "2030-01-01T00:00:00Z", "source_revision": "r1", "complete": True}
        staged = snapshot.build_flow_inventory_snapshot(report, **args)
        self.assertEqual(report, before)
        rows = staged["rows"]["rows"]
        self.assertEqual([row["name"] for row in rows], ["Alpha", "Beta"])
        self.assertIn("UNQUALIFIED_CORE_DEPENDENCY", rows[1]["errors"])
        self.assertTrue(all(row["source_only"] and not row["native_verified"] for row in rows))
        files = snapshot.render_csv_projection(staged)
        cells = list(csv.DictReader(io.StringIO(files["rows.csv"].decode("utf-8"))))
        self.assertEqual(len(cells), 2)
        self.assertEqual(json.loads(cells[1]["errors"]), rows[1]["errors"])
        self.assertNotIn(b"fictional-source-only", files["rows.json"])
        self.assertFalse(json.loads(files["projection.json"])["native_write_authorised"])
        self.assertEqual(files, snapshot.render_csv_projection(staged))
        for mutate in ("partial", "wrong-digest", "duplicate", "raw-input", "native", "bad-summary"):
            with self.subTest(mutate=mutate):
                bad, selected = deepcopy(report), dict(args)
                if mutate == "partial":
                    selected["complete"] = False
                elif mutate == "wrong-digest":
                    selected["expected_archive_sha256"] = "0" * 64
                elif mutate == "duplicate":
                    bad["flows"][1]["name"] = bad["flows"][0]["name"]
                elif mutate == "raw-input":
                    bad["flows"][0]["inputs"] = "fictional unprojected payload"
                elif mutate == "native":
                    bad["flows"][0]["native_verified"] = True
                else:
                    bad["summary"]["flow_count"] = 1
                with self.assertRaises(ValueError):
                    snapshot.build_flow_inventory_snapshot(bad, **selected)

    def test_review_status_exclusion_preserves_human_decisions(self):
        records = [
            {"record_id": "rec-src-1", "ReviewStatus": "Included", "status_origin": "source_writer"},
            {"record_id": "rec-hum-1", "ReviewStatus": "Included", "status_origin": "human_reviewer"},
            {"record_id": "rec-pend-1", "ReviewStatus": "NeedsReview", "status_origin": "source_writer"},
        ]
        result = audit.evaluate_review_status_exclusion(
            records, verify_human_review=lambda r: r["record_id"] == "rec-hum-1"
        )
        self.assertEqual(result["approved_reporting"], ["rec-hum-1"])
        self.assertEqual(result["excluded_unreviewed_source_included"], ["rec-src-1"])
        self.assertEqual(result["other_non_included"], ["rec-pend-1"])
        self.assertFalse(result["historical_human_decisions_rewritten"])

    def test_propose_flow_boundaries_flags_oversized_and_rejects_premium_core(self):
        report = {
            "core_scope": ["CoreWithPremium"],
            "flows": [
                {"name": "BigFlow", "nested_actions": 150, "premium_candidates": [], "unqualified_connectors": []},
                {"name": "SmallFlow", "nested_actions": 20, "premium_candidates": [], "unqualified_connectors": []},
                {"name": "CoreWithPremium", "nested_actions": 5, "premium_candidates": ["CONNECTOR_shared_commondataserviceforapps"], "unqualified_connectors": []},
            ],
        }
        result = audit.propose_flow_boundaries(report, action_threshold=120)
        self.assertEqual([p["flow_name"] for p in result["refactor_proposals"]], ["BigFlow"])
        self.assertEqual(result["rejected_core_flows"], ["CoreWithPremium"])
        self.assertFalse(result["core_compliant"])
        self.assertTrue(result["source_only"])


if __name__ == "__main__":
    unittest.main()
