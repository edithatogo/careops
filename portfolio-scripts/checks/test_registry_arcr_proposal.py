# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Fictional no-write proposal, conflict and replay cases."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'portfolio-scripts'))
import registry_arcr_proposal as proposal

EXAMPLES = ROOT / 'portfolio/clinical-registry/flows/examples'


def example():
    return (json.loads((EXAMPLES / 'arcr-source.fictional.json').read_text()),
            json.loads((EXAMPLES / 'arcr-target.fictional.json').read_text()))


class ProposalTests(unittest.TestCase):
    def test_source_fields_preimages_and_etags_only(self):
        source, target = example()
        original = copy.deepcopy(target)
        result = proposal.propose(source, target)
        self.assertEqual(target, original)
        self.assertEqual(len(result['proposed_updates']), 2)
        self.assertFalse(result['native_write'])
        for update in result['proposed_updates']:
            self.assertEqual(update['if_match'], '"1"')
            self.assertEqual(update['fields']['ARCRDescription'], 'Fictional source description changed.')
            self.assertEqual(update['preimage']['ARCRDescription'], target['value'][0]['ARCRDescription'])
            self.assertIn('ARCRFullRecord', update['fields'])
            self.assertIn('ARCRChecked', update['fields'])
            self.assertTrue(update['site_change_needs_review'])
            for local in ('ServiceCode', 'OwnerRole', 'RegistryWebsite', 'SiteRole'):
                self.assertNotIn(local, update['fields'])

    def test_one_conflict_holds_all_sites(self):
        source, target = example()
        target['value'][1]['ARCRDescription'] = 'A fictional local edit'
        result = proposal.propose(source, target)
        self.assertEqual(result['proposed_updates'], [])
        self.assertEqual(result['held_registries'][0]['reasons'], ['source_field_conflict'])

    def test_source_value_clearing_holds_all_sites_for_review(self):
        source, target = example()
        source['registries'][0]['fields']['Description']['text'] = ''
        result = proposal.propose(source, target)
        self.assertEqual(result['proposed_updates'], [])
        self.assertEqual(result['held_registries'][0]['reasons'], ['source_value_cleared_needs_review'])

    def test_fictional_applied_fields_replay_as_no_op(self):
        source, target = example()
        result = proposal.propose(source, target)
        by_id = {row['Id']: row for row in target['value']}
        for update in result['proposed_updates']:
            by_id[update['item_id']].update(update['fields'])
            by_id[update['item_id']]['odata.etag'] = '"2"'
        again = proposal.propose(source, target)
        self.assertEqual(again['proposed_updates'], [])
        self.assertEqual(again['held_registries'], [])

    def test_cli_refuses_bad_hash_and_existing_output(self):
        source = EXAMPLES / 'arcr-source.fictional.json'
        target = EXAMPLES / 'arcr-target.fictional.json'
        digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
        local = ROOT / '.local'
        local.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=local) as folder:
            output = Path(folder) / 'proposal.json'
            command = [sys.executable, '-IB', str(Path(proposal.__file__)), '--source', str(source),
                       '--source-sha256', digest(source), '--target', str(target),
                       '--target-sha256', digest(target), '--target-observed-at', '2026-12-07T09:59:00Z',
                       '--output', str(output)]
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 0)
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 2)
            command[command.index('--source-sha256') + 1] = '0' * 64
            command[-1] = str(Path(folder) / 'bad.json')
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 2)
            self.assertFalse((Path(folder) / 'bad.json').exists())


if __name__ == '__main__':
    unittest.main()
