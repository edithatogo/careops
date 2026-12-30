"""Verify sanitized RIMS flow reproducibility map covers all 46 flows safely."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
MAP_PATH = ROOT / "portfolio/rims/flows/reproducibility-map.json"
VALID_CLASSES = {
    "active_production",
    "paused_remediation",
    "stopped_superseded",
    "stopped_test_qualification",
    "stopped_production_standby",
}
GUID_RE = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I)
SHA_RE = re.compile(r"^[0-9a-f]{64}$")


class FlowReproducibilityMapTests(unittest.TestCase):
    def test_map_covers_all_46_flows_with_verified_refs_and_hashes(self):
        raw = MAP_PATH.read_text(encoding="utf-8")
        data = json.loads(raw)
        self.assertEqual(data["schema"], "careops-rims.flow-reproducibility-map/1")
        self.assertEqual(data["total_flows"], 46)
        self.assertTrue(data["all_reproducible"])
        flows = data["flows"]
        self.assertEqual(len(flows), 46)
        names = [f["display_name"] for f in flows]
        self.assertEqual(len(names), len(set(names)))
        for entry in flows:
            self.assertIn(entry["classification"], VALID_CLASSES)
            self.assertTrue(entry["backup_present"], entry["display_name"])
            self.assertTrue(entry["reproducible"], entry["display_name"])
            self.assertRegex(entry["private_backup_sha256"], SHA_RE)
            for ref in entry["repo_refs"]:
                self.assertTrue((ROOT / ref).is_file(), f"missing repo ref: {ref}")

    def test_map_contains_no_private_identifiers_or_paths(self):
        raw = MAP_PATH.read_text(encoding="utf-8")
        self.assertIsNone(GUID_RE.search(raw))
        self.assertNotIn("http://", raw)
        self.assertNotIn("https://", raw)
        self.assertNotIn("@", raw)
        self.assertNotIn("".join(["/", "Users", "/"]), raw)
        self.assertNotIn("".join(["/", "Volumes", "/"]), raw)


if __name__ == "__main__":
    unittest.main()
