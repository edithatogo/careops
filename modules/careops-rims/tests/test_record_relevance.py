"""Behavioral relevance/refresh and reviewed-link boundary checks.
SPDX-License-Identifier: Apache-2.0
"""
import copy
import json
import unittest
from scripts.record_relevance import append, display, identity, project
from scripts.record_relevance_intake import initial, prepare


class RecordRelevanceTests(unittest.TestCase):
    def exclude(self, history=None, **extra):
        history = [] if history is None else history
        values = dict(scope='qgip', record_key='source:1', excluded=True,
                      reason='Outside service remit', actor='test operator',
                      observed_utc='2026-11-05T00:00:00Z', expected_head=project(history)['head'])
        values.update(extra)
        return append(history, **values)

    def test_unreviewed_visible_without_promoting_candidate(self):
        row = {'key': 'source:1', 'ReviewState': 'Not reviewed', 'status': 'candidate'}
        result = display([row], [], scope='qgip', key_field='key')
        self.assertEqual(result[0]['ReviewState'], 'Not reviewed')
        self.assertEqual(result[0]['status'], 'candidate')
        self.assertFalse(result[0]['DashboardExcluded'])
        self.assertNotIn('DashboardExcluded', row)

    def test_exclusion_survives_new_version_disappearance_and_return(self):
        history = self.exclude()
        for records in ([{'key': 'source:1', 'version': 'new'}], [], [{'key': 'source:1', 'version': 'later'}]):
            self.assertEqual(display(records, history, scope='qgip', key_field='key'), [])
        self.assertEqual(len(project(history)['decisions']), 1)
        self.assertTrue(display([{'key': 'source:1'}], history, scope='qgip', key_field='key', include_excluded=True)[0]['DashboardExcluded'])

    def test_undo_retains_audit(self):
        history = self.exclude()
        history = self.exclude(history, excluded=False, reason='Reconsidered', observed_utc='2026-11-05T01:00:00Z')
        self.assertEqual(len(history), 2)
        self.assertEqual(len(display([{'key': 'source:1'}], history, scope='qgip', key_field='key')), 1)

    def test_identity_is_typed_literal_and_unambiguous(self):
        self.assertNotEqual(identity('a', 'b:c'), identity('a:b', 'c'))
        self.assertNotEqual(identity('qgip', 'ID'), identity('qgip', 'id'))
        self.assertEqual(len(display([{'key': 'source:1'}], self.exclude(), scope='dora-activities', key_field='key')), 1)

    def test_duplicate_or_missing_identity_refused(self):
        for rows in ([{'key': 'x'}, {'key': 'x'}], [{'key': ''}], [{}]):
            with self.assertRaises(ValueError):
                display(rows, [], scope='qgip', key_field='key')

    def test_stale_head_and_tampered_history_refused(self):
        history = self.exclude()
        with self.assertRaises(ValueError):
            self.exclude(history, expected_head=None)
        altered = copy.deepcopy(history)
        altered[0]['excluded'] = False
        with self.assertRaises(ValueError):
            project(altered)

    def test_native_pair_preimage_and_projection_integrity(self):
        snapshot = {**initial(), 'etag': '"7"'}
        decision = {k: v for k, v in self.exclude()[0].items() if k not in ('previous', 'revision')}
        decision['expected_head'] = None
        plan = prepare(snapshot, decision)
        self.assertEqual(plan['etag'], '"7"')
        self.assertEqual(plan['before'], initial())
        self.assertEqual(project(json.loads(plan['after']['journal'])), json.loads(plan['after']['projection']))
        snapshot['projection'] = '{}'
        with self.assertRaises(ValueError):
            prepare(snapshot, decision)

    def test_reasons_and_actor_and_utc_are_required(self):
        for values in ({'reason': ''}, {'actor': ''}, {'observed_utc': '2026-11-05'}, {'excluded': 'false'}):
            with self.assertRaises(ValueError):
                self.exclude(**values)


if __name__ == '__main__':
    unittest.main()
