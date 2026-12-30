"""Verify canonical RIMS deployment-locations map stays accurate and sanitized."""
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
LOC_PATH = ROOT / "portfolio/rims/platform/deployment-locations.json"
GUID_RE = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I)


class RimsDeploymentLocationsTests(unittest.TestCase):
    def test_schema_env_vars_and_repo_refs(self):
        data = json.loads(LOC_PATH.read_text(encoding="utf-8"))
        self.assertEqual(data["schema"], "careops-rims.deployment-locations/1")
        sol = data["power_platform_solution"]
        self.assertEqual(sol["unique_name"], "CHHHSRIMSPlatform")
        self.assertEqual(sol["publisher_prefix"], "rims")
        self.assertTrue(sol["connection_reference_mode"])
        env_vars = sol["environment_variables"]
        self.assertTrue(env_vars)
        for name in env_vars:
            self.assertTrue(name.startswith("rims_"), name)
        refs = data["tracking_refs"]
        for key in (
            "flow_reproducibility_map",
            "live_deployment_track",
            "private_pilot_track",
        ):
            self.assertTrue((ROOT / refs[key]).is_file(), f"missing ref: {refs[key]}")
        self.assertTrue((ROOT / data["storage_alignment"]["storage_profile_ref"]).is_file())
        self.assertTrue(data["storage_alignment"]["legacy_personal_onedrive_deprecated"])

    def test_no_private_identifiers_or_paths(self):
        raw = LOC_PATH.read_text(encoding="utf-8")
        self.assertIsNone(GUID_RE.search(raw))
        self.assertNotIn("http://", raw)
        self.assertNotIn("https://", raw)
        self.assertNotIn("@", raw)
        self.assertNotIn("".join(["/", "Users", "/"]), raw)
        self.assertNotIn("".join(["/", "Volumes", "/"]), raw)


if __name__ == "__main__":
    unittest.main()
