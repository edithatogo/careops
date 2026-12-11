# SPDX-License-Identifier: Apache-2.0
"""Check existing official PAC action routes without executing workflow steps."""
import unittest
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PREFIX = 'microsoft/powerplatform-actions/'
CURRENT = '6e91314a9c6e694ea5c894fe8c40e09d73aa892b'
RELEASE = '59c0b2abadc26618ca914c689ab9dc399da4d6bb'
SOLUTION_GATE = '0e44beb5424af932af47250a2568eba4c259e3d8'
ROUTES = {
    '.github/workflows/approve.yml': CURRENT,
    '.github/workflows/fcd-source.yml': CURRENT,
    '.github/workflows/solution-quality-gate.yml': SOLUTION_GATE,
    'careops-approve/.github/workflows/validate.yml': CURRENT,
    'careops-approve/.github/workflows/deploy-pilot.yml': CURRENT,
    'modules/careops-decisions/.github/workflows/validate.yml': CURRENT,
    'modules/careops-decisions/.github/workflows/release-artifact.yml': CURRENT,
    'modules/careops-costing/.github/workflows/source-ci.yml': CURRENT,
}


class PinControls(unittest.TestCase):
    def workflow(self, pin=CURRENT, version='2.13.1'):
        return {'jobs': {'fixture': {'steps': [
            {'uses': PREFIX + 'actions-install@' + pin,
             'with': {'pac-version-override': version, 'add-tools-to-path': True}},
            {'uses': PREFIX + 'pack-solution@' + pin},
        ]}}}

    def test_exact_route(self):
        self.assertEqual(2, verify(self.workflow(), CURRENT, '2.13.1'))

    def test_unreviewed_pin_or_pac_version_refused(self):
        for pin, version in [('main', '2.13.1'), (RELEASE, '2.13.1'), (CURRENT, '2.16.1')]:
            with self.subTest(pin=pin, version=version), self.assertRaises(ValueError):
                verify(self.workflow(pin, version), CURRENT, '2.13.1')

    def test_solution_gate_rejects_mixed_action_revisions(self):
        value = self.workflow(SOLUTION_GATE)
        self.assertEqual(2, verify(value, SOLUTION_GATE, '2.13.1'))
        value['jobs']['fixture']['steps'][0]['uses'] = PREFIX + 'actions-install@' + RELEASE
        with self.assertRaises(ValueError):
            verify(value, SOLUTION_GATE, '2.13.1')

    def test_missing_or_late_install_refused(self):
        value = self.workflow()
        value['jobs']['fixture']['steps'].reverse()
        with self.assertRaises(ValueError):
            verify(value, CURRENT, '2.13.1')
        with self.assertRaises(ValueError):
            verify({'jobs': {}}, CURRENT, '2.13.1')

    def test_discovery_includes_standalone_workflows(self):
        paths = ['.github/workflows/a.yml', 'modules/fixture/.github/workflows/b.yaml',
                 'careops-approve/.github/workflows/c.yml', 'docs/example.yml']
        self.assertEqual(paths[:3], workflow_paths(paths))

    def test_ambient_pac_and_new_action_refused(self):
        value = self.workflow()
        value['jobs']['fixture']['steps'][0]['with']['use-preinstalled-pac'] = True
        with self.assertRaises(ValueError):
            verify(value, CURRENT, '2.13.1')
        value = self.workflow()
        value['jobs']['fixture']['steps'][1]['uses'] = PREFIX + 'delete-environment@' + CURRENT
        with self.assertRaises(ValueError):
            verify(value, CURRENT, '2.13.1')


class RepositoryPinContract(unittest.TestCase):
    def test_observed_workflow_routes(self):
        manifest = json.loads((ROOT / 'careops-approve/tooling/powerplatform-tools.json').read_text())
        version = manifest['tools']['pac']['version']
        self.assertEqual(version, manifest['ciQualification']['pac'])
        for path, pin in ROUTES.items():
            with self.subTest(path=path):
                self.assertGreater(verify(yaml.safe_load((ROOT / path).read_text()), pin, version), 0)
        inventory = json.loads((ROOT / 'PUBLIC_SOURCE_FILES.json').read_text())
        for relative in workflow_paths(inventory['files']):
            path = ROOT / relative
            document = yaml.safe_load(path.read_text())
            if any(str(step.get('uses', '')).startswith(PREFIX)
                   for job in document.get('jobs', {}).values() for step in job.get('steps', [])):
                self.assertIn(path.relative_to(ROOT).as_posix(), ROUTES)


def workflow_paths(files):
    return [name for name in files if Path(name).suffix in {'.yml', '.yaml'}
            and Path(name).parent.name == 'workflows'
            and Path(name).parent.parent.name == '.github']


def verify(document, revision, pac_version):
    count = 0
    for job in document['jobs'].values():
        installed = False
        for step in job.get('steps', []):
            reference = step.get('uses', '')
            if not isinstance(reference, str) or not reference.startswith(PREFIX):
                continue
            action, _, pin = reference[len(PREFIX):].partition('@')
            if pin != revision or action not in {'actions-install', 'pack-solution', 'unpack-solution', 'check-solution', 'import-solution'}:
                raise ValueError('Unreviewed Power Platform action or revision')
            count += 1
            if action == 'actions-install':
                inputs = step.get('with', {})
                if inputs.get('pac-version-override') != pac_version or inputs.get('use-preinstalled-pac') not in (None, False, 'false'):
                    raise ValueError('Explicit reviewed PAC installer required')
                installed = True
            elif not installed:
                raise ValueError('Action precedes reviewed installer in its job')
    if not count:
        raise ValueError('Expected Power Platform action route missing')
    return count
