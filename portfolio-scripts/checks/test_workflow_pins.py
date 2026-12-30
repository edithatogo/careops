"""Prevent mutable remote execution references in shared and module workflows."""
import importlib.util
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
        step = next(s for s in steps if '--print-security-pin' in s.get('run', ''))
        self.assertEqual(step['env']['PUBLISHED_BASE'], '${{ github.event.pull_request.base.sha || github.sha }}')
        self.assertIn('git cat-file -t "$pin"', step['run'])
        self.assertIn('git merge-base --is-ancestor "$pin" "$PUBLISHED_BASE"', step['run'])
        self.assertIn('git ls-tree "$pin" -- .github/workflows/reusable-source-security.yml', step['run'])

    def test_security_pin_requires_matching_immutable_policy_and_callee(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            caller = root / '.github/workflows/security.yml'
            caller.parent.mkdir(parents=True)
            revision = 'a' * 40
            callee = 'edithatogo/careops/.github/workflows/reusable-source-security.yml@'
            valid = {'uses': callee + revision, 'with': {'policy-revision': revision}}
            caller.write_text(yaml.safe_dump({'jobs': {'security': valid}}))
            self.assertEqual(PINS.security_pin(root), revision)
            for job in [
                {},
                {'uses': callee + revision},
                {**valid, 'uses': callee + 'b' * 40},
                {**valid, 'uses': 'other/repo/.github/workflows/reusable-source-security.yml@' + revision},
                {'uses': callee + 'main', 'with': {'policy-revision': 'main'}},
                {'uses': callee + revision[:8], 'with': {'policy-revision': revision[:8]}},
                {**valid, 'with': {'policy-revision': None}},
            ]:
                with self.subTest(job=job):
                    caller.write_text(yaml.safe_dump({'jobs': {'security': job}}))
                    with self.assertRaises(ValueError):
                        PINS.security_pin(root)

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
