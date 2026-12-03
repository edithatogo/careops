# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from resolve_conflicts import ResolutionError, parse_conflicts, resolve_text, scope_prompt  # noqa: E402


def conflict(ours: str, base: str, theirs: str) -> str:
    return f"<<<<<<< HEAD\n{ours}||||||| base\n{base}=======\n{theirs}>>>>>>> branch\n"


class ResolverTests(unittest.TestCase):
    def test_independent_imports_use_fast_path(self):
        source = conflict("import os\nimport sys\n", "import os\n", "import os\nimport json\n")
        self.assertEqual(resolve_text(source, "module.py", None, lambda _: None),
                         "import os\nimport sys\nimport json\n")

    def test_whitespace_preserves_real_change(self):
        source = conflict("x = 1  \n", "x = 1\n", "x = 2\n")
        self.assertEqual(resolve_text(source, "module.py", None, lambda _: None), "x = 2\n")

    def test_string_whitespace_is_not_trivial(self):
        source = conflict('x = "a "\n', 'x = "a"\n', 'x = "b"\n')
        with self.assertRaises(ResolutionError):
            resolve_text(source, "module.py", None, lambda _: None)

    def test_retry_diagnostic_and_outside_hunk(self):
        source = ("def example():\n" + conflict("    return 1\n", "    return 0\n", "    return 2\n")
                  + "\n# unchanged\n")
        calls = []
        def generate(prompt):
            calls.append(prompt)
            return "    return (\n" if len(calls) == 1 else "    return (1, 2)\n"
        self.assertEqual(resolve_text(source, "module.py", generate, lambda _: None),
                         "def example():\n    return (1, 2)\n\n# unchanged\n")
        self.assertEqual(len(calls), 2)
        self.assertIn("SyntaxError", calls[1])
        self.assertNotIn("# unchanged", calls[0])

    def test_linter_error_is_retried(self):
        source = conflict("x = 1\n", "x = 0\n", "x = 2\n")
        calls = []
        def generate(prompt):
            calls.append(prompt)
            return "x = missing\n" if len(calls) == 1 else "x = (1, 2)\n"
        self.assertEqual(resolve_text(source, "module.py", generate,
                         lambda text: "F821 undefined name" if "missing" in text else None), "x = (1, 2)\n")
        self.assertIn("F821 undefined name", calls[1])

    def test_exhausted_retry_does_not_modify_input(self):
        source = conflict("x = 1\n", "x = 0\n", "x = 2\n")
        calls = []
        def generate(prompt):
            calls.append(prompt)
            return "x = (\n"
        with self.assertRaises(ResolutionError):
            resolve_text(source, "module.py", generate, lambda _: None)
        self.assertEqual(len(calls), 2)
        self.assertTrue(parse_conflicts(source))

    def test_abstention_and_non_diff3(self):
        with self.assertRaises(ResolutionError):
            resolve_text(conflict("x = 1\n", "x = 0\n", "x = 2\n"), "module.py", lambda _: "ABSTAIN", lambda _: None)
        with self.assertRaises(ResolutionError):
            parse_conflicts("<<<<<<< HEAD\nx\n=======\ny\n>>>>>>> branch\n")

    def test_prompt_scopes_imports_and_signature(self):
        source = ("import os\nimport json\n\ndef unrelated():\n    return 'sentinel'\n\ndef target():\n"
                  + conflict("    return json.dumps(1)\n", "    return None\n", "    return json.dumps(2)\n"))
        prompt = scope_prompt(source, parse_conflicts(source)[0], "")
        self.assertIn("def target():", prompt)
        self.assertIn("import json", prompt)
        self.assertNotIn("import os", prompt)
        self.assertNotIn("sentinel", prompt)

    def test_distinct_candidates_can_use_full_retry_budget(self):
        source = conflict("x = 1\n", "x = 0\n", "x = 2\n")
        attempts = iter(("x = missing\n", "x = (\n", "x = (1, 2)\n"))
        self.assertEqual(resolve_text(source, "module.py", lambda _: next(attempts),
                         lambda text: "F821" if "missing" in text else None), "x = (1, 2)\n")
