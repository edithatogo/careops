"""Offline contract tests for the Power BI release. No tenant or data-source calls."""

import base64
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch
from uuid import uuid4

import yaml
from test_pbi_lint import ROOT, fixture, write_json

import deploy
import pbi_project
import pbi_service
import run_dax_tests as dax


def uid():
    return str(uuid4())


def response(status, body=None, headers=None):
    return Mock(status_code=status, headers=headers or {}, json=Mock(return_value=body))


def table(*rows):
    return {"results": [{"tables": [{"rows": list(rows)}]}]}


class Promotion(unittest.TestCase):
    def test_release_target(self):
        workflow = yaml.safe_load((ROOT / ".github/workflows/pbi-cd-deploy.yml").read_text(encoding="utf-8"))
        self.assertEqual(workflow["on"]["workflow_dispatch"]["inputs"]["through"]["default"], "dev")
        selector, = workflow["jobs"]["target"]["steps"]
        self.assertEqual(selector["env"], {"MANUAL_TARGET": "${{ inputs.through }}",
                                           "AUTOMATIC_TARGET": "${{ vars.PBIP_AUTO_PROMOTE_THROUGH }}"})
        cases = [
            ("", "", "prod"), ("", "dev", "dev"), ("", "uat", "uat"), ("", "prod", "prod"),
            ("dev", "prod", "dev"), ("uat", "dev", "uat"), ("prod", "dev", "prod"),
            ("", "invalid", None), ("prod\nother=value", "", None),
        ]
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "output"
            summary = Path(directory) / "summary"
            for manual, automatic, expected in cases:
                with self.subTest(manual=manual, automatic=automatic):
                    output.write_text("")
                    summary.write_text("")
                    env = {"MANUAL_TARGET": manual, "AUTOMATIC_TARGET": automatic,
                           "GITHUB_OUTPUT": str(output), "GITHUB_STEP_SUMMARY": str(summary)}
                    run = subprocess.run(
                        ["/bin/bash", "--noprofile", "--norc", "-s"], input=selector["run"],
                        env=env, cwd=directory, capture_output=True, text=True, check=False,
                    )
                    if expected is None:
                        self.assertNotEqual(run.returncode, 0)
                        self.assertEqual(output.read_text(), "")
                    else:
                        self.assertEqual(run.returncode, 0, run.stderr)
                        self.assertEqual(output.read_text(), f"through={expected}\n")
                        self.assertIn(f"**{expected}**", summary.read_text())

    def test_release_calls_match_the_pinned_workflow_contracts(self):
        directory = ROOT / ".github/workflows"
        release = yaml.safe_load((directory / "pbi-cd-deploy.yml").read_text(encoding="utf-8"))
        stages = release["jobs"]
        self.assertEqual(set(release["on"]), {"push", "workflow_dispatch"})
        self.assertEqual(release["on"]["push"]["branches"], ["main"])
        self.assertEqual(release["permissions"], {"contents": "read"})
        self.assertNotIn("env", release)
        self.assertEqual(set(stages), {"target", "validate", "publish", "dev", "uat", "prod"})
        self.assertEqual(stages["validate"]["needs"], "target")
        self.assertEqual(stages["uat"]["needs"], ["target", "dev"])
        self.assertEqual(stages["uat"]["if"],
                         "needs.target.outputs.through == 'uat' || needs.target.outputs.through == 'prod'")
        self.assertEqual(stages["prod"]["needs"], ["target", "uat"])
        self.assertEqual(stages["prod"]["if"], "needs.target.outputs.through == 'prod'")
        # A PR-only commit can exist locally and disappear after a squash merge.
        # Both CI callers fetch full history. Check the published base, not the test merge.
        published = "HEAD"
        event = os.environ.get("GITHUB_EVENT_NAME")
        if event in {"pull_request", "merge_group"}:
            payload = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
            published = (payload["pull_request"]["base"]["sha"] if event == "pull_request"
                         else payload["merge_group"]["base_sha"])
            self.assertRegex(published, r"^[0-9a-f]{40}\Z")
        calls = {
            "validate": ("pbi-ci-pr.yml", {"require_projects": True}, {"require_projects": "boolean"}),
            "uat": ("pbi-cd-stage.yml", {"target": "uat"}, {"target": "string"}),
            "prod": ("pbi-cd-stage.yml", {"target": "prod"}, {"target": "string"}),
        }
        for name, (filename, arguments, types) in calls.items():
            with self.subTest(job=name):
                job = stages[name]
                path, delimiter, revision = job["uses"].partition("@")
                self.assertEqual(path + delimiter, f"edithatogo/careops/.github/workflows/{filename}@")
                self.assertRegex(revision, r"^[0-9a-f]{40}\Z")
                ancestry = subprocess.run(
                    ["git", "merge-base", "--is-ancestor", revision, published], cwd=ROOT, check=False,
                )
                self.assertEqual(ancestry.returncode, 0,
                                 f"Pin {filename} to a commit in published base history (full checkout required)")
                pinned = subprocess.check_output(
                    ["git", "show", f"{revision}:.github/workflows/{filename}"], cwd=ROOT,
                )
                self.assertTrue(pinned == (directory / filename).read_bytes(),
                                f"Repin {filename} to its current reviewed definition")
                callee = yaml.safe_load(pinned)["on"]["workflow_call"]
                self.assertEqual({key: spec["type"] for key, spec in callee["inputs"].items()}, types)
                self.assertEqual(job["with"], arguments)
                self.assertNotIn("secrets", job)
                self.assertNotIn("secrets", callee)

        # The published stage is the reviewed template for both direct dev jobs.
        # Only their environment, main guard, display names and dependencies differ.
        template = yaml.safe_load((directory / "pbi-cd-stage.yml").read_bytes())["jobs"]
        auth = {"AZURE_CLIENT_ID", "AZURE_TENANT_ID", "AZURE_CLIENT_SECRET"}
        for name, source, dependency in (("publish", "publish", "validate"), ("dev", "dax", "publish")):
            with self.subTest(dev_job=name):
                expected = template[source]
                expected["name"] = "dev / " + expected["name"]
                expected["needs"] = dependency
                expected["if"] = "github.ref == 'refs/heads/main' && github.ref_protected"
                expected["environment"] = "dev"
                expected["steps"][-1]["env"]["TARGET"] = "dev"
                self.assertEqual(stages[name], expected)
                keys = auth | ({"WORKFORCE_SOURCE_SITE", "WORKFORCE_SOURCE_FOLDER"} if name == "publish" else set())
                for key in keys:
                    self.assertEqual(stages[name]["steps"][-1]["env"][key], "${{ secrets." + key + " }}")
                self.assertEqual(json.dumps(stages[name]).count("secrets."), len(keys))
        self.assertEqual(stages["dev"]["steps"][-1]["env"].get("REFRESH_RECEIPT"),
                         "${{ needs.publish.outputs.receipt }}")

    def test_missing_dev_identity_stops_before_authentication(self):
        identity = {name: uid() for name in ("AZURE_TENANT_ID", "AZURE_CLIENT_ID", "AZURE_CLIENT_SECRET")}
        for missing in identity:
            with (self.subTest(missing=missing), patch.dict(os.environ, {**identity, missing: ""}, clear=True),
                  patch("azure.identity.ClientSecretCredential") as credential):
                with self.assertRaisesRegex(ValueError, missing):
                    with pbi_service.power_bi():
                        self.fail("An incomplete identity must stop the publisher")
                credential.assert_not_called()


