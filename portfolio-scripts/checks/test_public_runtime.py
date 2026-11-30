"""Source provenance and unavailable-module refusal for the real integration gate."""
import importlib.util
import json
from copy import deepcopy
import os
import yaml
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / 'scripts/qualify_public_module_runtime.py'
spec = importlib.util.spec_from_file_location('public_runtime', SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


release_spec = importlib.util.spec_from_file_location('release_pins', ROOT / 'scripts/validate_credentialing_release_pins.py')
release_module = importlib.util.module_from_spec(release_spec)
release_spec.loader.exec_module(release_module)


class Provenance(unittest.TestCase):
    def test_process_composition_requires_all_pins_together(self):
        qualification = json.loads((ROOT / 'portfolio/public-runtime-compatibility.json').read_text())
        publication = json.loads((ROOT / 'PUBLIC_SOURCE_FILES.json').read_text())
        topology = json.loads((ROOT / 'portfolio/repos.json').read_text())
        current = qualification['modules']['careops-process']
        publication['gitlinks']['modules/careops-process'] = current
        next(item for item in topology['components'] if item['name'] == 'careops-process')['publicSourceCommit'] = current
        self.assertEqual(release_module.validate_current_process_pin(current, qualification, publication, topology), [])
        for case in ('consumer', 'inventory', 'composition', 'duplicate', 'path'):
            with self.subTest(case=case):
                q, p, t = deepcopy(qualification), deepcopy(publication), deepcopy(topology)
                selected = next(item for item in t['components'] if item['name'] == 'careops-process')
                if case == 'consumer':
                    q['modules']['careops-process'] = '0' * 40
                elif case == 'inventory':
                    p['gitlinks']['modules/careops-process'] = '0' * 40
                elif case == 'composition':
                    selected['publicSourceCommit'] = '0' * 40
                elif case == 'duplicate':
                    t['components'].append(deepcopy(selected))
                else:
                    selected['path'] = 'wrong-module'
                self.assertTrue(release_module.validate_current_process_pin(current, q, p, t))

    def test_historical_release_and_current_source_pins_require_separate_exact_evidence(self):
        qualification = json.loads((ROOT / 'portfolio/public-runtime-compatibility.json').read_text())
        publication = json.loads((ROOT / 'PUBLIC_SOURCE_FILES.json').read_text())
        released = qualification['releaseBaseline']['careops-approve']
        current = qualification['modules']['careops-approve']
        publication['gitlinks']['careops-approve'] = current
        self.assertEqual(release_module.validate_current_approve_pin(released, current, qualification, publication), [])
        for case in ('unqualified-current', 'changed-baseline', 'missing-contract', 'invalid-digest', 'unreviewed-pin'):
            with self.subTest(case=case):
                q, p = deepcopy(qualification), deepcopy(publication)
                if case == 'unqualified-current': q['modules']['careops-approve'] = '0' * 40
                elif case == 'changed-baseline': q['releaseBaseline']['careops-approve'] = '0' * 40
                elif case == 'missing-contract': q['unchangedReleaseContracts'].pop(next(iter(q['unchangedReleaseContracts'])))
                elif case == 'invalid-digest': q['unchangedReleaseContracts'][next(iter(q['unchangedReleaseContracts']))] = 'not-a-digest'
                else: p['gitlinks']['careops-approve'] = '0' * 40
                self.assertTrue(release_module.validate_current_approve_pin(released, current, q, p))

    def test_exact_revision_and_dirty_tracked_source(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            def git(*args):
                return subprocess.run(['git', *args], cwd=root, check=True, capture_output=True, text=True).stdout.strip()
            git('init')
            (root / 'source.txt').write_text('qualified source\n')
            git('add', 'source.txt')
            git('-c', 'user.name=Synthetic CI', '-c', 'user.email=synthetic@example.invalid', 'commit', '-m', 'fixture')
            commit = git('rev-parse', 'HEAD')
            original = module.subprocess.run
            with patch.object(module.subprocess, 'run', wraps=original) as calls:
                module.verify_source(root, commit)
            self.assertEqual(len(calls.call_args_list), 2)
            self.assertTrue(all(Path(call.args[0][0]).is_absolute() for call in calls.call_args_list))
            with self.assertRaises(ValueError):
                module.verify_source(root, '0' * 40)
            (root / 'source.txt').write_text('changed source\n')
            with self.assertRaises(subprocess.CalledProcessError):
                module.verify_source(root, commit)

    def test_source_verification_refuses_missing_git_without_launching(self):
        with (
            patch.object(module.shutil, 'which', return_value=None),
            patch.object(module.subprocess, 'run') as launch,
            self.assertRaisesRegex(FileNotFoundError, 'Git executable is unavailable'),
        ):
            module.verify_source(Path('.'), '0' * 40)
        launch.assert_not_called()

    def test_actual_terminal_receipt_handles_bootstrap_failure_and_preserves_scope(self):
        workflow = yaml.safe_load((ROOT / '.github/workflows/credentialing-cross-module.yml').read_text())
        step = next(step for step in workflow['jobs']['public-runtime']['steps'] if step.get('name') == 'Record terminal execution outcomes')
        for install, qualification, existing in [('failure', 'skipped', False), ('success', 'success', True)]:
            with self.subTest(install=install), tempfile.TemporaryDirectory() as temporary:
                receipt = Path(temporary) / 'dist/public-runtime-compatibility.json'
                if existing:
                    receipt.parent.mkdir()
                    receipt.write_text(json.dumps({'passed': True, 'testsRun': 9, 'producerRuntimeQualified': False}))
                env = {**os.environ, 'GITHUB_SHA': '1' * 40, 'INSTALL_OUTCOME': install, 'QUALIFICATION_OUTCOME': qualification}
                interpreter = Path(temporary) / '.venv-careops-ci/bin/python'
                interpreter.parent.mkdir(parents=True)
                interpreter.symlink_to(sys.executable)
                env['GITHUB_WORKSPACE'] = temporary
                subprocess.run(['bash', '-e', '-c', step['run']], cwd=temporary, env=env, check=True)
                data = json.loads(receipt.read_text())
                self.assertIs(data['passed'], existing)
                self.assertIs(data['producerRuntimeQualified'], False)
                self.assertEqual(data['installOutcome'], install)
                self.assertEqual(data['qualificationOutcome'], qualification)

    def test_receipt_does_not_fall_back_to_an_ambient_python_after_setup_failure(self):
        workflow = yaml.safe_load((ROOT / '.github/workflows/credentialing-cross-module.yml').read_text())
        step = next(s for s in workflow['jobs']['public-runtime']['steps'] if s.get('name') == 'Record terminal execution outcomes')
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(['bash', '-euc', step['run']], cwd=tmp, env={**os.environ, 'GITHUB_WORKSPACE': tmp}, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            receipt = json.loads((Path(tmp) / 'dist/public-runtime-compatibility.json').read_text())
            self.assertFalse(receipt['passed'])
            self.assertFalse(receipt['producerRuntimeQualified'])
            self.assertEqual(receipt['setupFailure'], 'helper-environment-unavailable')

    def test_absent_modules_fail_with_retained_unqualified_receipt(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            receipt = root / 'receipt.json'
            result = subprocess.run([sys.executable, str(SCRIPT), '--module-root', str(root), '--receipt', str(receipt)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            data = json.loads(receipt.read_text())
            self.assertIs(data['passed'], False)
            self.assertIs(data['producerRuntimeQualified'], False)
            self.assertIs(data['productionWrites'], False)
            self.assertEqual(data['setupFailure'], 'FileNotFoundError')


if __name__ == '__main__':
    unittest.main()
