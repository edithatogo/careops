"""Exercise the actual harness against fictional Git publication boundaries."""
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


@unittest.skipUnless(shutil.which('pwsh'), 'PowerShell is required to execute the actual harness')
class HarnessSecretLines(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.harness = self.root / 'harness'
        self.harness.mkdir()
        self.script = self.harness / 'Test-Harness.ps1'
        shutil.copyfile(ROOT / 'harness/Test-Harness.ps1', self.script)
        self.policy = {
            'name': 'fictional secret-line regression', 'required': [],
            'forbiddenTrackedPrefixes': [], 'workflowFiles': [],
            'allowContentsWrite': False,
        }
        subprocess.run(['git', 'init', '-q', str(self.root)], check=True)

    def check_result(self, allowed):
        (self.harness / 'policy.json').write_text(json.dumps(self.policy))
        result = subprocess.run(
            ['pwsh', '-NoProfile', '-File', str(self.script)],
            cwd=self.root, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode == 0, allowed, result.stdout + result.stderr)

    def test_blank_values_do_not_consume_following_lines_and_values_are_rejected(self):
        for key in ('CLIENT_SECRET', 'ACCESS_TOKEN', 'REFRESH_TOKEN', 'PASSWORD'):
            for ending in ('\n', '\r\n'):
                for populated in (False, True):
                    with self.subTest(key=key, ending=repr(ending), populated=populated):
                        value = 'fictional-value' if populated else ''
                        (self.root / 'sample.env').write_bytes(
                            (key + '=\t' + value + ending + '# Next line is documentation.' + ending).encode()
                        )
                        self.check_result(allowed=not populated)

    def test_secret_review_requires_exact_path_content_and_match(self):
        field = 'password'
        flag = f'{field} = False'
        reviewed = f'args.{flag}\n'.encode()
        source = self.root / 'sample.py'
        source.write_bytes(reviewed)
        review = {
            'contentSha256': sha256(reviewed).hexdigest(),
            'spans': [f'password-assignment:{len("args.")}:{len(flag)}'],
        }
        self.policy['reviewedSecretFindings'] = {source.name: review}
        self.check_result(allowed=True)

        copy = self.root / 'other.py'
        copy.write_bytes(reviewed)
        self.check_result(allowed=False)
        copy.unlink()

        source.write_text(f'args.{field} = "fictional-value"\n')
        self.check_result(allowed=False)

        extra = reviewed + reviewed
        source.write_bytes(extra)
        review['contentSha256'] = sha256(extra).hexdigest()
        self.check_result(allowed=False)

        source.write_text('gh' + 'p_' + 'X' * 24)
        self.check_result(allowed=False)
