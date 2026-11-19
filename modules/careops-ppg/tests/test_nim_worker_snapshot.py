"""Reject a changed execution snapshot before starting a fictional worker."""
import hashlib
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/ppg_nim_worker.py'


class WorkerSnapshotTests(unittest.TestCase):
    def test_changed_file_or_symlink_cannot_be_launched(self):
        for symlink in (False, True):
            with self.subTest(symlink=symlink), tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                source = SCRIPT.read_bytes()
                snapshot = root / ('worker-' + hashlib.sha256(source).hexdigest() + '.py')
                if symlink:
                    alternate = root / 'other.py'
                    alternate.write_bytes(source)
                    snapshot.symlink_to(alternate)
                else:
                    snapshot.write_text('raise AssertionError("untrusted snapshot")\n')
                argv = [str(SCRIPT), 'start', '--state', str(root)]
                with patch.object(sys, 'argv', argv), patch('subprocess.Popen', side_effect=AssertionError('No launch allowed')):
                    with self.assertRaisesRegex(ValueError, 'snapshot differs'):
                        runpy.run_path(str(SCRIPT), run_name='__main__')

    def test_non_private_state_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / 'state'
            root.mkdir(mode=0o755)
            root.chmod(0o755)
            argv = [str(SCRIPT), 'start', '--state', str(root)]
            with patch.object(sys, 'argv', argv), patch('subprocess.Popen', side_effect=AssertionError('No launch allowed')):
                with self.assertRaisesRegex(ValueError, 'private permissions'):
                    runpy.run_path(str(SCRIPT), run_name='__main__')