class Discovery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.report, self.model, _, _ = fixture(self.root)

    def test_multiple_projects_and_shared_model(self):
        other, _, _, _ = fixture(self.root / "other solution", "Second")
        write_json(other / "definition.pbir", {"datasetReference": {"byPath": {"path": "../../Workforce.SemanticModel"}}})
        project = pbi_project.discover(self.root)
        self.assertEqual([m.name for m in project.models], ["Workforce", "Second"])
        self.assertEqual(project.bindings[other].path, self.model)

    def test_rule_engine_requires_an_absolute_executable_and_passes_literal_arguments(self):
        with patch.dict(os.environ, {"PBI_INSPECTOR": "PBIRInspectorCLI.exe"}):
            with self.assertRaisesRegex(ValueError, "absolute path"):
                pbi_project.run_rule_engine(self.report, "Report")
        program = Path(sys.executable).resolve()
        with patch.dict(os.environ, {"PBI_INSPECTOR": str(program)}):
            with patch("pbi_project.subprocess.run", return_value=response(0)) as invoke:
                pbi_project.run_rule_engine(self.report, "Report", capture=True, timeout=90)
        invoke.assert_called_once_with(
            [str(program), "-fabricitem", str(self.report), "-rules",
             str(ROOT / "linting/inspector-rules.json"), "-formats", "GitHub"],
            cwd=program.parent, shell=False, check=False, timeout=90, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )

    def test_missing_and_remote_dependencies(self):
        with self.assertRaises(ValueError):
            pbi_project.discover(self.root / "absent")
        write_json(self.report / "definition.pbir", {"datasetReference": {"byConnection": {}}})
        with self.assertRaisesRegex(ValueError, "byPath"):
            pbi_project.discover(self.root)
        write_json(self.report / "definition.pbir", {"datasetReference": {"byPath": {"path": "../../Other.SemanticModel"}}})
        with self.assertRaisesRegex(ValueError, "discovered"):
            pbi_project.discover(self.root)

    def test_no_unlinted_or_ambiguous_items(self):
        write_json(self.root / "Ghost/.platform", {"metadata": {"type": "SemanticModel"}})
        with self.assertRaisesRegex(ValueError, "suffix"):
            pbi_project.discover(self.root)
        (self.root / "Ghost/.platform").unlink()
        second, _, _, _ = fixture(self.root / "nested", "Second")
        platform = pbi_project.object_file(second / ".platform")
        platform["metadata"]["displayName"] = "workforce"
        write_json(second / ".platform", platform)
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            pbi_project.discover(self.root)

    def test_missing_registered_theme(self):
        (self.report / "StaticResources/RegisteredResources/fluent2-corporate.json").unlink()
        with self.assertRaises(FileNotFoundError):
            pbi_project.discover(self.root)

    def test_parameter_bindings_are_scoped_and_check_all_stages(self):
        project = pbi_project.discover(self.root)
        path = self.model / "definition/expressions.tmdl"
        path.write_text('expression Database = "__PBI_SQL_DATABASE__"\nexpression Workspace = "__PBI_WORKSPACE_ID__"\n')
        rules = yaml.safe_load((ROOT / "parameter.yml").read_text())
        for env in deploy.STAGES:
            with self.subTest(env=env), patch.dict(os.environ, {"SQL_DATABASE": f"warehouse_{env}"}):
                active = deploy.parameter_plan(project, rules, env)["find_replace"]
                self.assertEqual([entry["replace_value"][env] for entry in active], ["$ENV:SQL_DATABASE", "$workspace.$id"])
        with patch.dict(os.environ, {"SQL_DATABASE": ""}), self.assertRaisesRegex(ValueError, "SQL_DATABASE"):
            deploy.parameter_plan(project, rules, "uat")
        path.write_text('expression Database = "__PBI_UNKNOWN__"\n')
        with self.assertRaisesRegex(ValueError, "Missing parameter mappings"):
            deploy.parameter_plan(project, rules, "prod")

    def test_workforce_sharepoint_bindings(self):
        rules = yaml.safe_load((ROOT / "parameter.yml").read_text())
        project = pbi_project.discover(ROOT / "src" / "Workforce")
        for stage in deploy.STAGES:
            bindings = {"WORKFORCE_SOURCE_SITE": f"https://example.sharepoint.com/sites/{stage}",
                        "WORKFORCE_SOURCE_FOLDER": f"Workforce {stage}"}
            with self.subTest(stage=stage), patch.dict(os.environ, bindings):
                active = deploy.parameter_plan(project, rules, stage)["find_replace"]
                self.assertEqual({rule["replace_value"][stage] for rule in active},
                                 {"$ENV:WORKFORCE_SOURCE_SITE", "$ENV:WORKFORCE_SOURCE_FOLDER"})
        for name, value in [("WORKFORCE_SOURCE_SITE", ""), ("WORKFORCE_SOURCE_FOLDER", ""),
                            ("WORKFORCE_SOURCE_SITE", "https://example.org/sites/dev"),
                            ("WORKFORCE_SOURCE_SITE", "https://example.sharepoint.com/sites/dev?token=fixture"),
                            ("WORKFORCE_SOURCE_FOLDER", "../folder")]:
            with (self.subTest(name=name, value=value), patch.dict(os.environ, {**bindings, name: value}),
                  self.assertRaisesRegex(ValueError, name)):
                deploy.parameter_plan(project, rules, "dev")

    def test_fabric_arguments_and_post_publish_ids(self):
        project = pbi_project.discover(self.root)
        file = self.model / "definition/expressions.tmdl"
        file.write_text('expression Warehouse = "__PBI_LAKEHOUSE_ID__"')
        service = SimpleNamespace(workspace=uid(), credential=object())
        model_id, report_id = uid(), uid()
        calls = []

        def workspace(**kwargs):
            self.assertEqual(kwargs["repository_directory"], str(self.root))
            self.assertEqual(kwargs["environment"], "uat")
            self.assertEqual(kwargs["item_type_in_scope"], ["SemanticModel", "Report"])
            self.assertIs(kwargs["token_credential"], service.credential)
            self.assertFalse(kwargs["skip_parameterization"])
            plan = yaml.safe_load(Path(kwargs["parameter_file_path"]).read_text())
            self.assertEqual(plan["find_replace"][0]["replace_value"]["uat"], "$ENV:LAKEHOUSE_ID")
            return SimpleNamespace(repository_items={"SemanticModel": {"Workforce": SimpleNamespace(guid=model_id)},
                                                     "Report": {"Workforce": SimpleNamespace(guid=report_id)}})
        library = SimpleNamespace(FabricWorkspace=workspace, append_feature_flag=calls.append,
                                  publish_all_items=lambda workspace: calls.append("publish"))
        with patch.dict(sys.modules, {"fabric_cicd": library}), patch.dict(os.environ, {"LAKEHOUSE_ID": uid()}):
            ids = deploy.publish(project, self.root, "uat", service, ROOT / "parameter.yml")
        self.assertEqual(calls, ["enable_environment_variable_replacement", "disable_workspace_folder_publish", "publish"])
        self.assertEqual(ids, {self.model: model_id, self.report: report_id})
        web = Mock()
        web.item.side_effect = [{"id": model_id, "name": "Workforce"},
                                {"id": report_id, "name": "Workforce", "datasetId": uid()}]
        with self.assertRaisesRegex(RuntimeError, "binding mismatch"):
            deploy.verify_and_refresh(web, project, ids)
        web.refresh.assert_not_called()
        web.item.side_effect = [{"id": model_id, "name": "Workforce"},
                                {"id": report_id, "name": "Workforce", "datasetId": model_id}]
        web.refresh.return_value = uid()
        binding = {"id": uid()}
        self.assertEqual(deploy.verify_and_refresh(web, project, ids, {self.model: binding})["Workforce"]["id"], model_id)
        web.bind_connection.assert_called_once_with(model_id, binding)
        web.refresh.assert_called_once_with(model_id, standard=False)
        self.assertEqual([call[0] for call in web.method_calls][-2:], ["bind_connection", "refresh"])

    def test_rest_publisher_uses_returned_model_id_and_updates_the_existing_report(self):
        project = pbi_project.discover(self.root)
        workspace, model_id, report_id, operation = [uid() for _ in range(4)]
        tmdl = self.model / "definition/expressions.tmdl"
        source = 'expression Database = "__PBI_SQL_DATABASE__"\nexpression Workspace = "__PBI_WORKSPACE_ID__"'
        tmdl.write_text(source, encoding="utf-8")
        write_json(self.model / ".pbi/localSettings.json", {"local": "fixture"})
        service = pbi_service.Service(workspace, Mock(), Mock())
        service.wait_for_read = Mock()
        service.request = Mock(side_effect=[
            response(200, {"value": [], "continuationToken": "next-page"}),
            response(200, {"value": [{
                "id": report_id, "type": "Report", "displayName": "Workforce", "workspaceId": workspace,
            }]}),
            response(202, headers={"x-ms-operation-id": operation, "Retry-After": "1",
                                   "Location": f"{pbi_service.FABRIC}/v1/operations/{operation}"}),
            response(429),
            response(200, {"status": "Succeeded"}),
            response(200, {"id": model_id, "type": "SemanticModel",
                           "displayName": "Workforce", "workspaceId": workspace}),
            response(200),
        ])
        with patch.dict(os.environ, {"SQL_DATABASE": "uat_fictional"}):
            ids = deploy.publish(project, self.root, "uat", service, ROOT / "parameter.yml", backend="rest")
        self.assertEqual(ids, {self.model: model_id, self.report: report_id})
        calls = service.request.call_args_list
        collection = f"workspaces/{workspace}/items"
        self.assertEqual([c.args for c in calls], [
            ("GET", collection), ("GET", collection), ("POST", collection),
            ("GET", f"operations/{operation}"), ("GET", f"operations/{operation}"),
            ("GET", f"operations/{operation}/result"), ("POST", f"{collection}/{report_id}/updateDefinition"),
        ])
        self.assertTrue(all(c.kwargs["fabric"] for c in calls))
        self.assertEqual(calls[1].kwargs["params"], {"continuationToken": "next-page"})
        definitions = [c.kwargs["json"]["definition"] for c in calls if c.args[0] == "POST"]
        self.assertEqual([payload["format"] for payload in definitions], ["TMDL", "PBIR"])
        model_parts, report_parts = [
            {part["path"]: base64.b64decode(part["payload"]) for part in payload["parts"]}
            for payload in definitions
        ]
        self.assertNotIn(".pbi/localSettings.json", model_parts)
        self.assertEqual(model_parts["definition/expressions.tmdl"].decode(),
                         f'expression Database = "uat_fictional"\nexpression Workspace = "{workspace}"')
        self.assertEqual(json.loads(report_parts["definition.pbir"])["datasetReference"],
                         {"byConnection": {"connectionString": f"semanticmodelid={model_id}"}})
        self.assertIn("StaticResources/RegisteredResources/fluent2-corporate.json", report_parts)
        self.assertEqual(tmdl.read_text(encoding="utf-8"), source)

    def test_rest_publisher_rejects_a_different_write_operation(self):
        project = pbi_project.discover(self.root)
        service = pbi_service.Service(uid(), Mock(), Mock())
        service.request = Mock(return_value=response(202, headers={
            "x-ms-operation-id": uid(), "Location": f"{pbi_service.FABRIC}/v1/operations/{uid()}",
        }))
        with self.assertRaisesRegex(RuntimeError, "did not match"):
            service.publish_fabric_item(project.models[0], {"format": "TMDL", "parts": []})
        self.assertEqual(service.request.call_count, 1)

    def test_sharepoint_connection_is_scoped_to_source_models(self):
        fixture(self.root / "second", "Ledger")
        project = pbi_project.discover(self.root)
        (self.model / "definition/expressions.tmdl").write_text('expression Site = "__PBI_SHAREPOINT_SITE__"')
        service = Mock()
        settings = {"WORKFORCE_SOURCE_SITE": "https://example.sharepoint.com/sites/test",
                    "WORKFORCE_SHAREPOINT_CONNECTION_ID": uid()}
        with patch.dict(os.environ, settings):
            self.assertEqual(deploy.configured_connections(service, project), {self.model: service.sharepoint_connection.return_value})
        service.sharepoint_connection.assert_called_once_with(settings["WORKFORCE_SHAREPOINT_CONNECTION_ID"], settings["WORKFORCE_SOURCE_SITE"])
        with patch.dict(os.environ, {"WORKFORCE_SHAREPOINT_CONNECTION_ID": ""}):
            self.assertEqual(deploy.configured_connections(service, project), {})


