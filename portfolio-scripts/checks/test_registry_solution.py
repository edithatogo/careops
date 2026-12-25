# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Registry solution and isolated, no-send SharePoint projections."""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from defusedxml import ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "portfolio/clinical-registry"
sys.path.insert(0, str(ROOT / "portfolio-scripts"))
import registry_review_rows as rows

spec = importlib.util.spec_from_file_location("registry_build", BASE / "solution/build.py")
solution = importlib.util.module_from_spec(spec)
spec.loader.exec_module(solution)


class SolutionTests(unittest.TestCase):
    def test_unmanaged_stopped_unbound_and_stable(self):
        files = solution.files()
        self.assertEqual(files, solution.files())
        self.assertEqual(len(files), 13)
        manifest = ET.fromstring(files["Other/Solution.xml"]).find("SolutionManifest")
        self.assertEqual(manifest.findtext("UniqueName"), "CareOpsClinicalRegistries")
        self.assertEqual(manifest.findtext("Managed"), "0")
        self.assertEqual(len(manifest.findall("RootComponents/RootComponent")), 8)
        for path, text in files.items():
            if path.endswith(".data.xml"):
                flow = ET.fromstring(text)
                self.assertEqual(flow.findtext("StateCode"), "0")
                self.assertEqual(flow.findtext("StatusCode"), "1")
                self.assertIn(flow.findtext("JsonFileName").lstrip("/"), files)
            if path.startswith("environmentvariabledefinitions/"):
                var = ET.fromstring(text)
                self.assertEqual(var.findtext("isrequired"), "1")
                self.assertIsNone(var.find("defaultvalue"))
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "src"
            solution.build(output)
            with self.assertRaises(FileExistsError):
                solution.build(output)

    def test_only_six_bounded_sharepoint_reads(self):
        count = 0
        for name in ("Participation", "Review", "ResearchLink"):
            props = solution.flow(name)["properties"]
            self.assertEqual(props["connectionReferences"], {"shared_sharepointonline": {
                "runtimeSource": "embedded", "api": {"name": "shared_sharepointonline"},
                "connection": {"connectionReferenceLogicalName": "corx_registry_sharepoint"}}})
            definition = props["definition"]
            self.assertEqual(list(definition["triggers"]), ["manual"])
            manual = definition["triggers"]["manual"]
            self.assertEqual((manual["type"], manual["kind"]), ("Request", "Button"))
            self.assertEqual(list(definition["actions"]), ["Validate"])
            gate = definition["actions"]["Validate"]
            self.assertEqual(gate["else"]["actions"]["Invalid"]["inputs"]["runStatus"], "Failed")
            actions = gate["actions"]
            check = actions.pop("Check_references")
            self.assertEqual(check["else"]["actions"]["Mismatch"]["inputs"]["runStatus"], "Failed")
            self.assertEqual(check["actions"]["Matched"]["inputs"], "References matched")
            for action in actions.values():
                count += 1
                self.assertEqual(action["type"], "OpenApiConnection")
                self.assertEqual(action["runtimeConfiguration"]["secureData"]["properties"], ["inputs", "outputs"])
                inputs = action["inputs"]
                self.assertEqual(inputs["host"]["operationId"], "GetItem")
                self.assertEqual(set(inputs["parameters"]), {"dataset", "table", "id"})
                self.assertTrue(inputs["parameters"]["table"].startswith("@parameters("))
                self.assertEqual(inputs["retryPolicy"], {"type": "None"})
                self.assertNotIn("authentication", inputs)
            for required in {"Participation": ("@odata.etag", "ParticipationKey", "RegistrySourceID"),
                             "Review": ("RequestKey", "ReviewEventKey", "ParticipationID", "FacilityCode", "ServiceCode"),
                             "ResearchLink": ("source_reviewed", "RIMSKey", "LinkKey", "RegistrySourceID")}[name]:
                self.assertIn(required, check["expression"])
        self.assertEqual(count, 6)


class ReviewRowsTests(unittest.TestCase):
    def setUp(self):
        self.item = dict(ParticipationID="p", RegistrySourceID="registry", FacilityCode="site", ServiceCode=None)
        self.groups = {"p": {"areaKey": "area", "contactRefs": ["fictional-role"]}}
        self.old = dict(eventKey="old", participationId="p", registryKey="registry", siteKey="site",
                        reviewType="major", responseState="no_change", responseDate="2023-10-01",
                        completionDate="2023-10-02", reviewerRef="role", responseSource="manual", reportState="unknown")
        self.as_of = "2026-10-02"
        self.draft = self.plan()["requests"][0]
        self.request = dict(self.draft, RequestState="open")
        self.new = dict(self.old, eventKey="new", requestKey=self.draft["RequestKey"],
                        responseDate="2026-10-03", completionDate="2026-10-05")

    def plan(self, existing=None):
        return rows.stage_requests([self.item], self.groups, [self.old], existing or [], self.as_of)

    def response(self, event, history=None):
        return rows.stage_response(self.item, self.request, history or [self.old], event, "2026-10-05")

    def test_typed_rows_and_missing_dates(self):
        lists = json.loads((BASE / "review.sharepoint.v1.json").read_text())["core"]["lists"]
        for table, row in zip(lists, [self.draft, self.response(self.new)["history"][0]], strict=True):
            self.assertLessEqual(set(row), {c["name"] for c in table["columns"]})
            for col in table["columns"]:
                if col.get("required"):
                    self.assertTrue(row[col["name"]])
        self.assertIsNone(self.response(self.new)["history"][0]["ServiceCode"])
        self.assertTrue(json.loads(self.draft["SubjectRefs"])[0]["majorDue"])
        self.assertEqual(self.plan()["exceptions"][0]["reason"], "minor_date_unknown")
        self.assertIsNone(self.draft["ResponseDue"])
        self.assertFalse(self.plan()["native_write"])
        self.assertFalse(self.response(self.new)["email_send"])
        self.old.update(reviewType="minor", responseDate="2025-10-01", completionDate="2025-10-02")
        self.assertTrue(json.loads(self.plan()["requests"][0]["SubjectRefs"])[0]["minorDue"])
        self.groups = {}
        self.assertFalse(self.plan()["requests"])

    def test_drift_and_replay(self):
        self.assertTrue(self.plan([self.draft])["replayed"])
        self.assertFalse(self.plan([self.request])["requests"])
        self.assertTrue(self.plan([self.request])["holds"])
        self.assertTrue(self.response(self.new, [self.old, self.new])["replayed"])
        with self.assertRaises(ValueError):
            self.response(self.new, [self.new, self.old, self.old])
        with self.assertRaises(ValueError):
            self.response(dict(self.new, responseState="changed"), [self.new])

    def test_refuse_unmatched_or_premature_event(self):
        for change in ({"reviewType": "minor"}, {"siteKey": "other"}, {"completionDate": "2026-10-01"},
                       {"evidenceLink": "https://example.invalid/doc?key=bad"}, {"requestKey": "other"},
                       {"unmapped": "unknown"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.response(dict(self.new, **change))
        self.request = self.draft
        with self.assertRaises(ValueError):
            self.response(self.new)
