"""Tests for the JMO selection-sheet -> Dataverse -> Power BI metrics bridge."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from selection_sheet.dataverse_bridge import (
    METRICS_HEADERS,
    build_powerbi_metrics_csv,
    project_to_dataverse_cases,
    write_snapshot_bundle,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
DV_SCHEMA = REPO_ROOT / "modules/careops-workforce-recruitment/reference/dataverse-projection-schema.json"
PQ_FILE = REPO_ROOT / "modules/careops-workforce-recruitment/reporting/recruitment-metrics.pq"


class DataversePowerBIBridgeTests(unittest.TestCase):
    def test_projection_matches_workforce_recruitment_dataverse_schema(self):
        schema = json.loads(DV_SCHEMA.read_text(encoding="utf-8"))
        allowed_fields = set(schema["tables"]["jmow_case"]["fields"])
        rows = [
            {"ApplicationRef": f"DEMO-{i:03d}", "FollowUpStatus": "Received" if i % 2 == 0 else "Outstanding"}
            for i in range(1, 258)
        ]
        result = project_to_dataverse_cases(
            rows, facility="Fictional Hospital", service="Medicine", term="2027-T1", mode="Preview"
        )
        self.assertEqual(result["projectedCount"], 257)
        self.assertEqual(result["heldCount"], 0)
        self.assertFalse(result["writesAuthorised"])
        for record in result["records"]:
            self.assertTrue(set(record).issubset(allowed_fields))

    def test_duplicate_or_invalid_state_rejected_before_writes(self):
        with self.assertRaisesRegex(ValueError, "Duplicate ApplicationRef"):
            project_to_dataverse_cases(
                [
                    {"ApplicationRef": "DEMO-001", "FollowUpStatus": "Outstanding"},
                    {"ApplicationRef": "DEMO-001", "FollowUpStatus": "Received"},
                ],
                facility="Fictional Hospital",
                service="Medicine",
                term="2027-T1",
                mode="Apply",
            )
        with self.assertRaisesRegex(ValueError, "Unsupported state"):
            project_to_dataverse_cases(
                [{"ApplicationRef": "DEMO-002", "FollowUpStatus": "UnknownState"}],
                facility="Fictional Hospital",
                service="Medicine",
                term="2027-T1",
                mode="Apply",
            )

    def test_missing_ref_holds_and_blocks_apply_writes(self):
        result = project_to_dataverse_cases(
            [
                {"ApplicationRef": "DEMO-001", "FollowUpStatus": "Received"},
                {"ApplicationRef": "", "FollowUpStatus": "Needs review"},
            ],
            facility="Fictional Hospital",
            service="Medicine",
            term="2027-T1",
            mode="Apply",
        )
        self.assertEqual(result["projectedCount"], 1)
        self.assertEqual(result["heldCount"], 1)
        self.assertFalse(result["writesAuthorised"])

    def test_powerbi_csv_matches_recruitment_metrics_pq_contract(self):
        pq_text = PQ_FILE.read_text(encoding="utf-8")
        for header in METRICS_HEADERS:
            self.assertIn(f'"{header}"', pq_text)
        projection = project_to_dataverse_cases(
            [
                {"ApplicationRef": "DEMO-001", "FollowUpStatus": "Received"},
                {"ApplicationRef": "DEMO-002", "FollowUpStatus": "Outstanding"},
            ],
            facility="Fictional Hospital",
            service="Medicine",
            term="2027-T1",
            mode="Apply",
        )
        csv_text = build_powerbi_metrics_csv(
            projection,
            facility="Fictional Hospital",
            service="Medicine",
            clinical_year=2027,
            term_ref="2027-T1",
            as_of_date="2026-12-10",
            source_version="0.13.0.2",
        )
        lines = csv_text.strip().splitlines()
        self.assertEqual(lines[0], ",".join(METRICS_HEADERS))
        self.assertEqual(len(lines), 5)  # header + TotalCases + HeldRows + 2 states
        for line in lines[1:]:
            cols = line.split(",")
            self.assertEqual(len(cols), 14)
            self.assertEqual(cols[4], "Measured")
            self.assertNotEqual(cols[3], "")

    def test_snapshot_bundle_writes_sha256_manifest(self):
        projection = project_to_dataverse_cases(
            [{"ApplicationRef": "DEMO-001", "FollowUpStatus": "Received"}],
            facility="Fictional Hospital",
            service="Medicine",
            term="2027-T1",
            mode="Preview",
        )
        csv_text = build_powerbi_metrics_csv(
            projection,
            facility="Fictional Hospital",
            service="Medicine",
            clinical_year=2027,
            term_ref="2027-T1",
            as_of_date="2026-12-10",
            source_version="0.13.0.2",
        )
        with tempfile.TemporaryDirectory() as tmp:
            manifest_path = write_snapshot_bundle(projection, csv_text, Path(tmp))
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["projectedCount"], 1)
            self.assertEqual(set(manifest["files"]), {"jmow_cases.json", "recruitment-metrics.csv"})
            self.assertEqual(len(manifest["files"]["jmow_cases.json"]), 64)


if __name__ == "__main__":
    unittest.main()
