"""Workforce-selected application references on a frozen workbook edition."""

import csv
import json
import subprocess
import sys
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from selection_sheet import backfill
from selection_sheet.backfill import inspect, prepare, read_table, verify
from selection_sheet.fixture import TABLE_NAME, workbook
from selection_sheet.flow import FIELDS, create_only_definition
from tests.test_selection_sheet import PilotTarget, rehearsed_definition

HEADERS = (
    "First Name",
    "Last Name",
    "Payroll No.",
    "UNIT",
    "Selection Sheet Received",
    "Appointment",
) + tuple(f"Other field {i}" for i in range(113))
PILOT = "Fictional unit"
APPLICANT = {"First Name": "Fictional", "Last Name": "Worker", "Payroll No.": "2048", "UNIT": PILOT}
ROWS = [
    {**APPLICANT, "Appointment": "Appointment 1", "Selection Sheet Received": " Complete "},
    {**APPLICANT, "Appointment": "Appointment 2"},
    {**APPLICANT, "Last Name": "Unreviewed"},
    {**APPLICANT, "Last Name": "Other unit", "UNIT": "Different unit"},
    {**APPLICANT, "Last Name": "Unit absent", "UNIT": ""},
    {"UNIT": PILOT},
]


def instance(rows=ROWS, headings=HEADERS, *, first_column=2, heading_row=3):
    return read_table(
        workbook(rows, headings=headings, first_column=first_column, heading_row=heading_row), TABLE_NAME
    )


