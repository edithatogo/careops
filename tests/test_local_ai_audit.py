# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from repo_audit import normalized, summarize  # noqa: E402


class AuditTests(unittest.TestCase):
    def test_only_rule_metadata_survives_normalization(self):
        result = normalized("gitleaks", [{"RuleID": "example", "Secret": "synthetic sentinel", "Match": "sensitive sample"}])
        self.assertEqual(result, [{"scanner": "gitleaks", "rule": "example"}])
        self.assertNotIn("sentinel", str(result))

    def test_model_cannot_suppress_or_invent_findings(self):
        model = Mock()
        model.complete.return_value = {"priority": ["ruff:F401", "invented"]}
        data = normalized("gitleaks", [{"RuleID": "example"}, {"RuleID": "example"}])
        data += normalized("ruff", [{"code": "F401"}])
        result = summarize(data, {"gitleaks": "findings", "ruff": "findings"}, model)
        self.assertEqual(result["total"], 3)
        self.assertEqual(result["findings"], [{"id": "ruff:F401", "count": 1},
                                              {"id": "gitleaks:example", "count": 2}])