class Refresh(unittest.TestCase):
    def setUp(self):
        self.session = Mock()
        self.credential = Mock()
        self.service = pbi_service.Service(uid(), self.credential, self.session)
        self.dataset, self.refresh = uid(), uid()
        self.path = f"{self.service.root}/datasets/{self.dataset}/refreshes"
        self.location = self.path + "/" + self.refresh

    def test_access_errors_identify_the_read_without_disclosing_service_data(self):
        marker = "private-response-placeholder"
        for status in (401, 403):
            for label, read in [
                ("Power BI datasets", lambda: self.service.check_targets("datasets", [])),
                ("Power BI reports", lambda: self.service.check_targets("reports", [])),
                ("Power BI workspace", lambda: self.service.standard_refresh("dev")),
                ("Fabric connection", lambda: self.service.sharepoint_connection(uid(), marker)),
                ("Fabric items", lambda: self.service.fabric_targets([])),
            ]:
                with self.subTest(status=status, label=label):
                    self.session.request.reset_mock()
                    self.session.request.return_value = response(
                        status, {"error": {"code": marker, "message": marker}},
                        {"X-PowerBI-Error-Info": marker, "WWW-Authenticate": marker})
                    with self.assertRaisesRegex(RuntimeError, f"HTTP {status}") as error:
                        read()
                    self.assertIn(label, str(error.exception))
                    self.assertNotIn(marker, str(error.exception))
                    self.assertNotIn(self.service.workspace, str(error.exception))
                    self.session.request.assert_called_once()
                    self.assertEqual(self.session.request.call_args.args[0], "GET")

    def test_tenant_denial_is_distinguished_from_an_unspecified_401(self):
        code = "ServicePrincipalIsNotAllowedByTenantAdminSwitch"
        self.session.request.return_value = response(401, headers={"X-PowerBI-Error-Info": code})
        with self.assertRaisesRegex(RuntimeError, "tenant setting"):
            self.service.check_targets("datasets", [])
        self.session.request.return_value = response(401, headers={"X-PowerBI-Error-Info": code + " extra"})
        with self.assertRaises(RuntimeError) as error:
            self.service.check_targets("datasets", [])
        self.assertNotIn("tenant setting", str(error.exception))
        self.assertNotIn(code, str(error.exception))

    def test_workspace_denial_precedes_publish_and_receipt(self):
        with tempfile.TemporaryDirectory() as directory:
            receipt = Path(directory) / "receipt.json"
            self.session.request.side_effect = [
                response(200, {"value": []}), response(200, {"value": []}), response(403)]
            with (patch.dict(os.environ, {"GITHUB_SHA": "fictional"}),
                  patch.object(sys, "argv", ["deploy.py", "--environment", "dev", "--manifest", str(receipt)]),
                  patch.object(deploy, "power_bi", return_value=contextlib.nullcontext(self.service)),
                  patch.object(deploy, "publish") as publish,
                  self.assertRaisesRegex(RuntimeError, "HTTP 403")):
                deploy.main()
            publish.assert_not_called()
            self.assertFalse(receipt.exists())
            self.assertEqual([c.args[0] for c in self.session.request.call_args_list], ["GET"] * 3)

    def test_only_confirmed_shared_dev_selects_standard_refresh(self):
        for stage in ("uat", "prod"):
            self.assertIs(self.service.standard_refresh(stage), False)
        self.session.request.assert_not_called()
        workspace = {"id": self.service.workspace, "isReadOnly": False}
        for dedicated in (True, False):
            self.session.request.return_value = response(200, workspace | {"isOnDedicatedCapacity": dedicated})
            self.assertIs(self.service.standard_refresh("dev"), not dedicated)
            self.assertEqual(self.session.request.call_args.args, ("GET", self.service.root))
        for change in ({}, {"isOnDedicatedCapacity": "false"}, {"isOnDedicatedCapacity": 0},
                       {"id": uid(), "isOnDedicatedCapacity": False},
                       {"isReadOnly": "false", "isOnDedicatedCapacity": False},
                       {"isReadOnly": True, "isOnDedicatedCapacity": False}):
            self.session.request.return_value = response(200, workspace | change)
            with self.subTest(change=change), self.assertRaises(RuntimeError):
                self.service.standard_refresh("dev")

    def test_shared_dev_passes_the_matching_receipt_to_dax(self):
        project = pbi_project.discover(ROOT / "src")
        model, = project.models
        report, = project.reports
        ids = {model.path: self.dataset, report.path: uid()}
        workspace = self.service.workspace
        self.session.request.side_effect = [
            response(200, {"value": []}), response(200, {"value": []}),
            response(200, {"id": workspace, "isReadOnly": False, "isOnDedicatedCapacity": False}),
            response(200, {"id": self.dataset, "name": model.name}),
            response(200, {"id": ids[report.path], "name": report.name, "datasetId": self.dataset}),
            response(202, headers={"Location": self.location}),
            response(200, {"value": [{"requestId": self.refresh, "refreshType": "ViaApi", "status": "Completed"}]}),
        ]
        with tempfile.TemporaryDirectory() as directory:
            receipt = Path(directory) / "receipt.json"
            with (patch.dict(os.environ, {"GITHUB_SHA": "fictional", "WORKFORCE_SHAREPOINT_CONNECTION_ID": ""}),
                  patch.object(sys, "argv", ["deploy.py", "--environment", "dev", "--manifest", str(receipt)]),
                  patch.object(deploy, "power_bi", return_value=contextlib.nullcontext(self.service)),
                  patch.object(deploy, "publish", return_value=ids)):
                deploy.main()
            result = json.loads(receipt.read_text())
            self.assertEqual(result["models"][model.name]["refresh_id"], self.refresh)
            self.assertEqual(dax.refreshed_ids(result, workspace, "dev", "fictional", [model.name]),
                             {model.name: self.dataset})
            writes = [call for call in self.session.request.call_args_list if call.args[0] == "POST"]
            self.assertEqual([call.args[1] for call in writes], [self.path])
            self.assertEqual(writes[0].kwargs["json"], {})

    def test_shared_refresh_waits_for_the_accepted_request_in_history(self):
        other = {"requestId": uid(), "status": "Completed", "refreshType": "ViaApi"}
        entry = {"requestId": self.refresh, "refreshType": "ViaApi"}
        self.session.request.side_effect = [
            response(202, headers={"x-ms-request-id": self.refresh}),
            response(200, {"value": [other]}),
            response(429, headers={"Retry-After": "3"}),
            response(200, {"value": [other, entry | {"status": "Unknown"}]}),
            response(200, {"value": [other, entry | {"status": "Completed"}]}),
        ]
        pause = Mock()
        self.assertEqual(self.service.refresh(self.dataset, standard=True, pause=pause), self.refresh)
        calls = self.session.request.call_args_list
        self.assertEqual([call.args for call in calls], [("POST", self.path)] + [("GET", self.path)] * 4)
        self.assertEqual(calls[0].kwargs["json"], {})
        self.assertFalse(any(call.kwargs["allow_redirects"] for call in calls))
        self.assertEqual(pause.call_args_list[1].args, (3,))

    def test_shared_refresh_fails_closed_without_reposting(self):
        entry = {"requestId": self.refresh, "status": "Completed", "refreshType": "ViaApi"}
        for history in ([entry, entry], [entry | {"refreshType": "Scheduled"}],
                        [entry | {"status": "Failed"}], [entry | {"status": "Cancelled"}], None):
            self.session.request.reset_mock()
            self.session.request.side_effect = [
                response(202, headers={"Location": self.location}), response(200, {"value": history})]
            with self.subTest(history=history), self.assertRaises(RuntimeError):
                self.service.refresh(self.dataset, standard=True, pause=Mock())
            self.assertEqual([call.args[0] for call in self.session.request.call_args_list], ["POST", "GET"])
        self.session.request.side_effect = [
            response(202, headers={"x-ms-request-id": self.refresh}), response(200, {"value": []})]
        with self.assertRaisesRegex(RuntimeError, "Timed out"):
            self.service.refresh(self.dataset, standard=True, timeout=1,
                                 clock=Mock(side_effect=[0, 0, 0, 1]), pause=Mock())

    def test_no_resubmission_or_mode_switch_on_rejection_or_missing_receipt(self):
        for standard in (False, True):
            for reply in (response(400), response(401), response(429), response(202),
                          response(202, headers={"Location": self.location, "x-ms-request-id": uid()})):
                with self.subTest(standard=standard, status=reply.status_code), self.assertRaises(RuntimeError):
                    self.session.request.reset_mock()
                    self.session.request.return_value = reply
                    self.service.refresh(self.dataset, standard=standard)
                self.session.request.assert_called_once()

    def test_target_name_collision_and_eventual_readback(self):
        items = [SimpleNamespace(name="Ledger")]
        self.session.request.return_value = response(200, {"value": [{"name": "Other"}, {"name": "Ledger"}]})
        self.service.check_targets("datasets", items)
        self.session.request.return_value = response(200, {"value": [{"name": "Ledger"}, {"name": "Ledger"}]})
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            self.service.check_targets("datasets", items)
        self.session.request.side_effect = [response(404), response(200, {"id": self.dataset})]
        self.assertEqual(self.service.item("datasets", self.dataset, pause=Mock()), {"id": self.dataset})

    def test_publisher_validates_the_configured_connection(self):
        connection = uid()
        site = "https://example.sharepoint.com/sites/dev"
        binding = {"id": connection, "connectivityType": "ShareableCloud",
                   "connectionDetails": {"type": "SharePoint", "path": site}}
        self.session.request.return_value = response(200, binding)
        self.assertEqual(self.service.sharepoint_connection(connection, site + "/"), binding)
        self.credential.get_token.assert_called_with(pbi_service.FABRIC + "/.default")
        self.assertEqual(self.session.request.call_args.args, ("GET", pbi_service.FABRIC + "/v1/connections/" + connection))
        for invalid in ({"id": uid()}, {"connectivityType": "PersonalCloud"},
                        {"connectionDetails": {"type": "Web", "path": site}},
                        {"connectionDetails": {"type": "SharePoint", "path": site + "-other"}}):
            self.session.request.return_value = response(200, binding | invalid)
            with self.subTest(change=invalid), self.assertRaises(ValueError):
                self.service.sharepoint_connection(connection, site)

    def test_sharepoint_binding_reads_all_pages_and_verifies_one_write(self):
        binding = {"id": uid(), "connectivityType": "ShareableCloud",
                   "connectionDetails": {"type": "SharePoint", "path": "https://example.sharepoint.com/sites/dev"}}
        first = response(200, {"value": [], "continuationToken": "page-two"})
        attached = response(200, {"value": [binding]})
        automatic = response(200, {"value": [{"connectivityType": "Automatic", "connectionDetails": binding["connectionDetails"]}]})
        self.session.request.side_effect = [first, attached]
        self.service.bind_connection(self.dataset, binding)
        self.assertEqual([call.args[0] for call in self.session.request.call_args_list], ["GET", "GET"])
        self.assertEqual(self.session.request.call_args.kwargs["params"], {"continuationToken": "page-two"})
        self.session.reset_mock()
        self.session.request.side_effect = [automatic, response(200), response(429, headers={"Retry-After": "1"}), attached]
        pause = Mock()
        self.service.bind_connection(self.dataset, binding, pause=pause)
        requests = self.session.request.call_args_list
        self.assertEqual([call.args[0] for call in requests], ["GET", "POST", "GET", "GET"])
        self.assertEqual(requests[1].args[1], f"{pbi_service.FABRIC}/v1/workspaces/{self.service.workspace}/semanticModels/{self.dataset}/bindConnection")
        self.assertEqual(requests[1].kwargs["json"], {"connectionBinding": binding})
        pause.assert_called_once_with(1)
        self.session.reset_mock()
        self.session.request.side_effect = [first, first]
        with self.assertRaisesRegex(RuntimeError, "repeated"):
            self.service.bind_connection(self.dataset, binding)
        self.assertTrue(all(call.args[0] == "GET" for call in self.session.request.call_args_list))

    def test_exact_request_poll_throttle_and_completion(self):
        self.session.request.side_effect = [response(202, headers={"Location": self.location}),
                                            response(429, headers={"Retry-After": "2"}),
                                            response(202, {"status": "Unknown"}),
                                            response(200, {"status": "Completed"})]
        pause = Mock()
        self.assertEqual(self.service.refresh(self.dataset, pause=pause), self.refresh)
        requests = self.session.request.call_args_list
        self.assertEqual([c.args for c in requests], [("POST", self.path)] + [("GET", self.location)] * 3)
        self.assertEqual(pause.call_args_list[0].args, (2,))
        self.assertEqual(requests[0].kwargs["json"]["retryCount"], 0)
        self.assertFalse(any(c.kwargs["allow_redirects"] for c in requests))
        self.credential.get_token.assert_called_with(pbi_service.SCOPE)

    def test_rejected_missing_or_misdirected_receipt(self):
        for reply in (response(403), response(202), response(202, headers={"Location": self.location.replace(
                      "api.powerbi.com", "service.invalid")}), response(202, headers={"Location": self.location,
                                                                                     "x-ms-request-id": uid()})):
            with self.subTest(reply=reply), self.assertRaises(RuntimeError):
                self.session.request.reset_mock()
                self.session.request.return_value = reply
                self.service.refresh(self.dataset)
            self.assertEqual(self.session.request.call_count, 1)

    def test_failure_and_deadline_do_not_restart_refresh(self):
        for status in ("Failed", "Cancelled", "Disabled"):
            self.session.request.side_effect = [response(202, headers={"x-ms-request-id": self.refresh}),
                                                response(200, {"status": status})]
            with self.subTest(status=status), self.assertRaisesRegex(RuntimeError, status):
                self.service.refresh(self.dataset)
        self.session.request.side_effect = [response(202, headers={"x-ms-request-id": self.refresh}),
                                            response(202, {"status": "Unknown"})]
        with self.assertRaisesRegex(RuntimeError, "Timed out"):
            self.service.refresh(self.dataset, timeout=1, clock=Mock(side_effect=[0, 0, 0, 1]), pause=Mock())


