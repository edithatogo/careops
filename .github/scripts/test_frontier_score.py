# SPDX-License-Identifier: Apache-2.0
"""Focused regressions for the Frontier gate's format and fail-closed boundaries."""

import importlib.util
import json
from pathlib import Path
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
                                       pac="unused", require_managed=False,
                                       source_commit="a" * 40, created_epoch=0)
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

    def test_actual_archive_receipt_binds_metadata_and_member_inventory(self):
        archive = self.root / "solution-001.zip"
        manifest = (
            '<ImportExportXml><SolutionManifest><UniqueName>Sample</UniqueName>'
            '<Version>1.0.0.0</Version><Managed>0</Managed><RootComponents>'
            '<RootComponent type="1" schemaName="sample"/>'
            '</RootComponents></SolutionManifest></ImportExportXml>'
        )
        package = {"id": archive.stem, "source": "solution/sample", "solution": "Sample",
                   "type": "Unmanaged", "version": "1.0.0.0", "componentCount": 1,
                   "scaffold": False}
        with ZipFile(archive, "w") as output:
            output.writestr("solution.xml", manifest)
            output.writestr("customizations.xml", "<Sample/>")
        sbom = self.root / "solution-001.spdx.json"
        receipt = frontier.package_release_receipt(
            PATH.parents[2], archive, package, "a" * 40, 0, sbom)
        document = json.loads(sbom.read_text())
        self.assertEqual(receipt["fileCount"], 2)
        self.assertEqual(receipt["sourceCommit"], "a" * 40)
        self.assertEqual(receipt["sha256"], document["packages"][0]["checksums"][0]["checksumValue"])
        frontier.verify_release_digest(archive, receipt["sha256"])
        with ZipFile(archive, "a") as output:
            output.writestr("changed.txt", "synthetic")
        with self.assertRaisesRegex(ValueError, "digest"):
            frontier.verify_release_digest(archive, receipt["sha256"])
        with self.assertRaisesRegex(ValueError, "identity"):
            frontier.package_release_receipt(
                PATH.parents[2], archive, {**package, "version": "2.0.0.0"},
                "a" * 40, 0, self.root / "wrong.spdx.json")

    def test_malformed_artifact_inventory_is_controlled_refusal(self):
        archive = self.root / "solution-001.zip"
        with ZipFile(archive, "w") as output:
            output.writestr("solution.xml",
                '<ImportExportXml><SolutionManifest><UniqueName>Sample</UniqueName>'
                '<Version>1.0.0.0</Version><Managed>0</Managed><RootComponents>'
                '<RootComponent type="1" schemaName="sample"/>'
                '</RootComponents></SolutionManifest></ImportExportXml>')
        package = {"id": archive.stem, "solution": "Sample", "version": "1.0.0.0",
                   "type": "Unmanaged", "componentCount": 1, "scaffold": False}
        for malformed in ({"packages": [], "files": []},
                          {"packages": [{"checksums": []}], "files": [{}]},
                          {"packages": [{"checksums": [{"algorithm": "SHA256",
                                                       "checksumValue": "b" * 64}]}], "files": []}):
            destination = self.root / "invalid.spdx.json"
            with self.subTest(case=malformed), patch.object(
                    frontier.runpy, "run_path", return_value={"build": lambda *args: malformed}):
                with self.assertRaisesRegex(ValueError, "Incomplete artifact inventory"):
                    frontier.package_release_receipt(
                        PATH.parents[2], archive, package, "a" * 40, 0, destination)
            self.assertFalse(destination.exists())

    def test_release_receipt_schema_refuses_unbound_or_incomplete_evidence(self):
        evidence = self.evidence("solution-001")
        evidence["sourceCommit"] = "a" * 40
        package = evidence["packages"][0]
        package.update(solution="Sample", type="Unmanaged", version="1.0.0.0",
                       componentCount=1, scaffold=False,
                       release={"sourceCommit": "a" * 40, "createdEpoch": 0,
                                "sha256": "b" * 64, "sbomSha256": "c" * 64, "fileCount": 2,
                                "settings": {"status": "qualified", "sha256": "d" * 64,
                                             "environmentVariables": 1, "connectionReferences": 0}})
        path = self.root / "source.json"
        frontier.write_json(path, evidence)
        self.assertEqual(frontier.validated_source(path), evidence)
        for invalid in ({"sourceCommit": "d" * 40}, {"sha256": "not-a-digest"}, {"fileCount": 0},
                        {"settings": {"status": "not-applicable-scaffold", "sha256": None,
                                      "environmentVariables": 0, "connectionReferences": 0}}):
            with self.subTest(invalid=invalid):
                original = package["release"]
                package["release"] = {**original, **invalid}
                frontier.write_json(path, evidence)
                with self.assertRaises(ValueError):
                    frontier.validated_source(path)
                package["release"] = original
        del package["release"]
        frontier.write_json(path, evidence)
        with self.assertRaises(ValueError):
            frontier.validated_source(path)

    def test_release_preflight_verifies_bytes_and_refuses_unmanaged_promotion(self):
        bundle = self.root / "bundle"
        (bundle / "packs").mkdir(parents=True)
        (bundle / "release").mkdir()
        archive = bundle / "packs" / "solution-001.zip"
        with ZipFile(archive, "w") as output:
            output.writestr("solution.xml",
                '<ImportExportXml><SolutionManifest><UniqueName>Sample</UniqueName>'
                '<Version>1.0.0.0</Version><Managed>0</Managed><RootComponents>'
                '<RootComponent type="1" schemaName="sample"/>'
                '</RootComponents></SolutionManifest></ImportExportXml>')
            output.writestr("customizations.xml", "<Sample/>")
        evidence = self.evidence("solution-001")
        evidence["sourceCommit"] = "a" * 40
        package = evidence["packages"][0]
        package.update(solution="Sample", type="Unmanaged", version="1.0.0.0",
                       componentCount=1, scaffold=False)
        sbom = bundle / "release" / "solution-001.spdx.json"
        settings = bundle / "release" / "solution-001.settings.json"
        raw = b'{"EnvironmentVariables":[],"ConnectionReferences":[]}'
        settings.write_bytes(raw)
        package["release"] = frontier.package_release_receipt(
            PATH.parents[2], archive, package, evidence["sourceCommit"], 0, sbom)
        package["release"]["settings"] = {
            "status": "qualified", "sha256": frontier.hashlib.sha256(raw).hexdigest(),
            "environmentVariables": 0, "connectionReferences": 0}
        source = bundle / "source.json"
        frontier.write_json(source, evidence)
        def verify(stage="dev", revision="a" * 40):
            return frontier.verify_release_bundle(
                PATH.parents[2], bundle, "solution-001", revision, stage)
        result = verify()
        self.assertEqual(result["status"], "offline-package-verified")
        self.assertEqual(result["nativeStatus"], "unverified")
        self.assertFalse(result["deploymentAuthorized"])
        with self.assertRaisesRegex(ValueError, "managed"):
            verify("test")
        with self.assertRaisesRegex(ValueError, "revision"):
            verify(revision="b" * 40)
        for member in (settings, sbom, archive):
            with self.subTest(member=member.name):
                original = member.read_bytes()
                member.write_bytes(original + b"changed")
                with self.assertRaisesRegex(ValueError, "digest"):
                    verify()
                member.write_bytes(original)

    def test_release_preflight_rejects_scaffold_before_native_handoff(self):
        evidence = self.evidence("solution-001")
        evidence["sourceCommit"] = "a" * 40
        evidence["packages"][0].update(
            solution="Sample", type="Unmanaged", version="1.0.0.0",
            componentCount=0, scaffold=True,
            release={"sourceCommit": "a" * 40, "createdEpoch": 0,
                     "sha256": "b" * 64, "sbomSha256": "c" * 64, "fileCount": 1,
                     "settings": {"status": "not-applicable-scaffold", "sha256": None,
                                  "environmentVariables": 0, "connectionReferences": 0}})
        frontier.write_json(self.root / "source.json", evidence)
        with self.assertRaisesRegex(ValueError, "scaffold"):
            frontier.verify_release_bundle(
                PATH.parents[2], self.root.resolve(), "solution-001", "a" * 40, "dev")

    def test_candidate_parity_binds_semantics_not_zip_serialization(self):
        evidence = self.evidence("solution-001")
        evidence["sourceCommit"] = "a" * 40
        package = evidence["packages"][0]
        package.update(solution="Sample", type="Unmanaged", version="1.0.0.0",
                       componentCount=1, scaffold=False,
                       release={"sourceCommit": "a" * 40, "createdEpoch": 0,
                                "sha256": "b" * 64, "sbomSha256": "c" * 64, "fileCount": 2,
                                "settings": {"status": "qualified", "sha256": "d" * 64,
                                             "environmentVariables": 1, "connectionReferences": 0}})
        baseline = frontier.semantic_release_digest(evidence)
        package["release"]["sha256"] = "e" * 64
        package["release"]["sbomSha256"] = "f" * 64
        package["release"]["settings"]["sha256"] = "e" * 64
        self.assertEqual(frontier.semantic_release_digest(evidence), baseline)
        package["release"]["settings"]["environmentVariables"] = 2
        self.assertNotEqual(frontier.semantic_release_digest(evidence), baseline)
        package["release"]["settings"]["environmentVariables"] = 1
        package["componentCount"] = 2
        self.assertNotEqual(frontier.semantic_release_digest(evidence), baseline)
        evidence["packages"].clear()
        with self.assertRaises(ValueError):
            frontier.semantic_release_digest(evidence)

    def test_settings_names_and_connector_identity_match_actual_archive(self):
        archive = self.root / "sample.zip"
        connector = "/providers/Microsoft.PowerApps/apis/shared_sample"
        with ZipFile(archive, "w") as output:
            output.writestr("customizations.xml",
                '<ImportExportXml><connectionreferences><connectionreference '
                'connectionreferencelogicalname="sample_ref"><connectorid>' + connector +
                '</connectorid></connectionreference></connectionreferences></ImportExportXml>')
            output.writestr("environmentvariabledefinitions/sample_variable/environmentvariabledefinition.xml",
                '<environmentvariabledefinition schemaname="sample_variable"/>')
        expected = frontier.settings_expectations(archive)
        neutral = {"EnvironmentVariables": [{"SchemaName": "sample_variable", "Value": ""}],
                   "ConnectionReferences": [{"LogicalName": "sample_ref", "ConnectionId": "",
                                              "ConnectorId": connector}]}
        self.assertEqual(frontier.validate_neutral_settings(json.dumps(neutral).encode(), expected),
                         {"environmentVariables": 1, "connectionReferences": 1})
        cases = [
            {**neutral, "EnvironmentVariables": []},
            {**neutral, "EnvironmentVariables": [{"SchemaName": "sample_variable", "Value": False}]},
            {**neutral, "EnvironmentVariables": neutral["EnvironmentVariables"] * 2},
            {**neutral, "ConnectionReferences": [{"LogicalName": "sample_ref", "ConnectionId": "bound",
                                                  "ConnectorId": connector}]},
            {**neutral, "ConnectionReferences": [{"LogicalName": "sample_ref", "ConnectionId": "",
                                                  "ConnectorId": connector + "_other"}]},
            {**neutral, "Unknown": []},
            {**neutral, "CopilotAgents": [{}]},
        ]
        for invalid in cases:
            with self.subTest(case=invalid):
                with self.assertRaises(ValueError):
                    frontier.validate_neutral_settings(json.dumps(invalid).encode(), expected)
        with self.assertRaises(ValueError):
            frontier.validate_neutral_settings(
                b'{"EnvironmentVariables":[],"EnvironmentVariables":[],"ConnectionReferences":[]}', ({}, {}))

    def test_pac_extended_metadata_is_exact_and_neutral(self):
        archive = self.root / "sample.zip"
        declaration = (
            '<environmentvariabledefinition schemaname="sample_variable">'
            '<displayname default="Sample"><label languagecode="1033" description="Sample"/>'
            '</displayname><isrequired>1</isrequired><type>100000000</type>'
            '</environmentvariabledefinition>')
        with ZipFile(archive, "w") as output:
            output.writestr("environmentvariabledefinitions/sample/environmentvariabledefinition.xml", declaration)
        expected = frontier.settings_expectations(archive)
        item = {"SchemaName": "sample_variable", "Value": "", "DefaultValue": "",
                "Name": {"Default": "Sample", "ByLcid": {"1033": "Sample"}},
                "TypeId": 100000000, "IsRequired": True}
        def validate(value):
            return frontier.validate_neutral_settings(json.dumps({
                "EnvironmentVariables": [value], "ConnectionReferences": []}).encode(), expected)
        self.assertEqual(validate(item), {"environmentVariables": 1, "connectionReferences": 0})
        for invalid in ({"DefaultValue": "bound"}, {"TypeId": True}, {"TypeId": 100000001},
                        {"IsRequired": 1}, {"IsRequired": False},
                        {"Name": {"Default": "Other", "ByLcid": {"1033": "Sample"}}},
                        {"UnknownField": ""}):
            with self.subTest(case=invalid), self.assertRaises(ValueError):
                validate({**item, **invalid})
        bound = self.root / "bound.zip"
        with ZipFile(bound, "w") as output:
            output.writestr("environmentvariabledefinitions/sample/environmentvariabledefinition.xml",
                            declaration.replace("</environmentvariabledefinition>",
                                                "<defaultvalue>bound</defaultvalue></environmentvariabledefinition>"))
        with self.assertRaisesRegex(ValueError, "nonempty default"):
            frontier.settings_expectations(bound)

    def test_settings_generation_refuses_bound_output_without_retaining_it(self):
        archive = self.root / "sample.zip"
        with ZipFile(archive, "w") as output:
            output.writestr("customizations.xml",
                '<ImportExportXml><environmentvariabledefinitions><environmentvariabledefinition '
                'schemaname="sample_variable"/></environmentvariabledefinitions></ImportExportXml>')
        destination = self.root / "settings.json"
        def generate(command, log):
            Path(command[-1]).write_text(
                '{"EnvironmentVariables":[{"SchemaName":"sample_variable","Value":"bound"}],'
                '"ConnectionReferences":[]}')
        with patch.object(frontier, "run_pac", side_effect=generate):
            with self.assertRaises(ValueError):
                frontier.generate_package_settings("pac", archive, destination, self.root / "settings.log")
        self.assertFalse(destination.exists())
        self.assertEqual({item.name for item in self.root.iterdir()}, {"sample.zip"})

    def test_settings_diagnostics_do_not_echo_values_or_unknown_keys(self):
        neutral = {"EnvironmentVariables": [], "ConnectionReferences": []}
        malformed = {**neutral, "EnvironmentVariables": [
            {"SchemaName": "sample", "unexpected_sample_key": "sample-content"}]}
        with self.assertRaisesRegex(ValueError, "EnvironmentVariables setting fields differ") as result:
            frontier.validate_neutral_settings(json.dumps(malformed).encode(), ({"sample": None}, {}))
        self.assertNotIn("unexpected_sample_key", str(result.exception))
        self.assertNotIn("sample-content", str(result.exception))
        bound = {**neutral, "EnvironmentVariables": [{"SchemaName": "sample", "Value": "sample-content"}]}
        with self.assertRaisesRegex(ValueError, "EnvironmentVariables binding is not empty") as result:
            frontier.validate_neutral_settings(json.dumps(bound).encode(), ({"sample": None}, {}))
        self.assertNotIn("sample-content", str(result.exception))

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
