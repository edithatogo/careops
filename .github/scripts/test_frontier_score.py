# SPDX-License-Identifier: Apache-2.0
"""Focused regressions for the Frontier gate's format and fail-closed boundaries."""

import hashlib
import importlib.util
import json
from pathlib import Path
import runpy
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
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
        expected = {name: "solution/" + name.removesuffix("_managed") for name in packages}
        counts = dict.fromkeys(frontier.WEIGHTS, 0)
        counts[frontier.STRUCTURE] = len(set(expected.values()))
        return {"counts": counts,
                "packages": [{"id": name, "source": source} for name, source in expected.items()],
                "expectedPackageSources": expected, "findings": []}

    def test_offline_gate_refuses_incomplete_inventory(self):
        missing = self.evidence("solution-001", "solution-001_managed")
        missing["packages"].pop()
        misplaced = self.evidence("solution-001", "solution-002")
        misplaced["packages"][1]["source"] = misplaced["packages"][0]["source"]
        duplicate = self.evidence("solution-001")
        duplicate["packages"].append(dict(duplicate["packages"][0]))
        for evidence in (self.evidence(), missing, misplaced, duplicate):
            with self.subTest(evidence=evidence):
                report, _, _ = frontier.scorecard_report(
                    evidence, self.root, "success", "skipped", checker_disabled=True)
                self.assertFalse(report["passed"])
                self.assertEqual(report["checks"][0]["status"], "Unavailable")

    def test_reviewed_roots_cannot_silently_disappear_or_expand(self):
        profiles = {"solution/a": {"mode": "2", "scaffold": False}}
        frontier.validate_solution_roots([Path("solution/a")], profiles)
        for roots in ([], [Path("solution/a"), Path("solution/b")]):
            with self.assertRaises(ValueError):
                frontier.validate_solution_roots(roots, profiles)
        self.assertEqual(frontier.expected_package_ids(1, "2", False),
                         ["solution-001", "solution-001_managed"])
        self.assertEqual(frontier.expected_package_ids(1, "2", True), ["solution-001_managed"])
        self.assertEqual(frontier.expected_package_ids(1, "0", True), [])

    def test_invalid_inventory_produces_unavailable_evidence_without_packing(self):
        profile_path = Path("portfolio/power-platform-alm.json")
        manifest_path = Path("solution/a/Other/Solution.xml")
        (self.root / profile_path.parent).mkdir()
        for index, content in enumerate(("{", "{}", '{"offlineQualification":{}}',
                                         '{"offlineQualification":{"solution/a":{"mode":[],"scaffold":false}}}')):
            with self.subTest(case=index):
                (self.root / profile_path).write_text(content)
                args = SimpleNamespace(root=self.root, output=self.root / f"evidence-{index}",
                                       pac="unused", require_managed=False)
                with (patch.object(frontier, "tracked_files", return_value=[profile_path, manifest_path]),
                      patch.object(frontier, "pack_solution") as pack,
                      patch.object(frontier, "github_output") as output):
                    frontier.source_inspection(args)
                pack.assert_not_called()
                evidence = frontier.validated_source(args.output / "source.json")
                self.assertFalse(evidence["packages"])
                self.assertEqual(evidence["findings"][0]["rule"], "solution-inventory")
                output.assert_called_once_with({"packages-ready": "false", "matrix": '{"include":[]}'})
                report, _, _ = frontier.scorecard_report(
                    evidence, self.root, "success", "skipped", checker_disabled=True)
                self.assertFalse(report["passed"])
                self.assertEqual(report["checks"][0]["status"], "Unavailable")

    def test_missing_comparator_is_reported_as_a_controlled_failure(self):
        helper = self.root / "modules/careops-costing/powerplatform/scripts/compare_solution_packages.py"
        helper.parent.mkdir(parents=True)
        helper.write_text("# Synthetic module with no comparator export.\n")
        stage, unpack = self.root / "source", self.root / "unpacked"
        for folder in (stage, unpack):
            folder.mkdir()
            (folder / "sample.xml").write_text("<Sample/>")
        with self.assertRaisesRegex(ValueError, "XML comparator unavailable"):
            frontier.compare_component_contents(self.root.resolve(), stage, unpack)

    def test_round_trip_checks_content_not_just_path_inventory(self):
        stage, unpack = self.root / "source", self.root / "unpacked"
        stage.mkdir()
        unpack.mkdir()
        (stage / "entity.xml").write_text('<Entity a="1" b="2"><Name>Sample</Name></Entity>')
        (unpack / "entity.xml").write_text('<Entity b="2" a="1">\n<Name>Sample</Name>\n</Entity>')
        (stage / "flow.json").write_text('{"enabled":false,"name":"Sample"}')
        (unpack / "flow.json").write_text('{"name":"Sample","enabled":false}')
        (stage / "asset.bin").write_bytes(b"abc")
        (unpack / "asset.bin").write_bytes(b"abc")
        frontier.compare_component_contents(PATH.parents[2], stage, unpack)
        (unpack / "flow.json").write_text('{"name":"Sample","enabled":true}')
        with self.assertRaisesRegex(ValueError, "component content"):
            frontier.compare_component_contents(PATH.parents[2], stage, unpack)
        (unpack / "flow.json").write_text('{"name":"Sample","enabled":false}')
        (unpack / "entity.xml").write_text('<Entity b="2" a="1"><Name>Changed</Name></Entity>')
        with self.assertRaisesRegex(ValueError, "component content"):
            frontier.compare_component_contents(PATH.parents[2], stage, unpack)
        (unpack / "entity.xml").write_text('<Entity b="2" a="1"><Name>Sample</Name></Entity>')
        (unpack / "asset.bin").write_bytes(b"xyz")
        with self.assertRaisesRegex(ValueError, "component content"):
            frontier.compare_component_contents(PATH.parents[2], stage, unpack)

    def test_manifest_normalization_preserves_dependency_and_component_semantics(self):
        stage, unpack = self.root / "source", self.root / "unpacked"
        for folder in (stage, unpack):
            (folder / "Other").mkdir(parents=True)
        before = stage / "Other" / "Solution.xml"
        after = unpack / "Other" / "Solution.xml"
        prefix = '<ImportExportXml><SolutionManifest><UniqueName>Sample</UniqueName><RootComponents>'
        first = '<RootComponent type="1" schemaName="a" behavior="0"/>'
        second = '<RootComponent type="1" schemaName="b" behavior="0"/>'
        suffix = '</RootComponents>'
        end = '</SolutionManifest></ImportExportXml>'
        before.write_text(prefix + first + second + suffix + '<MissingDependencies/>' + end)
        after.write_text(prefix + second + first + suffix + end)
        frontier.compare_component_contents(PATH.parents[2], stage, unpack)
        after.write_text(prefix + second.replace('behavior="0"', 'behavior="1"') + first + suffix + end)
        with self.assertRaisesRegex(ValueError, "component content"):
            frontier.compare_component_contents(PATH.parents[2], stage, unpack)
        after.write_text(prefix + second + first + suffix + '<MissingDependencies><MissingDependency/></MissingDependencies>' + end)
        with self.assertRaisesRegex(ValueError, "component content"):
            frontier.compare_component_contents(PATH.parents[2], stage, unpack)

    def release_fixture(self, *, actual_mode="1"):
        source = self.root / "source-manifest.xml"
        template = (
            '<ImportExportXml><SolutionManifest><UniqueName>ExampleSolution</UniqueName>'
            '<Version>1.2.3.4</Version><Managed>{mode}</Managed><RootComponents>'
            '<RootComponent type="380" schemaName="example_Setting" behavior="0"/>'
            '</RootComponents></SolutionManifest></ImportExportXml>'
        )
        source.write_text(template.format(mode="2"))
        package = self.root / "solution-001_managed.zip"
        with ZipFile(package, "w") as archive:
            archive.writestr("solution.xml", template.format(mode=actual_mode))
            archive.writestr("customizations.xml", "<Customizations/>")
            archive.writestr("environmentvariabledefinitions/example_Setting/environmentvariabledefinition.xml",
                             "<EnvironmentVariableDefinition/>")
        settings = {"EnvironmentVariables": [{"SchemaName": "example_Setting", "Value": ""}],
                    "ConnectionReferences": [], "CopilotAgents": []}
        return source, package, settings

    def test_release_receipt_binds_actual_zip_manifest_settings_and_spdx(self):
        source, package, settings = self.release_fixture()
        output = self.root / "release"
        output.mkdir()
        builder = runpy.run_path(str(PATH.parents[2] / "portfolio-scripts/artifact_sbom.py"))["build"]

        def runner(command, log):
            self.assertEqual(command[1:4], ["solution", "create-settings", "--solution-zip"])
            self.assertEqual(Path(command[4]), package)
            Path(command[6]).write_text(json.dumps(settings))

        receipt = frontier.package_release_receipt(
            package, source, "ExampleSolution", "Managed", "a" * 40, 1700000000,
            output, "pac", builder, runner=runner)
        self.assertEqual(receipt["sourceCommit"], "a" * 40)
        self.assertEqual(receipt["version"], "1.2.3.4")
        self.assertEqual(receipt["rootComponents"], 1)
        self.assertFalse(receipt["scaffold"])
        self.assertFalse(receipt["nativeQualified"])
        self.assertEqual(receipt["packageSha256"], hashlib.sha256(package.read_bytes()).hexdigest())
        for suffix, key in (("settings.json", "settingsSha256"), ("spdx.json", "sbomSha256")):
            path = output / (package.stem + "." + suffix)
            self.assertEqual(receipt[key], hashlib.sha256(path.read_bytes()).hexdigest())
        sbom = json.loads((output / (package.stem + ".spdx.json")).read_text())
        self.assertEqual(sbom["packages"][0]["checksums"][0]["checksumValue"], receipt["packageSha256"])
        self.assertEqual(len(sbom["files"]), 3)

    def test_release_receipt_refuses_wrong_variant_and_changed_package(self):
        source, package, settings = self.release_fixture(actual_mode="0")
        output = self.root / "release"
        output.mkdir()
        builder = runpy.run_path(str(PATH.parents[2] / "portfolio-scripts/artifact_sbom.py"))["build"]

        def runner(command, log):
            self.fail("Wrong package identity must be refused before settings generation")

        with self.assertRaisesRegex(ValueError, "identity"):
            frontier.package_release_receipt(
                package, source, "ExampleSolution", "Managed", "a" * 40, 1700000000,
                output, "pac", builder, runner=runner)
        source, package, settings = self.release_fixture()

        def mutate(command, log):
            Path(command[6]).write_text(json.dumps(settings))
            with package.open("ab") as stream:
                stream.write(b"synthetic change")

        with self.assertRaisesRegex(ValueError, "bytes changed"):
            frontier.package_release_receipt(
                package, source, "ExampleSolution", "Managed", "a" * 40, 1700000000,
                output, "pac", builder, runner=mutate)

    def test_settings_reject_bindings_unknown_members_duplicate_keys_and_missing_names(self):
        expected = {"EnvironmentVariables": {"example_setting"}, "ConnectionReferences": set()}
        valid = {"EnvironmentVariables": [{"SchemaName": "example_Setting", "Value": ""}],
                 "ConnectionReferences": []}
        frontier.validate_neutral_settings(json.dumps(valid), expected)
        invalid = [
            {"EnvironmentVariables": [{"SchemaName": "example_Setting", "Value": "synthetic"}],
             "ConnectionReferences": []},
            {"EnvironmentVariables": [], "ConnectionReferences": []},
            {"EnvironmentVariables": [{"SchemaName": "unknown_Setting", "Value": ""}],
             "ConnectionReferences": []},
            {**valid, "CopilotAgents": [{"Name": "sample"}]},
            {**valid, "EnvironmentVariables": valid["EnvironmentVariables"] * 2},
            {**valid, "Unexpected": []},
        ]
        for payload in invalid:
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                frontier.validate_neutral_settings(json.dumps(payload), expected)
        with self.assertRaises(ValueError):
            frontier.validate_neutral_settings(
                '{"EnvironmentVariables":[],"EnvironmentVariables":[],"ConnectionReferences":[]}', expected)

    def test_connection_reference_requires_reviewed_name_and_empty_binding(self):
        expected = {"EnvironmentVariables": set(), "ConnectionReferences": {"example_connection"}}
        row = {"LogicalName": "example_Connection", "ConnectionId": "",
               "ConnectorId": "/providers/Microsoft.PowerApps/apis/shared_example"}
        valid = {"EnvironmentVariables": [], "ConnectionReferences": [row]}
        frontier.validate_neutral_settings(json.dumps(valid), expected)
        for changed in ({**row, "ConnectionId": "synthetic-binding"},
                        {**row, "ConnectorId": "https://example.invalid"},
                        {**row, "LogicalName": "unknown_Connection"}):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                frontier.validate_neutral_settings(
                    json.dumps({**valid, "ConnectionReferences": [changed]}), expected)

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
