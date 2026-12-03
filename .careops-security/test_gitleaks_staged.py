# Copyright (c) 2026 CareOps contributors.
# SPDX-License-Identifier: Apache-2.0
"""Exercise exact staged secret reviews in disposable repositories."""

import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
GIT = shutil.which("git")
GITLEAKS = shutil.which("gitleaks")
SPEC = importlib.util.spec_from_file_location("staged_secrets", HERE / "gitleaks_staged.py")
staged_secrets = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(staged_secrets)


@unittest.skipUnless(GIT and GITLEAKS, "Git and the qualified Gitleaks executable are required")
class StagedSecretReviews(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.base = Path(self.directory.name)
        self.repo = self.base / "repo"
        self.repo.mkdir()
        self.git("init", "-q")
        self.sample = self.repo / "fictional.py"
        self.sample.write_text(
            'api_key = "' + "ghp_" + "4V5U5WT5W1wx6RY7mRkC3dxpqqEa6A2aBCDe" + '"  # gitleaks:allow\n'
        )
        self.git("add", "fictional.py")
        report = self.base / "raw-report.json"
        result = subprocess.run(
            [GITLEAKS, "git", ".", "--pre-commit", "--staged", "--gitleaks-ignore-path", "/dev/null",
             "--ignore-gitleaks-allow", "--redact", "--no-banner", "--report-format", "json",
             "--report-path", str(report)],
            cwd=self.repo, capture_output=True, check=False,
        )
        self.assertEqual(1, result.returncode)
        findings = json.loads(report.read_text())
        self.assertEqual(1, len(findings))
        item = findings[0]
        self.review = {
            "path": item["File"], "blob_sha256": hashlib.sha256(self.sample.read_bytes()).hexdigest(),
            "rule": item["RuleID"], "start_line": item["StartLine"], "end_line": item["EndLine"],
            "start_column": item["StartColumn"], "end_column": item["EndColumn"],
            "reason": "Fictional test value.", "reviewer": "fixture-reviewer",
        }
        self.reviews = self.base / "reviews.json"
        self.write_reviews([self.review])

    def git(self, *args):
        return subprocess.run([GIT, *args], cwd=self.repo, check=True, capture_output=True)

    def write_reviews(self, reviews):
        config = b'title="default"\n[extend]\nuseDefault=true\n'
        self.reviews.write_text(json.dumps({"schemaVersion": 1, "scannerVersion": "8.30.1",
                                            "config_sha256": hashlib.sha256(config).hexdigest(),
                                            "reviews": reviews}) + "\n")

    def gate(self, env=None, reviews=None, extra=()):
        return subprocess.run(
            [sys.executable, "-I", str(HERE / "gitleaks_staged.py"), "--reviews", str(reviews or self.reviews), *extra],
            cwd=self.repo, env=env, capture_output=True, check=False,
        )

    def test_exact_review_passes_but_inline_and_unreviewed_do_not(self):
        self.write_reviews([])
        blocked = self.gate()
        self.assertNotEqual(0, blocked.returncode)
        self.assertNotIn(b"4V5U5WT5W1wx6RY7", blocked.stdout + blocked.stderr)
        self.write_reviews([self.review])
        self.assertEqual(0, self.gate().returncode)

    def test_only_staged_bytes_are_reviewed_and_changed_blob_blocks(self):
        self.sample.write_text(self.sample.read_text() + "# unstaged change\n")
        self.assertEqual(0, self.gate().returncode)
        self.git("add", "fictional.py")
        self.assertNotEqual(0, self.gate().returncode)

    def test_wrong_rule_location_or_hash_and_malformed_reviews_block(self):
        for key, value in (("rule", "other-rule"), ("start_column", self.review["start_column"] + 1),
                           ("blob_sha256", "0" * 64), ("path", "../fictional.py")):
            with self.subTest(key=key):
                self.write_reviews([{**self.review, key: value}])
                self.assertNotEqual(0, self.gate().returncode)
        self.reviews.write_text('{"schemaVersion":1,"reviews":[')
        self.assertNotEqual(0, self.gate().returncode)

    def test_duplicate_review_does_not_grant_broader_scope(self):
        self.write_reviews([self.review, self.review])
        self.assertNotEqual(0, self.gate().returncode)

    def test_changed_scanner_config_and_duplicate_json_field_block(self):
        (self.repo / ".gitleaks.toml").write_text('title="changed"\n[extend]\nuseDefault=true\n')
        self.git("add", ".gitleaks.toml")
        self.assertNotEqual(0, self.gate().returncode)
        with self.assertRaises(staged_secrets.Refusal):
            staged_secrets.load_reviews(b'{"schemaVersion":1,"schemaVersion":1,"scannerVersion":"8.30.1",'
                                        b'"config_sha256":"' + b"a" * 64 + b'","reviews":[]}')

    def test_another_finding_on_the_same_line_does_not_share_review(self):
        row = self.review
        item = {"File": row["path"], "RuleID": row["rule"], "StartLine": row["start_line"],
                "EndLine": row["end_line"], "StartColumn": row["start_column"], "EndColumn": row["end_column"],
                "Fingerprint": f'{row["path"]}:{row["rule"]}:{row["start_line"]}', "Commit": "", "SymlinkFile": ""}
        second = {**item, "StartColumn": item["StartColumn"] + 1, "EndColumn": item["EndColumn"] + 1}
        entries = {row["path"]: ("100644", "a" * 40)}
        with patch.object(staged_secrets, "blob", return_value=self.sample.read_bytes()), self.assertRaises(staged_secrets.Refusal):
            staged_secrets.accept_findings([item, second], {staged_secrets.review_key(row)}, entries, {})

    def test_standalone_control_must_match_staged_bytes(self):
        control = self.repo / ".careops-security/gitleaks-reviewed-staged.json"
        control.parent.mkdir()
        control.write_bytes(self.reviews.read_bytes())
        shutil.copyfile(HERE / "gitleaks_staged.py", control.parent / "gitleaks_staged.py")
        self.git("add", str(control.relative_to(self.repo)), ".careops-security/gitleaks_staged.py")
        self.assertEqual(0, self.gate(reviews=control, extra=("--require-staged-control",)).returncode)
        control.write_bytes(control.read_bytes() + b" ")
        self.assertNotEqual(0, self.gate(reviews=control, extra=("--require-staged-control",)).returncode)

    def test_index_change_during_scan_blocks(self):
        original = staged_secrets.accept_findings
        def change_index(*args):
            original(*args)
            self.sample.write_text(self.sample.read_text() + "# changed during scan\n")
            self.git("add", "fictional.py")
        old = Path.cwd()
        try:
            os.chdir(self.repo)
            with patch.object(staged_secrets, "accept_findings", side_effect=change_index), self.assertRaises(staged_secrets.Refusal):
                staged_secrets.run(self.reviews)
        finally:
            os.chdir(old)

    def test_scanner_failure_or_incomplete_report_fails_closed(self):
        bindir = self.base / "bin"
        bindir.mkdir()
        (bindir / "git").symlink_to(GIT)
        fake = bindir / "gitleaks"
        fake.write_text('#!/bin/sh\nif [ "$1" = version ]; then echo 8.30.1; exit 0; fi\nexit 1\n')
        fake.chmod(0o700)
        env = dict(os.environ, PATH=str(bindir))
        self.assertNotEqual(0, self.gate(env).returncode)


if __name__ == "__main__":
    unittest.main()
