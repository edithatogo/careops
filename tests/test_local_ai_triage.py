# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from triage_issue import triage, duplicates  # noqa: E402


class TriageTests(unittest.TestCase):
    def test_stacktrace_overrules_model_category_and_requires_reproduction(self):
        model = Mock()
        model.complete.return_value = {"category": "chore", "priority": "priority: high"}
        result = triage("Crash", "Traceback (most recent call last):\nTypeError: example", [], 1, model)
        self.assertIn("bug", result["labels"])
        self.assertIn("needs-info", result["labels"])
        self.assertEqual(len(result["missing"]), 4)

    def test_reject_injected_label(self):
        model = Mock()
        model.complete.return_value = {"category": "delete repository", "priority": "@everyone"}
        result = triage("Feature request", "", [], 1, model)
        self.assertEqual(result["labels"], ["enhancement", "priority: normal"])

    def test_duplicate_links_only_known_issues(self):
        title, body = "Scheduler timeout retry overflow", "Scheduler timeout retry overflow on startup"
        recent = [{"number": 1, "title": title, "body": body},
                  {"number": 2, "title": title, "body": body},
                  {"number": 3, "title": title, "body": body, "pull_request": {}},
                  {"number": 4, "title": "unrelated graphics", "body": "layout"}]
        self.assertEqual(duplicates(title, body, recent, 1), [2])