class DaxAssertions(unittest.TestCase):
    def test_throttled_query_repeats_only_the_read(self):
        service, pause = Mock(), Mock()
        service.expect = pbi_service.Service.expect
        service.request.side_effect = [response(429, headers={"Retry-After": "4"}), response(200, table({"[Ok]": 0}))]
        self.assertEqual(dax.query_rows(service, uid(), "EVALUATE ROW(\"Ok\", 0)", pause=pause), [{"[Ok]": 0}])
        pause.assert_called_once_with(4)
        self.assertEqual(service.request.call_count, 2)

    def test_suite_covers_each_discovered_model(self):
        path = ROOT / "tests/dax-tests.json"
        self.assertEqual(len(dax.load_suite(path, ["Workforce"])["Workforce"]), 5)
        with self.assertRaisesRegex(ValueError, "Additional"):
            dax.load_suite(path, ["Workforce", "Additional"])

    def test_single_scalar_and_strict_types(self):
        cond = {"kind": "number", "column": "[Variance]", "operator": "eq", "value": 0}
        dax.assert_condition([{"[Variance]": 0}], cond)
        for rows in ([], [{}, {}], [{}], [{"[Variance]": None}], [{"[Variance]": False}],
                     [{"[Variance]": "0"}], [{"[Variance]": 1}]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                dax.assert_condition(rows, cond)
        dax.assert_condition([{"[Variance]": 0}], {"kind": "non_blank", "column": "[Variance]"})

    def test_partial_results_and_malformed_responses(self):
        payloads = [{"error": {}}, {"results": [{"error": {}, "tables": [{"rows": []}]}]},
                    {"results": [{"tables": [{"error": {}, "rows": []}]}]},
                    {"results": [{"tables": [{"rows": []}, {"rows": []}]}]}, {"results": [{}]}, {}]
        for payload in payloads:
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                dax.result_rows(payload)

    def test_summary_after_every_assertion_and_no_raw_rows(self):
        suite = dax.load_suite(ROOT / "tests/dax-tests.json", ["Workforce"])
        dataset = uid()
        service = Mock()
        service.expect = pbi_service.Service.expect
        service.request.side_effect = [response(200, table({"[Loaded]": 1})), response(200, table({"[Hours]": None})),
                                       response(200, table({"[Variance]": 987654321})),
                                       response(200, table({"[Mismatches]": 0})), response(200, table({"[Mismatches]": 0}))]
        results = dax.run_cases(service, {"Workforce": dataset}, suite)
        self.assertEqual(len(results), 5)
        self.assertTrue(all(call.args == ("POST", f"datasets/{dataset}/executeQueries")
                            and call.kwargs["json"]["serializerSettings"]["includeNulls"]
                            for call in service.request.call_args_list))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "summary.md"
            with patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": str(path)}), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(dax.summary(results), 1)
            summary = path.read_text()
        self.assertIn("3 passed, 2 failed", summary)
        self.assertNotIn("987654321", summary)

    def test_receipt_must_match_environment_revision_and_all_models(self):
        workspace, dataset = uid(), uid()
        receipt = {"workspace": workspace, "revision": "abc", "environment": "dev",
                   "models": {"A": {"id": dataset, "refresh_id": uid(), "status": "Completed"}}}
        self.assertEqual(dax.refreshed_ids(receipt, workspace, "dev", "abc", ["A"]), {"A": dataset})
        for arguments in ((uid(), "dev", "abc", ["A"]), (workspace, "uat", "abc", ["A"]),
                          (workspace, "dev", "ef0", ["A"]), (workspace, "dev", "abc", ["A", "B"])):
            with self.assertRaises(ValueError):
                dax.refreshed_ids(receipt, *arguments)
