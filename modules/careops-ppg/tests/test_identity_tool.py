import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from build_identity_tool import build, ROOT


class IdentityToolTests(unittest.TestCase):
    def test_package_has_complete_license_notices_and_exact_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'tool.zip'
            proof = build(path)
            with zipfile.ZipFile(path) as archive:
                self.assertIsNone(archive.testzip())
                manifest = json.loads(archive.read('tool-members.json'))
                self.assertEqual(set(archive.namelist()), set(manifest) | {'tool-members.json'})
                self.assertIn('LICENSE', manifest)
                self.assertIn('NOTICE.md', manifest)
                for member, digest in manifest.items():
                    self.assertEqual(archive.read(member), (ROOT / member).read_bytes())
                    self.assertEqual(hashlib.sha256(archive.read(member)).hexdigest(), digest)
                self.assertEqual(proof['members'], manifest)

    def test_build_is_repeatable_and_never_overwrites_an_existing_package(self):
        with tempfile.TemporaryDirectory() as directory:
            first, second = [Path(directory) / name for name in ('first.zip', 'second.zip')]
            build(first); build(second)
            self.assertEqual(first.read_bytes(), second.read_bytes())
            with self.assertRaises(FileExistsError):
                build(first)


if __name__ == '__main__':
    unittest.main()
