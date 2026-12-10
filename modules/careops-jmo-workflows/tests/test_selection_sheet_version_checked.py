"""Fictional rehearsal of the packaged conditional SharePoint action."""

import json
import os
import unittest
from collections import Counter
from copy import deepcopy
from zipfile import ZipFile

from selection_sheet.build import WF_FILENAME
from selection_sheet.fixture import fictional_rows
from selection_sheet.flow import FIELDS, version_checked_definition
from tests.test_selection_sheet import STAFF, PilotTarget
from tests.workflow_rehearsal import LostReply, Terminated


def dispositions(receipt):
    return {row["reference"]: row["action"] for row in receipt["sourceRows"] if row["reference"]}


class ConditionalTarget(PilotTarget):
    sent_fields = frozenset(
        {"__metadata", "SourceStatus", "SourcePresence", "SourceVersion", "SourceCheckedAt"}
    )

    def __init__(self, rows):
        super().__init__(rows)
        self.merges = 0
        self.reads = 0
        self.timeout = None
        self.read_override = {}

    def connector(self, operation, parameters):
        if operation != "HttpRequest":
            return super().connector(operation, parameters)
        if parameters["parameters/method"] == "GET":
            self.reads += 1
            result = super().connector(operation, parameters)
            for key, value in self.read_override.items():
                if key == "etag":
                    result["d"]["__metadata"]["etag"] = value
                else:
                    result["d"][key] = value
            return result
        self.merges += 1
        assert set(json.loads(parameters["parameters/body"])) == self.sent_fields
        if self.timeout == "before write":
            raise LostReply("Synthetic timeout with no committed write")
        result = super().connector(operation, parameters)
        if self.timeout == "after write":
            raise LostReply("Synthetic timeout after committed conditional write")
        return result


class VersionCheckedRefreshTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.definition = version_checked_definition()
        if path := os.environ.get("JMO_SELECTION_VERSION_CHECK_PACKAGE"):
            with ZipFile(path) as archive:
                packed = json.loads(archive.read("Workflows/" + WF_FILENAME))["properties"]["definition"]
            assert packed == cls.definition, "Package contains a different version-check workflow"
            cls.definition = packed

    def changed_case(self):
        target = ConditionalTarget(fictional_rows()[16:17])
        target.execute(self.definition)
        target.rows[0][FIELDS[2]] = "yes"
        target.edition += 1
        return target

    def test_preview_apply_and_replay_preserve_staff_and_hold_missing_cases(self):
        target = ConditionalTarget(fictional_rows())
        projected = target.execute(self.definition, mode="Preview")
        self.assertEqual(Counter(dispositions(projected).values()), {"Create": 257})
        self.assertEqual(target.records, {})
        target.execute(self.definition)
        self.assertEqual(len(target.records), 257)
        self.assertEqual(target.last_pages["excel"], [256, 1])
        target.records["DEMO-017"].update(STAFF)
        target.rows[16][FIELDS[2]] = "yes"
        target.rows[12][FIELDS[2]] = "unrecognised marker"
        target.rows.pop(17)
        target.rows.append({**target.rows[-1], FIELDS[0]: "DEMO-258"})
        target.edition += 1
        before = deepcopy(target.records)

        preview = target.execute(self.definition, mode="Preview")
        self.assertEqual(dispositions(preview)["DEMO-017"], "Would update")
        self.assertEqual(target.records, before)
        self.assertEqual(target.merges, 0)
        receipt = target.execute(self.definition)
        self.assertEqual(dispositions(receipt)["DEMO-017"], "Updated - verified")
        self.assertEqual(dispositions(receipt)["DEMO-013"], "Held - source needs review")
        self.assertEqual(dispositions(receipt)["DEMO-258"], "Create")
        self.assertEqual(receipt["missingTargetReferences"], ["DEMO-018"])
        self.assertEqual(target.records["DEMO-018"], before["DEMO-018"])
        self.assertEqual(target.records["DEMO-017"]["SourceStatus"], "Received")
        self.assertEqual({field: target.records["DEMO-017"][field] for field in STAFF}, STAFF)
        self.assertEqual((target.merges, target.reads), (1, 2))
        versions = target.revisions.copy()
        target.execute(self.definition)
        self.assertEqual(target.revisions, versions)

    def test_shared_workbook_updates_status_and_holds_unit_changes(self):
        first, second = fictional_rows()[:2]
        second[FIELDS[1]] = "Fictional placement B"
        target = ConditionalTarget([first, second])
        target.config.pop("unit", None)
        target.execute(self.definition)
        first_record = deepcopy(target.records[first[FIELDS[0]]])
        target.records[second[FIELDS[0]]].update(STAFF)
        first.update({FIELDS[1]: "Fictional placement C", FIELDS[2]: "requested"})
        second[FIELDS[2]] = "yes"
        target.edition += 1

        receipt = target.execute(self.definition)
        self.assertEqual(
            dispositions(receipt),
            {
                first[FIELDS[0]]: "Held - unit changed",
                second[FIELDS[0]]: "Updated - verified",
            },
        )
        self.assertEqual(target.records[first[FIELDS[0]]], first_record)
        item = target.records[second[FIELDS[0]]]
        self.assertEqual((item["Unit"], item["SourceStatus"]), ("Fictional placement B", "Received"))
        self.assertEqual({field: item[field] for field in STAFF}, STAFF)
        self.assertEqual(target.merges, 1)

    def test_concurrent_receipt_save_rejects_stale_update(self):
        target = self.changed_case()
        target.interfere = True
        receipt = target.execute(self.definition)
        item = target.records["DEMO-017"]
        self.assertEqual(dispositions(receipt)["DEMO-017"], "Held - version conflict")
        self.assertEqual(target.revisions["DEMO-017"], 2)
        self.assertEqual(item["SourceStatus"], "Needs review")
        self.assertEqual({field: item[field] for field in STAFF}, STAFF)
        self.assertEqual((target.merges, target.reads), (1, 1))

    def test_timeout_resolves_only_with_exact_readback(self):
        for fault, expected, version in (
            ("before write", "Held - update not verified", 1),
            ("after write", "Updated - verified", 2),
        ):
            with self.subTest(fault=fault):
                target = self.changed_case()
                target.timeout = fault
                receipt = target.execute(self.definition)
                self.assertEqual(dispositions(receipt)["DEMO-017"], expected)
                self.assertEqual(target.revisions["DEMO-017"], version)
                self.assertEqual((target.merges, target.reads), (1, 2))

    def test_identity_recheck_and_missing_input_prevent_writes(self):
        for override in ({"FlowScope": "other"}, {"etag": "*"}, {"ApplicationRef": "DEMO-000"}):
            with self.subTest(override=override):
                target = self.changed_case()
                target.read_override = override
                receipt = target.execute(self.definition)
                self.assertEqual(
                    dispositions(receipt)["DEMO-017"], "Held - target identity or version changed"
                )
                self.assertEqual(target.merges, 0)
        target = self.changed_case()
        target.incomplete = "excel"
        with self.assertRaises(Terminated):
            target.execute(self.definition)
        self.assertEqual((target.merges, target.reads), (0, 0))
