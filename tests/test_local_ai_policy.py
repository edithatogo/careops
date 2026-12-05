# SPDX-License-Identifier: Apache-2.0
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from local_ai_common import LocalAIError, collect, commit, inference, number, prepare_merge, report, safe_path  # noqa: E402
from local_ai_pr_ops import reviewbench_scope  # noqa: E402
import local_ai_pr_ops as pr_ops  # noqa: E402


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
        self.assertTrue({
            "local-ai-ci-repair.yml", "local-ai-docs-sync.yml",
            "local-ai-issue-triage.yml", "local-ai-pr-ops.yml",
            "local-ai-weekly-audit.yml",
        }.issubset({path.name for path in paths}))
        for path in paths:
            text = path.read_text()
            self.assertNotIn("upload-artifact", text)
            self.assertNotIn("pull_request_target", text)
            self.assertIn("cancel-in-progress: true", text)
            self.assertIn("runs-on: ubuntu-latest", text)
            self.assertIn("persist-credentials: false", text)
            self.assertNotIn("contents: write", text)
            self.assertNotIn("issues: write", text)
            self.assertNotIn("  workflow_run:", text)
            self.assertNotIn("  issue_comment:", text)
            self.assertNotIn(" --publish", text)

    def test_advisory_setup_preserves_checked_out_source_boundary(self):
        import yaml

        for path in sorted((ROOT / ".github/workflows").glob("local-ai-*.yml")):
            with self.subTest(workflow=path.name):
                document = yaml.safe_load(path.read_text())
                candidate = document["jobs"]["candidate"]
                self.assertTrue(candidate["name"])
                self.assertTrue(all(value == "read" for value in document["permissions"].values()))
                steps = candidate["steps"]
                checkout = [i for i, step in enumerate(steps)
                            if step.get("uses", "").startswith("actions/checkout@")]
                setup = [i for i, step in enumerate(steps)
                         if step.get("run") == "bash scripts/local-ai-setup.sh"]
                self.assertEqual(len(checkout), 1)
                self.assertEqual(len(setup), 1)
                self.assertLess(checkout[0], setup[0])
                self.assertTrue(steps[checkout[0]]["with"]["ref"])
                self.assertFalse(steps[checkout[0]]["with"]["persist-credentials"])
                self.assertTrue(all(not step.get("uses", "").startswith(("./", "$/"))
                                    for step in steps))
                self.assertEqual(steps[setup[0] - 1]["with"]["python-version"], "3.15.1")

    def test_setup_refuses_unrecognised_tooling_before_creating_environment(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                ["bash", str(ROOT / "scripts/local-ai-setup.sh")], cwd=directory,
                env={**os.environ, "STATIC_TOOLS": "invalid", "AUDIT_TOOLS": "false"},
                capture_output=True, text=True, timeout=10,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Invalid static tooling selection.", result.stderr)
            self.assertFalse((Path(directory) / ".venv-careops-local-ai").exists())

    def test_model_cache_keys_match_the_verified_manifest_digest(self):
        manifest = json.loads((ROOT / "scripts/local-ai-models.json").read_text())
        digest = manifest["reasoning"]["sha256"]
        for path in sorted((ROOT / ".github/workflows").glob("local-ai-*.yml")):
            keys = re.findall(r"key: careops-local-ai-linux-x64-qwen7b-([a-f0-9]+)", path.read_text())
            self.assertEqual(keys, [digest, digest], str(path))

    def test_inference_rejects_unknown_modes_and_missing_commands(self):
        for data in ({"mode": "unknown"}, {"mode": "pr"}, {"mode": "pr", "command": "unknown"}):
            with self.subTest(data=data), self.assertRaises(LocalAIError):
                inference(data, Path("."), None, None)

    def test_workflow_run_rejects_forks_before_any_pr_read(self):
        for head_repo in ({"full_name": "other/fork"}, None):
            event = {"repository": {"full_name": "edithatogo/careops"},
                     "workflow_run": {"head_repository": head_repo, "pull_requests": [{"number": 1}]}}
            with self.subTest(head_repo=head_repo), patch("local_ai_common.pr_identity") as identity:
                with self.assertRaises(LocalAIError):
                    collect("repair", event, "workflow_run", Path("."))
                identity.assert_not_called()

    def test_workflow_run_accepts_same_repository_for_exact_pr_checks(self):
        event = {"repository": {"full_name": "edithatogo/careops"},
                 "workflow_run": {"head_repository": {"full_name": "edithatogo/careops"},
                                  "pull_requests": [{"number": 1}]}}
        pr = {"number": 1, "head": "a" * 40, "base": "b" * 40, "head_repo": "edithatogo/careops"}
        with patch("local_ai_common.pr_identity", return_value=pr), \
                patch("local_ai_common.failed_run", return_value={"rule": "F821"}) as failed, \
                patch("local_ai_common.exact_head") as exact:
            result = collect("repair", event, "workflow_run", Path("."))
        failed.assert_called_once_with(event, pr)
        exact.assert_called_once()
        self.assertEqual(result["failure"], {"rule": "F821"})

    def test_workflow_run_rejects_fork_pr_even_if_event_claims_local(self):
        event = {"repository": {"full_name": "edithatogo/careops"},
                 "workflow_run": {"head_repository": {"full_name": "edithatogo/careops"},
                                  "pull_requests": [{"number": 1}]}}
        pr = {"number": 1, "head": "a" * 40, "base": "b" * 40, "head_repo": "other/fork"}
        with patch("local_ai_common.pr_identity", return_value=pr), \
                patch("local_ai_common.failed_run") as failed:
            with self.assertRaises(LocalAIError):
                collect("repair", event, "workflow_run", Path("."))
            failed.assert_not_called()

    def test_ci_repair_checks_out_trusted_default_and_gates_fork_events(self):
        workflow = (ROOT / ".github/workflows/local-ai-ci-repair.yml").read_text()
        self.assertIn("ref: ${{ github.event.repository.default_branch }}", workflow)
        self.assertIn("github.ref == 'refs/heads/main'", workflow)
        self.assertIn("workflow_dispatch:", workflow)
        self.assertNotIn("github.event.pull_request.base.sha", workflow)

    def test_disposable_merge_fetch_uses_nonpersistent_scoped_gh_credentials(self):
        pr = {"number": 42, "head": "a" * 40, "base": "b" * 40}
        with tempfile.TemporaryDirectory() as directory, \
                patch("local_ai_common.git", side_effect=["", "", pr["head"], "", ""]) as git, \
                patch("local_ai_common.subprocess.run", return_value=SimpleNamespace(returncode=0)):
            self.assertFalse(prepare_merge(pr, Path(directory)))
        args = git.call_args_list[1].args[1:]
        self.assertEqual(args[:4], ("-c", "credential.helper=", "-c",
                                    "credential.https://github.com.helper=!gh auth git-credential"))
        self.assertEqual(args[4:7], ("fetch", "--no-tags", "https://github.com/edithatogo/careops.git"))

    def test_fetch_helper_is_called_only_for_github(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            helper = root / "gh"
            marker = root / "called"
            helper.write_text('#!/bin/sh\nprintf called > "$TEST_MARKER"\nexit 1\n')
            helper.chmod(0o700)
            env = {**os.environ, "PATH": str(root) + os.pathsep + os.environ["PATH"],
                   "TEST_MARKER": str(marker), "GIT_TERMINAL_PROMPT": "0"}
            command = ["git", "-c", "credential.helper=", "-c",
                       "credential.https://github.com.helper=!gh auth git-credential", "credential", "fill"]
            accepted = subprocess.run(command, input="protocol=https\nhost=github.com\n\n",
                                      text=True, capture_output=True, env=env, cwd=root)
            self.assertNotEqual(accepted.returncode, 0)
            # Invocation is the assertion; never generate a dummy credential.
            self.assertTrue(marker.exists())
            marker.unlink()
            rejected = subprocess.run(command, input="protocol=https\nhost=example.invalid\n\n",
                                      text=True, capture_output=True, env=env, cwd=root)
            self.assertNotEqual(rejected.returncode, 0)
            self.assertFalse(marker.exists())

    def test_manual_repair_is_same_repository_and_explicit(self):
        event = {"repository": {"full_name": "edithatogo/careops"},
                 "ref": "main", "inputs": {"pr_number": "42"}}
        pr = {"number": 42, "head": "a" * 40, "base": "b" * 40,
              "head_repo": "edithatogo/careops"}
        with patch("local_ai_common.pr_identity", return_value=pr) as identity, \
                patch("local_ai_common.failed_run", return_value={"rule": "F821"}), \
                patch("local_ai_common.exact_head"):
            result = collect("repair", event, "workflow_dispatch", Path("."))
            identity.assert_called_once_with(42)
            self.assertEqual(result["command"], "fix-ci")
        for invalid in (dict(event, ref="other"), dict(event, inputs={"pr_number": "-1"})):
            with patch("local_ai_common.pr_identity") as identity, self.assertRaises(LocalAIError):
                collect("repair", invalid, "workflow_dispatch", Path("."))
            identity.assert_not_called()
        with patch("local_ai_common.pr_identity", return_value=dict(pr, head_repo="other/fork")), \
                patch("local_ai_common.failed_run") as failed, self.assertRaises(LocalAIError):
            collect("repair", event, "workflow_dispatch", Path("."))
        failed.assert_not_called()

    def test_public_summary_never_contains_candidate_body(self):
        with patch("local_ai_common.exact_head"):
            for key in ("patch", "resolved", "review", "notes"):
                result = report({"mode": "pr"}, {key: "fictional withheld candidate"}, False)
                self.assertIn("Candidate digest:", result)
                self.assertNotIn("fictional withheld candidate", result)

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

    def test_review_refuses_missing_or_empty_host_path(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for env in ({}, {"PATH": ""}):
                with self.subTest(env=env), patch.dict(os.environ, env, clear=True), patch("local_ai_pr_ops.subprocess.run") as process:
                    with self.assertRaisesRegex(LocalAIError, "Host executable search path unavailable"):
                        pr_ops.review("fictional", "review", root, root / "cli", root / "work")
                    process.assert_not_called()
                    self.assertFalse((root / "work").exists())

    def test_reviewbench_pinned_malformed_json_is_refused_without_payload(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.json"
            for raw in (b"{fictional", b"\xff\xfe\xff"):
                path.write_bytes(raw)
                digest = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw, usedforsecurity=False).hexdigest()
                with self.subTest(raw=raw), patch.object(pr_ops, "REVIEWBENCH_BLOB", digest), patch.object(sys, "argv", ["reviewbench", str(path)]):
                    with self.assertRaisesRegex(LocalAIError, "Invalid ReviewBench manifest JSON"):
                        pr_ops.main()
