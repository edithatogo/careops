# SPDX-License-Identifier: Apache-2.0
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
from local_ai_common import LocalAIError, bounded, collect, commit, inference, number, prepare_merge, report, safe_path  # noqa: E402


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

    def test_bounded_collection_refuses_unexpected_executables(self):
        with patch("local_ai_common.subprocess.Popen") as start:
            for command in ([], ["curl", "https://example.invalid"]):
                with self.subTest(command=command), self.assertRaises(LocalAIError):
                    bounded(command)
            start.assert_not_called()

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

    def test_owner_comment_rejects_fork_before_preparing_merge(self):
        event = {"repository": {"full_name": "edithatogo/careops"},
                 "issue": {"number": 42},
                 "comment": {"author_association": "OWNER", "body": "/resolve-conflicts"}}
        pr = {"number": 42, "head": "a" * 40, "base": "b" * 40, "head_repo": "other/fork"}
        with patch("local_ai_common.pr_identity", return_value=pr), \
                patch("local_ai_common.prepare_merge") as prepare:
            with self.assertRaises(LocalAIError):
                collect("pr", event, "issue_comment", Path("."))
            prepare.assert_not_called()

        with patch("local_ai_common.pr_identity", return_value=dict(pr, head_repo="edithatogo/careops")), \
                patch("local_ai_common.prepare_merge", return_value=False) as prepare, \
                patch("local_ai_common.exact_head"):
            self.assertFalse(collect("pr", event, "issue_comment", Path("."))["conflicted"])
            prepare.assert_called_once()

    def test_ci_repair_checks_out_trusted_default_and_gates_fork_events(self):
        workflow = (ROOT / ".github/workflows/local-ai-ci-repair.yml").read_text()
        self.assertIn("ref: ${{ github.event.repository.default_branch }}", workflow)
        self.assertIn("github.ref == 'refs/heads/main'", workflow)
        self.assertIn("workflow_dispatch:", workflow)
        self.assertNotIn("github.event.pull_request.base.sha", workflow)

    def test_disposable_merge_fetch_uses_nonpersistent_scoped_gh_credentials(self):
        pr = {"number": 42, "head": "a" * 40, "base": "b" * 40,
              "head_repo": "edithatogo/careops"}
        with tempfile.TemporaryDirectory() as directory, \
                patch("local_ai_common.git", side_effect=["", "", pr["head"], "", ""]) as git, \
                patch("local_ai_common.subprocess.run", return_value=SimpleNamespace(returncode=0)):
            self.assertFalse(prepare_merge(pr, Path(directory)))
        args = git.call_args_list[1].args[1:]
        self.assertEqual(args[:4], ("-c", "credential.helper=", "-c",
                                    "credential.https://github.com.helper=!gh auth git-credential"))
        self.assertEqual(args[4:7], ("fetch", "--no-tags", "https://github.com/edithatogo/careops.git"))

    def test_disposable_merge_refuses_other_repositories_before_git(self):
        for head_repo in ("other/fork", None, ""):
            pr = {"number": 42, "head": "a" * 40, "base": "b" * 40, "head_repo": head_repo}
            with self.subTest(head_repo=head_repo), tempfile.TemporaryDirectory() as directory, \
                    patch("local_ai_common.git") as git:
                with self.assertRaises(LocalAIError):
                    prepare_merge(pr, Path(directory))
                git.assert_not_called()
                self.assertFalse((Path(directory) / "merge").exists())

    def test_checkout_and_merge_exclude_workflow_tokens(self):
        pr = {"number": 42, "head": "a" * 40, "base": "b" * 40,
              "head_repo": "edithatogo/careops"}
        sensitive = {"GH_TOKEN": "fictional-token", "GITHUB_TOKEN": "fictional-token",
                     "ACTIONS_RUNTIME_TOKEN": "fictional-token", "GITHUB_ENV": "/fictional/env",
                     "GITHUB_OUTPUT": "/fictional/output"}
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, sensitive), \
                patch("local_ai_common.git", side_effect=["", "", pr["head"], "", ""]) as git, \
                patch("local_ai_common.subprocess.run", return_value=SimpleNamespace(returncode=0)) as merge:
            self.assertFalse(prepare_merge(pr, Path(directory)))
        checkout = next(call for call in git.call_args_list if "checkout" in call.args)
        diff = next(call for call in git.call_args_list if "diff" in call.args)
        child_env = checkout.kwargs["env"]
        self.assertTrue(all(name not in child_env for name in sensitive))
        self.assertEqual(merge.call_args.kwargs["env"], child_env)
        self.assertEqual(diff.kwargs["env"], child_env)

    def test_filtered_environment_reaches_actual_git_child(self):
        import local_ai_common

        with tempfile.TemporaryDirectory() as directory:
            fake_git = Path(directory) / "git"
            fake_git.write_text('#!/bin/sh\n[ -z "${GH_TOKEN+x}" ] && [ -z "${GITHUB_ENV+x}" ] || exit 1\nprintf filtered\n')
            fake_git.chmod(0o700)
            with patch.dict(os.environ, {"PATH": directory + os.pathsep + os.environ["PATH"],
                                         "GH_TOKEN": "fictional-token", "GITHUB_ENV": "/fictional/env"}):
                result = bounded(["git", "version"], env=local_ai_common.checkout_environment())
        self.assertEqual(result, "filtered")

    def test_fetch_helper_is_called_only_for_github(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            helper = root / "gh"
            marker = root / "called"
            helper.write_text('#!/bin/sh\nprintf called > "$TEST_MARKER"\nexit 1\n')
            helper.chmod(0o700)
            env = {**os.environ, "PATH": str(root) + os.pathsep + os.environ["PATH"],
                   "TEST_MARKER": str(marker), "GIT_TERMINAL_PROMPT": "0"}
            for host, expected in (("github.com", True), ("example.invalid", False)):
                result = subprocess.run(
                    ["git", "-c", "credential.helper=", "-c",
                     "credential.https://github.com.helper=!gh auth git-credential", "credential", "fill"],
                    input=f"protocol=https\nhost={host}\n\n", text=True, capture_output=True, env=env, cwd=root)
                self.assertNotEqual(result.returncode, 0)
                # Invocation is the assertion; never generate a dummy credential.
                self.assertEqual(marker.exists(), expected)
                marker.unlink(missing_ok=True)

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
