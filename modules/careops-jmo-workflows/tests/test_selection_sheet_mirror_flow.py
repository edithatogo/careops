"""Fictional checks for the offline positional mirror contract."""

import json
import unittest

from selection_sheet.mirror_flow import definition
from tests.workflow_rehearsal import ConnectorError, Run, Terminated


class FictionalRun(Run):
    def evaluate(self, node):
        if node[0] == "call" and node[1] == "utcNow":
            return self.target.now
        if node[0] == "call" and node[1] == "sub":
            left, right = (self.evaluate(arg) for arg in node[2])
            return left - right
        if node[0] == "call" and node[1] == "range":
            start, count = (self.evaluate(arg) for arg in node[2])
            return list(range(start, start + count))
        if node[0] == "call" and node[1] == "intersection":
            left, right = (self.evaluate(arg) for arg in node[2])
            return [item for item in left if item in right]
        return super().evaluate(node)


class FictionalTarget:
    def __init__(self, rows, changed=False):
        self.rows = rows
        self.items = [{"ID": 1, "SourceOrdinal": 1}, {"ID": 2, "SourceOrdinal": len(rows) + 1}]
        self.metadata_reads = 0
        self.changed = changed
        self.writes = 0
        self.excel_reads = 0
        self.change_at = None
        self.version = "v1"
        self.fail_at_write = None
        self.now = "2026-11-27T00:00:00+00:00"

    def connector(self, op, p):
        if op == "GetFileMetadata":
            self.metadata_reads += 1
            different = (self.changed and self.metadata_reads > 1) or (self.change_at and self.metadata_reads >= self.change_at)
            return {"Id": "fictional", "ETag": "v2" if different else self.version}
        if op == "GetItems" and "source" in p:
            self.excel_reads += 1
            return {"value": self.rows[p.get("$skip", 0):][:p.get("$top", 5000)]}
        if op == "GetItems":
            if p.get("$filter") == "SourceOrdinal eq 0":
                return {"value": [item for item in self.items if item["SourceOrdinal"] == 0]}
            if "$filter" in p:
                threshold = int(p["$filter"].split()[-1])
                return {"value": [item for item in self.items if item["ID"] > threshold][:1]}
            return {"value": list(self.items)}
        if op in ("PostItem", "PatchItem"):
            if self.fail_at_write == self.writes + 1:
                raise ConnectorError("fictional failure")
            fields = {key[5:]: value for key, value in p.items() if key.startswith("item/")}
            if op == "PostItem":
                self.items.append({"ID": max((item["ID"] for item in self.items), default=0) + 1, **fields})
                result = self.items[-1]
            else:
                result = next(item for item in self.items if item["ID"] == p["id"])
                result.update(fields)
            self.writes += 1
            return dict(result)
        raise AssertionError(op)


def fictional_definition(headers):
    candidate = definition(headers)
    candidate["actions"].pop("Unqualified_source")
    candidate["actions"]["Configuration"]["runAfter"] = {}
    return candidate


