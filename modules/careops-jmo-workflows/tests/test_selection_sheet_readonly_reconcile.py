# SPDX-License-Identifier: Apache-2.0
"""Fictional, read-only cross-edition reconciliation checks."""

import json
import unittest
from hashlib import sha256

from selection_sheet.backfill import read_table
from selection_sheet.fixture import workbook
from selection_sheet.readonly_reconcile import compare_editions


class ReadonlyReconciliationTests(unittest.TestCase):
    def setUp(self):
        self.headings = ("First Name", "Last Name", "UNIT", "Other", "Selection Sheet Received")
        self.rows = [
            {"First Name": "Alpha", "Last Name": "Example", "UNIT": "Unit A", "Other": "A", "Selection Sheet Received": "Outstanding"},
            {"First Name": "Beta", "Last Name": "Example", "UNIT": "Unit B", "Other": "B", "Selection Sheet Received": "Complete"},
            {"First Name": "Held", "Last Name": "Example", "UNIT": "Unit C", "Other": "C", "Selection Sheet Received": ""},
        ]
        self.base = self.table(self.rows)
        self.mapping = {"sourceSha256": self.base.sha256, "table": "Table5", "refPrefix": "DEMO-",
                        "assignments": [{"worksheetRow": 4, "applicationRef": "DEMO-A"},
                                        {"worksheetRow": 5, "applicationRef": "DEMO-B"}]}
        self.mapping_bytes = json.dumps(self.mapping, sort_keys=True).encode()
        self.plan = {"source": {"sha256": self.base.sha256}, "mappingSha256": sha256(self.mapping_bytes).hexdigest(),
                     "records": [{"ApplicationRef": "DEMO-A"}, {"ApplicationRef": "DEMO-B"}]}

    def table(self, rows, headings=None):
        return read_table(workbook(rows, headings=headings or self.headings, heading_row=3, first_column=2))

    def compare(self, current):
        return compare_editions(self.base, current, self.mapping, self.mapping_bytes, self.plan)

    def test_reorder_and_marker_change_are_detected_without_new_application(self):
        changed = [dict(self.rows[1]), dict(self.rows[0], **{"Selection Sheet Received": "Complete"}),
                   dict(self.rows[2]), {"First Name": "New", "Last Name": "Example", "UNIT": "D", "Other": "D"}]
        result = self.compare(self.table(changed))
        by_ref = {r["applicationRef"]: r for r in result["applications"]}
        self.assertEqual(by_ref["DEMO-A"]["disposition"], "marker changed - review")
        self.assertEqual(by_ref["DEMO-A"]["currentWorksheetRow"], 5)
        self.assertEqual(by_ref["DEMO-B"]["disposition"], "unchanged")
        self.assertEqual(len(by_ref), 2)
        self.assertNotIn("Alpha", json.dumps(result))

    def test_changed_or_duplicate_identity_is_held(self):
        changed = [dict(self.rows[0], Other="Changed"), dict(self.rows[1]), dict(self.rows[1]), dict(self.rows[2])]
        result = self.compare(self.table(changed))
        self.assertEqual([r["disposition"] for r in result["applications"]], ["not uniquely matched - review"] * 2)
        self.assertTrue(all(r["currentWorksheetRow"] is None for r in result["applications"]))

    def test_rejects_wrong_approval_or_schema(self):
        self.plan["mappingSha256"] = "0" * 64
        with self.assertRaises(ValueError):
            self.compare(self.base)
        self.plan["mappingSha256"] = sha256(self.mapping_bytes).hexdigest()
        with self.assertRaises(ValueError):
            self.compare(self.table(self.rows, headings=("First Name", "Last Name", "UNIT", "Selection Sheet Received")))


if __name__ == "__main__":
    unittest.main()
