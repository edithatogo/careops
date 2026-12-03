import copy
import json
from pathlib import Path
import unittest

from scripts.ppg_accreditation_requests import (
    fingerprint, replay_narratives, replay_requests, validate_narratives,
    validate_package, work_view,
)


class AccreditationRequestTests(unittest.TestCase):
    def setUp(self):
        self.graph = json.loads(Path(
            'tests/fixtures/accreditation/minimal-graph.json').read_text())
        self.package = json.loads(Path(
            'tests/fixtures/accreditation/requests.json').read_text())

    def test_request_to_accepted_response_preserves_unknown_assessment(self):
        original_graph = copy.deepcopy(self.graph)
        original_package = copy.deepcopy(self.package)
        result = validate_package(self.package, self.graph, '2026-10-26')
        self.assertEqual(result['counts'], {
            'requests': 2, 'assignmentEvents': 3, 'responseEvents': 3,
        })
        self.assertEqual(result['acceptedResponses'], 1)
        self.assertEqual(result['overdueOpenRequests'], 1)
        self.assertFalse(result['assessmentOutcomeChanges'])
        self.assertFalse(result['emailEnabled'])
        self.assertEqual(result['directAlertPaths'], 0)
        self.assertEqual(result['indirectAlertPaths'], 0)
        self.assertEqual(result['nativeWrites'], 0)
        self.assertEqual(self.graph, original_graph)
        self.assertEqual(self.package, original_package)
        self.assertEqual(self.graph['assessments'][0]['outcome'], 'unknown')

    def test_owner_and_delegate_views_return_only_bounded_work_fields(self):
        expected = [{
            'RequestKey': 'request-complete',
            'AssessmentKey': 'a1',
            'ExpectationVersionKey': 'expect-v1',
            'DueDate': '2026-10-20',
            'RequestState': 'completed',
        }]
        owner_view = work_view(self.package, 'fixture-role-evidence-owner')
        self.assertEqual(owner_view[0], expected[0])
        self.assertEqual(len(owner_view), 2)
        self.assertEqual(owner_view[1]['RequestState'], 'open')
        self.assertEqual(work_view(self.package, 'fixture-role-cover'), expected)
        self.assertEqual(work_view(self.package, 'unassigned-person'), [])

    def test_replay_is_noop_and_preserves_human_edits_and_event_history(self):
        existing = copy.deepcopy(self.package['requests'])
        existing[0]['HumanNote'] = 'Changed by a human after the original save.'
        existing[0]['DueDate'] = '2026-10-22'
        # Due date is part of the idempotency identity; a human edit creates a
        # conditional conflict instead of being overwritten by stale replay.
        with self.assertRaisesRegex(ValueError, 'Conditional request conflict'):
            replay_requests(existing, [self.package['requests'][0]])

        existing = copy.deepcopy(self.package['requests'])
        existing[0]['HumanNote'] = 'Changed by a human after the original save.'
        result, receipts = replay_requests(existing, [self.package['requests'][0]])
        self.assertEqual(receipts, [{
            'RequestKey': 'request-complete', 'result': 'unchanged-replay',
        }])
        self.assertEqual(result[0]['HumanNote'],
                         'Changed by a human after the original save.')
        self.assertEqual(len(result), len(existing))

    def test_new_request_creates_once_then_replay_is_unchanged(self):
        proposed = copy.deepcopy(self.package['requests'][0])
        proposed['RequestKey'] = 'request-new'
        proposed['RequestDedupeKey'] = 'ctx1|a1|expect-v1|scope1|2026-11-01'
        proposed['DueDate'] = '2026-11-01'
        proposed['RequestState'] = 'open'
        for field in ('CompletedAt', 'CompletedByIdentityRef',
                      'CompletionDecisionRef', 'CompletionRationale'):
            proposed.pop(field, None)
        proposed['RequestFingerprint'] = fingerprint(proposed)
        current, receipts = replay_requests(self.package['requests'], [proposed])
        self.assertEqual(receipts[0]['result'], 'created-once')
        self.assertEqual(len(current), 3)
        unchanged, receipts = replay_requests(current, [proposed])
        self.assertEqual(receipts[0]['result'], 'unchanged-replay')
        self.assertEqual(unchanged, current)

    def test_replay_refuses_duplicate_semantic_identity(self):
        proposed = copy.deepcopy(self.package['requests'][0])
        proposed['RequestKey'] = 'request-duplicate-key'
        proposed['RequestFingerprint'] = fingerprint(proposed)
        with self.assertRaisesRegex(ValueError, 'Duplicate request semantic identity'):
            replay_requests(self.package['requests'], [proposed])

    def test_replay_refuses_preexisting_duplicate_request_keys(self):
        duplicate = copy.deepcopy(self.package['requests'][0])
        with self.assertRaisesRegex(ValueError, 'Existing request key'):
            replay_requests(self.package['requests'] + [duplicate], [])

    def test_response_must_link_to_exact_assessment_mapping_and_version(self):
        event = self.package['responseEvents'][1]
        event['MappingKey'] = 'map2'
        with self.assertRaisesRegex(ValueError, 'mapping identity/version mismatch'):
            validate_package(self.package, self.graph, '2026-10-26')

    def test_response_cannot_change_exact_evidence_version_during_review(self):
        event = self.package['responseEvents'][1]
        event['EvidenceVersionKey'] = 'ev1'
        event['MappingKey'] = 'map1'
        with self.assertRaisesRegex(ValueError, 'Review state changed evidence version'):
            validate_package(self.package, self.graph, '2026-10-26')

    def test_received_response_is_not_accepted_and_cannot_close_request(self):
        self.package['requests'][0]['RequestState'] = 'open'
        self.package['responseEvents'] = self.package['responseEvents'][:1]
        result = validate_package(self.package, self.graph, '2026-10-26')
        self.assertEqual(result['acceptedResponses'], 0)
        self.assertFalse(result['assessmentOutcomeChanges'])

    def test_completed_request_without_response_is_rejected(self):
        self.package['responseEvents'] = []
        with self.assertRaisesRegex(ValueError, 'Completed request needs accepted'):
            validate_package(self.package, self.graph, '2026-10-26')

    def test_dates_reject_trailing_garbage_and_accept_valid_iso_timestamp(self):
        self.package['requests'][0]['RequestedAt'] = '2026-10-01not-a-date'
        self.package['requests'][0]['RequestFingerprint'] = fingerprint(
            self.package['requests'][0])
        with self.assertRaisesRegex(ValueError, 'Invalid date RequestedAt'):
            validate_package(self.package, self.graph, '2026-10-26')

        self.package['requests'][0]['RequestedAt'] = '2026-10-01T09:30:00Z'
        self.package['requests'][0]['RequestFingerprint'] = fingerprint(
            self.package['requests'][0])
        self.assertEqual(validate_package(
            self.package, self.graph, '2026-10-26')['counts']['requests'], 2)

    def test_timestamped_request_requires_utc_offset(self):
        request = self.package['requests'][0]
        request['RequestedAt'] = '2026-10-01T09:30:00'
        request['RequestFingerprint'] = fingerprint(request)
        with self.assertRaisesRegex(ValueError, 'Invalid date RequestedAt'):
            validate_package(self.package, self.graph, '2026-10-26')

    def test_request_and_history_events_cannot_be_future_dated(self):
        request = self.package['requests'][0]
        request['RequestedAt'] = '2026-10-27'
        with self.assertRaisesRegex(ValueError, 'Request date is in the future'):
            validate_package(self.package, self.graph, '2026-10-26')

        request['RequestedAt'] = '2026-10-10'
        request['CompletedAt'] = '2026-10-27'
        with self.assertRaisesRegex(ValueError, 'Request completion date is in the future'):
            validate_package(self.package, self.graph, '2026-10-26')

        request['CompletedAt'] = '2026-10-20'
        self.package['assignmentEvents'][0]['EffectiveAt'] = '2026-10-27'
        with self.assertRaisesRegex(ValueError, 'Assignment event date is in the future'):
            validate_package(self.package, self.graph, '2026-10-26')

        self.package['assignmentEvents'][0]['EffectiveAt'] = '2026-10-01'
        request['RequestedAt'] = '2026-10-01'
        self.package['responseEvents'][0]['OccurredAt'] = '2026-10-27'
        with self.assertRaisesRegex(ValueError, 'Response event date is in the future'):
            validate_package(self.package, self.graph, '2026-10-26')

    def test_invalid_response_transition_is_rejected(self):
        self.package['responseEvents'][2]['State'] = 'received'
        with self.assertRaisesRegex(ValueError, 'Invalid response state transition'):
            validate_package(self.package, self.graph, '2026-10-26')

    def test_response_cannot_start_with_acceptance_or_review(self):
        for state in ('accepted', 'reviewed', 'rejected'):
            package = copy.deepcopy(self.package)
            event = package['responseEvents'][-1]
            event.update(State=state, PreviousResponseEventKey=None)
            package['responseEvents'] = [event]
            with self.subTest(state=state):
                with self.assertRaisesRegex(ValueError, 'begin with receipt'):
                    validate_package(package, self.graph, '2026-10-26')

    def test_events_cannot_precede_request_and_closure_cannot_precede_acceptance(self):
        for collection, field, message in (
                ('assignmentEvents', 'EffectiveAt', 'Assignment precedes request'),
                ('responseEvents', 'OccurredAt', 'Response precedes request')):
            package = copy.deepcopy(self.package)
            package[collection][0][field] = '2026-09-30'
            with self.subTest(collection=collection):
                with self.assertRaisesRegex(ValueError, message):
                    validate_package(package, self.graph, '2026-10-26')
        self.package['requests'][0]['CompletedAt'] = '2026-10-19'
        with self.assertRaisesRegex(ValueError, 'completion precedes accepted'):
            validate_package(self.package, self.graph, '2026-10-26')

    def test_blank_or_malformed_actor_has_no_work_view(self):
        for actor in (None, [], '', ' '):
            self.assertEqual(work_view(self.package, actor), [])

    def test_closure_chronology_compares_timezone_qualified_instants(self):
        self.package['requests'][0]['CompletedAt'] = '2026-10-20T12:30:00+01:00'
        self.package['responseEvents'][-1]['OccurredAt'] = '2026-10-20T12:00:00Z'
        with self.assertRaisesRegex(ValueError, 'completion precedes accepted'):
            validate_package(self.package, self.graph, '2026-10-26')

    def test_narrative_append_rejects_sequence_gap_and_identity_change(self):
        rows = self.package['narratives']
        proposal = copy.deepcopy(rows[-1])
        proposal.update(NarrativeVersionKey='new-version', VersionNumber=99,
                        SupersedesVersionKey=rows[-1]['NarrativeVersionKey'])
        with self.assertRaisesRegex(ValueError, 'sequence gap'):
            replay_narratives(rows, [proposal])
        proposal['VersionNumber'] = rows[-1]['VersionNumber'] + 1
        proposal['AssessmentKey'] = 'different-assessment'
        with self.assertRaisesRegex(ValueError, 'changed assessment identity'):
            replay_narratives(rows, [proposal])

    def test_narrative_history_and_append_reject_reversed_edit_dates(self):
        rows = self.package['narratives']
        rows[-1]['EditedAt'] = '2020-01-01'
        with self.assertRaisesRegex(ValueError, 'chronology reversed'):
            validate_narratives(rows, self.graph)
        with self.assertRaisesRegex(ValueError, 'chronology reversed'):
            replay_narratives(rows[:1], rows[1:])

    def test_unchanged_replay_refuses_partial_or_corrupt_existing_history(self):
        original = copy.deepcopy(self.package['narratives'])
        for defect in ('missing-first', 'chain', 'identity', 'chronology', 'boolean-version'):
            rows = copy.deepcopy(original)
            if defect == 'missing-first':
                rows = rows[1:]
            elif defect == 'chain':
                rows[-1]['SupersedesVersionKey'] = 'missing-predecessor'
            elif defect == 'identity':
                rows[-1]['AssessmentKey'] = 'different-assessment'
            elif defect == 'chronology':
                rows[-1]['EditedAt'] = '2020-01-01'
            else:
                rows[0]['VersionNumber'] = True
            before = copy.deepcopy(rows)
            with self.subTest(defect=defect):
                with self.assertRaises(ValueError):
                    replay_narratives(rows, [rows[-1]])
                self.assertEqual(rows, before)
        result, receipts = replay_narratives(original, original)
        self.assertEqual(result, original)
        self.assertTrue(all(row['result'] == 'unchanged-replay' for row in receipts))

    def test_response_history_orders_same_day_instants_by_utc_time(self):
        events = self.package['responseEvents'][:2]
        events[0]['OccurredAt'] = '2026-10-18T23:00:00-08:00'
        events[1]['OccurredAt'] = '2026-10-19T06:00:00Z'
        self.package['responseEvents'] = events
        with self.assertRaisesRegex(ValueError, 'Response history chain mismatch'):
            validate_package(self.package, self.graph, '2026-10-26')

    def test_assignment_history_orders_same_day_instants_by_utc_time(self):
        events = self.package['assignmentEvents'][:2]
        events[0]['EffectiveAt'] = '2026-10-01T23:00:00-08:00'
        events[1]['EffectiveAt'] = '2026-10-02T06:00:00Z'
        self.package['assignmentEvents'] = events
        with self.assertRaisesRegex(ValueError, 'Assignment history chain mismatch'):
            validate_package(self.package, self.graph, '2026-10-26')

    def test_alert_delivery_must_remain_disabled(self):
        self.package['delivery']['indirectAlertPaths'] = ['workflow-email']
        with self.assertRaisesRegex(ValueError, 'not fail-closed'):
            validate_package(self.package, self.graph, '2026-10-26')

    def test_operational_identity_cannot_be_inferred_from_local_fixture(self):
        self.package['fixtureOnly'] = False
        with self.assertRaisesRegex(ValueError, 'cannot qualify operational identities'):
            validate_package(self.package, self.graph, '2026-10-26')

    def test_versioned_narratives_keep_exact_citations_gaps_and_improvement_refs(self):
        result = validate_narratives(self.package['narratives'], self.graph)
        self.assertEqual(result, {
            'narratives': 1, 'narrativeVersions': 2, 'citations': 3,
            'gapReferences': 2, 'improvementReferences': 2,
            'assessmentOutcomeChanges': False,
        })
        self.assertEqual(self.graph['assessments'][0]['outcome'], 'unknown')

    def test_narrative_citation_must_resolve_exact_mapping_version_and_locator(self):
        self.package['narratives'][1]['Citations'][1]['EvidenceVersionKey'] = 'ev1'
        with self.assertRaisesRegex(ValueError, 'citation identity/version/locator mismatch'):
            validate_narratives(self.package['narratives'], self.graph)
        self.package['narratives'][1]['Citations'][1]['EvidenceVersionKey'] = 'ev3'
        self.package['narratives'][1]['Citations'][1]['Locator'] = ''
        with self.assertRaisesRegex(ValueError, 'citation identity/version/locator mismatch'):
            validate_narratives(self.package['narratives'], self.graph)

    def test_narrative_references_must_be_structured_and_nonempty(self):
        self.package['narratives'][0]['Citations'][0] = 'map1'
        with self.assertRaisesRegex(ValueError, 'structured reference'):
            validate_narratives(self.package['narratives'], self.graph)
        self.package['narratives'][0]['Citations'][0] = {
            'MappingKey': 'map1', 'EvidenceVersionKey': 'ev1',
            'Locator': 'fictional section 1',
        }
        self.package['narratives'][0]['GapRefs'] = ['']
        with self.assertRaisesRegex(ValueError, 'GapRefs must be explicit'):
            validate_narratives(self.package['narratives'], self.graph)

    def test_narrative_version_requires_valid_date_and_positive_integer(self):
        row = self.package['narratives'][1]
        row['EditedAt'] = '2026-10-01trailing'
        with self.assertRaisesRegex(ValueError, 'Invalid date EditedAt'):
            validate_narratives(self.package['narratives'], self.graph)

        row['EditedAt'] = '2026-10-01T09:30:00Z'
        row['VersionNumber'] = True
        with self.assertRaisesRegex(ValueError, 'Invalid narrative version number'):
            validate_narratives(self.package['narratives'], self.graph)

    def test_narrative_replay_retains_human_edits_and_appends_next_version(self):
        existing = copy.deepcopy(self.package['narratives'])
        existing[1]['Body'] = 'Human-edited text saved after the fixture version.'
        existing[1]['HumanEditNote'] = 'Preserve this change.'
        original = copy.deepcopy(existing)
        with self.assertRaisesRegex(ValueError, 'Conditional narrative version conflict'):
            replay_narratives(existing, [self.package['narratives'][1]])
        self.assertEqual(existing, original)

        result, receipts = replay_narratives(existing, [existing[1]])
        self.assertEqual(receipts[0]['result'], 'unchanged-replay')
        self.assertEqual(result, existing)

        new_version = copy.deepcopy(existing[1])
        new_version.update({
            'NarrativeVersionKey': 'narrative-action-a1-v3',
            'VersionNumber': 3,
            'SupersedesVersionKey': 'narrative-action-a1-v2',
            'Body': 'Third fictional human edit.',
            'EditedAt': '2026-10-22',
        })
        result, receipts = replay_narratives(existing, [new_version])
        self.assertEqual(receipts[0]['result'], 'appended-once')
        self.assertEqual(len(result), 3)
        self.assertEqual(result[1], existing[1])
        replayed, receipts = replay_narratives(result, [new_version])
        self.assertEqual(receipts[0]['result'], 'unchanged-replay')
        self.assertEqual(replayed, result)


if __name__ == '__main__':
    unittest.main()
