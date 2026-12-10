"""Exercise the saved Power Automate WDL against a fictional paged Excel/SharePoint adapter."""

import json
import os
import re
import unittest
from collections import Counter
from copy import deepcopy
from datetime import UTC, datetime
from io import BytesIO
from pathlib import Path
from urllib.parse import quote
from defusedxml import ElementTree as SafeET
from xml.etree.ElementTree import Element, ElementTree, SubElement, register_namespace, tostring
from zipfile import ZipFile

from selection_sheet.build import WF_FILENAME
from selection_sheet.fixture import (
    SHEET,
    TABLE_NAME,
    fictional_rows,
    sample_config,
    workbook,
)
from selection_sheet.flow import (
    ABSENT,
    FIELDS,
    PAGE_LIMIT,
    SETTING,
    conditional_definition,
)
from tests.workflow_rehearsal import ConnectorError, LostReply, Run, Terminated

STAFF = {
    "FollowUpStatus": "Received",
    "FollowUpOwner": "Fictional officer",
    "DueDate": "2026-11-25",
    "ReceivedDate": "2026-11-24",
}


class ItemVersionConflict(ConnectorError):
    pass


def read_table(data, name):
    ns = {"x": SHEET}
    with ZipFile(BytesIO(data)) as archive:
        assert archive.testzip() is None
        table = SafeET.fromstring(archive.read("xl/tables/table1.xml"))
        assert table.get("name") == name
        records = SafeET.fromstring(archive.read("xl/worksheets/sheet1.xml")).findall("x:sheetData/x:row", ns)
        cells = [[c.findtext("x:is/x:t", default="", namespaces=ns) for c in row] for row in records]
        assert [c.get("name") for c in table.findall("x:tableColumns/x:tableColumn", ns)] == cells[0]
        return [dict(zip(cells[0], row, strict=True)) for row in cells[1:]]


class PilotRun(Run):
    def evaluate(self, node):
        if node[0] == "call":
            funcs = {
                "trim": str.strip,
                "toUpper": str.upper,
                "range": lambda start, count: list(range(start, start + count)),
                "intersection": lambda a, b: [x for x in a if x in b],
                "substring": lambda value, start, length=None: (
                    value[start:] if length is None else value[start : start + length]
                ),
                "uriComponent": lambda value: quote(value, safe="-_.!~*'()"),
                "formatDateTime": lambda stamp, fmt: (
                    datetime.fromisoformat(stamp)
                    .astimezone(UTC)
                    .strftime({"yyyy-MM-ddTHH:mm:ssZ": "%Y-%m-%dT%H:%M:%SZ"}[fmt])
                ),
                "workflow": lambda: {"run": {"name": f"fictional-run-{self.target.run_number}"}},
            }
            if node[1] in funcs:
                return funcs[node[1]](*(self.evaluate(arg) for arg in node[2]))
        return super().evaluate(node)

    def action(self, name, act):
        if act["type"] == "OpenApiConnection":
            self.target.page_limit = (
                act.get("runtimeConfiguration", {}).get("paginationPolicy", {}).get("minimumItemCount")
            )
        try:
            return super().action(name, act)
        except ConnectorError as error:
            self.outputs[name] = {"statusCode": 412} if isinstance(error, ItemVersionConflict) else {}
            raise