class ApplicationBackfillTests(unittest.TestCase):
    def setUp(self):
        self.source = instance()
        self.decisions = {
            "sourceSha256": self.source.sha256,
            "table": TABLE_NAME,
            "unit": PILOT,
            "refPrefix": "JMO-",
            "assignments": [
                {"worksheetRow": 4, "applicationRef": "JMO-PILOT-A"},
                {"worksheetRow": 5, "applicationRef": "JMO-PILOT-B"},
            ],
        }

    def edited(self, keys):
        return [{**row, "ApplicationRef": key} for row, key in zip(ROWS, keys, strict=True)]

    def test_review_sheet_reserves_identity_decisions_for_owner(self):
        rows = list(backfill.review_rows(self.source))
        self.assertEqual([r["worksheetRow"] for r in rows], ["4", "5", "6", "7", "8"])
        self.assertEqual([r["sameNameGroup"] for r in rows[:3]], ["G001", "G001", ""])
        self.assertEqual(rows[-1]["unitPresent"], "no")
        self.assertNotIn("Worker", str(rows))
        for invalid in (rows[:-1], [*rows, rows[0]], [{**rows[0], "sourceSha256": "old"}, *rows[1:]]):
            with self.assertRaises(ValueError):
                backfill.selected_review(self.source, invalid, "JMO-")
        with self.assertRaisesRegex(ValueError, "Confirm one reviewed row"):
            backfill.propose(self.source, backfill.selected_review(self.source, rows, "JMO-"))
        rows[0].update(disposition="confirm", existingApplicationRef="JMO-RETAINED")
        rows[1]["disposition"] = "hold"
        decision = backfill.propose(self.source, backfill.selected_review(self.source, reversed(rows), "JMO-"))
        self.assertEqual(decision["assignments"], [{"worksheetRow": 4, "applicationRef": "JMO-RETAINED"}])
        rows[1]["existingApplicationRef"] = "JMO-WRONG"
        with self.assertRaisesRegex(ValueError, "Only a confirmed"):
            backfill.selected_review(self.source, rows, "JMO-")

    def test_wide_table_preparation_and_readback(self):
        inventory = inspect(self.source)
        self.assertEqual(inventory["tableRef"], "B3:DP9")
        self.assertEqual(inventory["namedRows"], 5)
        self.assertEqual(inventory["repeatedNameGroups"], 1)
        self.assertEqual(inventory["namedRowsMissingUnit"], 1)
        keys = prepare(self.source, self.decisions)
        self.assertEqual(keys, ("JMO-PILOT-A", "JMO-PILOT-B", "", "", "", ""))
        self.assertEqual(prepare(self.source, self.decisions), keys)
        changed = instance(self.edited(keys), HEADERS + ("ApplicationRef",))
        self.assertEqual(verify(self.source, changed, self.decisions)["tableRef"], "B3:DQ9")

    def test_existing_references_are_preserved_and_checked_across_units(self):
        keys = ["jmo-pilot-a", "", "", "JMO-OTHER-UNIT", "", ""]
        existing = instance(self.edited(keys), HEADERS + ("ApplicationRef",))
        decision = deepcopy(self.decisions)
        decision["sourceSha256"] = existing.sha256
        self.assertEqual(prepare(existing, decision), (keys[0], "JMO-PILOT-B", "", keys[3], "", ""))
        decision["assignments"][1]["applicationRef"] = "jmo-other-unit"
        with self.assertRaisesRegex(ValueError, "unique across the named table"):
            prepare(existing, decision)
        decision["assignments"][0]["applicationRef"] = "JMO-DIFFERENT"
        with self.assertRaisesRegex(ValueError, "already has a different application reference"):
            prepare(existing, decision)

    def test_cli_prepares_aligned_text_values_and_verifies_the_saved_copy(self):
        with TemporaryDirectory() as folder:
            directory = Path(folder)
            source, approvals, output, revised = (
                directory / name for name in ("before.xlsx", "approved.json", "column.csv", "after.xlsx")
            )
            source.write_bytes(workbook(ROWS, headings=HEADERS, first_column=2, heading_row=3))
            approved = {**self.decisions, "sourceSha256": read_table(source.read_bytes()).sha256}
            approvals.write_text(json.dumps(approved))
            command = [sys.executable, "-m", "selection_sheet.backfill"]
            subprocess.run(
                [*command, "prepare", source, approvals, output], capture_output=True, check=True
            )
            with output.open(newline="") as handle:
                values = [row[0] for row in csv.reader(handle)]
            self.assertEqual(values, ["ApplicationRef", "JMO-PILOT-A", "JMO-PILOT-B", "", "", "", ""])
            content = output.read_bytes()
            repeat = subprocess.run(
                [*command, "prepare", source, approvals, output], capture_output=True, check=False
            )
            self.assertNotEqual(repeat.returncode, 0)
            self.assertEqual(output.read_bytes(), content)
            revised.write_bytes(
                workbook(
                    self.edited(values[1:]),
                    headings=(*HEADERS, "ApplicationRef"),
                    first_column=2,
                    heading_row=3,
                )
            )
            result = subprocess.check_output([*command, "verify", source, approvals, revised])
            self.assertEqual(json.loads(result)["verifiedReferences"], 2)

    def test_propose_saves_distinct_opaque_references_and_reuses_known_ones(self):
        with TemporaryDirectory() as folder:
            directory = Path(folder)
            source, review, proposed = (
                directory / name for name in ("before.xlsx", "review.json", "refs.json")
            )
            source.write_bytes(workbook(ROWS, headings=HEADERS, first_column=2, heading_row=3))
            review.write_text(
                json.dumps(
                    {
                        "sourceSha256": read_table(source.read_bytes()).sha256,
                        "table": TABLE_NAME,
                        "unit": PILOT,
                        "refPrefix": "JMO-",
                        "applicationRowsConfirmed": True,
                        "applications": [
                            {"worksheetRow": 4, "applicationRef": "JMO-EXISTING"},
                            {"worksheetRow": 5},
                        ],
                    }
                )
            )
            command = [
                sys.executable,
                "-m",
                "selection_sheet.backfill",
                "propose",
                source,
                review,
                proposed,
            ]
            subprocess.run(command, capture_output=True, check=True)
            generated = json.loads(proposed.read_bytes())
            self.assertEqual(generated["assignments"][0]["applicationRef"], "JMO-EXISTING")
            new_ref = generated["assignments"][1]["applicationRef"]
            self.assertRegex(new_ref, r"^JMO-[0-9A-F]{32}$")
            self.assertEqual(prepare(self.source, generated), ("JMO-EXISTING", new_ref, "", "", "", ""))
            saved = proposed.read_bytes()
            self.assertNotEqual(subprocess.run(command, capture_output=True, check=False).returncode, 0)
            self.assertEqual(proposed.read_bytes(), saved)

    def test_proposal_requires_a_reviewed_matching_scope_and_preserves_existing_keys(self):
        source = instance(self.edited(["JMO-KEPT", "", "", "", "", ""]), HEADERS + ("ApplicationRef",))
        reviewed = {
            "sourceSha256": source.sha256,
            "table": TABLE_NAME,
            "unit": PILOT,
            "refPrefix": "JMO-",
            "applicationRowsConfirmed": True,
            "applications": [{"worksheetRow": 4}, {"worksheetRow": 5}],
        }
        proposal = backfill.propose(source, reviewed)
        self.assertEqual(proposal["assignments"][0]["applicationRef"], "JMO-KEPT")
        self.assertEqual(prepare(source, proposal)[0], "JMO-KEPT")
        for changed in (
            {"applicationRowsConfirmed": False},
            {"sourceSha256": "different edition"},
            {"applications": [{"worksheetRow": 4}, {"worksheetRow": 4}]},
            {"applications": [{"worksheetRow": 7}]},
            {"applications": [{"worksheetRow": 4, "applicationRef": "JMO-DIFFERENT"}]},
        ):
            with self.subTest(changed=changed), self.assertRaises((ValueError, TypeError)):
                backfill.propose(source, {**reviewed, **changed})

    def test_generated_key_avoids_a_known_reference(self):
        review = {
            "sourceSha256": self.source.sha256,
            "table": TABLE_NAME,
            "unit": PILOT,
            "refPrefix": "JMO-",
            "applicationRowsConfirmed": True,
            "applications": [
                {"worksheetRow": 4, "applicationRef": "JMO-" + "A" * 32},
                {"worksheetRow": 5},
            ],
        }
        with patch("selection_sheet.backfill.secrets.token_hex", side_effect=["a" * 32, "b" * 32]):
            proposal = backfill.propose(self.source, review)
        self.assertEqual(proposal["assignments"][1]["applicationRef"], "JMO-" + "B" * 32)

    def test_shared_workbook_generates_keys_for_reviewed_rows_across_units(self):
        review = {
            "sourceSha256": self.source.sha256,
            "table": TABLE_NAME,
            "refPrefix": "JMO-",
            "applicationRowsConfirmed": True,
            "applications": [
                {"worksheetRow": 4, "applicationRef": "JMO-PILOT-A"},
                {"worksheetRow": 7},
                {"worksheetRow": 8},
            ],
        }
        mapping = backfill.propose(self.source, review)
        self.assertNotIn("unit", mapping)
        keys = prepare(self.source, mapping)
        self.assertEqual(keys[0], "JMO-PILOT-A")
        self.assertEqual(len({key for key in keys if key}), 3)
        self.assertTrue(keys[3] and keys[4])
        self.assertEqual(keys[5], "")
        edited = instance(self.edited(keys), HEADERS + ("ApplicationRef",))
        self.assertEqual(verify(self.source, edited, mapping)["verifiedReferences"], 3)

    def test_recommended_markers_do_not_close_staff_tasks(self):
        template = json.loads(
            (Path(__file__).parents[1] / "selection_sheet/workbook-marker-config.json").read_bytes()
        )
        self.assertFalse(template["markerValuesConfirmed"])
        self.assertFalse(template["applicationKeysConfirmed"])
        target = PilotTarget(
            [
                {FIELDS[0]: f"DEMO-{number}", FIELDS[1]: PILOT, FIELDS[2]: marker}
                for number, marker in enumerate((" Complete ", "Outstanding", "", "unknown"), 1)
            ]
        )
        target.config.update(
            template, unit=PILOT, applicationKeysConfirmed=True, markerValuesConfirmed=True
        )
        target.execute(create_only_definition())
        self.assertEqual(
            [target.records[f"DEMO-{number}"]["SourceStatus"] for number in range(1, 5)],
            ["Received", "Outstanding", "Needs review", "Needs review"],
        )
        self.assertTrue(all(item["FollowUpStatus"] == "Unreviewed" for item in target.records.values()))
        self.assertTrue(all(not item.get("ReceivedDate") for item in target.records.values()))

    def test_rejects_stale_ambiguous_or_out_of_scope_assignments(self):
        cases = [
            ("different edition", instance(list(reversed(ROWS))), None),
            ("same ref for two rows", self.source, {"worksheetRow": 5, "applicationRef": " jmo-pilot-a "}),
            ("two entries for a row", self.source, {"worksheetRow": 4, "applicationRef": "JMO-OTHER"}),
            ("different unit", self.source, {"worksheetRow": 7, "applicationRef": "JMO-OTHER"}),
            ("no unit", self.source, {"worksheetRow": 8, "applicationRef": "JMO-OTHER"}),
            ("placeholder", self.source, {"worksheetRow": 9, "applicationRef": "JMO-OTHER"}),
            ("bad ref", self.source, {"worksheetRow": 6, "applicationRef": "=1+1"}),
        ]
        for label, source, entry in cases:
            with self.subTest(label=label), self.assertRaises(ValueError):
                decision = deepcopy(self.decisions)
                if entry is not None:
                    decision["assignments"][-1] = entry
                prepare(source, decision)

    def test_verifier_rejects_unexpanded_table_reordered_rows_and_other_edits(self):
        keys = prepare(self.source, self.decisions)
        edited = self.edited(keys)
        columns = HEADERS + ("ApplicationRef",)
        for changed in [
            instance(edited),
            instance([edited[1], edited[0], *edited[2:]], columns),
            instance([{**edited[0], "Appointment": "Unrelated edit"}, *edited[1:]], columns),
            instance([{**edited[0], "ApplicationRef": "JMO-OTHER"}, *edited[1:]], columns),
        ]:
            with self.assertRaises(ValueError):
                verify(self.source, changed, self.decisions)

    def test_flow_matches_keys_after_backfill_and_sort(self):
        edited = instance(self.edited(prepare(self.source, self.decisions)), HEADERS + ("ApplicationRef",))
        verify(self.source, edited, self.decisions)
        target = PilotTarget([dict(zip(edited.headers, row, strict=True)) for row in edited.rows])
        target.config.update(unit=PILOT, refPrefix="JMO-", receivedValues=[], outstandingValues=[])
        wdl = rehearsed_definition()
        target.execute(wdl)
        self.assertEqual(target.records["JMO-PILOT-A"]["SourceStatus"], "Needs review")
        target.config["receivedValues"] = ["complete"]
        receipt = target.execute(wdl)
        self.assertEqual(set(target.records), {"JMO-PILOT-A", "JMO-PILOT-B"})
        self.assertEqual(target.records["JMO-PILOT-A"]["SourceStatus"], "Received")
        self.assertEqual(target.records["JMO-PILOT-B"]["SourceStatus"], "Needs review")
        self.assertTrue(any(row["action"] == "Missing reference" for row in receipt["sourceRows"]))
        original_item = target.records["JMO-PILOT-B"]["ID"]
        target.rows.reverse()
        receipt = target.execute(wdl)
        self.assertEqual(target.records["JMO-PILOT-B"]["ID"], original_item)
        self.assertFalse(any(row["action"] in ("Create", "Update") for row in receipt["sourceRows"]))