class FlowReplayTest(unittest.TestCase):
    def test_paged_snapshot_and_changed_source(self):
        rows = [{"Fictional A": "same", "Fictional B": ""} for _ in range(300)]
        params = {name: "fictional" for name in ("sourceSite", "sourceFile", "excelLocation", "excelDrive", "table", "listSite", "listId")}
        params = {"Workbook mirror configuration (jmow_WorkbookMirrorConfig)": json.dumps(params)}
        wdl = fictional_definition(["Fictional A", "Fictional B"])
        target = FictionalTarget(rows)
        FictionalRun(target, {}, params).block(wdl["actions"])
        self.assertEqual(target.writes, 303)
        self.assertFalse(target.items[1]["SourcePresent"])
        self.assertEqual(next(item for item in target.items if item["SourceOrdinal"] == 300)["Source002"], "")
        self.assertEqual(target.items[0]["Title"], "Row 1")
        target.changed = True  # A new source version with identical values.
        FictionalRun(target, {}, params).block(wdl["actions"])
        self.assertEqual(target.writes, 305)  # Pending and completion marker only.
        self.assertEqual(target.excel_reads, 4)
        FictionalRun(target, {}, params).block(wdl["actions"])
        self.assertEqual(target.writes, 305)
        self.assertEqual(target.excel_reads, 4)  # Matching version takes the fast path.
        self.assertEqual(wdl["triggers"]["Scheduled_refresh"]["recurrence"], {"frequency": "Minute", "interval": 15})
        changed = FictionalTarget(rows, changed=True)
        with self.assertRaises(Terminated):
            FictionalRun(changed, {}, params).block(wdl["actions"])
        self.assertEqual(changed.writes, 0)
        late = FictionalTarget(rows)
        late.change_at = 3
        with self.assertRaises(Terminated):
            FictionalRun(late, {}, params).block(wdl["actions"])
        self.assertEqual(next(item for item in late.items if item["SourceOrdinal"] == 0)["SourceVersion"], "PENDING")

    def test_reorder_insert_change_and_partial_write(self):
        params = {name: "fictional" for name in ("sourceSite", "sourceFile", "excelLocation", "excelDrive", "table", "listSite", "listId")}
        params = {"Workbook mirror configuration (jmow_WorkbookMirrorConfig)": json.dumps(params)}
        wdl = fictional_definition(["Fictional A", "Fictional B"])
        target = FictionalTarget([{"Fictional A": "a", "Fictional B": ""}, {"Fictional A": "b", "Fictional B": ""}])
        FictionalRun(target, {}, params).block(wdl["actions"])
        target.rows = [{"Fictional A": "b", "Fictional B": ""}, {"Fictional A": "a", "Fictional B": "changed"}, {"Fictional A": "b", "Fictional B": ""}]
        target.version = "v3"
        FictionalRun(target, {}, params).block(wdl["actions"])
        active = {item["SourceOrdinal"]: item for item in target.items if item.get("SourcePresent")}
        self.assertEqual([active[i]["Source001"] for i in (1, 2, 3)], ["b", "a", "b"])
        self.assertEqual(active[2]["Source002"], "changed")
        target.rows[1] = {"Fictional A": "a", "Fictional B": "changed again"}
        before = target.writes
        target.version = "single-change"
        FictionalRun(target, {}, params).block(wdl["actions"])
        self.assertEqual(target.writes - before, 3)  # Pending, one row, completion.
        target.rows = target.rows[:1]
        target.version = "v4"
        target.fail_at_write = target.writes + 2
        with self.assertRaises(ConnectorError):
            FictionalRun(target, {}, params).block(wdl["actions"])
        marker = next(item for item in target.items if item["SourceOrdinal"] == 0)
        self.assertEqual(marker["SourceVersion"], "PENDING")
        target.fail_at_write = None
        FictionalRun(target, {}, params).block(wdl["actions"])
        self.assertEqual(marker["SourceVersion"], "COMPLETE:v4")
        self.assertFalse(active[2]["SourcePresent"])
        self.assertFalse(active[3]["SourcePresent"])

    def test_binding_empty_table_duplicates_and_pending_recovery(self):
        config = {name: "fictional" for name in ("sourceSite", "sourceFile", "excelLocation", "excelDrive", "table", "listSite", "listId")}
        def params():
            return {"Workbook mirror configuration (jmow_WorkbookMirrorConfig)": json.dumps(config)}
        wdl = fictional_definition(["Fictional A", "Fictional B"])
        target = FictionalTarget([{"Fictional A": "a", "Fictional B": ""}])
        FictionalRun(target, {}, params()).block(wdl["actions"])
        old_reads = target.excel_reads
        config["table"] = "another fictional table"
        FictionalRun(target, {}, params()).block(wdl["actions"])
        self.assertGreater(target.excel_reads, old_reads)  # Same ETag, changed binding.
        marker = next(item for item in target.items if item["SourceOrdinal"] == 0)
        target.rows = []
        target.version = "v2"
        target.fail_at_write = target.writes + 2
        with self.assertRaises(ConnectorError):
            FictionalRun(target, {}, params()).block(wdl["actions"])
        self.assertEqual(marker["SourceVersion"], "PENDING")
        target.fail_at_write = None
        target.version = "v1"  # Previous ETag must not bypass an interrupted run.
        old_reads = target.excel_reads
        FictionalRun(target, {}, params()).block(wdl["actions"])
        self.assertGreater(target.excel_reads, old_reads)
        self.assertEqual(marker["SourceVersion"], "COMPLETE:v1")
        self.assertFalse(next(item for item in target.items if item["SourceOrdinal"] == 1)["SourcePresent"])
        duplicates = FictionalTarget([{"Fictional A": "a", "Fictional B": ""}])
        duplicates.items.append({"ID": 3, "SourceOrdinal": 1})
        with self.assertRaises(Terminated):
            FictionalRun(duplicates, {}, params()).block(wdl["actions"])
        self.assertEqual(duplicates.writes, 0)

    def test_release_gate_and_periodic_drift_repair(self):
        params = {"Workbook mirror configuration (jmow_WorkbookMirrorConfig)": json.dumps({name: "fictional" for name in ("sourceSite", "sourceFile", "excelLocation", "excelDrive", "table", "listSite", "listId")})}
        target = FictionalTarget([{"Fictional A": "original", "Fictional B": ""}])
        with self.assertRaises(Terminated):
            FictionalRun(target, {}, params).block(definition(["Fictional A", "Fictional B"])["actions"])
        self.assertEqual(target.metadata_reads, 0)
        wdl = fictional_definition(["Fictional A", "Fictional B"])
        FictionalRun(target, {}, params).block(wdl["actions"])
        row = next(item for item in target.items if item["SourceOrdinal"] == 1)
        row["Source001"] = "drift"
        before = target.excel_reads
        FictionalRun(target, {}, params).block(wdl["actions"])
        self.assertEqual(target.excel_reads, before)
        target.now = "2026-11-28T00:00:00+00:00"
        FictionalRun(target, {}, params).block(wdl["actions"])
        self.assertGreater(target.excel_reads, before)
        self.assertEqual(row["Source001"], "original")
        marker = next(item for item in target.items if item["SourceOrdinal"] == 0)
        self.assertEqual(marker["SourceReconciledAt"], target.now)

    def test_projected_capacity_exact_boundary(self):
        wdl = fictional_definition(["Fictional A", "Fictional B"])
        checks = wdl["actions"]["Check_control"]["actions"]["Refresh_if_changed"]["actions"]["Check_complete_and_stable"]["actions"]["Check_unique_ordinals"]["actions"]
        expression = checks["Check_capacity"]["expression"]
        run = FictionalRun(FictionalTarget([]), {}, {})
        for existing, source_count, has_control, allowed in [
            ([], 4999, False, False),
            ([], 4998, False, True),
            (list(range(1, 4999)), 1, True, True),
            (list(range(1, 4999)), 4999, True, False),
        ]:
            run.outputs.update({"Source_ordinals": list(range(1, source_count + 1)),
                                "Mirror_ordinals": existing,
                                "Read_mirror": {"value": [None] * (len(existing) + int(has_control))},
                                "Read_control": {"value": [{}] if has_control else []}})
            self.assertEqual(run.resolve(expression), allowed)

    def test_no_termination_inside_foreach(self):
        def visit(value, inside_loop=False):
            if isinstance(value, dict):
                inside_loop = inside_loop or value.get("type") == "Foreach"
                self.assertFalse(inside_loop and value.get("type") == "Terminate")
                for child in value.values():
                    visit(child, inside_loop)
            elif isinstance(value, list):
                for child in value:
                    visit(child, inside_loop)
        visit(definition(["Fictional A", "Fictional B"]))

    def test_expressions_fit_platform_limit(self):
        wdl = definition([f"Fictional column {i:03d}" for i in range(1, 120)])
        def visit(value):
            if isinstance(value, dict):
                for child in value.values():
                    visit(child)
            elif isinstance(value, list):
                for child in value:
                    visit(child)
            elif isinstance(value, str) and value.startswith("@"):
                self.assertLessEqual(len(value), 8192)
        visit(wdl)


if __name__ == "__main__":
    unittest.main()
