"""Fictional source preservation and disclosure-boundary regressions."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import unittest
from uuid import UUID

spec = importlib.util.spec_from_file_location("rims_source_template",
    Path(__file__).resolve().parents[1] / "rims_source_template.py")
source = importlib.util.module_from_spec(spec)
spec.loader.exec_module(source)


def fixture():
    return {"definition": {"triggers": {"start": {"type": "Request"}},
        "actions": {"Read": {"type": "Compose", "inputs": "@concat('TENANT-EXAMPLE','/items')",
                              "futureExtension": {"nullable": None, "values": [False, 7]}}}},
        "connectionReferences": {"existing": {"connectionName": "EXAMPLE-CONNECTION"}},
        "flowTriggerUri": "https://invalid.example/private-callback", "creator": {"private": True}}


class SourceTemplateTests(unittest.TestCase):
    def test_exact_inverse_preserves_unknown_properties_and_types(self):
        native = fixture()
        template, private = source.export(native,
            {"site": "TENANT-EXAMPLE", "connection": "EXAMPLE-CONNECTION"})
        self.assertEqual(source.restore(template, private), source.project(native))
        self.assertEqual(template["properties"]["state"], "Stopped")
        self.assertEqual(template["emailDelivery"], "Off")
        self.assertFalse(template["deployable"])
        self.assertNotIn("flowTriggerUri", template["properties"])
        self.assertNotIn("creator", template["properties"])
        self.assertEqual(native, fixture())

    def test_changed_template_or_map_cannot_claim_parity(self):
        template, private = source.export(fixture(), {"site": "TENANT-EXAMPLE"})
        for target in ("template", "private"):
            t, p = copy.deepcopy(template), copy.deepcopy(private)
            if target == "template":
                t["properties"]["definition"]["actions"]["Read"]["futureExtension"]["values"][1] = 8
            else:
                p["bindings"]["site"] = "DIFFERENT"
            with self.subTest(target=target), self.assertRaises(ValueError):
                source.restore(t, p)

    def test_reserved_tokens_and_duplicate_literals_are_refused(self):
        native = fixture()
        native["definition"]["description"] = "{{private.already}}"
        with self.assertRaises(ValueError):
            source.export(native, {"site": "TENANT-EXAMPLE"})
        with self.assertRaises(ValueError):
            source.export(fixture(), {"one": "same", "two": "same"})

    def test_incomplete_capture_is_refused(self):
        native = fixture()
        del native["definition"]["triggers"]
        with self.assertRaises(ValueError):
            source.export(native, {"site": "TENANT-EXAMPLE"})

    def test_overlapping_literals_use_longest_exact_span(self):
        template, private = source.export(fixture(),
            {"long": "TENANT-EXAMPLE", "short": "TENANT"})
        self.assertEqual(template["bindings"], [{"key": "long", "occurrences": 1}])
        self.assertEqual(source.restore(template, private), source.project(fixture()))

    def test_whole_values_preserve_approved_strings_containing_the_same_text(self):
        native = fixture()
        native["definition"]["description"] = "An EXAMPLE-CONNECTION description"
        template, private = source.export(
            native, {"connection": "EXAMPLE-CONNECTION"}, whole_values=True
        )
        self.assertEqual(template["bindings"], [{"key": "connection", "occurrences": 1}])
        self.assertEqual(template["properties"]["definition"]["description"],
                         native["definition"]["description"])
        self.assertEqual(source.restore(template, private), source.project(native))

    def test_saved_solution_templates_pin_their_release_candidates(self):
        root = Path(__file__).resolve().parents[2]
        folder = root / "portfolio/rims/flows/solution"
        manifest = json.loads((folder / "manifest.json").read_bytes())
        entries = manifest["flows"]
        self.assertEqual(len(entries), 7)
        self.assertEqual(len({row["key"] for row in entries}), len(entries))
        for entry in entries:
            with self.subTest(flow=entry["key"]):
                raw = (root / entry["source"]).read_bytes()
                candidate = (root / entry["releaseCandidate"]).read_bytes()
                snapshot = json.loads(raw)
                self.assertEqual(hashlib.sha256(raw).hexdigest(), entry["sha256"])
                self.assertEqual(hashlib.sha256(candidate).hexdigest(), entry["releaseCandidateSha256"])
                self.assertTrue(snapshot["sourceOnly"])
                self.assertFalse(snapshot["deployable"])
                self.assertEqual(snapshot["emailDelivery"], "Off")
                self.assertEqual(snapshot["properties"]["state"], "Stopped")


class SolutionCandidateTests(unittest.TestCase):
    def setUp(self):
        self.target, self.other = UUID(int=1), UUID(int=2)
        self.validation = source._validation(Path(__file__).resolve().parents[2])
        xml = self.validation.ET
        self.members = {"[Content_Types].xml": b"<Types/>"}
        solution = xml.Element("ImportExportXml")
        manifest = xml.SubElement(solution, "SolutionManifest")
        xml.SubElement(manifest, "UniqueName").text = source.SOLUTION_NAME
        xml.SubElement(manifest, "Managed").text = "0"
        roots = xml.SubElement(manifest, "RootComponents")
        custom = xml.Element("ImportExportXml")
        workflows = xml.SubElement(custom, "Workflows")
        references = xml.SubElement(custom, "connectionreferences")
        native = fixture()
        for uid, logical in ((self.target, "fixture_required"), (self.other, "fixture_other")):
            xml.SubElement(roots, "RootComponent", {"type": "29", "id": str(uid)})
            path = f"Workflows/Fixture-{uid}.json"
            node = xml.SubElement(workflows, "Workflow", {"WorkflowId": str(uid)})
            xml.SubElement(node, "JsonFileName").text = "/" + path
            xml.SubElement(node, "StateCode").text = "1"
            xml.SubElement(node, "StatusCode").text = "2"
            ref = xml.SubElement(references, "connectionreference", {"connectionreferencelogicalname": logical})
            xml.SubElement(ref, "connectorid").text = "/providers/Microsoft.PowerApps/apis/shared_sharepointonline"
            document = {"properties": {
                "definition": native["definition"], "templateName": "Fixture",
                "connectionReferences": {"fixture": {
                    "api": {"name": "shared_sharepointonline"},
                    "connection": {"connectionReferenceLogicalName": logical},
                }},
            }}
            self.members[path] = json.dumps(document).encode()
        self.members["solution.xml"] = xml.tostring(solution)
        self.members["customizations.xml"] = xml.tostring(custom)
        self.path = f"Workflows/Fixture-{self.target}.json"
        self.expected = {self.target: source.project(json.loads(self.members[self.path])["properties"])}

    def test_selects_workflow_and_reference_and_stages_draft(self):
        selected = source.prepare_solution(self.members, self.expected, self.validation)
        self.assertEqual(set(selected), source.PACKAGE_METADATA | {self.path})
        self.assertEqual(selected[self.path], self.members[self.path])
        custom = self.validation._safe_xml(selected["customizations.xml"])
        workflow, = custom.findall("./Workflows/Workflow")
        self.assertEqual((workflow.findtext("StateCode"), workflow.findtext("StatusCode")), ("0", "1"))
        reference, = custom.findall("./connectionreferences/connectionreference")
        self.assertEqual(reference.get("connectionreferencelogicalname"), "fixture_required")
        source._verify_packed(selected, selected, self.validation)

    def test_rejects_native_drift_and_unreviewed_nested_connector(self):
        changed = copy.deepcopy(self.expected)
        changed[self.target]["definition"]["actions"]["Read"]["inputs"] = "Different value"
        with self.assertRaisesRegex(ValueError, "differ from the native export"):
            source.prepare_solution(self.members, changed, self.validation)
        document = json.loads(self.members[self.path])
        document["properties"]["definition"]["actions"]["Scope"] = {
            "type": "Scope", "actions": {"Transfer": {"type": "Http"}},
        }
        self.members[self.path] = json.dumps(document).encode()
        with self.assertRaisesRegex(ValueError, "unreviewed external action"):
            source.prepare_solution(self.members, {self.target: source.project(document["properties"])}, self.validation)

    def test_readback_rejects_activated_workflow_or_changed_graph(self):
        selected = source.prepare_solution(self.members, self.expected, self.validation)
        armed = dict(selected)
        armed["customizations.xml"] = armed["customizations.xml"].replace(b"<StateCode>0", b"<StateCode>1")
        with self.assertRaisesRegex(ValueError, "draft state"):
            source._verify_packed(selected, armed, self.validation)
        different = dict(selected)
        different[self.path] = different[self.path].replace(b"TENANT-EXAMPLE", b"CHANGED-EXAMPLE")
        with self.assertRaisesRegex(ValueError, "changed a workflow definition"):
            source._verify_packed(selected, different, self.validation)
