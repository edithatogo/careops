# SPDX-License-Identifier: Apache-2.0
"""Fictional capture-to-plan integration."""
import json
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path

from selection_sheet.backfill import read_table
from selection_sheet.fixture import workbook
from selection_sheet.recurring_plan import seed_ledger
from selection_sheet.recurring_plan_cli import prepare_capture
from tests import test_selection_sheet_recurring_plan as fixtures


class CapturePlanTests(unittest.TestCase):
    def test_guarded_capture_plans_change_and_rejects_changed_content(self):
        f = fixtures.RecurringPlanTests()
        f.setUp()
        original = workbook(f.rows, headings=f.headers, heading_row=3, first_column=2)
        base = read_table(original)
        f.mapping["sourceSha256"] = base.sha256
        mapping_bytes = json.dumps(f.mapping, sort_keys=True).encode()
        f.plan["source"]["sha256"] = base.sha256
        f.plan["mappingSha256"] = sha256(mapping_bytes).hexdigest()
        plan_bytes = json.dumps(f.plan, sort_keys=True).encode()
        f.journal[0]["planSha256"] = sha256(plan_bytes).hexdigest()
        ledger = seed_ledger(f.plan, plan_bytes, f.journal)
        rows = [dict(f.rows[0], **{"Selection Sheet Received": "Complete"}), *f.rows[1:]]
        current_bytes = workbook(rows, headings=f.headers, heading_row=3, first_column=2)
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            baseline, mapping, plan, ledger_path, capture_path, snapshot = [directory / n for n in
                ("baseline.xlsx", "mapping.json", "plan.json", "ledger.json", "capture.json", "snapshot.xlsx")]
            baseline.write_bytes(original)
            mapping.write_bytes(mapping_bytes)
            plan.write_bytes(plan_bytes)
            ledger_path.write_text(json.dumps(ledger))
            snapshot.write_bytes(current_bytes)
            capture = {"kind": "guarded-exact-target-read", "exactReadOnly": True,
                       "metadataBeforeAfterMatched": True, "snapshot": str(snapshot), "sourceId": f.source_id,
                       "sourceEtag": f'"{{{f.source_id}}},2"', "sourceSha256": sha256(current_bytes).hexdigest(),
                       "items": f.items}
            capture_path.write_text(json.dumps(capture))
            result = prepare_capture(baseline, mapping, plan, ledger_path, capture_path)
            self.assertEqual(len(result["changes"]), 1)
            self.assertEqual(result["changes"][0]["patch"]["SourceStatus"], "Received")
            capture["sourceSha256"] = "0" * 64
            capture_path.write_text(json.dumps(capture))
            with self.assertRaises(ValueError):
                prepare_capture(baseline, mapping, plan, ledger_path, capture_path)


if __name__ == "__main__":
    unittest.main()
