"""Delivery-profile and inventory boundary regressions (no network or tenant)."""

import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


def load(name):
    spec = importlib.util.spec_from_file_location(
        name, Path(__file__).resolve().parents[1] / f"{name}.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


delivery = load("validate_delivery")
dependencies = load("inventory_dependencies")


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / ".careops").mkdir()
        (self.root / "guide.md").write_text("fictional guide\n")
        self.profile = {
            "schemaVersion": 1,
            "module": "fictional-module",
            "sourceKind": "reusable-source",
            "releasePolicy": "development-first-verified-promotion",
            "standards": "https://github.com/edithatogo/careops/blob/main/docs/development-and-delivery.md",
            "localGuide": "guide.md",
            "nextTasks": [
                {
                    "id": "first",
                    "operation": "Check fixture",
                    "success": "Fixture readback",
                    "lane": "existing",
                    "tools": ["local"],
                    "status": "queued",
                }
            ],
        }

    def write(self):
        (self.root / ".careops/module.json").write_text(json.dumps(self.profile))

    def test_valid_and_duplicate_tasks(self):
        self.write()
        self.assertEqual(delivery.validate(self.root), [])
        self.profile["nextTasks"] *= 2
        self.write()
        self.assertIn(
            "task IDs must be nonempty and unique", delivery.validate(self.root)
        )

    def test_guide_cannot_escape_and_empty_queue_fails(self):
        self.profile.update(localGuide="../outside.md", nextTasks=[])
        self.write()
        errors = delivery.validate(self.root)
        self.assertIn("localGuide must be a repository-relative path", errors)
        self.assertIn("nextTasks must contain an executable queue", errors)

    def test_malformed_profile_fails_without_traceback(self):
        (self.root / ".careops/module.json").write_text("{")
        self.assertTrue(delivery.validate(self.root))
        (self.root / ".careops/module.json").write_text("[]")
        self.assertEqual(
            delivery.validate(self.root), ["module profile must be a JSON object"]
        )

    def test_inventory_uses_tracked_manifests_only_and_marks_action_mutability(self):
        subprocess.run(["git", "init", "--quiet", str(self.root)], check=True)
        workflow = self.root / ".github/workflows/test.yml"
        workflow.parent.mkdir(parents=True)
        workflow.write_text(
            "uses: actions/checkout@v7\nuses: actions/setup-python@" + "a" * 40 + "\n"
        )
        (self.root / "requirements-dev.txt").write_text("pytest==9.1.1\n")
        (self.root / "requirements-private.txt").write_text("untracked\n")
        (self.root / "operational.txt").write_text("must never be read\n")
        subprocess.run(
            [
                "git",
                "-C",
                str(self.root),
                "add",
                ".github/workflows/test.yml",
                "requirements-dev.txt",
                "operational.txt",
            ],
            check=True,
        )
        result = dependencies.inventory(self.root)
        self.assertEqual(
            {f["path"] for f in result["declarations"]},
            {".github/workflows/test.yml", "requirements-dev.txt"},
        )
        self.assertEqual([a["immutable"] for a in result["actions"]], [False, True])
        self.assertEqual(
            result["dependencies"],
            [
                {
                    "path": "requirements-dev.txt",
                    "package": "pytest",
                    "version": "==9.1.1",
                    "ecosystem": "pypi",
                }
            ],
        )

    def test_inventory_redacts_nonversion_references(self):
        subprocess.run(["git", "init", "--quiet", str(self.root)], check=True)
        (self.root / "package.json").write_text(
            json.dumps(
                {
                    "dependencies": {"fictional": "file:../private"},
                    "engines": {"node": ">=24"},
                }
            )
        )
        subprocess.run(["git", "-C", str(self.root), "add", "package.json"], check=True)
        result = dependencies.inventory(self.root)
        self.assertEqual(
            result["dependencies"][0]["version"],
            "non-version-reference; inspect privately",
        )
        self.assertNotIn("file:../private", json.dumps(result))

    def test_inventory_rejects_oversized_project_xml(self):
        project = self.root / "large.csproj"
        project.write_bytes(b" " * (dependencies.MAX_PROJECT_XML_BYTES + 1))
        with patch.object(
            dependencies.subprocess,
            "run",
            return_value=type("Result", (), {"stdout": b"large.csproj\0"})(),
        ), self.assertRaisesRegex(ValueError, "Project XML exceeds size limit"):
            dependencies.inventory(self.root)



class DeploymentProfileTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parents[2]
        try:
            self.schema = json.loads((self.root / "portfolio/deployment-profile.schema.json").read_text())
            self.catalog = json.loads((self.root / "portfolio/module-capabilities.json").read_text())
        except (OSError, ValueError):
            self.fail("Required deployment schema or module catalog is missing or malformed")
        self.assertIsInstance(self.schema, dict, "Deployment schema must be an object")
        self.assertIsInstance(self.catalog, dict, "Module catalog must be an object")
        self.revision = "a" * 40
        self.profile = {
            "schemaVersion": 1,
            "source": {
                "repository": "https://github.com/edithatogo/careops",
                "commit": self.revision,
            },
            "stage": "development",
            "platformProfile": "standard-m365",
            "targetFile": "bindings/target.json",
            "modules": {
                "careops-rims": {"extensions": [], "bindingFiles": ["bindings/rims.json"]},
                "careops-ppg": {"extensions": [], "bindingFiles": ["bindings/ppg.json"]},
            },
        }

    def validate(self):
        return delivery.validate_deployment(self.profile, self.schema, self.catalog, self.revision)

    def test_only_selected_modules_and_no_actual_binding_reads(self):
        self.assertEqual(self.validate(), [])
        self.profile["modules"] = {}
        self.assertEqual(self.validate(), [])
        self.profile.update(stage="local", targetFile=None)
        self.assertEqual(self.validate(), [])

    def test_wrong_revision_and_unknown_modules_or_extensions_fail_closed(self):
        self.profile["source"]["commit"] = "b" * 40
        self.assertTrue(self.validate())
        self.profile["source"]["commit"] = self.revision
        self.profile["modules"]["fictional-module"] = {"extensions": [], "bindingFiles": []}
        self.assertTrue(self.validate())
        del self.profile["modules"]["fictional-module"]
        self.profile["modules"]["careops-ppg"]["extensions"] = ["unsupported-extension"]
        self.assertTrue(self.validate())

    def test_multiple_invalid_selections_are_reported_without_values(self):
        self.profile["modules"]["fictional-one"] = {"extensions": [], "bindingFiles": []}
        self.profile["modules"]["fictional-two"] = {"extensions": [], "bindingFiles": []}
        self.profile["modules"]["careops-ppg"]["extensions"] = ["unsupported-extension"]
        self.assertEqual(self.validate(), ["unknown extension for selected module",
                                           "unknown module selection", "unknown module selection"])

    def test_missing_version_in_permissive_schema_fails_closed(self):
        self.assertEqual(delivery.validate_deployment({}, {}, self.catalog, self.revision),
                         ["unsupported deployment schema version"])

    def test_missing_or_invalid_source_in_permissive_schema_fails_closed(self):
        for source in (None, "not-an-object", {}):
            with self.subTest(source=source):
                profile = dict(self.profile, source=source)
                self.assertEqual(
                    delivery.validate_deployment(profile, {}, self.catalog, self.revision),
                    ["source revision does not match selected checkout"],
                )

        profile = dict(self.profile)
        del profile["source"]
        self.assertEqual(
            delivery.validate_deployment(profile, {}, self.catalog, self.revision),
            ["source revision does not match selected checkout"],
        )

    def test_inline_values_unknown_fields_and_unsafe_binding_paths_are_rejected(self):
        self.profile["targetFile"] = None
        self.assertTrue(self.validate())
        for value in ("/absolute.json", "bindings/../escape.json",
                      "bindings/target.json\n", "bindings\\target.json",
                      "https://example.invalid/bindings/target.json"):
            self.profile["targetFile"] = value
            self.assertTrue(self.validate())
        self.profile["targetFile"] = "bindings/target.json"
        self.profile["modules"]["careops-ppg"]["inlineSettings"] = {"example": "fictional"}
        self.assertTrue(self.validate())
        self.assertNotIn("fictional", str(self.validate()))

    def test_local_profile_cannot_select_a_native_target(self):
        self.profile["stage"] = "local"
        self.assertTrue(self.validate())
        self.profile["targetFile"] = None
        self.assertEqual(self.validate(), [])

    def test_local_condition_requires_an_explicit_stage(self):
        from jsonschema import Draft202012Validator

        condition = Draft202012Validator(self.schema["allOf"][0]["if"])
        self.assertFalse(condition.is_valid({}))
        self.assertTrue(condition.is_valid({"stage": "local"}))

    def alm_fixture(self):
        ids = [f"ALM-{number:02d}" for number in range(1, 25)]
        required = {"ALM-01", "ALM-06", "ALM-09", "ALM-12", "ALM-14", "ALM-16",
                    "ALM-17", "ALM-18", "ALM-21", "ALM-22", "ALM-24"}
        return {"schemaVersion": 1, "profileSha256": delivery.profile_digest(self.profile),
                "modules": {name: {"artifactSha256": "b" * 64, "capabilities": {
                    capability: {"disposition": "required" if capability in required else "not-applicable",
                                 "status": "qualified" if capability in required else "not-applicable",
                                 "ownerRole": "fixture role", "reason": "fictional decision",
                                 "receiptSha256": "c" * 64 if capability in required else None}
                    for capability in ids}} for name in self.profile["modules"]}}

    def test_alm_disposition_completeness_and_stale_selection(self):
        evidence = self.alm_fixture()
        self.assertEqual(delivery.validate_alm_dispositions(self.profile, evidence), [])
        del evidence["modules"]["careops-rims"]["capabilities"]["ALM-24"]
        self.assertTrue(delivery.validate_alm_dispositions(self.profile, evidence))
        evidence = self.alm_fixture()
        self.profile["stage"] = "test"
        self.assertEqual(delivery.validate_alm_dispositions(self.profile, evidence),
                         ["ALM dispositions refer to a different deployment selection"])

    def test_alm_required_cannot_be_waived_or_qualified_without_receipt(self):
        evidence = self.alm_fixture()
        entry = evidence["modules"]["careops-rims"]["capabilities"]["ALM-24"]
        entry.update(disposition="not-applicable", status="not-applicable", receiptSha256=None)
        self.assertIn("mandatory ALM capability must be selected", delivery.validate_alm_dispositions(self.profile, evidence))
        entry.update(disposition="required", status="qualified")
        self.assertIn("invalid ALM qualification or receipt reference", delivery.validate_alm_dispositions(self.profile, evidence))
        entry.update(status="pending")
        self.assertIn("required ALM qualification declaration remains outstanding", delivery.validate_alm_dispositions(self.profile, evidence))

    def test_alm_selected_native_solution_requires_native_controls(self):
        self.profile["modules"]["careops-rims"]["extensions"] = ["dataverse"]
        evidence = self.alm_fixture()
        self.assertIn("mandatory ALM capability must be selected", delivery.validate_alm_dispositions(self.profile, evidence))

    def test_alm_rejects_unknown_or_malformed_selection_without_disclosing_values(self):
        evidence = self.alm_fixture()
        evidence["modules"]["fictional-private-module"] = {}
        errors = delivery.validate_alm_dispositions(self.profile, evidence)
        self.assertEqual(errors, ["ALM module coverage does not match selected modules"])
        evidence = self.alm_fixture()
        evidence["modules"]["careops-rims"]["capabilities"]["ALM-01"]["status"] = []
        self.assertEqual(delivery.validate_alm_dispositions(self.profile, evidence), ["invalid ALM capability declaration"])

    def test_independent_fictional_rims_and_ppg_envelopes(self):
        for module in ("careops-rims", "careops-ppg"):
            with self.subTest(module=module):
                self.profile["modules"] = {module: {"extensions": [], "bindingFiles": ["bindings/fictional.json"]}}
                self.assertEqual(self.validate(), [])
                self.profile["source"]["commit"] = "b" * 40
                self.assertTrue(self.validate())
                self.profile["source"]["commit"] = self.revision
                self.profile["modules"][module]["bindingFiles"] = ["bindings/../escape.json"]
                self.assertTrue(self.validate())

    def test_premium_projection_and_copilot_require_explicit_selection(self):
        for module, extension in (("careops-rims", "parquet-projection"),
                                  ("careops-ppg", "copilot-document-generation"),
                                  ("careops-decisions", "dataverse")):
            self.profile["modules"] = {module: {"extensions": [extension], "bindingFiles": []}}
            self.profile["platformProfile"] = "standard-m365"
            self.assertIn("premium extension requires explicit premium profile", self.validate())
            self.profile["platformProfile"] = "premium-extensions"
            self.assertEqual(self.validate(), [])
        self.profile["modules"] = {"careops-ppg": {"extensions": ["ppg-standards"], "bindingFiles": []}}
        self.profile["platformProfile"] = "standard-m365"
        self.assertEqual(self.validate(), [])


if __name__ == "__main__":
    unittest.main()
