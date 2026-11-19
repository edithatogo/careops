"""Fictional source preservation and disclosure-boundary regressions."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import unittest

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
