# SPDX-License-Identifier: Apache-2.0
"""Focused regressions for the Frontier gate's format and fail-closed boundaries."""

import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

PATH = Path(__file__).with_name("evaluate-frontier-score.py")
SPEC = importlib.util.spec_from_file_location("frontier_score", PATH)
frontier = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = frontier
SPEC.loader.exec_module(frontier)


class FrontierScoreTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def evidence(self, *packages):
        return {"counts": {check: int(check == frontier.STRUCTURE) for check in frontier.WEIGHTS},
                "packages": [{"id": name, "source": "solution/source"} for name in packages], "findings": []}

    def sarif(self, package, findings, *, compressed=False, successful=True):
        path = self.root / ("frontier-checker-" + package)
        path.mkdir()
        document = {"version": "2.1.0", "runs": [{"tool": {"driver": {"name": "PowerApps Checker"}},
            "invocations": [{"executionSuccessful": successful}], "results": findings}]}
        value = json.dumps(document)
        if compressed:
            with ZipFile(path / "checker-results.zip", "w") as archive:
                archive.writestr("reports/run.sarif", value)
        else:
            (path / "run.sarif").write_text(value, encoding="utf-8")

    def test_clean_checker_and_optional_absence(self):
        self.sarif("solution-001", [], compressed=True)
        report, _, runs = frontier.scorecard_report(self.evidence("solution-001"), self.root, "success", "success")
        self.assertTrue(report["passed"])
        self.assertEqual(report["score"], 100)
        self.assertEqual(report["checks"][2]["status"], "Not applicable")
        self.assertEqual(runs[0]["automationDetails"]["id"], "frontier-checker/solution-001/0/")

    def test_microsoft_high_and_critical_fail_even_with_sarif_warning(self):
        self.sarif("solution-001", [
            {"ruleId": "review-a", "level": "warning", "properties": {"problem.severity": "High"}},
            {"ruleId": "review-b", "level": "warning", "properties": {"IssueSeverity": "Critical"}},
        ])
        report, _, _ = frontier.scorecard_report(self.evidence("solution-001"), self.root, "success", "success")
        self.assertFalse(report["passed"])
        self.assertEqual(report["checks"][1]["status"], "Fail")
        self.assertEqual(report["checks"][1]["counts"]["Critical"], 1)
        self.assertEqual(report["checks"][1]["counts"]["High"], 1)

    def test_missing_second_package_is_unavailable(self):
        self.sarif("solution-001", [])
        report, _, _ = frontier.scorecard_report(
            self.evidence("solution-001", "solution-002"), self.root, "success", "success")
        self.assertFalse(report["passed"])
        self.assertEqual(report["scannedPackages"], 1)
        self.assertEqual(report["checks"][1]["status"], "Unavailable")
        self.assertLess(report["score"], 100)

    def test_explicitly_disabled_checker_is_excluded_from_score(self):
        report, _, runs = frontier.scorecard_report(
            self.evidence("solution-001"), self.root, "success", "skipped", checker_disabled=True)
        self.assertTrue(report["passed"])
        self.assertEqual(report["score"], 100)
        self.assertEqual(report["checks"][1]["status"], "Not applicable")
        self.assertEqual(report["expectedPackages"], 0)
        self.assertEqual(runs, [])
        self.assertIn("Solution Checker coverage · Disabled.", frontier.markdown(report))

    def test_skipped_checker_blocks_when_required(self):
        report, _, _ = frontier.scorecard_report(
            self.evidence("solution-001"), self.root, "success", "skipped")
        self.assertFalse(report["passed"])
        self.assertEqual(report["checks"][1]["status"], "Unavailable")

    def test_disabling_checker_preserves_local_failures(self):
        evidence = self.evidence("solution-001")
        evidence["findings"].append({
            "check": frontier.GOVERNANCE, "severity": "High", "rule": "public-http-trigger",
            "file": "flows/example.definition.json", "detail": "Anonymous trigger",
        })
        for source, state in ((evidence, "success"), (self.evidence("solution-001"), "failure"), ({}, "success")):
            with self.subTest(source=source, state=state):
                report, _, _ = frontier.scorecard_report(
                    source, self.root, state, "skipped", checker_disabled=True)
                self.assertFalse(report["passed"])

    def test_failed_checker_job_and_malformed_report_cannot_pass(self):
        self.sarif("solution-001", [], successful=False)
        report, _, _ = frontier.scorecard_report(
            self.evidence("solution-001"), self.root, "success", "failure", checker_disabled=True)
        self.assertFalse(report["passed"])
        self.assertEqual(report["scannedPackages"], 0)
        self.assertEqual(report["checks"][1]["status"], "Unavailable")
        empty, _, _ = frontier.scorecard_report({}, self.root, "success", "skipped")
        self.assertFalse(empty["passed"])
        self.assertEqual(empty["score"], 0)

    def test_http_trigger_checks_are_scoped_to_http_and_detect_fixed_binding(self):
        trigger = lambda kind, auth: {"type": "Request", "kind": kind, "inputs": {"triggerAuthenticationType": auth}}
        flow = {"properties": {
            "definition": {"triggers": {
                "manual": trigger("Button", None), "trusted": trigger("Http", "AnyUserInMyTenant"),
                "public": trigger("Http", "Anyone"), "unspecified": trigger("Http", None),
            }, "actions": {}},
            "connectionReferences": {
                "instance": {"connectionReferenceLogicalName": "sample_ref",
                             "connectionName": "00000000-0000-0000-0000-000000000001"},
                "parameterized": {"connectionName": "__ENV_SAMPLE_REFERENCE__"},
            },
        }}
        findings = []
        self.assertTrue(frontier.inspect_flow(flow, Path("flows/example.definition.json"), findings))
        self.assertCountEqual([item.rule for item in findings],
            ["public-http-trigger", "unverified-http-trigger", "hardcoded-connection-instance"])

    def test_canvas_checks_formula_heuristics_without_echoing_literals(self):
        file = self.root / "App.pa.yaml"
        file.write_text("""App:
  Properties:
    OnStart: '=Collect(a,b); Collect(a,b); Collect(a,b); Collect(a,b); Collect(a,b); Collect(a,b)'
    Items: '=Filter(FirstN(records, 10), Ready)'
    Other: '=Launch("http://example.invalid")'
""", encoding="utf-8")
        screen = self.root / "Screen.pa.yaml"
        screen.write_text("Screens:\n  Screen:\n    Children:\n" +
                          "".join(f"      - Control{index}: {{Control: Text@1.0}}\n" for index in range(501)), encoding="utf-8")
        findings = []
        frontier.inspect_canvas([file, screen], "canvas/synthetic", findings)
        self.assertCountEqual([f.rule for f in findings], ["hardcoded-power-fx-literal", "delegation-risk",
            "app-onerror", "canvas-control-count", "onstart-collect-count"])
        self.assertNotIn("example.invalid", str(findings))

    def test_connector_transport_and_operation_ids(self):
        findings = []
        action = {"operationId": "GetRecord", "responses": {"200": {}}}
        frontier.inspect_connector({
            "swagger": "2.0", "info": {"title": "Records", "description": "Examples", "version": "1"},
            "host": "example.invalid", "schemes": ["http"],
            "paths": {"/a": {"get": action}, "/b": {"get": action}},
        }, "apiDefinition.swagger.json", findings)
        self.assertTrue({"connector-https", "connector-operation-id"} <= {item.rule for item in findings})

    def test_role_scope_and_empty_relationship_normalization(self):
        findings = []
        frontier.inspect_role(b'<Role><RolePrivilege name="prvDeleteSample" level="Global"/>'
                              b'<RolePrivilege name="prvDeleteOther" level="Basic"/></Role>', "Roles/Sample.xml", findings)
        self.assertEqual([item.rule for item in findings], ["global-sensitive-privilege"])
        file = self.root / "Other" / "Relationships.xml"
        file.parent.mkdir()
        file.write_text("<EntityRelationships/>", encoding="utf-8")
        self.assertEqual(frontier.tree_components(self.root), set())
        file.write_text("<EntityRelationships><Relationship/></EntityRelationships>", encoding="utf-8")
        self.assertEqual(frontier.tree_components(self.root), {"other/relationships.xml"})


if __name__ == "__main__":
    unittest.main()
