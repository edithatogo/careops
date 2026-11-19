import copy
import json
from pathlib import Path
import unittest

from scripts.ppg_accreditation_decisions import validate_case


class AccreditationDecisionTests(unittest.TestCase):
    def setUp(self):
        self.graph = json.loads(Path(
            'tests/fixtures/accreditation/minimal-graph.json').read_text())
        self.package = json.loads(Path(
            'tests/fixtures/accreditation/decision-case.json').read_text())

    def test_source_backed_decision_history_condition_and_change(self):
        original = copy.deepcopy(self.package)
        result = validate_case(self.package, self.graph, '2026-10-26')
        self.assertEqual(result['counts'], {
            'decisions': 2, 'conditions': 1, 'changes': 1,
        })
        self.assertFalse(result['submissionEnabled'])
        self.assertFalse(result['notificationsEnabled'])
        self.assertFalse(result['externalDecisionChanges'])
        self.assertEqual(self.package['decisions'][0]['DecisionOutcome'],
                         'conditional accreditation')
        self.assertEqual(self.package['decisions'][1]['SupersedesDecisionKey'],
                         'dec-old')
        self.assertEqual(self.package['conditions'][0]['ConditionState'], 'outstanding')
        self.assertEqual(self.package['conditions'][0]['InternalActionRef']['State'],
                         'completed')
        self.assertEqual(self.package, original)

    def test_internal_action_completion_does_not_clear_external_condition(self):
        self.package['conditions'][0]['ConditionState'] = 'externally-cleared'
        self.package['conditions'][0]['responseHistory'][-1]['State'] = 'answered'
        with self.assertRaisesRegex(ValueError, 'needs a source decision reference'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_external_clearance_must_resolve_to_a_retained_decision(self):
        condition = self.package['conditions'][0]
        condition['ConditionState'] = 'externally-cleared'
        condition['responseHistory'][-1]['State'] = 'answered'
        condition['ExternalClearanceDecisionRef'] = 'missing-decision'
        with self.assertRaisesRegex(ValueError, 'reference is unresolved'):
            validate_case(self.package, self.graph, '2026-10-26')
        condition['ExternalClearanceDecisionRef'] = 'dec-current'
        with self.assertRaisesRegex(ValueError, 'later decision'):
            validate_case(self.package, self.graph, '2026-10-26')
        condition['ExternalClearanceDecisionRef'] = 'dec-old'
        with self.assertRaisesRegex(ValueError, 'later decision'):
            validate_case(self.package, self.graph, '2026-10-26')

        clearance = dict(self.package['decisions'][1])
        clearance.update({
            'DecisionKey': 'dec-clearance',
            'DecisionOutcome': 'condition cleared',
            'SourceEvidenceVersionKey': 'ev3',
            'SourceLocator': 'fictional decision page 3',
            'IssuedAt': '2026-10-20',
            'EffectiveFrom': '2026-10-20',
            'SupersedesDecisionKey': None,
        })
        self.package['decisions'].append(clearance)
        condition['ExternalClearanceDecisionRef'] = 'dec-clearance'
        self.assertEqual(validate_case(
            self.package, self.graph, '2026-10-26')['counts']['conditions'], 1)

        self.graph['contexts'][0]['ScopeKeys'].append('scope2')
        clearance['ScopeKeys'] = ['scope2']
        with self.assertRaisesRegex(ValueError, 'same issuer, framework, review context and scope'):
            validate_case(self.package, self.graph, '2026-10-26')
        clearance['ScopeKeys'] = ['scope1']

        clearance['IssuerRef'] = 'unrelated-issuer'
        with self.assertRaisesRegex(ValueError, 'same issuer, framework, review context and scope'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_decision_requires_exact_source_version_scope_and_authority(self):
        self.package['decisions'][1]['SourceEvidenceVersionKey'] = 'missing'
        with self.assertRaisesRegex(ValueError, 'exact source version'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_supersession_cannot_change_issuer_or_scope(self):
        self.package['decisions'][1]['IssuerRef'] = 'issuer2'
        with self.assertRaisesRegex(ValueError, 'Superseded decision identity mismatch'):
            validate_case(self.package, self.graph, '2026-10-26')
        self.package['decisions'][1]['IssuerRef'] = 'issuer1'
        self.package['decisions'][1]['ScopeKeys'] = ['scope2']
        with self.assertRaisesRegex(ValueError, 'Decision scope is invalid'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_malformed_scope_and_supersession_references_fail_as_contract_errors(self):
        self.package['decisions'][0]['ScopeKeys'] = [{'unexpected': 'object'}]
        with self.assertRaisesRegex(ValueError, 'Decision scope is invalid'):
            validate_case(self.package, self.graph, '2026-10-26')
        self.package['decisions'][0]['ScopeKeys'] = ['scope1']
        self.package['decisions'][0]['SupersedesDecisionKey'] = ['dec-current']
        with self.assertRaisesRegex(ValueError, 'Supersedes decision reference'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_supersession_uses_exact_utc_order_for_same_day_timestamps(self):
        previous, current = self.package['decisions']
        previous['IssuedAt'] = '2026-04-20T23:00:00-08:00'
        current['IssuedAt'] = '2026-04-21T06:00:00Z'
        with self.assertRaisesRegex(ValueError, 'Superseded decision identity mismatch'):
            validate_case(self.package, self.graph, '2026-10-26')
        current['IssuedAt'] = '2026-04-21T08:00:00Z'
        self.package['conditions'][0]['responseHistory'][0]['OccurredAt'] = '2026-04-22'
        self.assertEqual(validate_case(
            self.package, self.graph, '2026-10-26')['counts']['decisions'], 2)

    def test_clearance_uses_exact_utc_order_for_same_day_timestamps(self):
        imposed = self.package['decisions'][1]
        imposed['IssuedAt'] = '2026-04-20T23:00:00-08:00'
        clearance = dict(imposed)
        clearance.update({
            'DecisionKey': 'dec-clearance',
            'DecisionOutcome': 'condition cleared',
            'SourceEvidenceVersionKey': 'ev3',
            'SourceLocator': 'fictional decision page 3',
            'IssuedAt': '2026-04-21T06:00:00Z',
            'EffectiveFrom': '2026-04-21',
            'SupersedesDecisionKey': None,
        })
        self.package['decisions'].append(clearance)
        condition = self.package['conditions'][0]
        condition['ConditionState'] = 'externally-cleared'
        condition['responseHistory'][-1]['State'] = 'answered'
        condition['ExternalClearanceDecisionRef'] = 'dec-clearance'
        with self.assertRaisesRegex(ValueError, 'later decision'):
            validate_case(self.package, self.graph, '2026-10-26')
        clearance['IssuedAt'] = '2026-04-21T08:00:00Z'
        condition['responseHistory'][0]['OccurredAt'] = '2026-04-22'
        self.assertEqual(validate_case(
            self.package, self.graph, '2026-10-26')['counts']['conditions'], 1)

    def test_supersession_cycles_are_rejected(self):
        self.package['decisions'][0]['SupersedesDecisionKey'] = 'dec-current'
        with self.assertRaisesRegex(ValueError, 'Superseded decision identity mismatch'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_supersession_preserves_authority_and_review_context(self):
        for field in ('AuthorityRef', 'ReviewContextKey'):
            package = copy.deepcopy(self.package)
            if field == 'ReviewContextKey':
                context = copy.deepcopy(self.graph['contexts'][0])
                context['ReviewContextKey'] = 'other-context'
                self.graph['contexts'].append(context)
            package['decisions'][1][field] = ('other-context' if field == 'ReviewContextKey'
                                            else 'other-authority')
            with self.subTest(field=field):
                with self.assertRaisesRegex(ValueError, 'Superseded decision identity mismatch'):
                    validate_case(package, self.graph, '2026-10-26')

    def test_false_optional_interval_is_not_an_open_end(self):
        for value in (False, 0, ''):
            self.package['decisions'][1]['EffectiveTo'] = value
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, 'Invalid date EffectiveTo'):
                    validate_case(self.package, self.graph, '2026-10-26')

    def test_change_effective_date_rejects_false_blank_and_malformed_values(self):
        for value in (False, 0, '', [], {}, 'not-a-date'):
            package = copy.deepcopy(self.package)
            package['changes'][0]['EffectiveAt'] = value
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, 'Invalid date EffectiveAt'):
                    validate_case(package, self.graph, '2026-10-26')

    def test_change_effective_date_may_be_absent_null_or_valid(self):
        for value in (None, '2026-05-01', '2026-05-01T12:00:00+10:00'):
            package = copy.deepcopy(self.package)
            package['changes'][0]['EffectiveAt'] = value
            with self.subTest(value=value):
                self.assertEqual(validate_case(package, self.graph,
                                              '2026-10-26')['counts']['changes'], 1)
        del package['changes'][0]['EffectiveAt']
        self.assertEqual(validate_case(package, self.graph,
                                      '2026-10-26')['counts']['changes'], 1)

    def test_condition_response_cannot_precede_source_decision(self):
        self.package['conditions'][0]['responseHistory'][0]['OccurredAt'] = '2026-01-14'
        with self.assertRaisesRegex(ValueError, 'precedes source decision'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_change_cannot_move_to_a_different_context_with_same_scope(self):
        context = copy.deepcopy(self.graph['contexts'][0])
        context['ReviewContextKey'] = 'other-context'
        self.graph['contexts'].append(context)
        self.package['changes'][0]['ReviewContextKey'] = 'other-context'
        with self.assertRaisesRegex(ValueError, 'Change scope or context mismatch'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_impact_review_cannot_precede_proposal_at_exact_utc_instant(self):
        self.package['changes'][0].update(ProposedAt='2026-05-05T12:00:00Z',
                                          ImpactReviewedAt='2026-05-05T12:30:00+01:00')
        with self.assertRaisesRegex(ValueError, 'review precedes change proposal'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_malformed_collections_and_version_raise_contract_errors(self):
        for name in ('decisions', 'conditions', 'changes'):
            for malformed in (None, {}, [None]):
                package = copy.deepcopy(self.package)
                package[name] = malformed
                with self.subTest(name=name, malformed=malformed):
                    with self.assertRaisesRegex(ValueError, 'list of objects'):
                        validate_case(package, self.graph, '2026-10-26')
        self.package['contractVersion'] = True
        with self.assertRaisesRegex(ValueError, 'Unsupported decision contract version'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_change_impact_review_needs_human_reference_and_notification_state(self):
        change = self.package['changes'][0]
        change['ImpactRationale'] = ''
        with self.assertRaisesRegex(ValueError, 'human attribution and rationale'):
            validate_case(self.package, self.graph, '2026-10-26')
        change['ImpactRationale'] = 'Fictional rationale.'
        change['NotificationDetermination'] = 'auto-submit'
        with self.assertRaisesRegex(ValueError, 'Unknown notification determination'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_change_proposal_date_cannot_be_in_the_future(self):
        self.package['changes'][0]['ProposedAt'] = '2026-10-27'
        with self.assertRaisesRegex(ValueError, 'Change proposal date is in the future'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_timestamped_condition_event_requires_utc_offset(self):
        event = self.package['conditions'][0]['responseHistory'][0]
        event['OccurredAt'] = '2026-04-20T09:00:00'
        with self.assertRaisesRegex(ValueError, 'Invalid date OccurredAt'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_human_impact_review_date_cannot_be_in_the_future(self):
        self.package['changes'][0]['ImpactReviewedAt'] = '2026-10-27'
        with self.assertRaisesRegex(ValueError, 'Impact review date is in the future'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_external_response_requires_a_source_reference(self):
        change = self.package['changes'][0]
        change['ExternalResponseState'] = 'answered'
        with self.assertRaisesRegex(ValueError, 'needs source reference'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_local_case_cannot_claim_a_submission_or_enable_sending(self):
        change = self.package['changes'][0]
        change['SubmissionState'] = 'submitted'
        with self.assertRaisesRegex(ValueError, 'cannot claim an external submission'):
            validate_case(self.package, self.graph, '2026-10-26')
        change['SubmissionState'] = 'not-submitted'
        self.package['submissionEnabled'] = True
        with self.assertRaisesRegex(ValueError, 'must remain disabled'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_condition_response_history_is_append_linked_and_overdue_explicit(self):
        event = self.package['conditions'][0]['responseHistory'][0]
        event['PreviousResponseEventKey'] = 'invented-prior-event'
        with self.assertRaisesRegex(ValueError, 'history chain mismatch'):
            validate_case(self.package, self.graph, '2026-10-26')
        event['PreviousResponseEventKey'] = None
        self.package['conditions'][0]['Overdue'] = False
        with self.assertRaisesRegex(ValueError, 'Overdue external condition'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_duplicate_condition_response_event_key_is_rejected(self):
        event = dict(self.package['conditions'][0]['responseHistory'][0])
        event['State'] = 'acknowledged'
        event['PreviousResponseEventKey'] = event['ResponseEventKey']
        self.package['conditions'][0]['responseHistory'].append(event)
        with self.assertRaisesRegex(ValueError, 'Duplicate condition response event key'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_condition_response_history_cannot_be_future_dated_or_reverse_ordered(self):
        events = self.package['conditions'][0]['responseHistory']
        events[0]['OccurredAt'] = '2026-10-27'
        with self.assertRaisesRegex(ValueError, 'date is in the future'):
            validate_case(self.package, self.graph, '2026-10-26')
        events[0]['OccurredAt'] = '2026-04-20'
        events.append({
            'ResponseEventKey': 'condresp2', 'State': 'acknowledged',
            'OccurredAt': '2026-04-19', 'ActorRef': 'role1',
            'Rationale': 'Fictional acknowledgement.',
            'PreviousResponseEventKey': 'condresp1',
        })
        with self.assertRaisesRegex(ValueError, 'dates are out of order'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_timestamped_response_events_use_exact_utc_order_within_a_day(self):
        events = self.package['conditions'][0]['responseHistory']
        events[0]['OccurredAt'] = '2026-04-20T23:00:00-08:00'
        events.append({
            'ResponseEventKey': 'condresp2', 'State': 'acknowledged',
            'OccurredAt': '2026-04-21T06:00:00Z', 'ActorRef': 'role1',
            'Rationale': 'Fictional acknowledgement.',
            'PreviousResponseEventKey': 'condresp1',
        })
        with self.assertRaisesRegex(ValueError, 'times are out of order'):
            validate_case(self.package, self.graph, '2026-10-26')

        events[1]['OccurredAt'] = '2026-04-21T08:00:00Z'
        self.assertEqual(validate_case(
            self.package, self.graph, '2026-10-26')['counts']['conditions'], 1)

        events[0]['OccurredAt'] = '2026-10-26T23:30:00-08:00'
        with self.assertRaisesRegex(ValueError, 'date is in the future'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_external_response_reference_must_be_nonblank(self):
        change = self.package['changes'][0]
        change['ExternalResponseState'] = 'answered'
        change['ExternalResponseReference'] = '   '
        with self.assertRaisesRegex(ValueError, 'needs source reference'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_overdue_is_explicit_for_each_unresolved_external_condition_state(self):
        for state in ('outstanding', 'response-prepared', 'disputed'):
            with self.subTest(state=state):
                self.package['conditions'][0]['ConditionState'] = state
                self.package['conditions'][0]['Overdue'] = False
                with self.assertRaisesRegex(ValueError, 'Overdue external condition'):
                    validate_case(self.package, self.graph, '2026-10-26')

    def test_decision_dates_reject_trailing_garbage_and_accept_iso_timestamp(self):
        self.package['decisions'][0]['IssuedAt'] = '2026-01-01garbage'
        with self.assertRaisesRegex(ValueError, 'Invalid date IssuedAt'):
            validate_case(self.package, self.graph, '2026-10-26')
        self.package['decisions'][0]['IssuedAt'] = '2026-01-01T09:00:00Z'
        self.assertEqual(validate_case(
            self.package, self.graph, '2026-10-26')['counts']['decisions'], 2)

    def test_nonfictional_or_mutating_package_is_rejected(self):
        self.package['fixtureOnly'] = False
        with self.assertRaisesRegex(ValueError, 'fixture-only'):
            validate_case(self.package, self.graph, '2026-10-26')
        self.package['fixtureOnly'] = True
        self.package['nativeWrites'] = True
        with self.assertRaisesRegex(ValueError, 'fixture-only'):
            validate_case(self.package, self.graph, '2026-10-26')


if __name__ == '__main__':
    unittest.main()
