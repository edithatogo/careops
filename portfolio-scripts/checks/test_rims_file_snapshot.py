"""Fictional standard-library typed snapshot and readback tests."""
import importlib.util
import hashlib
import json
from pathlib import Path
import unittest

script = Path(__file__).resolve().parents[1] / "rims_file_snapshot.py"
spec = importlib.util.spec_from_file_location("rims_file_snapshot", script)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.fields = [
            {"name": "id", "type": "string"},
            {"name": "count", "type": "integer"},
            {"name": "observed_utc", "type": "string", "format": "date-time"},
            {"name": "contributors", "type": "array", "nullable": True}]
        self.rows = [{"id": "fictional", "count": 0,
                      "observed_utc": "2026-11-10T00:00:00Z",
                      "contributors": [{"id": "author-fictional"}]}]
        self.snapshot = mod.build("fictional-source", "synthetic-run", self.rows, self.fields,
                                  captured_utc="2026-11-10T00:00:00Z",
                                  source_revision="v1", complete=True)

    def test_typed_nested_roundtrip(self):
        s = self.snapshot
        self.assertEqual(s["rows"]["rows"], self.rows)
        self.assertEqual(s["json_schema"]["items"]["properties"]["observed_utc"]["format"], "date-time")
        result = mod.verify_readback(s, persisted_rows=s["rows"], persisted_schema=s["json_schema"])
        self.assertTrue(result["readback_valid"])
        self.assertFalse(result["native_commit_authorised"])

    def test_schema_declares_required_and_logical_decimal(self):
        fields = self.fields + [{
            "name": "amount", "type": "string", "logical_type": "decimal"
        }]
        rows = [{**self.rows[0], "amount": "1200.50"}]
        result = mod.build(
            "source", "run", rows, fields,
            captured_utc="2026-11-10T00:00:00Z",
            source_revision="v1", complete=True,
        )
        item = result["json_schema"]["items"]
        self.assertIn("amount", item["required"])
        self.assertEqual(
            item["properties"]["amount"]["x-rims-logical-type"], "decimal"
        )

    def test_invalid_exact_decimal_and_timestamp_are_refused(self):
        fields = self.fields + [{
            "name": "amount", "type": "string", "logical_type": "decimal"
        }]
        for amount in ("1e6", "01.5", "NaN", "+1"):
            with self.subTest(amount=amount), self.assertRaises(ValueError):
                mod.build(
                    "source", "run",
                    [{**self.rows[0], "amount": amount}], fields,
                    captured_utc="2026-11-10T00:00:00Z",
                    source_revision="v1", complete=True,
                )
        with self.assertRaises(ValueError):
            mod.build(
                "source", "run",
                [{**self.rows[0], "observed_utc": "2026-11-10T00:00:00"}],
                self.fields, captured_utc="2026-11-10T00:00:00Z",
                source_revision="v1", complete=True,
            )

    def test_naive_capture_timestamp_refused(self):
        with self.assertRaises(ValueError):
            mod.build(
                "source", "run", self.rows, self.fields,
                captured_utc="2026-11-10T00:00:00",
                source_revision="v1", complete=True,
            )

    def test_native_byte_readback_verification(self):
        byte_files = mod.render_bytes(self.snapshot)
        receipt = mod.verify_byte_readback(
            self.snapshot,
            persisted_rows_bytes=byte_files["rows.json"],
            persisted_schema_bytes=byte_files["schema.json"],
        )
        self.assertTrue(receipt["readback_valid"])
        self.assertFalse(receipt["native_commit_authorised"])
        with self.assertRaises(ValueError):
            mod.verify_byte_readback(
                self.snapshot,
                persisted_rows_bytes=byte_files["rows.json"] + b" ",
                persisted_schema_bytes=byte_files["schema.json"],
            )

    def test_incomplete_refused(self):
        with self.assertRaises(ValueError):
            mod.build("source", "run", self.rows, self.fields, captured_utc="now",
                      source_revision="v1", complete=False)

    def test_type_mismatch_refused(self):
        bad = [{**self.rows[0], "count": "0"}]
        with self.assertRaises(ValueError):
            mod.build("source", "run", bad, self.fields, captured_utc="2026-11-10T00:00:00Z",
                      source_revision="v1", complete=True)

    def test_undeclared_fields_refused(self):
        bad = [{**self.rows[0], "unmapped": "source field"}]
        with self.assertRaises(ValueError):
            mod.build("source", "run", bad, self.fields, captured_utc="2026-11-10T00:00:00Z",
                      source_revision="v1", complete=True)

    def test_tampered_readback_refused(self):
        changed = {**self.snapshot["rows"], "rows": [{**self.rows[0], "count": 12}]}
        with self.assertRaises(ValueError):
            mod.verify_readback(self.snapshot, persisted_rows=changed,
                                persisted_schema=self.snapshot["json_schema"])


    def test_csv_projection_uses_typed_snapshot_and_preserves_missing_null_and_empty(self):
        import csv
        import io
        fields = [
            {"name": "record", "type": "string"},
            {"name": "value", "type": "string", "nullable": True},
            {"name": "count", "type": "integer"},
            {"name": "detail", "type": "object", "nullable": True},
        ]
        rows = [
            {"record": "fictional-a", "count": -2, "detail": {"z": 1, "a": True}},
            {"record": "fictional-b", "value": None, "count": 0},
            {"record": "fictional-c", "value": "", "count": 3},
            {"record": "fictional-d", "value": "  =1+1", "count": 4},
            {"record": "fictional-e", "value": "Māori, example", "count": 5},
        ]
        snapshot = mod.build("fixture", "run", rows, fields,
                             captured_utc="2030-01-01T00:00:00Z",
                             source_revision="r1", complete=True)
        files = mod.render_csv_projection(snapshot)
        self.assertEqual(files["rows.json"], mod.render_bytes(snapshot)["rows.json"])
        self.assertEqual(files["schema.json"], mod.render_bytes(snapshot)["schema.json"])
        cells = list(csv.DictReader(io.StringIO(files["rows.csv"].decode("utf-8"))))
        self.assertEqual(len(cells), len(rows))
        self.assertEqual(cells[0]["count"], "-2")
        self.assertEqual(cells[0]["detail"], '{"a":true,"z":1}')
        self.assertEqual(json.loads(cells[0]["__careops_missing"]), ["value"])
        self.assertEqual(json.loads(cells[1]["__careops_null"]), ["value"])
        self.assertEqual(json.loads(cells[2]["__careops_missing"]), ["detail"])
        self.assertEqual(json.loads(cells[2]["__careops_null"]), [])
        self.assertEqual(cells[2]["value"], "")
        self.assertEqual(cells[3]["value"], "'  =1+1")
        self.assertEqual(json.loads(cells[3]["__careops_escaped"]), ["value"])
        self.assertEqual(cells[4]["value"], "Māori, example")
        manifest = json.loads(files["projection.json"])
        self.assertFalse(manifest["native_write_authorised"])
        self.assertEqual(manifest["count"], len(rows))
        for name in ("rows.json", "schema.json", "rows.csv"):
            self.assertEqual(manifest["files"][name], hashlib.sha256(files[name]).hexdigest())
        self.assertEqual(files, mod.render_csv_projection(snapshot))

    def test_csv_projection_refuses_tampering_and_reserved_field_names(self):
        changed = {**self.snapshot, "rows": {**self.snapshot["rows"], "rows": []}}
        with self.assertRaises(ValueError):
            mod.render_csv_projection(changed)
        bad = mod.build("fixture", "run", [], [{"name": "__careops_null", "type": "string"}],
                        captured_utc="2030-01-01T00:00:00Z",
                        source_revision="r1", complete=True)
        with self.assertRaises(ValueError):
            mod.render_csv_projection(bad)

    def test_csv_projection_escapes_formula_like_text_and_headers(self):
        import csv
        import io
        fields = [{"name": "=field", "type": "string"}]
        values = ["=1+1", "+1", "-1", "@x", "\tplain", "  =1", "＝1+1", "'original"]
        snapshot = mod.build("fixture", "run", [{"=field": v} for v in values], fields,
                             captured_utc="2030-01-01T00:00:00Z",
                             source_revision="r1", complete=True)
        table = list(csv.reader(io.StringIO(mod.render_csv_projection(snapshot)["rows.csv"].decode("utf-8"))))
        self.assertEqual(table[0][0], "'=field")
        self.assertEqual([row[0] for row in table[1:]], ["'" + v for v in values])
        self.assertEqual(json.loads(mod.render_csv_projection(snapshot)["projection.json"])["escapedHeaders"], ["=field"])


    def test_sharepoint_desired_inventory_projection_retains_resource_and_field_scope(self):
        import csv
        import io
        bootstrap_path = script.with_name("standard_bootstrap.py")
        bootstrap_spec = importlib.util.spec_from_file_location("snapshot_bootstrap", bootstrap_path)
        bootstrap = importlib.util.module_from_spec(bootstrap_spec)
        bootstrap_spec.loader.exec_module(bootstrap)
        inventory = bootstrap.compile_plan(["careops-catalogue"])["inventory"]
        digest = hashlib.sha256(json.dumps(inventory, sort_keys=True, ensure_ascii=False,
                                           separators=(",", ":")).encode()).hexdigest()
        snapshot = mod.build_sharepoint_schema_snapshot(
            inventory, expected_inventory_sha256=digest, run_id="fixture",
            captured_utc="2030-01-01T00:00:00Z", source_revision="r1", complete=True)
        rows = snapshot["rows"]["rows"]
        resources = [row for row in rows if row["record_type"] == "resource"]
        self.assertEqual({row["name"] for row in resources},
                         {resource["name"] for resource in inventory["resources"]})
        self.assertEqual({row["template_type"] for row in resources}, {100, 101})
        fields = [row for row in rows if row["record_type"] == "resource-field"]
        self.assertEqual(len(fields), sum(len(resource["fields"]) for resource in inventory["resources"]))
        self.assertEqual(len([row for row in rows if row["record_type"] == "site-column"]),
                         len(inventory["siteColumns"]))
        self.assertEqual(len([row for row in rows if row["record_type"] == "content-type"]),
                         len(inventory["contentTypes"]))
        self.assertEqual(len({row["record_key"] for row in rows}), len(rows))
        self.assertTrue(all(row["source_only"] and not row["native_verified"] for row in rows))
        files = mod.render_csv_projection(snapshot)
        self.assertEqual(len(list(csv.DictReader(io.StringIO(files["rows.csv"].decode())))), len(rows))
        self.assertFalse(json.loads(files["projection.json"])["native_write_authorised"])
        self.assertEqual(files, mod.render_csv_projection(snapshot))

    def test_sharepoint_schema_projection_refuses_drift_and_unknown_metadata(self):
        from copy import deepcopy
        inventory = {"schemaVersion": 1, "siteColumns": [], "contentTypes": [],
                     "resources": [{"module": "fictional", "name": "Example", "templateType": 100,
                                    "fields": [{"name": "Field", "type": "Text",
                                                "id": "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee",
                                                "required": False, "unique": False, "indexed": False}]}]}
        def stage(value, *, complete=True, wrong_digest=False):
            digest = hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                                separators=(",", ":")).encode()).hexdigest()
            return mod.build_sharepoint_schema_snapshot(
                value, expected_inventory_sha256="0" * 64 if wrong_digest else digest,
                run_id="fixture", captured_utc="2030-01-01T00:00:00Z",
                source_revision="r1", complete=complete)
        self.assertEqual(len(stage(inventory)["rows"]["rows"]), 2)
        for mode in ("partial", "stale", "duplicate", "unknown", "wrong-type", "raw-record"):
            bad = deepcopy(inventory)
            if mode == "duplicate":
                bad["resources"].append(deepcopy(bad["resources"][0]))
            elif mode == "unknown":
                bad["resources"][0]["fields"][0]["nativeBinding"] = "fictional"
            elif mode == "wrong-type":
                bad["resources"][0]["fields"][0]["required"] = "false"
            elif mode == "raw-record":
                bad["records"] = []
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                stage(bad, complete=mode != "partial", wrong_digest=mode == "stale")


if __name__ == "__main__":
    unittest.main()