class PilotTarget:
    def __init__(self, rows, *, headings=FIELDS):
        self.config = sample_config()
        self.rows = rows
        self.headings = headings
        self.edition = 1
        self.run_number = 0
        self.index_ok = True
        self.records = {}
        self.revisions = Counter()
        self.calls = Counter()
        self.snapshots = {}
        self.receipts = []
        self.last_pages = {}
        self.stale_source = False
        self.lost_ack_at = None
        self.interfere = False
        self.broken_headers = False
        self.incomplete = None
        self.silent_short_page = False

    def execute(self, wdl, *, mode="Apply", config=None):
        self.config.update(mode=mode)
        self.run_number += 1
        run = PilotRun(self, {}, {SETTING: json.dumps(self.config if config is None else config)})
        run.block(wdl["actions"])
        return self.receipts[-1]

    def paged(self, kind, rows):
        limit = self.page_limit or 256
        values = rows[:limit]
        self.last_pages[kind] = [len(values[n : n + 256]) for n in range(0, len(values), 256)]
        result = {"value": deepcopy(values)}
        if len(rows) > limit or self.incomplete == kind:
            result["@odata.nextLink"] = "fictional-continuation"
        return result

    def connector(self, op, p):
        cfg = self.config
        self.calls[op] += 1
        if op == "GetFileMetadata":
            assert (p["dataset"], p["id"]) == (cfg["sourceSite"], cfg["sourceFile"])
            changed = self.stale_source and self.calls[op] % 2 == 0
            return {
                "Id": cfg["sourceFile"],
                "ETag": str(self.edition + int(changed)),
                "Name": cfg["sourceName"],
                "IsFolder": False,
            }
        if op == "GetFileContent":
            assert p["id"] == cfg["sourceFile"] and p["dataset"] == cfg["sourceSite"]
            return workbook(self.rows, headings=self.headings)
        if op == "CreateFile":
            assert p["dataset"] == cfg["stageSite"]
            key = "fictional-staging-identifier:" + p["name"]
            if p["folderPath"] == cfg["snapshotFolder"]:
                assert key not in self.snapshots
                self.snapshots[key] = p["body"]
            else:
                assert p["folderPath"] == cfg["receiptFolder"]
                self.receipts.append(json.loads(p["body"]))
            return {"Id": key, "Name": p["name"]}
        if op == "GetItems" and "drive" in p:
            assert (p["source"], p["drive"], p["table"]) == (
                cfg["excelLocation"],
                cfg["excelDrive"],
                TABLE_NAME,
            )
            rows = read_table(self.snapshots[p["file"]], p["table"])
            if "$skip" in p:
                assert p["$top"] == 1 and p["$skip"] >= 0
                return {"value": rows[p["$skip"] : p["$skip"] + 1]}
            if self.broken_headers:
                del rows[-1][FIELDS[1]]
            if self.silent_short_page:
                rows = rows[:256]
            return self.paged("excel", rows)
        if op == "GetItems":
            assert (p["dataset"], p["table"]) == (cfg["listSite"], cfg["listId"])
            assert p["$filter"] == f"FlowScope eq '{cfg['scope']}'"
            return self.paged("list", [r for r in self.records.values() if r["FlowScope"] == cfg["scope"]])
        if op == "PostItem":
            assert (p["dataset"], p["table"]) == (cfg["listSite"], cfg["listId"])
            fields = p.get("item") or {k[5:]: v for k, v in p.items() if k.startswith("item/")}
            assert not set(STAFF) & set(fields)
            key = fields["ApplicationRef"]
            if key in self.records:
                raise ConnectorError("Duplicate unique application reference")
            fields.update(ID=len(self.records) + 1, FollowUpStatus="Unreviewed")
            self.records[key] = fields
            self.revisions[key] += 1
            if self.calls[op] == self.lost_ack_at:
                raise LostReply("Synthetic timeout after committed list write")
            return deepcopy(fields)
        assert op == "HttpRequest"
        assert p["dataset"] == cfg["listSite"]
        uri = p["parameters/uri"]
        assert f"lists(guid'{cfg['listId']}')" in uri
        if "/fields/" in uri:
            return {
                "d": {
                    "InternalName": "ApplicationRef",
                    "TypeAsString": "Text",
                    "Required": True,
                    "Indexed": True,
                    "EnforceUniqueValues": self.index_ok,
                }
            }
        item_id = int(re.search(r"/items\((\d+)\)$", uri).group(1))
        item = next(row for row in self.records.values() if row["ID"] == item_id)
        key = item["ApplicationRef"].strip().upper()
        if p["parameters/method"] == "GET":
            return {
                "d": {
                    **deepcopy(item),
                    "__metadata": {"etag": str(self.revisions[key]), "type": "SP.Data.FictionalItem"},
                }
            }
        assert p["parameters/method"] == "POST" and p["parameters/headers"]["X-HTTP-Method"] == "MERGE"
        fields = json.loads(p["parameters/body"])
        assert set(fields) <= {
            "__metadata",
            "Unit",
            "SourceStatus",
            "SourcePresence",
            "SourceVersion",
            "SourceCheckedAt",
        }
        if self.interfere:
            item.update(STAFF)
            self.revisions[key] += 1
            self.interfere = False
        if p["parameters/headers"]["IF-MATCH"] != str(self.revisions[key]):
            raise ItemVersionConflict("HTTP 412 version changed")
        fields.pop("__metadata")
        item.update(fields)
        self.revisions[key] += 1
        return {}


def rehearsed_definition():
    source = conditional_definition()
    path = os.environ.get("JMO_SELECTION_SOLUTION")
    if not path:
        return source
    with ZipFile(Path(path)) as archive:
        saved = json.loads(archive.read("Workflows/" + WF_FILENAME))["properties"]["definition"]
    assert saved == source, "Package contains a different workflow edition"
    return saved


class SelectionSheetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wdl = rehearsed_definition()

    def test_scheduled_and_serial(self):
        (trigger,) = self.wdl["triggers"].values()
        self.assertEqual(trigger["type"], "Recurrence")
        self.assertEqual(trigger["recurrence"], {"frequency": "Day", "interval": 1})
        self.assertEqual(trigger["runtimeConfiguration"]["concurrency"]["runs"], 1)
        for name in ("Read_Excel_table", "Read_target"):
            self.assertEqual(
                self.wdl["actions"][name]["runtimeConfiguration"]["paginationPolicy"]["minimumItemCount"],
                PAGE_LIMIT,
            )

    def test_preview_and_257_row_apply_then_replay(self):
        target = PilotTarget(fictional_rows())
        preview = target.execute(self.wdl, mode="Preview")
        self.assertEqual((preview["tableCount"], preview["pilotCount"], len(target.records)), (257, 257, 0))
        self.assertEqual(target.last_pages["excel"], [256, 1])
        create = target.execute(self.wdl)
        self.assertEqual(Counter(x["action"] for x in create["sourceRows"]), {"Create": 257})
        self.assertEqual(target.records["DEMO-017"]["SourceStatus"], "Needs review")
        self.assertNotIn("DueDate", target.records["DEMO-017"])
        target.records["DEMO-017"].update(STAFF)
        target.rows[16][FIELDS[2]] = " YES "
        target.edition += 1
        update = target.execute(self.wdl)
        self.assertEqual(
            Counter(x["action"] for x in update["sourceRows"]), {"Update": 1, "Unchanged": 256}
        )
        self.assertEqual(target.records["DEMO-017"]["SourceStatus"], "Received")
        self.assertEqual({k: target.records["DEMO-017"][k] for k in STAFF}, STAFF)
        before = dict(target.revisions)
        repeat = target.execute(self.wdl)
        self.assertEqual(Counter(x["action"] for x in repeat["sourceRows"]), {"Unchanged": 257})
        self.assertEqual(target.revisions, before)
        self.assertEqual(target.last_pages["list"], [256, 1])

    def test_committed_create_after_interruption_recovers_on_replay(self):
        target = PilotTarget(fictional_rows())
        target.lost_ack_at = 37
        with self.assertRaises(ConnectorError):
            target.execute(self.wdl)
        self.assertEqual((len(target.records), len(target.receipts)), (37, 0))
        recovered = target.execute(self.wdl)
        self.assertEqual(
            Counter(x["action"] for x in recovered["sourceRows"]), {"Unchanged": 37, "Create": 220}
        )
        self.assertEqual((len(target.records), max(target.revisions.values())), (257, 1))

    def test_missing_duplicate_invalid_blank_and_cross_unit(self):
        rows = fictional_rows()[:7]
        target = PilotTarget(deepcopy(rows))
        target.config["unit"] = rows[0][FIELDS[1]]
        target.execute(self.wdl)
        target.records["DEMO-006"].update(STAFF)
        cases = deepcopy(rows)
        cases[0][FIELDS[0]] = " "
        cases[1][FIELDS[0]] = " demo-003 "
        cases[3][FIELDS[0]] = "unapproved"
        cases[4][FIELDS[2]] = "other"
        cases[5][FIELDS[1]] = "Other unit"
        cases.append({**cases[6], FIELDS[1]: "Other unit"})
        target.rows = cases
        result = target.execute(self.wdl)
        self.assertEqual(
            Counter(x["action"] for x in result["sourceRows"]),
            {
                "Missing reference": 1,
                "Duplicate reference": 3,
                "Invalid reference": 1,
                "Update": 1,
            },
        )
        self.assertFalse(result["absenceReviewEligible"])
        self.assertEqual(
            result["sourceRows"][0], {"tableRow": 1, "reference": "", "action": "Missing reference"}
        )
        self.assertEqual(target.records["DEMO-005"]["SourceStatus"], "Needs review")
        self.assertEqual(target.records["DEMO-006"]["SourcePresence"], "Present")
        target.rows = [row for row in rows if row[FIELDS[0]] != "DEMO-006"]
        result = target.execute(self.wdl)
        self.assertTrue(result["absenceReviewEligible"])
        self.assertEqual(result["missingTargetReferences"], ["DEMO-006"])
        self.assertEqual(target.records["DEMO-006"]["SourcePresence"], ABSENT)
        self.assertEqual({k: target.records["DEMO-006"][k] for k in STAFF}, STAFF)
        target.rows = rows
        target.execute(self.wdl)
        self.assertEqual(target.records["DEMO-006"]["SourcePresence"], "Present")
        self.assertEqual(len(target.records), 7)

    def test_empty_or_ambiguous_slice_preserves_presence(self):
        target = PilotTarget(fictional_rows()[:2])
        target.config["unit"] = target.rows[0][FIELDS[1]]
        target.execute(self.wdl)
        saved = deepcopy(target.records)
        for changes in ({FIELDS[0]: ""}, {FIELDS[1]: "Other unit"}):
            target.rows = [{**r, **changes} for r in fictional_rows()[:2]]
            receipt = target.execute(self.wdl)
            self.assertFalse(receipt["absenceReviewEligible"])
            self.assertEqual(target.records, saved)

    def test_bare_prefix_held_and_existing_casefolded_key_reconciled(self):
        target = PilotTarget(fictional_rows()[:2])
        target.execute(self.wdl)
        target.records["DEMO-001"]["ApplicationRef"] = "demo-001"
        target.records["DEMO-001"].update(STAFF)
        target.rows[0][FIELDS[2]] = "requested"
        target.rows[1][FIELDS[0]] = "DEMO-"
        result = target.execute(self.wdl)
        self.assertEqual([x["action"] for x in result["sourceRows"]], ["Update", "Invalid reference"])
        self.assertEqual(len(target.records), 2)
        self.assertEqual(result["missingTargetReferences"], ["DEMO-002"])
        self.assertEqual({k: target.records["DEMO-001"][k] for k in STAFF}, STAFF)

    def test_incomplete_reads_mixed_headers_and_source_change(self):
        for field, value, code in (
            ("incomplete", "excel", "HeadersMissingOrSourcePagingIncomplete"),
            ("incomplete", "list", "TargetPagingIncomplete"),
            ("broken_headers", True, "HeadersMissingOrSourcePagingIncomplete"),
            ("stale_source", True, "SourceChangedDuringCapture"),
            ("index_ok", False, "RequiredUniqueTargetReferenceMissing"),
            ("rows", [], "HeadersMissingOrSourcePagingIncomplete"),
        ):
            with self.subTest(field=field, value=value):
                target = PilotTarget(fictional_rows()[:3])
                setattr(target, field, value)
                with self.assertRaisesRegex(Terminated, code):
                    target.execute(self.wdl)
                self.assertEqual(target.records, {})
                self.assertEqual(target.receipts, [])

    def test_etag_conflict_preserves_officer_edit_and_next_run_recovers(self):
        target = PilotTarget(fictional_rows()[:1])
        target.execute(self.wdl)
        target.rows[0][FIELDS[2]] = "requested"
        target.interfere = True
        with self.assertRaises(ConnectorError):
            target.execute(self.wdl)
        self.assertEqual(target.records["DEMO-001"]["SourceStatus"], "Received")
        self.assertEqual({k: target.records["DEMO-001"][k] for k in STAFF}, STAFF)
        replay = target.execute(self.wdl)
        self.assertEqual([x["action"] for x in replay["sourceRows"]], ["Update"])
        self.assertEqual(target.records["DEMO-001"]["SourceStatus"], "Outstanding")
        self.assertEqual({k: target.records["DEMO-001"][k] for k in STAFF}, STAFF)

    def test_silent_256_row_truncation_and_capacity_ceiling(self):
        target = PilotTarget(fictional_rows())
        target.silent_short_page = True
        with self.assertRaisesRegex(Terminated, "UnreadSourceRows"):
            target.execute(self.wdl)
        self.assertEqual(target.records, {})
        target = PilotTarget([fictional_rows()[0]] * PAGE_LIMIT)
        with self.assertRaisesRegex(Terminated, "HeadersMissingOrSourcePagingIncomplete"):
            target.execute(self.wdl)
        self.assertEqual(target.records, {})

    def test_mapping_errors_rejected_before_source_or_target_data(self):
        for received, outstanding in ((["yes"], ["yes"]), (["YES"], []), ([" "], [])):
            target = PilotTarget(fictional_rows()[:1])
            with self.assertRaises((Terminated, ConnectorError)):
                target.execute(
                    self.wdl,
                    config={
                        **sample_config(),
                        "receivedValues": received,
                        "outstandingValues": outstanding,
                    },
                )
            self.assertEqual(target.records, {})
            self.assertEqual(target.calls["GetFileContent"], 0)


if __name__ == "__main__":
    unittest.main()
