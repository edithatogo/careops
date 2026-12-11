# SPDX-License-Identifier: Apache-2.0
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from local_llm_runner import LocalAIError, LocalModel, provision, read_manifest, select_role, CACHE_LIMIT  # noqa: E402


class RunnerTests(unittest.TestCase):
    def test_model_size_and_licence_selection(self):
        manifest = read_manifest()
        self.assertLess(manifest["reasoning"]["bytes"], CACHE_LIMIT)
        self.assertEqual(select_role("fast", False), "reasoning")
        self.assertEqual(select_role("fast", True), "fast")
        self.assertEqual(select_role("reasoning", True), "reasoning")

    def test_interrupted_download_is_removed_before_retry(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cache = root / "cache"
            cache.mkdir()
            partial = cache / "model.gguf.part"
            partial.write_bytes(b"fictional incomplete weight")
            with patch("local_llm_runner.verified_download") as download, \
                    patch("local_llm_runner.extract_asset", return_value=root / "server"):
                provision("reasoning", root, cache)
            self.assertFalse(partial.exists())
            self.assertEqual(download.call_count, 1)

    def test_cache_rejects_unexpected_files_and_partial_symlinks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cache = root / "cache"
            cache.mkdir()
            unexpected = cache / "unrelated"
            unexpected.write_text("keep")
            with self.assertRaises(LocalAIError):
                provision("reasoning", root, cache)
            self.assertEqual(unexpected.read_text(), "keep")
            unexpected.unlink()
            partial = cache / "model.gguf.part"
            partial.symlink_to(root / "outside")
            with self.assertRaises(LocalAIError):
                provision("reasoning", root, cache)
            self.assertTrue(partial.is_symlink())

    def test_reject_non_loopback_route(self):
        model = LocalModel(Path("server"), Path("weights"))
        with self.assertRaises(LocalAIError):
            model.request("https://example.invalid")

    def test_actual_token_count_is_enforced(self):
        model = LocalModel(Path("server"), Path("weights"))
        with patch.object(model, "request", side_effect=[
            {"prompt": "mock template"}, {"tokens": list(range(1501))},
        ]) as req:
            with self.assertRaises(LocalAIError):
                model.complete("classify", "fictional", {"type": "object"})
            self.assertEqual(req.call_count, 2)

    def test_structured_output_and_truncation(self):
        model = LocalModel(Path("server"), Path("weights"))
        replies = [{"prompt": "mock"}, {"tokens": [1, 2, 3]},
                   {"choices": [{"finish_reason": "stop", "message": {"content": '{"x": 1}'}}]}]
        with patch.object(model, "request", side_effect=replies) as req:
            self.assertEqual(model.complete("test", {}, {"type": "object"}), {"x": 1})
            self.assertEqual(req.call_args.args[1]["temperature"], 0.1)
            self.assertEqual(req.call_args.args[1]["response_format"]["type"], "json_schema")
        replies[-1]["choices"][0]["finish_reason"] = "length"
        with patch.object(model, "request", side_effect=replies):
            with self.assertRaises(LocalAIError):
                model.complete("test", {}, {"type": "object"})

    def test_refuses_missing_isolation_marker(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(LocalAIError):
                with LocalModel(Path(directory) / "server", Path(directory) / "weights"):
                    self.fail("No server should be started")
