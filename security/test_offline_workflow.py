# SPDX-License-Identifier: Apache-2.0
import unittest
from pathlib import Path

import yaml


class OfflineWorkflow(unittest.TestCase):
    def test_boundaries(self):
        path = Path(__file__).resolve().parents[1] / ".github/workflows/offline-ai-security.yml"
        config = yaml.safe_load(path.read_text())
        self.assertEqual(config["permissions"], {"contents": "read"})
        self.assertEqual(set(config.get("on", config.get(True))), {"push", "pull_request", "workflow_dispatch"})
        job = config["jobs"]["offline-ai-security"]
        self.assertEqual(job["runs-on"], "ubuntu-24.04")
        self.assertNotIn("continue-on-error", job)
        steps = job["steps"]
        self.assertTrue(all("continue-on-error" not in step and "if" not in step for step in steps))
        for step in steps:
            if "uses" in step:
                self.assertRegex(step["uses"], r"@[0-9a-f]{40}$")
        for step in steps[:2]:
            options = step["with"]
            self.assertEqual(options["fetch-depth"], 0)
            self.assertIs(options["persist-credentials"], False)
            self.assertIs(options["submodules"], False)
        self.assertIn("pull_request.head.sha", steps[0]["with"]["ref"])
        self.assertEqual(steps[1]["with"]["repository"], "edithatogo/repository-standards")
        self.assertRegex(steps[1]["with"]["ref"], r"^[a-f0-9]{40}$")
        scan = steps[-1]["run"]
        for required in (
            "--pull=never", "--network none", "--read-only", "--cap-drop ALL",
            "--security-opt no-new-privileges", "--user 65534:65534", "dst=/work,readonly",
            "dst=/policy,readonly", "ENFORCE_AI=true", "security.verify_network",
            "test_agent_security_adapter.py", "promptfooconfig.integration.yaml",
            "/policy/security/offline-ai/run.sh", "exit 1",
        ):
            self.assertIn(required, scan)
        self.assertNotIn("|| true", scan)
        self.assertNotIn("docker.sock", scan)


if __name__ == "__main__":
    unittest.main()
