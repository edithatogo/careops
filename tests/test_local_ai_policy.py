# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from local_ai_common import LocalAIError, commit, number, safe_path  # noqa: E402
from local_ai_pr_ops import reviewbench_scope  # noqa: E402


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

    def test_reviewbench_scope_is_upper_bound_not_completion(self):
        fixture = [
            {"nwo": "example/fictional", "pr_number": 1, "files_changed": 1,
             "lines_added": 12, "lines_removed": 2},
            {"nwo": "example/fictional", "pr_number": 2, "files_changed": 51,
             "lines_added": 12, "lines_removed": 2},
            {"nwo": "example/fictional", "pr_number": 3, "files_changed": 2,
             "lines_added": 4000, "lines_removed": 1},
            {"nwo": "example/fictional", "pr_number": 4, "files_changed": 51,
             "lines_added": 4000, "lines_removed": 1},
        ]
        self.assertEqual(reviewbench_scope(fixture),
                         {"total": 4, "file_excluded": 2, "line_excluded": 2,
                          "excluded_either": 3, "eligible_upper_bound": 1})
        with self.assertRaises(LocalAIError):
            reviewbench_scope(fixture + [fixture[0]])
        with self.assertRaises(LocalAIError):
            reviewbench_scope([dict(fixture[0], files_changed=True)])
