# SPDX-License-Identifier: Apache-2.0
"""Fictional checks for the version-bound, read-only workbook bootstrap."""

import json
import unittest
from hashlib import sha256

from selection_sheet.backfill import read_table, review_rows
from selection_sheet.fixture import workbook
from selection_sheet.readonly_bootstrap import build_plan


class ReadonlyBootstrapPlanTests(unittest.TestCase):
    def setUp(self):
        rows = [
            {"First Name": "Fictional A", "Last Name": "Example", "UNIT": "Unit A", "Selection Sheet Received": "Complete"},
            {"First Name": "Fictional B", "Last Name": "Example", "UNIT": "Unit B", "Selection Sheet Received": "Outstanding"},
            {"First Name": "Fictional C", "Last Name": "Example", "UNIT": "Unit C", "Selection Sheet Received": ""},
            {"First Name": "Fictional D", "Last Name": "Example", "UNIT": "Unit D", "Selection Sheet Received": "Complete"},
            {"First Name": "", "Last Name": "", "UNIT": "Unit D", "Selection Sheet Received": ""},
        ]
        headings = ("First Name", "Last Name", "UNIT", "Selection Sheet Received")
        self.source = read_table(workbook(rows, headings=headings, heading_row=3, first_column=2))
        self.review = list(review_rows(self.source))
        for row in self.review:
            row["disposition"] = "hold" if row["worksheetRow"] == "7" else "confirm"
        self.mapping = {
            "sourceSha256": self.source.sha256,
            "table": "Table5",
            "refPrefix": "DEMO-2027-",
            "assignments": [
                {"worksheetRow": n, "applicationRef": f"DEMO-2027-{n:03d}"}
                for n in (4, 5, 6)
            ],
        }
        self.mapping_bytes = json.dumps(self.mapping, sort_keys=True).encode()
        self.approval = {
            "approved": True,
            "sourceSha256": self.source.sha256,
            "mappingSha256": sha256(self.mapping_bytes).hexdigest(),
            "candidateRows": 3,
            "heldRows": 1,
        }
        self.source_metadata = {
            "uniqueId": "11111111-1111-4111-8111-111111111111",
            "etag": '"{11111111-1111-4111-8111-111111111111},8"',
            "sha256": self.source.sha256,
            "version": "1.0",
        }
        self.binding = {
            "sourceSite": "https://example.sharepoint.com/sites/source",
            "listSite": "https://example.sharepoint.com/sites/target",
            "listId": "22222222-2222-4222-8222-222222222222",
            "scope": "Fictional2027",
        }

    def plan(self):
        return build_plan(
            self.source, self.review, self.mapping, self.mapping_bytes,
            self.approval, self.source_metadata, self.binding,
        )

    def test_only_approved_rows_are_prepared_without_names(self):
        plan = self.plan()
        self.assertEqual(plan["heldRows"], 1)
        self.assertEqual([r["SourceStatus"] for r in plan["records"]], ["Received", "Outstanding", "Needs review"])
        self.assertEqual([r["Unit"] for r in plan["records"]], ["Unit A", "Unit B", "Unit C"])
        self.assertTrue(all(r["FlowScope"] == "Fictional2027" for r in plan["records"]))
        self.assertTrue(all("FollowUpStatus" not in r and "ReceivedDate" not in r for r in plan["records"]))
        self.assertNotIn("Fictional A", json.dumps(plan))

    def test_source_or_approval_drift_stops_preparation(self):
        for key, value in (("sourceSha256", "0" * 64), ("mappingSha256", "0" * 64), ("approved", False)):
            original = self.approval[key]
            self.approval[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.plan()
            self.approval[key] = original
        self.source_metadata["etag"] = "*"
        with self.assertRaises(ValueError):
            self.plan()

    def test_mapping_must_match_the_reviewed_rows(self):
        self.review[0]["disposition"] = "hold"
        with self.assertRaises(ValueError):
            self.plan()


if __name__ == "__main__":
    unittest.main()
