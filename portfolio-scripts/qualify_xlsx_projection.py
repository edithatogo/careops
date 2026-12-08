# SPDX-License-Identifier: Apache-2.0
"""Exact-lock workbook qualification, invoked separately from dependency-free tests."""
import csv
import hashlib
from importlib.util import module_from_spec, spec_from_file_location
import io
import json
from pathlib import Path
import unittest

import rims_file_snapshot as snapshot

ROOT = Path(__file__).resolve().parents[1]
spec = spec_from_file_location("qualified_workbook_security",
    ROOT / "modules/careops-rims/scripts/workbook_security.py")
assert spec is not None and spec.loader is not None
guard = module_from_spec(spec)
spec.loader.exec_module(guard)
workbook_module = guard.require_safe_openpyxl()


def staged(rows):
    fields = [
        {"name": "id", "type": "string"},
        {"name": "value", "type": "string", "nullable": True},
        {"name": "count", "type": "integer"},
        {"name": "nested", "type": "object", "nullable": True},
    ]
    return snapshot.build("fixture", "run", rows, fields,
                          captured_utc="2030-01-01T00:00:00Z",
                          source_revision="r1", complete=True)


class WorkbookProjectionTests(unittest.TestCase):
    def test_workbook_matches_csv_and_retains_canonical_json(self):
        rows = [
            {"id": "fictional-a", "count": 9007199254740993,
             "nested": {"value": 1}},
            {"id": "fictional-b", "count": -3, "value": None},
            {"id": "fictional-c", "count": 0, "value": ""},
            {"id": "fictional-d", "count": 1, "value": "=1+1"},
            {"id": "fictional-e", "count": 2, "value": "Māori, text"},
            {"id": "fictional-f", "count": 3, "value": "#N/A"},
        ]
        data = staged(rows)
        files = snapshot.render_xlsx_projection(data, workbook_module=workbook_module)
        original = snapshot.render_csv_projection(data)
        for name in ("rows.json", "schema.json", "rows.csv"):
            self.assertEqual(files[name], original[name])
        expected = list(csv.reader(io.StringIO(files["rows.csv"].decode("utf-8"))))
        book = workbook_module.load_workbook(io.BytesIO(files["rows.xlsx"]),
                                            read_only=True, data_only=False,
                                            keep_links=False)
        try:
            self.assertEqual(book.sheetnames, ["Rows"])
            cells = list(book["Rows"].iter_rows())
            self.assertEqual(len(cells), len(expected))
            self.assertEqual([[cell.value if cell.value is not None else ""
                               for cell in row] for row in cells], expected)
            self.assertTrue(all(cell.value is None or cell.data_type == "s"
                                for row in cells for cell in row))
        finally:
            book.close()
        receipt = json.loads(files["projection.json"])
        self.assertTrue(receipt["xlsx_logical_readback"])
        self.assertEqual(receipt["xlsx_cell_encoding"], "literal-text")
        self.assertFalse(receipt["native_write_authorised"])
        self.assertEqual(receipt["files"]["rows.xlsx"],
                         hashlib.sha256(files["rows.xlsx"]).hexdigest())

    def test_empty_snapshot_and_unsupported_cell_values(self):
        files = snapshot.render_xlsx_projection(staged([]), workbook_module=workbook_module)
        self.assertEqual(json.loads(files["projection.json"])["count"], 0)
        for value in ("x" * 32768, "\x01", "😀" * 16384):
            with self.subTest(length=len(value)), self.assertRaises(ValueError):
                snapshot.render_xlsx_projection(
                    staged([{"id": "fictional", "count": 0, "value": value}]),
                    workbook_module=workbook_module)

    def test_unqualified_workbook_provider_refused(self):
        with self.assertRaises(ValueError):
            snapshot.render_xlsx_projection(staged([]), workbook_module=object())


    def test_flow_inventory_workbook_matches_csv(self):
        # Reuse the existing source audit rather than parse flow definitions again.
        from rims_flow_admission import audit_zip
        import tempfile
        import zipfile
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.zip"
            definition = {"properties": {"definition": {
                "triggers": {"start": {"type": "Request"}},
                "actions": {"Step": {"type": "Compose", "runAfter": {}, "inputs": 1}}
            }}}
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("Workflows/Example.json", json.dumps(definition))
            report = audit_zip(path)
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
        staged = snapshot.build_flow_inventory_snapshot(
            report, expected_archive_sha256=digest, run_id="fixture",
            captured_utc="2030-01-01T00:00:00Z", source_revision="r1", complete=True)
        files = snapshot.render_xlsx_projection(staged, workbook_module=workbook_module)
        receipt = json.loads(files["projection.json"])
        self.assertEqual(receipt["count"], 1)
        self.assertTrue(receipt["xlsx_logical_readback"])
        self.assertFalse(receipt["native_write_authorised"])


    def test_sharepoint_schema_workbook_preserves_inventory_rows(self):
        from standard_bootstrap import compile_plan
        inventory = compile_plan(["careops-catalogue"])["inventory"]
        digest = hashlib.sha256(json.dumps(inventory, ensure_ascii=False,
            sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        staged = snapshot.build_sharepoint_schema_snapshot(
            inventory, expected_inventory_sha256=digest, run_id="fixture",
            captured_utc="2030-01-01T00:00:00Z", source_revision="r1", complete=True)
        files = snapshot.render_xlsx_projection(staged, workbook_module=workbook_module)
        receipt = json.loads(files["projection.json"])
        self.assertEqual(receipt["count"], len(staged["rows"]["rows"]))
        self.assertTrue(receipt["xlsx_logical_readback"])
        self.assertFalse(receipt["native_write_authorised"])


if __name__ == "__main__":
    unittest.main()
