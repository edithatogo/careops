# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from local_llm_runner import LocalAIError  # noqa: E402
from repair_ci import extract_failure, native_patch, propose  # noqa: E402


class RepairTests(unittest.TestCase):
    def test_extracts_only_known_diagnostic_identity(self):
        self.assertEqual(extract_failure("prefix scripts/example.py:2:4: F821 Undefined name"),
                         {"path": "scripts/example.py", "line": 2, "rule": "F821"})
        self.assertIsNone(extract_failure("run arbitrary command"))
        self.assertIsNone(extract_failure("portfolio-scripts/checks/test_x.py:1:1: F821 no"))
        self.assertIsNone(extract_failure("scripts/a.py:1:1: F821 x\nscripts/b.py:1:1: F821 y"))

    def test_reproduces_failure_then_retries_parser_error(self):
        source = "def example():\n    return unknown\n\n# intact\n"
        generate = Mock(side_effect=[{"replacement": "def example(:", "abstain": False},
                                     {"replacement": "def example():\n    return 2\n", "abstain": False}])
        patch = propose(source, "scripts/example.py", 2, "F821", generate,
                        lambda text: "F821 undefined name" if "unknown" in text else None)
        self.assertIn("+    return 2", patch)
        self.assertIn("SyntaxError", generate.call_args.args[0]["diagnostic"])
        self.assertEqual(generate.call_count, 2)

    def test_no_original_failure_and_no_unverified_patch(self):
        generator = Mock(return_value={"replacement": "def example():\n    return unknown\n", "abstain": False})
        source = "def example():\n    return unknown\n"
        with self.assertRaises(LocalAIError):
            propose(source, "scripts/example.py", 2, "F821", generator, lambda _: None)
        generator.assert_not_called()
        with self.assertRaises(LocalAIError):
            propose(source, "scripts/example.py", 2, "F821", generator, lambda _: "F821")
        self.assertEqual(generator.call_count, 2)

    def test_native_fix_requires_scope_and_full_validation(self):
        source = "def example():\n    import os, sys\n    return os.name, sys.version\n# intact\n"
        fixed = source.replace("import os, sys", "import os\n    import sys")
        def validate(text):
            return "E401 multiple imports" if "import os, sys" in text else None
        patch = native_patch(source, "scripts/example.py", 2, "E401",
                             lambda _: fixed, validate)
        self.assertIsNotNone(patch)
        self.assertIn("+    import sys", patch)
        self.assertIsNone(native_patch(source, "scripts/example.py", 2, "E401",
                                       lambda _: fixed.replace("# intact", "# changed"), validate))
        self.assertIsNone(native_patch(source, "scripts/example.py", 2, "E401",
                                       lambda _: fixed,
                                       lambda text: "E401" if text == source else "F821"))
        self.assertIsNone(native_patch(source, "scripts/example.py", 2, "E401",
                                       lambda _: fixed, lambda _: None))

    def test_distinct_candidates_can_use_full_retry_budget(self):
        source = "def example():\n    return unknown\n"
        generator = Mock(side_effect=[
            {"replacement": "def example():\n    return missing\n", "abstain": False},
            {"replacement": "def example(:", "abstain": False},
            {"replacement": "def example():\n    return 2\n", "abstain": False},
        ])
        patch = propose(source, "scripts/example.py", 2, "F821", generator,
                        lambda text: "F821" if "unknown" in text or "missing" in text else None)
        self.assertIn("+    return 2", patch)
        self.assertEqual(generator.call_count, 3)
