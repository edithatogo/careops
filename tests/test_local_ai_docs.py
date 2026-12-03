# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from sync_docs import draft_notes, drift  # noqa: E402


class DocsTests(unittest.TestCase):
    def test_signature_change_without_docs(self):
        change = {"filename": "scripts/example.py", "before": "def main(): pass\n",
                  "after": "def main(value: int): pass\n"}
        self.assertEqual(drift([change]), ["scripts/example.py: public Python signature changed"])
        self.assertEqual(drift([change, {"filename": "docs/manual.md"}]), [])

    def test_workflow_and_cli_change(self):
        self.assertEqual(len(drift([{"filename": ".github/workflows/example.yml"},
                                    {"filename": "scripts/cli.py", "patch": '+parser.add_argument("--flag")'}])), 2)

    def test_invalid_model_output_falls_back_to_change_inventory(self):
        model = Mock()
        model.complete.return_value = {"notes": "not a list"}
        self.assertEqual(draft_notes(["Fictional API change"], model), ["Fictional API change"])
