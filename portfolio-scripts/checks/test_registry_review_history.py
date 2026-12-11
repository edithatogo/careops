# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Fictional review history, response and due-date behavior."""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import registry_review_history as history


def event(**updates):
    row = {'eventKey': 'event-1', 'requestKey': 'request-1', 'participationId': 'participation-1',
           'registryKey': 'registry-a', 'siteKey': 'site-1', 'reviewType': 'minor',
           'responseState': 'no_change', 'responseDue': '2026-12-01', 'responseDate': '2026-11-20',
           'completionDate': '2026-11-20', 'reviewerRef': 'fictional-reviewer',
           'responseSource': 'fictional-review', 'reportState': 'unknown', 'reportLink': None,
           'evidenceLink': None, 'registryItemLink': None}
    row.update(updates)
    return row


def subject(**updates):
    row = {'participationId': 'participation-1', 'registryKey': 'registry-a', 'siteKey': 'site-1',
           'areaKey': 'area-a', 'contactRefs': ['person-1']}
    row.update(updates)
    return row


class ReviewHistoryTests(unittest.TestCase):
    def test_append_replay_and_conflict_preserve_history(self):
        original = []
        one, added = history.append_event(original, event(), '2026-12-08')
        self.assertTrue(added)
        self.assertEqual(original, [])
        replay, added = history.append_event(one, event(), '2026-12-08')
        self.assertFalse(added)
        self.assertEqual(replay, one)
        with self.assertRaises(ValueError):
            history.append_event(one, event(responseState='changed'), '2026-12-08')
        self.assertEqual(one[0]['responseState'], 'no_change')

    def test_major_never_manufactures_a_minor_completion(self):
        major = event(reviewType='major', completionDate='2023-12-01', responseDate='2023-12-01')
        result = history.due_work([subject()], [major], '2026-12-08')
        self.assertTrue(result['groups'][0]['majorDue'])
        self.assertFalse(result['groups'][0]['minorDue'])
        self.assertIsNone(result['groups'][0]['records'][0]['nextMinor'])
        self.assertIn('minor_date_unknown', {x['reason'] for x in result['exceptions']})
        self.assertFalse(result['email_send'])
        self.assertFalse(result['native_write'])

    def test_latest_explicit_completions_and_leap_day(self):
        old = event(eventKey='old', completionDate='2023-02-28', responseDate='2023-02-28')
        newer = event(eventKey='new', completionDate='2024-02-29', responseDate='2024-02-29')
        major = event(eventKey='major', reviewType='major', completionDate='2024-02-29', responseDate='2024-02-29')
        result = history.due_work([subject()], [newer, old, major], '2027-02-28')
        row = result['groups'][0]['records'][0]
        self.assertEqual(row['nextMinor'], '2025-02-28')
        self.assertEqual(row['nextMajor'], '2027-02-28')
        self.assertTrue(row['minorDue'] and row['majorDue'])

    def test_unknown_pending_and_no_response_do_not_complete(self):
        waiting = event(responseState='pending', responseDate=None, completionDate=None,
                        reviewerRef=None, responseSource=None)
        missing = event(eventKey='missing', reviewType='major', responseState='no_response',
                        responseDate=None, completionDate=None, reviewerRef=None, responseSource=None)
        result = history.due_work([subject()], [waiting, missing], '2026-12-08')
        self.assertEqual(result['groups'], [])
        self.assertEqual({x['reason'] for x in result['exceptions']}, {'minor_date_unknown', 'major_date_unknown'})
        with self.assertRaises(ValueError):
            history.validate_event(missing, '2026-12-01')
        with self.assertRaises(ValueError):
            history.validate_event({**waiting, 'completionDate': '2026-11-20'}, '2026-12-08')

    def test_report_link_and_actual_response_evidence(self):
        linked = event(reportState='available', reportLink='https://example.invalid/report')
        self.assertEqual(history.validate_event(linked, '2026-12-08')['reportLink'], linked['reportLink'])
        long_link = 'https://example.invalid/' + 'report-' * 40
        self.assertEqual(history.validate_event(event(reportState='available', reportLink=long_link),
                                                '2026-12-08')['reportLink'], long_link)
        for invalid in (event(reportState='available'), event(reportState='unknown', reportLink='https://example.invalid/report'),
                        event(reportState='available', reportLink='javascript:alert(1)'),
                        event(responseSource=None), event(reviewerRef=None), event(responseDate=None),
                        event(completionDate='2027-01-01')):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                history.validate_event(invalid, '2026-12-08')
        self.assertIsNone(history.validate_event(event(reportState='none_available'), '2026-12-08')['reportLink'])

    def test_two_services_same_site_are_separate_participations(self):
        other = subject(participationId='participation-2')
        first = event(completionDate='2025-11-20', responseDate='2025-11-20')
        second = event(eventKey='event-2', participationId='participation-2',
                       completionDate='2025-11-21', responseDate='2025-11-21')
        result = history.due_work([subject(), other], [first, second], '2026-12-08')
        self.assertEqual({r['participationId'] for r in result['groups'][0]['records']},
                         {'participation-1', 'participation-2'})
        with self.assertRaises(ValueError):
            history.due_work([subject()], [event(siteKey='wrong-site')], '2026-12-08')
        with self.assertRaises(ValueError):
            history.due_work([subject()], [event(), copy.deepcopy(event())], '2026-12-08')

    def test_manual_request_grouping_replay_and_changed_scope_hold(self):
        selected = subject(registryItemLink='https://example.invalid/registry/one')
        completed = event(completionDate='2025-11-20', responseDate='2025-11-20')
        plan = history.plan_requests([selected], [completed], [], '2026-12-08')
        self.assertEqual(len(plan['requests']), 1)
        request = plan['requests'][0]
        self.assertEqual(request['delivery'], 'manual')
        self.assertFalse(request['email_send'])
        self.assertTrue(request['minorQuestions'])
        self.assertIn('uses, maintains', request['systemQuestion'])
        self.assertEqual(request['subjects'][0]['registryItemLink'], selected['registryItemLink'])
        replay = history.plan_requests([selected], [completed], [request], '2026-12-08')
        self.assertEqual(replay['requests'], [])
        self.assertEqual(replay['replayed'], [request['requestKey']])
        changed = copy.deepcopy(request)
        changed['subjects'][0]['siteKey'] = 'different'
        held = history.plan_requests([selected], [completed], [changed], '2026-12-08')
        self.assertEqual(held['requests'], [])
        self.assertEqual(held['holds'][0]['reason'], 'existing_request_differs')

    def test_missing_contact_and_unknown_dates_stay_exceptions(self):
        missing_contact = subject(areaKey=None, contactRefs=[])
        due = event(completionDate='2025-11-20', responseDate='2025-11-20')
        plan = history.plan_requests([missing_contact], [due], [], '2026-12-08')
        self.assertEqual(plan['requests'], [])
        self.assertTrue({'area_unknown', 'contacts_unknown', 'major_date_unknown'} <=
                        {row['reason'] for row in plan['exceptions']})


if __name__ == '__main__':
    unittest.main()
