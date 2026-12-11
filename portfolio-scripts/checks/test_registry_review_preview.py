# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Fictional review dates, grouping and no-send boundaries."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import registry_review_preview as review


def record(registry='registry-a', site='site-1', area='area-a', contacts=None,
           minor='2026-02-28', major='2024-02-29'):
    return {'registryKey': registry, 'siteKey': site, 'areaKey': area,
            'contactRefs': ['person-1'] if contacts is None else contacts,
            'lastMinorCompleted': minor, 'lastMajorCompleted': major}


class ReviewPreviewTests(unittest.TestCase):
    def test_due_dates_and_multi_site_grouping_are_repeatable(self):
        observation = {'schemaVersion': 1, 'asOf': '2027-02-28', 'records': [
            record(contacts=['person-2', 'person-1', 'person-1']),
            record(site='site-2', contacts=['person-1', 'person-2']),
        ]}
        old = copy.deepcopy(observation)
        result = review.prepare(observation)
        self.assertEqual(result, review.prepare(observation))
        self.assertEqual(observation, old)
        self.assertEqual(len(result['groups']), 1)
        group = result['groups'][0]
        self.assertEqual(group['contactRefs'], ['person-1', 'person-2'])
        self.assertEqual([r['siteKey'] for r in group['records']], ['site-1', 'site-2'])
        self.assertEqual(group['records'][0]['nextMajor'], '2027-02-28')
        self.assertTrue(group['records'][0]['minorDue'])
        self.assertTrue(group['records'][0]['majorDue'])
        self.assertFalse(result['native_write'])
        self.assertFalse(result['email_send'])

    def test_different_recipient_scopes_are_not_combined(self):
        observation = {'schemaVersion': 1, 'asOf': '2027-03-01', 'records': [
            record('registry-a', contacts=['person-1']),
            record('registry-b', contacts=['person-1', 'person-2']),
        ]}
        groups = review.prepare(observation)['groups']
        self.assertEqual(len(groups), 2)
        self.assertEqual(groups[0]['records'][0]['registryKey'], 'registry-a')
        self.assertEqual(groups[1]['records'][0]['registryKey'], 'registry-b')

    def test_same_site_requires_distinct_participation_ids(self):
        first = {**record(), 'participationId': 'participation-one'}
        second = {**record(), 'participationId': 'participation-two'}
        observation = {'schemaVersion': 1, 'asOf': '2027-03-01', 'records': [first, second]}
        result = review.prepare(observation)
        self.assertEqual({r['participationId'] for r in result['groups'][0]['records']},
                         {'participation-one', 'participation-two'})
        with self.assertRaises(ValueError):
            review.prepare({**observation, 'records': [first, record()]})
        with self.assertRaises(ValueError):
            review.prepare({**observation, 'records': [first, first]})

    def test_unknown_dates_and_routing_are_never_invented(self):
        observation = {'schemaVersion': 1, 'asOf': '2027-03-01', 'records': [
            record('registry-a', major=None),
            record('registry-b', area=None, contacts=[]),
            record('registry-c', minor=None, major=None),
        ]}
        result = review.prepare(observation)
        self.assertEqual([r['registryKey'] for r in result['groups'][0]['records']], ['registry-a'])
        self.assertIsNone(result['groups'][0]['records'][0]['nextMajor'])
        reasons = {(e['registryKey'], e['reason']) for e in result['exceptions']}
        self.assertIn(('registry-a', 'major_date_unknown'), reasons)
        self.assertIn(('registry-b', 'area_unknown'), reasons)
        self.assertIn(('registry-b', 'contacts_unknown'), reasons)
        self.assertIn(('registry-c', 'minor_date_unknown'), reasons)
        self.assertIn(('registry-c', 'major_date_unknown'), reasons)

    def test_future_completion_duplicate_and_bad_hash_refuse(self):
        observation = {'schemaVersion': 1, 'asOf': '2027-01-01', 'records': [record(minor='2027-01-02')]}
        with self.assertRaises(ValueError):
            review.prepare(observation)
        observation['records'] = [record(), record()]
        with self.assertRaises(ValueError):
            review.prepare(observation)
        observation['records'] = [record()]
        local = Path(__file__).resolve().parents[2] / '.local'
        local.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=local) as folder:
            source, output = Path(folder) / 'input.json', Path(folder) / 'preview.json'
            source.write_text(json.dumps(observation), encoding='utf-8')
            command = [sys.executable, '-IB', str(Path(review.__file__)), '--input', str(source),
                       '--input-sha256', hashlib.sha256(source.read_bytes()).hexdigest(),
                       '--output', str(output)]
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 0)
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 2)
            command[command.index('--input-sha256') + 1] = '0' * 64
            command[-1] = str(Path(folder) / 'bad.json')
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 2)
            self.assertFalse((Path(folder) / 'bad.json').exists())


if __name__ == '__main__':
    unittest.main()
