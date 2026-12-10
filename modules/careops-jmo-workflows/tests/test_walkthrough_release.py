"""Fictional release labels, evidence binding and edition allocation."""

import json
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from walkthrough_editions import digest, read, write_json
from walkthrough_release import SOLUTION, fingerprint, package_inventory, prepare, version_key

ENV = "1ce6ae1e-c940-5a16-b4cf-9888fa4a213b"
FLOW = "54cc7f67-f87d-5eb5-8e2f-a95644ab41c3"
CURRENT = datetime(2026, 12, 2, 5, tzinfo=UTC)


class ReleaseWalkthroughTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.history = self.root / "history"
        previous = self.history / "v004"
        previous.mkdir(parents=True)
        write_json(previous / "manifest.json", {"edition": "v004"})
        self.drafts = self.root / "drafts"
        self.spec = self.fixture("0.13.0.2")

    def reference(self, path):
        return {"path": str(path), "sha256": digest(path)}

    def fixture(self, version, *, managed=False, duplicate=False):
        work = self.root / (version + ("-test" if managed else ""))
        work.mkdir()
        package = work / "solution.zip"
        enabled = "1" if managed else "0"
        flow = (
            f'<Workflow WorkflowId="{{{FLOW}}}">'
            "<JsonFileName>/Workflows/intake.json</JsonFileName>"
            "<StateCode>0</StateCode><StatusCode>1</StatusCode></Workflow>"
        )
        with ZipFile(package, "w") as zip:
            zip.writestr("solution.xml", f"<ImportExportXml><SolutionManifest><UniqueName>{SOLUTION}</UniqueName>"
                         f"<Version>{version}</Version><Managed>{enabled}</Managed></SolutionManifest></ImportExportXml>")
            zip.writestr("customizations.xml", "<ImportExportXml><Workflows>" + flow + (flow if duplicate else "")
                         + "</Workflows><CanvasApps><CanvasApp><Name>staff</Name>"
                         "<DocumentUri>/CanvasApps/staff.msapp</DocumentUri></CanvasApp><CanvasApp><Name>intake</Name>"
                         "<DocumentUri>/CanvasApps/intake.msapp</DocumentUri></CanvasApp></CanvasApps></ImportExportXml>")
            zip.writestr("Workflows/intake.json", json.dumps({"properties":{"definition":{"fictional":"intake"}}}))
            zip.writestr("CanvasApps/staff.msapp", b"fictional staff app")
            zip.writestr("CanvasApps/intake.msapp", b"fictional intake app")
        if duplicate:
            return package
        installed = work / "installed.json"
        capture = work / "capture.json"
        evidence = {}
        inventory = package_inventory(package)
        for name, value in {
            "identity":f"Environment ID: {ENV}\n",
            "solution":f"{SOLUTION} {version} {'Managed' if managed else 'Unmanaged'}\n",
            "componentParity":json.dumps({"installedInventory": inventory}),
            "flowStates":f"{FLOW} Draft Draft Fictional intake\n",
            "screen":"Fictional staff player readback.",
        }.items():
            file = work / (name + ".txt")
            file.write_text(value)
            evidence[name] = self.reference(file)
        mode = "managed-test" if managed else "developer"
        package_sha = digest(package)
        stamp = CURRENT.isoformat()
        write_json(installed, {"checkedAt":stamp,"authenticatedVia":"pac","identityVerified":True,
                               "environment":mode,"environmentId":ENV,"packageSha256":package_sha,
                               "installedInventory":inventory,"publishedApps":{"staff":"fixture-app-v2"},
                               "evidence":{k:v for k,v in evidence.items() if k!="screen"}})
        write_json(capture, {"capturedAt":stamp,"environmentId":ENV,"packageSha256":package_sha,
                             "componentFingerprint":fingerprint(inventory),"fictional":True,
                             "sections":[{"id":"assigned","heading":"Assigned cases","body":"One fictional case opened.",
                                          "evidence":[evidence["screen"]],
                                          "publishedApp":{"name":"staff","version":"fixture-app-v2"}}]})
        return {"package":str(package),"installedReceipt":str(installed),"capture":str(capture),
                "environment":mode,"environmentId":ENV,"sourceCommit":"f"*40}

    def update(self, name, apply):
        path = self.spec[name]
        row = read(path)
        apply(row)
        write_json(path, row)

    def draft(self):
        return prepare(self.history, self.drafts, self.spec, now=CURRENT)

    def test_derived_title_and_no_op_with_new_receipt(self):
        first = self.draft()
        self.assertEqual(first["edition"], "v005")
        self.assertEqual(first["title"], "JMO workforce walkthrough · Developer 0.13.0.2 · Walkthrough rev 5")
        self.assertEqual(first["sectionHeadings"], ["Assigned cases"])
        story = self.drafts / "v005/Storyline.md"
        self.assertIn("## Developer 0.13.0.2 · Walkthrough rev 5", story.read_text())
        old = story.stat().st_mtime_ns
        self.update("installedReceipt", lambda r:r.update(checkedAt=(CURRENT - timedelta(seconds=1)).isoformat()))
        self.update("capture", lambda r:r.update(capturedAt=(CURRENT - timedelta(seconds=2)).isoformat()))
        self.assertEqual(first, self.draft())
        self.assertEqual(old, story.stat().st_mtime_ns)

    def test_docs_only_changes_keep_solution_version(self):
        previous = self.draft()
        self.update("capture", lambda r:r["sections"][0].update(body="The custodian opened one fictional case."))
        next_edition = self.draft()
        self.assertEqual(next_edition["walkthroughRevision"], previous["walkthroughRevision"] + 1)
        self.assertEqual(next_edition["solutionVersion"], previous["solutionVersion"])

    def test_regressive_release_and_duplicate_component(self):
        self.draft()
        self.spec = self.fixture("0.12.2.3")
        with self.assertRaisesRegex(ValueError, "regress"):
            self.draft()
        with self.assertRaisesRegex(ValueError, "duplicate workflow"):
            package_inventory(self.fixture("0.13.0.3", duplicate=True))

    def test_receipt_identity_package_and_evidence_checks(self):
        fixtures = (
            ("identityVerified", False, "Authenticated PAC"),
            ("environmentId", "70a99431-b4cc-5687-9467-cfa3037119f1", "different environment"),
            ("packageSha256", "1"*64, "differs from the selected package"),
            ("checkedAt", (CURRENT - timedelta(days=2)).isoformat(), "stale"),
        )
        initial = read(self.spec["installedReceipt"])
        for field, value, error in fixtures:
            with self.subTest(field=field):
                write_json(self.spec["installedReceipt"], {**initial, field:value})
                with self.assertRaisesRegex(ValueError, error):
                    self.draft()
        write_json(self.spec["installedReceipt"], initial)
        Path(initial["evidence"]["solution"]["path"]).write_text("Changed after capture.")
        with self.assertRaisesRegex(ValueError, "fingerprint"):
            self.draft()

    def test_duplicate_sections_and_stale_app_capture(self):
        first = read(self.spec["capture"])
        self.update("capture", lambda r:r["sections"].append({**r["sections"][0], "id":"other"}))
        with self.assertRaisesRegex(ValueError, "duplicate section heading"):
            self.draft()
        write_json(self.spec["capture"], first)
        self.update("capture", lambda r:r["sections"][0]["publishedApp"].update(version="fixture-app-v1"))
        with self.assertRaisesRegex(ValueError, "stale published app"):
            self.draft()

    def test_managed_test_scope_and_invalid_package_version(self):
        self.spec = self.fixture("0.13.0.3", managed=True)
        self.assertIn("Managed test 0.13.0.3", self.draft()["title"])
        self.spec["environment"] = "developer"
        with self.assertRaisesRegex(ValueError, "mode disagrees"):
            self.draft()
        with self.assertRaisesRegex(ValueError, "four-part"):
            version_key("0.13.2")

    def test_changed_draft_rejected_on_replay(self):
        self.draft()
        (self.drafts / "v005/Storyline.md").write_text("Changed before release.")
        with self.assertRaisesRegex(ValueError, "changed after qualification"):
            self.draft()

    def test_guided_story_starts_with_the_case_and_keeps_the_version_in_references(self):
        before = self.draft()

        def add_guide(capture):
            example = capture["sections"][0]
            capture["sections"].append({**example, "id": "references", "heading": "Further reading"})
            capture["guide"] = {
                "title": "Follow a JMO case", "duration": "3–5 minutes",
                "opening": ["For workforce staff rehearsing with one fictional case."],
                "referenceId": "references",
            }

        self.update("capture", add_guide)
        result = self.draft()
        text = (self.drafts / "v006/Storyline.md").read_text()
        self.assertTrue(text.startswith("# Follow a JMO case"))
        self.assertIn("[Assigned cases](#assigned-cases)", text)
        self.assertNotIn("](#further-reading)", text)
        self.assertLess(text.index("Further reading"), text.index("Developer 0.13.0.2"))
        self.assertEqual(result["solutionVersion"], before["solutionVersion"])
        self.assertEqual(result["storyTitle"], "Follow a JMO case")
        self.assertEqual(self.draft(), result)
        self.update("capture", lambda value: value["guide"].update(referenceId="assigned"))
        with self.assertRaisesRegex(ValueError, "reference section"):
            self.draft()
