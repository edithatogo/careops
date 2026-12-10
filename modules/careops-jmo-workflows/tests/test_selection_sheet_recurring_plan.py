# SPDX-License-Identifier: Apache-2.0
"""Fictional tests for the no-write recurring refresh candidate planner."""

import copy
import json
import unittest
from hashlib import sha256

from selection_sheet.backfill import read_table
from selection_sheet.fixture import workbook
from selection_sheet.recurring_plan import prepare_refresh, seed_ledger


class RecurringPlanTests(unittest.TestCase):
    def setUp(self):
        self.headers = ("First Name", "Last Name", "UNIT", "Other", "Selection Sheet Received")
        self.rows = [
            {"First Name": "Alpha", "Last Name": "Example", "UNIT": "Unit A", "Other": "A", "Selection Sheet Received": "Outstanding"},
            {"First Name": "Beta", "Last Name": "Example", "UNIT": "Unit B", "Other": "B", "Selection Sheet Received": "Complete"},
            {"First Name": "Held", "Last Name": "Example", "UNIT": "Unit C", "Other": "C", "Selection Sheet Received": ""},
        ]
        self.base = self.table(self.rows)
        self.source_id = "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"
        self.list_id = "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb"
        self.old_tag = f'"{{{self.source_id}}},1"'
        self.mapping = {"sourceSha256": self.base.sha256, "table": "Table5", "refPrefix": "DEMO-",
                        "assignments": [{"worksheetRow": 4, "applicationRef": "DEMO-A"},
                                        {"worksheetRow": 5, "applicationRef": "DEMO-B"}]}
        self.mapping_bytes = json.dumps(self.mapping, sort_keys=True).encode()
        records = []
        for ref, unit, status in [("DEMO-A", "Unit A", "Outstanding"), ("DEMO-B", "Unit B", "Received")]:
            records.append({"Title": ref, "ApplicationRef": ref, "FlowScope": "DEMO", "Unit": unit,
                            "SourceStatus": status, "SourcePresence": "Present", "SourceVersion": self.old_tag})
        self.plan = {"source": {"sha256": self.base.sha256, "fileId": self.source_id},
                     "target": {"listId": self.list_id, "scope": "DEMO"},
                     "mappingSha256": sha256(self.mapping_bytes).hexdigest(),
                     "approvedRows": 2, "heldRows": 1, "records": records}
        self.plan_bytes = json.dumps(self.plan, sort_keys=True).encode()
        self.journal = [{"phase": "bound", "planSha256": sha256(self.plan_bytes).hexdigest(),
                         "sourceId": self.source_id, "listId": self.list_id}]
        for i, record in enumerate(records, 1):
            self.journal.extend([{"phase": "intent", "reference": record["ApplicationRef"]},
                                 {"phase": "verified", "reference": record["ApplicationRef"], "id": i}])
        self.ledger = seed_ledger(self.plan, self.plan_bytes, self.journal)
        self.items = [dict(row, ID=i, itemEtag=f'"{i}"', FollowUpStatus="In progress", ReceivedDate="2026-01-01")
                      for i, row in enumerate(records, 1)]

    def table(self, rows):
        return read_table(workbook(rows, headings=self.headers, heading_row=3, first_column=2))

    def prepare(self, rows, *, items=None, ledger=None, meta=None):
        current = self.table(rows)
        source_meta = meta or {"fileId": self.source_id, "etag": f'"{{{self.source_id}}},2"',
                               "sha256": current.sha256, "metadataBeforeAfterMatched": True}
        return prepare_refresh(self.base, current, self.mapping, self.mapping_bytes, self.plan, self.plan_bytes,
                               ledger or self.ledger, source_meta, items if items is not None else self.items)

    def test_reordered_unique_row_yields_only_source_field_patch(self):
        rows = [self.rows[1], dict(self.rows[0], **{"Selection Sheet Received": "Complete"}), self.rows[2],
                {"First Name": "New", "Last Name": "Example", "UNIT": "D", "Other": "D"}]
        result = self.prepare(rows)
        self.assertEqual(result["unchanged"], 1)
        self.assertEqual(result["previouslyHeldSourceRows"], 1)
        self.assertEqual(result["unmappedCurrentRows"], 2)
        self.assertEqual(len(result["changes"]), 1)
        change = result["changes"][0]
        self.assertEqual(change["applicationRef"], "DEMO-A")
        self.assertEqual(change["patch"], {"SourceStatus": "Received", "SourceVersion": f'"{{{self.source_id}}},2"'})
        self.assertEqual(change["itemEtag"], '"1"')
        self.assertNotIn("FollowUpStatus", change["patch"])
        self.assertNotIn("ReceivedDate", change["patch"])
        self.assertNotIn("Alpha", json.dumps(result))

    def test_blank_marker_is_flagged_for_review(self):
        result = self.prepare([dict(self.rows[0], **{"Selection Sheet Received": ""}), self.rows[1], self.rows[2]])
        self.assertEqual(result["changes"][0]["patch"]["SourceStatus"], "Needs review")
        self.assertTrue(result["changes"][0]["reviewRequired"])

    def test_changed_other_field_and_duplicate_rows_are_held(self):
        result = self.prepare([dict(self.rows[0], Other="Changed"), self.rows[1], self.rows[1], self.rows[2]])
        self.assertEqual(len(result["changes"]), 0)
        self.assertEqual(len(result["held"]), 2)

    def test_target_source_drift_or_missing_item_etag_is_held(self):
        items = copy.deepcopy(self.items)
        items[0]["Unit"] = "Manually changed"
        items[1]["itemEtag"] = "*"
        result = self.prepare(self.rows, items=items)
        self.assertEqual(len(result["held"]), 2)
        self.assertEqual(result["unchanged"], 0)

    def test_missing_duplicate_or_unapproved_target_reference_stops_plan(self):
        for items in (self.items[:1], self.items + [self.items[0]], self.items + [dict(self.items[0], ApplicationRef="DEMO-X")]):
            with self.subTest(count=len(items)), self.assertRaises(ValueError):
                self.prepare(self.rows, items=items)

    def test_unverified_source_capture_cannot_produce_candidates(self):
        meta = {"fileId": self.source_id, "etag": f'"{{{self.source_id}}},2"', "sha256": self.base.sha256,
                "metadataBeforeAfterMatched": False}
        with self.assertRaises(ValueError):
            self.prepare(self.rows, meta=meta)

    def test_bootstrap_ledger_requires_unique_verified_items(self):
        for journal in (self.journal[:-1], self.journal + [{"phase": "uncertain", "reference": "DEMO-A"}],
                        self.journal + [self.journal[-1]]):
            with self.subTest(events=len(journal)), self.assertRaises(ValueError):
                seed_ledger(self.plan, self.plan_bytes, journal)

    def test_verified_source_state_makes_replay_idempotent(self):
        rows = [dict(self.rows[0], **{"Selection Sheet Received": "Complete"}), self.rows[1], self.rows[2]]
        first = self.prepare(rows)
        ledger, items = copy.deepcopy(self.ledger), copy.deepcopy(self.items)
        ledger["records"]["DEMO-A"]["fields"].update(first["changes"][0]["patch"])
        items[0].update(first["changes"][0]["patch"])
        result = self.prepare(rows, items=items, ledger=ledger)
        self.assertEqual(len(result["changes"]), 0)
        self.assertEqual(result["unchanged"], 2)


if __name__ == "__main__":
    unittest.main()
