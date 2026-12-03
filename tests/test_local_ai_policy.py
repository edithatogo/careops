# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from local_ai_common import LocalAIError, commit, number, safe_path  # noqa: E402


class PolicyTests(unittest.TestCase):
    def test_rejects_malformed_api_identities(self):
        for value in (True, "1", 0, -1):
            with self.assertRaises(LocalAIError):
                number(value)
        with self.assertRaises(LocalAIError):
            commit("main")
        for value in ("../escape.py", "/absolute.py", "x;echo", "a\nb"):
            with self.assertRaises(LocalAIError):
                safe_path(value)

    def test_workflow_source_has_no_artifact_upload_or_privileged_pr_execution(self):
        paths = sorted((ROOT / ".github/workflows").glob("local-ai-*.yml"))
        self.assertEqual(len(paths), 5)
        for path in paths:
            text = path.read_text()
            self.assertNotIn("upload-artifact", text)
            self.assertNotIn("pull_request_target", text)
            self.assertIn("cancel-in-progress: true", text)
            self.assertIn("runs-on: ubuntu-latest", text)
            self.assertIn("persist-credentials: false", text)
            self.assertNotIn("contents: write", text)
