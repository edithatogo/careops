"""Offline tests for the schema cache's source and filesystem boundaries."""
import hashlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import cache_schemas as cache

URL = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.0.0/schema.json"
BODY = b'{"type":"object"}'


def entry(**changes):
    value = {"path": "fabric/example.json", "url": URL,
             "sha256": hashlib.sha256(BODY).hexdigest()}
    value.update(changes)
    return value


class Response(io.BytesIO):
    def __init__(self, body=BODY, url=URL):
        super().__init__(body)
        self.url = url

    def geturl(self):
        return self.url


class Opener:
    def __init__(self, response=None, before_open=None):
        self.calls = []
        self.response = response or Response()
        self.before_open = before_open

    def open(self, url, timeout):
        self.calls.append((url, timeout))
        if self.before_open:
            self.before_open()
        return self.response


class SchemaCacheTests(unittest.TestCase):
    def test_verified_download_is_reused_without_a_second_request(self):
        with TemporaryDirectory() as folder:
            root = Path(folder) / "cache"; opener = Opener()
            cache.cache_schemas([entry()], root, opener=opener)
            self.assertEqual((root / "fabric/example.json").read_bytes(), BODY)
            cache.cache_schemas([entry()], root, opener=opener)
            self.assertEqual(opener.calls, [(URL, 30)])

    def test_unqualified_url_or_path_is_rejected_before_any_write(self):
        cases = [
            {"path": "../outside.json"}, {"path": "/outside.json"},
            {"path": "fabric//schema.json"}, {"path": "fabric\\schema.json"},
            {"url": "file:///etc/passwd"},
            {"url": "https://developer.microsoft.com@attacker.test/schema.json"},
            {"url": "https://@developer.microsoft.com/json-schemas/fabric/item/report/schema.json"},
            {"url": "https://developer.microsoft.com:443/json-schemas/fabric/item/report/schema.json"},
            {"url": "https://developer.microsoft.com/json-schemas/fabric/item/../other/schema.json"},
            {"url": URL + "?other=1"},
            {"url": "https://raw.githubusercontent.com/microsoft/RdlMigration/master/RdlMigration.UnitTest/reportdefinition.xsd"},
            {"sha256": "not-a-digest"},
        ]
        for change in cases:
            with self.subTest(change=change), TemporaryDirectory() as folder:
                root = Path(folder) / "cache"; opener = Opener()
                with self.assertRaises(ValueError):
                    cache.cache_schemas([entry(), entry(**change)], root, opener=opener)
                self.assertFalse(root.exists())
                self.assertEqual(opener.calls, [])

    def test_duplicate_paths_and_duplicate_json_members_are_refused(self):
        with TemporaryDirectory() as folder:
            root = Path(folder) / "cache"
            with self.assertRaisesRegex(ValueError, "Duplicate schema cache path"):
                cache.cache_schemas([entry(), entry()], root, opener=Opener())
            self.assertFalse(root.exists())
            manifest = Path(folder) / "manifest.json"
            manifest.write_text('[{"path":"a.json","path":"b.json"}]')
            with self.assertRaisesRegex(ValueError, "Duplicate schema manifest member"):
                cache.read_manifest(manifest)
            manifest.write_text('[{"value":NaN}]')
            with self.assertRaisesRegex(ValueError, "Non-finite"):
                cache.read_manifest(manifest)

    def test_wrong_digest_oversized_body_and_redirect_fail_closed(self):
        for response, message in ((Response(b"wrong"), "digest changed"),
                                  (Response(b"x" * 32), "size limit"),
                                  (Response(BODY, "https://attacker.test/schema"), "redirect refused")):
            with self.subTest(message=message), TemporaryDirectory() as folder:
                root = Path(folder) / "cache"
                with patch.object(cache, "MAX_SCHEMA_BYTES", 16), self.assertRaisesRegex(ValueError, message):
                    cache.cache_schemas([entry()], root, opener=Opener(response))
                self.assertFalse((root / "fabric/example.json").exists())
        with self.assertRaisesRegex(ValueError, "redirects require"):
            cache.NoRedirect().redirect_request(None, None, 302, "redirect", {}, "https://attacker.test")

    def test_existing_drift_and_symlink_are_never_replaced(self):
        with TemporaryDirectory() as folder:
            root = Path(folder) / "cache"; (root / "fabric").mkdir(parents=True)
            target = root / "fabric/example.json"; target.write_bytes(b"retained")
            with self.assertRaisesRegex(ValueError, "digest changed"):
                cache.cache_schemas([entry()], root, opener=Opener())
            self.assertEqual(target.read_bytes(), b"retained")
            target.unlink(); outside = Path(folder) / "outside"; outside.write_bytes(b"private")
            target.symlink_to(outside)
            with self.assertRaisesRegex(ValueError, "Linked schema cache"):
                cache.cache_schemas([entry()], root, opener=Opener())
            self.assertEqual(outside.read_bytes(), b"private")

    def test_concurrent_target_creation_is_not_overwritten_or_accepted(self):
        with TemporaryDirectory() as folder:
            root = Path(folder) / "cache"; target = root / "fabric/example.json"
            opener = Opener(before_open=lambda: target.write_bytes(b"other writer"))
            with self.assertRaises(FileExistsError):
                cache.cache_schemas([entry()], root, opener=opener)
            self.assertEqual(target.read_bytes(), b"other writer")


if __name__ == "__main__":
    unittest.main()
