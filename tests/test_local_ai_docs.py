# SPDX-License-Identifier: Apache-2.0
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from sync_docs import draft_notes, drift  # noqa: E402
from local_ai_common import LocalAIError, collect  # noqa: E402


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

    def test_tag_event_verifies_the_ref_before_peeling(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)

            def git(*args):
                return subprocess.run(["git", "-C", str(repo), *args],
                                      check=True, capture_output=True, text=True).stdout.strip()

            git("init", "--quiet", "--initial-branch=main")
            git("config", "user.name", "Fictional CI")
            git("config", "user.email", "ci@example.invalid")
            git("commit", "--allow-empty", "-m", "fictional baseline")
            commit = git("rev-parse", "HEAD")
            git("-c", "tag.gpgSign=false", "tag", "-a", "v1.2.3", "-m", "fictional release")
            tag_object = git("rev-parse", "refs/tags/v1.2.3")
            self.assertNotEqual(tag_object, commit)
            event = {"repository": {"full_name": "edithatogo/careops"},
                     "ref": "refs/tags/v1.2.3", "after": tag_object}
            with patch("local_ai_common.ROOT", repo):
                result = collect("docs", event, "push", repo)
                self.assertEqual(result["head_tag"], commit)
                self.assertEqual(result["tag"], "v1.2.3")
                with self.assertRaises(LocalAIError):
                    collect("docs", {**event, "after": "a" * 40}, "push", repo)
                git("tag", "v1.2.4")
                light = collect("docs", {**event, "ref": "refs/tags/v1.2.4", "after": commit}, "push", repo)
                self.assertEqual(light["head_tag"], commit)
