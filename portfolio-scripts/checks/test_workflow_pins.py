"""Prevent mutable remote execution references in shared and module workflows."""
import importlib.util
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import yaml

SPEC = importlib.util.spec_from_file_location('workflow_pins', Path(__file__).resolve().parents[1] / 'check_workflow_pins.py')
PINS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PINS)


class WorkflowPins(unittest.TestCase):
    def test_public_source_validates_security_outside_the_caller(self):
        path = Path(__file__).resolve().parents[2] / '.github/workflows/public-source.yml'
        workflow = yaml.safe_load(path.read_text())
        steps = workflow['jobs']['source']['steps']
        checkout = next(s for s in steps if s.get('uses', '').startswith('actions/checkout@'))
        self.assertEqual(checkout['with']['fetch-depth'], 0)
        step = next(s for s in steps if 'check_workflow_pins.py --security-base' in s.get('run', ''))
        self.assertEqual(step['env']['PUBLISHED_BASE'], '${{ github.event.pull_request.base.sha || github.sha }}')
        self.assertIn('--security-base "$PUBLISHED_BASE"', step['run'])

    def test_security_pin_must_already_ship_the_workflow_on_the_base(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workflows = root / '.github/workflows'
            workflows.mkdir(parents=True)
            git = str(Path(shutil.which('git')).resolve(strict=True))

            def commit(message):
                subprocess.run([git, 'add', '.github'], cwd=root, check=True)
                subprocess.run([git, '-c', 'user.name=Fixture', '-c', 'user.email=fixture',
                                'commit', '-qm', message], cwd=root, check=True)
                return subprocess.check_output([git, 'rev-parse', 'HEAD'], cwd=root, text=True).strip()

            subprocess.run([git, 'init', '-q', '-b', 'main'], cwd=root, check=True)
            caller = workflows / 'security.yml'
            caller.write_text('name: Fixture\n')
            missing = commit('Before reusable workflow')
            (workflows / 'reusable-source-security.yml').write_text('on: workflow_call\n')
            published = commit('Publish reusable workflow')
            subprocess.run([git, 'switch', '-qc', 'candidate'], cwd=root, check=True)
            caller.write_text('name: Candidate\n')
            candidate = commit('PR-only commit with identical reusable workflow')

            for pin, policy, valid in [
                (published, published, True),
                (candidate, candidate, False),
                (missing, missing, False),
                (published, candidate, False),
                ('main', 'main', False),
                ('a' * 40, 'a' * 40, False),
            ]:
                with self.subTest(pin=pin, policy=policy):
                    caller.write_text(yaml.safe_dump({'jobs': {'security': {
                        'uses': 'edithatogo/careops/.github/workflows/reusable-source-security.yml@' + pin,
                        'with': {'policy-revision': policy},
                    }}}))
                    self.assertEqual(not PINS.check_security_pin(root, published), valid)

    def test_remote_commit_local_workflow_and_image_digest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workflow = root / '.github/workflows/ci.yml'
            workflow.parent.mkdir(parents=True)
            for ref, valid in [('actions/checkout@' + 'a' * 40, True), ('org/repo/.github/workflows/ci.yml@' + 'b' * 40, True), ('docker://alpine@sha256:' + 'c' * 64, True), ('$/.github/workflows/ci.yml', True), ('./.github/actions/local', True), ('actions/checkout@v7', False), ('org/repo/.github/workflows/ci.yml@main', False), ('docker://alpine:latest', False)]:
                workflow.write_text('jobs:\n  test:\n    steps:\n      - uses: ' + ref + '\n')
                with self.subTest(ref=ref):
                    self.assertEqual(not PINS.check(root), valid)


if __name__ == '__main__':
    unittest.main()
