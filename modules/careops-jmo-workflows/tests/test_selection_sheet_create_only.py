"""Fictional checks for the tenant-compatible create-only refresh."""

import json
import os
import unittest
from collections import Counter
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile

from selection_sheet.build import WF_FILENAME
from selection_sheet.fixture import fictional_rows, sample_config
from selection_sheet.flow import FIELDS, create_only_definition
from tests.test_selection_sheet import STAFF, PilotTarget
from tests.workflow_rehearsal import ConnectorError, Terminated


def operations(actions):
    for action in actions.values():
        if action["type"] == "OpenApiConnection":
            yield action["inputs"]["host"]["operationId"]
        yield from operations(action.get("actions", {}))
        yield from operations(action.get("else", {}).get("actions", {}))


class CreateOnlyRefreshTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wdl = create_only_definition()
        if path := os.environ.get("JMO_SELECTION_SOLUTION"):
            with ZipFile(Path(path)) as archive:
                saved = json.loads(archive.read("Workflows/" + WF_FILENAME))["properties"]["definition"]
            assert saved == cls.wdl, "Package contains a different workflow edition"
            cls.wdl = saved

    def test_257_create_replay_and_manual_review(self):
        target = PilotTarget(fictional_rows())
        preview = target.execute(self.wdl, mode="Preview")
        self.assertEqual(Counter(x["action"] for x in preview["sourceRows"]), {"Create": 257})
        self.assertEqual(len(target.records), 0)
        applied = target.execute(self.wdl)
        self.assertEqual(Counter(x["action"] for x in applied["sourceRows"]), {"Create": 257})
        self.assertEqual(target.last_pages["excel"], [256, 1])
        replay = target.execute(self.wdl)
        self.assertEqual(
            Counter(x["action"] for x in replay["sourceRows"]),
            {"Unchanged": 171, "Held - source needs review": 86},
        )
        self.assertEqual(target.last_pages["list"], [256, 1])

        target.records["DEMO-017"].update(STAFF)
        target.rows[16][FIELDS[2]] = "yes"
        target.rows = [row for row in target.rows if row[FIELDS[0]] != "DEMO-018"]
        target.rows.append({**target.rows[-1], FIELDS[0]: "DEMO-258"})
        before = deepcopy(target.records)
        revisions = target.revisions.copy()
        result = target.execute(self.wdl)
        self.assertEqual(
            Counter(row["action"] for row in result["sourceRows"]),
            {"Unchanged": 171, "Held - source needs review": 84, "Held - changed": 1, "Create": 1},
        )
        self.assertTrue(result["absenceReviewEligible"])
        self.assertEqual(result["missingTargetReferences"], ["DEMO-018"])
        held = next(row for row in result["sourceRows"] if row["action"] == "Held - changed")
        self.assertEqual(
            (held["reference"], held["proposedSourceStatus"], held["existingSourceStatus"]),
            ("DEMO-017", "Received", "Needs review"),
        )
        for key in before:
            self.assertEqual(target.records[key], before[key])
            self.assertEqual(target.revisions[key], revisions[key])
        self.assertEqual(len(target.records), 258)

    def test_ambiguous_slice_does_not_assert_a_missing_case(self):
        target = PilotTarget(fictional_rows()[:3])
        target.execute(self.wdl)
        before = deepcopy(target.records)
        target.rows = [{**target.rows[0], FIELDS[0]: ""}, target.rows[1]]
        receipt = target.execute(self.wdl)
        self.assertFalse(receipt["absenceReviewEligible"])
        self.assertEqual(receipt["missingTargetReferences"], [])
        self.assertEqual(target.records, before)

    def test_incomplete_create_is_recovered_and_no_update_actions_ship(self):
        target = PilotTarget(fictional_rows())
        target.lost_ack_at = 37
        with self.assertRaises(ConnectorError):
            target.execute(self.wdl)
        result = target.execute(self.wdl)
        self.assertEqual(
            Counter(row["action"] for row in result["sourceRows"]),
            {"Unchanged": 24, "Held - source needs review": 13, "Create": 220},
        )
        self.assertEqual(max(target.revisions.values()), 1)
        self.assertNotIn("HttpRequest", list(operations(self.wdl["actions"])))
        self.assertNotIn("PatchItem", list(operations(self.wdl["actions"])))

    def test_shared_workbook_reconciles_multiple_units_and_skips_placeholders(self):
        first, second, third = fictional_rows()[:3]
        first["First Name"] = "Fictional"
        second.update({FIELDS[1]: "Fictional placement B", "Last Name": "Example"})
        third.update({FIELDS[1]: "", FIELDS[2]: "yes", "First Name": "Fictional"})
        unresolved = {"First Name": "Needs key"}
        placeholder = {FIELDS[1]: "Fictional placement B"}
        target = PilotTarget(
            [first, second, third, unresolved, placeholder], headings=(*FIELDS, "First Name", "Last Name")
        )
        target.config.pop("unit", None)

        preview = target.execute(self.wdl, mode="Preview")
        self.assertEqual(preview["tableCount"], 5)
        self.assertEqual(
            Counter(row["action"] for row in preview["sourceRows"]), {"Create": 3, "Missing reference": 1}
        )
        self.assertEqual(target.records, {})
        self.assertFalse(target.execute(self.wdl)["absenceReviewEligible"])
        self.assertEqual(
            [item["Unit"] for item in target.records.values()], [first[FIELDS[1]], second[FIELDS[1]], ""]
        )

        target.records[third[FIELDS[0]]]["Unit"] = None
        target.records[second[FIELDS[0]]].update(STAFF)
        target.rows = [third, placeholder, second]
        before = deepcopy(target.records)
        replay = target.execute(self.wdl)
        self.assertEqual(replay["missingTargetReferences"], [first[FIELDS[0]]])
        self.assertEqual(Counter(row["action"] for row in replay["sourceRows"]), {"Unchanged": 2})
        self.assertEqual(target.records, before)

    def test_apply_requires_key_attestation_for_exact_list(self):
        for key in ("", "00000000-0000-0000-0000-000000000000"):
            target = PilotTarget(fictional_rows()[:1])
            config = {**sample_config(), "mode": "Apply", "uniqueKeyVerifiedForListId": key}
            with self.assertRaisesRegex(Terminated, "ApplyPreflightRequired"):
                target.execute(self.wdl, config=config)
            self.assertEqual(target.calls["GetFileContent"], 0)
            self.assertEqual(target.records, {})

        for field in ("applicationKeysConfirmed", "markerValuesConfirmed"):
            target = PilotTarget(fictional_rows()[:1])
            with self.subTest(field=field), self.assertRaisesRegex(Terminated, "ApplyPreflightRequired"):
                target.execute(self.wdl, config={**sample_config(), "mode": "Apply", field: False})
            self.assertEqual(target.records, {})

    def test_unmapped_marker_remains_visible_for_review(self):
        target = PilotTarget(fictional_rows()[:1])
        target.rows[0][FIELDS[2]] = ""
        target.execute(self.wdl)
        target.rows[0][FIELDS[2]] = "unconfirmed value"
        result = target.execute(self.wdl)
        self.assertEqual(result["sourceRows"][0]["action"], "Held - source needs review")
        self.assertEqual(target.records["DEMO-001"]["SourceStatus"], "Needs review")

    def test_complete_is_unconfirmed_without_an_explicit_mapping(self):
        target = PilotTarget(fictional_rows()[:1])
        target.rows[0][FIELDS[2]] = "complete"
        target.execute(self.wdl)
        self.assertEqual(target.records["DEMO-001"]["SourceStatus"], "Needs review")
        result = target.execute(self.wdl)
        self.assertEqual(result["sourceRows"][0]["action"], "Held - source needs review")

    def test_duplicate_references_suppress_missing_case_assertions(self):
        target = PilotTarget(fictional_rows()[:3])
        target.execute(self.wdl)
        before = deepcopy(target.records)
        target.rows = [target.rows[0], {**target.rows[0]}, target.rows[1]]
        result = target.execute(self.wdl)
        self.assertFalse(result["absenceReviewEligible"])
        self.assertEqual(result["missingTargetReferences"], [])
        self.assertEqual(target.records, before)

    def test_configuration_guards_hold_unsafe_values(self):
        for changes in (
            {"scope": "Unit' or 1 eq 1"},
            {"unit": ""},
            {"unit": None},
            {"refPrefix": "demo-"},
            {"listId": "not-a-guid"},
            {"sourceSite": "http://example.invalid"},
            {"receivedValues": [" YES "]},
            {"outstandingValues": [""]},
            {"receivedValues": ["yes"], "outstandingValues": ["yes"]},
        ):
            with self.subTest(changes=changes):
                target = PilotTarget(fictional_rows()[:1])
                with self.assertRaises((Terminated, ConnectorError)):
                    target.execute(self.wdl, config={**sample_config(), **changes})
                self.assertEqual(target.calls["GetFileContent"], 0)
                self.assertEqual(target.records, {})


if __name__ == "__main__":
    unittest.main()
