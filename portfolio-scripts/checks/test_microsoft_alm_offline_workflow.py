# SPDX-License-Identifier: Apache-2.0
"""Keep the shared offline ALM job limited to existing synthetic controls."""
import copy
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = '.github/workflows/microsoft-alm-offline.yml'
FIXTURE = {
    'on': {'pull_request': {'paths': [WORKFLOW]}},
    'permissions': {'contents': 'read'},
    'jobs': {'offline': {'runs-on': 'ubuntu-latest', 'steps': [
        {'uses': 'actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1',
         'with': {'persist-credentials': False, 'submodules': False}},
        {'uses': 'actions/setup-node@949feb2413d6458794dcd2491c4babbbce0c15c1',
         'with': {'node-version': '26.12.1', 'package-manager-cache': False}},
        {'run': 'node --test harness/powerquery/qualify.test.cjs'},
        {'working-directory': 'modules/careops-rims',
         'run': 'node --test tests/test_m365_qualified.mjs tests/test_m365_workload_lock.mjs tests/test_sharepoint_change_log_read.mjs tests/test_grants_monitor_compatibility.mjs'},
    ]}},
}


class OfflineWorkflowControls(unittest.TestCase):
    def test_offline_fixture(self):
        verify(FIXTURE)

    def test_untrusted_events_credentials_and_native_step_refused(self):
        for update in ('event', 'credential', 'runner', 'extra'):
            with self.subTest(update=update), self.assertRaises(ValueError):
                value = copy.deepcopy(FIXTURE)
                if update == 'event':
                    value['on']['pull_request_target'] = {}
                elif update == 'credential':
                    value['jobs']['offline']['steps'][0]['with']['persist-credentials'] = True
                elif update == 'runner':
                    value['jobs']['offline']['runs-on'] = 'self-hosted'
                else:
                    value['jobs']['offline']['steps'].append({'run': 'echo unreviewed'})
                verify(value)


class RepositoryOfflineWorkflow(unittest.TestCase):
    def test_committed_profile(self):
        verify(yaml.safe_load((ROOT / WORKFLOW).read_text()))


def verify(document):
    events = document.get('on', document.get(True, {}))
    if set(events) != {'pull_request'} or not events['pull_request'].get('paths'):
        raise ValueError('Only scoped ordinary PR events are allowed')
    if document.get('permissions') != FIXTURE['permissions'] or set(document['jobs']) != {'offline'}:
        raise ValueError('Read-only isolated job required')
    job = document['jobs']['offline']
    if job['runs-on'] != 'ubuntu-latest' or set(job) - {'name', 'runs-on', 'timeout-minutes', 'steps'}:
        raise ValueError('Unexpected job scope')
    steps = [{k: v for k, v in step.items() if k != 'name'} for step in job['steps']]
    if steps != FIXTURE['jobs']['offline']['steps']:
        raise ValueError('Unexpected offline execution step')
