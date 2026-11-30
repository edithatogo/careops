import copy
import json
from pathlib import Path
import unittest

from scripts.ppg_accreditation_improvement import (
    evidence_view, reverse_navigation, validate_case,
)


class AccreditationImprovementTests(unittest.TestCase):
    def setUp(self):
        self.graph = json.loads(Path(
            'tests/fixtures/accreditation/minimal-graph.json').read_text())
        self.package = json.loads(Path(
            'tests/fixtures/accreditation/improvement-case.json').read_text())
        self.graph['contexts'].append({
            'ReviewContextKey': 'ctx2',
            'purpose': 'Second fictional service scope review',
            'period': 'fictional-period',
            'ScopeKeys': ['scope2'],
            'FrameworkKeys': ['fixture-edition-1'],
        })
        self.graph['mappings'].append({
            'MappingKey': 'map-scope2', 'RequirementKey': 'fixture-action',
            'ReviewContextKey': 'ctx2', 'ScopeKey': 'scope2',
            'EvidenceVersionKey': 'ev3',
            'rationale': 'Fictional explicit mapping for a separate scope.',
            'locator': 'fictional target-scope sample',
            'period': 'fictional-period', 'reviewState': 'proposed',
            'establishesCompliance': False,
        })
        self.graph['assessments'].append({
            'AssessmentKey': 'a2', 'ReviewContextKey': 'ctx2',
            'RequirementKey': 'fixture-action', 'ScopeKey': 'scope2',
            'MappingKeys': ['map-scope2'], 'applicability': 'unknown',
            'outcome': 'unknown', 'narrative': 'Separate fictional assessment.',
        })
        self.graph['evidenceVersions'][1]['FixtureTitle'] = 'Fictional restricted title'
        self.graph['evidenceVersions'][1]['FixtureSnippet'] = 'Fictional restricted snippet'

    def test_full_observation_finding_action_measurement_judgement_chain(self):
        original_graph = copy.deepcopy(self.graph)
        original_package = copy.deepcopy(self.package)
        result = validate_case(self.package, self.graph, '2026-10-26')
        self.assertEqual(result['counts'], {
            'observations': 1, 'findings': 1, 'actionReferences': 1,
            'measurements': 2, 'scopeReuseDecisions': 1,
        })
        self.assertEqual(result['humanEffectivenessOutcome'], 'inconclusive')
        self.assertFalse(result['assessmentOutcomeChanges'])
        self.assertFalse(result['readinessScoreComputed'])
        self.assertEqual(self.graph, original_graph)
        self.assertEqual(self.package, original_package)
        self.assertEqual([row['outcome'] for row in self.graph['assessments']],
                         ['unknown', 'unknown'])

    def test_action_completion_does_not_automatically_determine_effectiveness(self):
        result = validate_case(self.package, self.graph, '2026-10-26')
        self.assertEqual(self.package['actionReferences'][0]['State'], 'completed')
        self.assertEqual(result['humanEffectivenessOutcome'], 'inconclusive')
        self.assertEqual(self.graph['assessments'][0]['outcome'], 'unknown')

    def test_baseline_and_follow_up_cannot_overlap_or_run_backwards(self):
        for start in ('2026-01-31', '2025-12-01'):
            with self.subTest(start=start):
                self.package['measurements'][1]['PeriodStart'] = start
                with self.assertRaisesRegex(ValueError, 'after the baseline'):
                    validate_case(self.package, self.graph, '2026-10-26')

    def test_judgement_cannot_precede_follow_up_completion(self):
        self.package['effectivenessJudgements'][0]['JudgedAt'] = '2026-03-30'
        with self.assertRaisesRegex(ValueError, 'precedes follow-up completion'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_judgement_chronology_compares_timezone_qualified_instants(self):
        self.package['measurements'][1]['PeriodEnd'] = '2026-03-31T12:00:00Z'
        self.package['effectivenessJudgements'][0]['JudgedAt'] = '2026-03-31T12:30:00+01:00'
        with self.assertRaisesRegex(ValueError, 'precedes follow-up completion'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_observation_must_be_mapped_to_exact_assessment(self):
        self.package['observations'][0]['EvidenceVersionKey'] = 'ev1'
        self.package['findings'][0]['EvidenceLocators'][0]['EvidenceVersionKey'] = 'ev1'
        self.graph['assessments'][0]['MappingKeys'] = ['map3']
        with self.assertRaisesRegex(ValueError, 'not mapped to the finding assessment'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_measurement_only_evidence_has_reverse_navigation(self):
        result = reverse_navigation(self.package, self.graph, 'reviewer1', 'ev1')
        self.assertEqual(result['findingKeys'], ['find1'])
        self.assertEqual(result['actionReferenceKeys'], ['actref1'])
        self.assertEqual(result['measurementKeys'], ['m1'])
        self.assertEqual(result['judgementKeys'], ['judge1'])
        self.assertEqual(result['observationKeys'], [])
        self.assertEqual(reverse_navigation(self.package, self.graph, 'restricted1', 'ev1'),
                         {'access': 'restricted', 'title': None, 'snippet': None})

    def test_malformed_collections_and_boolean_version_are_contract_errors(self):
        for name in ('observations', 'findings', 'actionReferences', 'measurements',
                     'effectivenessJudgements'):
            for malformed in (None, {}, [None]):
                package = copy.deepcopy(self.package)
                package[name] = malformed
                with self.subTest(name=name, malformed=malformed):
                    with self.assertRaisesRegex(ValueError, 'list of objects'):
                        validate_case(package, self.graph, '2026-10-26')
        self.package['contractVersion'] = True
        with self.assertRaisesRegex(ValueError, 'local fictional fixture'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_observation_requires_method_sample_period_limitations_and_exact_locator(self):
        self.package['observations'][0]['Limitations'] = []
        with self.assertRaisesRegex(ValueError, 'Limitations must be explicit'):
            validate_case(self.package, self.graph, '2026-10-26')
        self.package['observations'][0]['Limitations'] = ['Fictional limit.']
        self.package['findings'][0]['EvidenceLocators'][0]['EvidenceVersionKey'] = 'ev1'
        with self.assertRaisesRegex(ValueError, 'exact observation evidence'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_observation_and_measurement_limitations_need_nonblank_text(self):
        for row in (self.package['observations'][0], self.package['measurements'][0]):
            original = row['Limitations']
            for malformed in (['   '], [None], ['valid limitation', '']):
                with self.subTest(malformed=malformed):
                    row['Limitations'] = malformed
                    with self.assertRaisesRegex(ValueError, 'nonblank text'):
                        validate_case(self.package, self.graph, '2026-10-26')
            row['Limitations'] = original

    def test_observation_date_rejects_trailing_garbage(self):
        self.package['observations'][0]['ObservedAt'] = '2026-10-01trailing'
        with self.assertRaisesRegex(ValueError, 'Invalid date ObservedAt'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_observation_completion_and_judgement_dates_cannot_be_future(self):
        self.package['observations'][0]['ObservedAt'] = '2026-10-26T23:30:00-08:00'
        with self.assertRaisesRegex(ValueError, 'Observation date is in the future'):
            validate_case(self.package, self.graph, '2026-10-26')

        self.package['observations'][0]['ObservedAt'] = '2026-03-31'
        self.package['actionReferences'][0]['CompletedAt'] = '2026-10-27'
        with self.assertRaisesRegex(ValueError, 'Action completion date is in the future'):
            validate_case(self.package, self.graph, '2026-10-26')

        self.package['actionReferences'][0]['CompletedAt'] = '2026-03-18'
        self.package['effectivenessJudgements'][0]['JudgedAt'] = '2026-10-27'
        with self.assertRaisesRegex(ValueError, 'Effectiveness judgement date is in the future'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_boolean_sample_and_measurement_counts_are_not_integers(self):
        self.package['observations'][0]['SampleSize'] = True
        with self.assertRaisesRegex(ValueError, 'positive sample size'):
            validate_case(self.package, self.graph, '2026-10-26')

        self.package['observations'][0]['SampleSize'] = 4
        self.package['measurements'][0]['Numerator'] = True
        with self.assertRaisesRegex(ValueError, 'valid numerator and denominator'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_measurement_action_must_belong_to_the_same_finding(self):
        other_finding = copy.deepcopy(self.package['findings'][0])
        other_finding['FindingKey'] = 'other-finding'
        self.package['findings'].append(other_finding)
        self.package['actionReferences'][0]['FindingKey'] = 'other-finding'
        with self.assertRaisesRegex(
                ValueError, 'Measurement finding/action reference mismatch'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_action_is_a_versioned_reference_and_completion_evidence_is_exact(self):
        self.package['actionReferences'][0]['RecordVersion'] = ''
        with self.assertRaisesRegex(ValueError, 'Missing action reference field RecordVersion'):
            validate_case(self.package, self.graph, '2026-10-26')
        self.package['actionReferences'][0]['RecordVersion'] = '1'
        self.package['actionReferences'][0]['CompletionEvidenceVersionKey'] = 'missing'
        with self.assertRaisesRegex(ValueError, 'exact completion evidence'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_follow_up_must_use_same_indicator_as_baseline(self):
        self.package['measurements'][1]['IndicatorVersionKey'] = 'indicator-v2'
        with self.assertRaisesRegex(ValueError, 'baseline and follow-up'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_denominator_and_measurement_period_are_valid_and_explicit(self):
        self.package['measurements'][1]['Denominator'] = 0
        with self.assertRaisesRegex(ValueError, 'valid numerator and denominator'):
            validate_case(self.package, self.graph, '2026-10-26')
        self.package['measurements'][1]['Denominator'] = 5
        self.package['measurements'][1]['PeriodEnd'] = '2027-03-31'
        with self.assertRaisesRegex(ValueError, 'Invalid measurement period'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_effectiveness_outcome_needs_human_identity_date_and_rationale(self):
        self.package['effectivenessJudgements'][0]['ActorIdentityRef'] = ''
        with self.assertRaisesRegex(ValueError, 'Missing effectiveness judgement field ActorIdentityRef'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_scope_reuse_requires_a_separate_target_mapping(self):
        self.package['scopeReuse'][0]['AutoInherited'] = True
        with self.assertRaisesRegex(ValueError, 'explicit source and target mappings'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_scope_reuse_requires_rationale(self):
        self.package['scopeReuse'][0]['Rationale'] = '  '
        with self.assertRaisesRegex(ValueError, 'Missing scope reuse field Rationale'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_malformed_scope_reuse_shape_is_a_contract_error(self):
        original = self.package['scopeReuse']
        for malformed in (None, 'not-a-list', [None], ['not-an-object']):
            with self.subTest(malformed=malformed):
                self.package['scopeReuse'] = malformed
                with self.assertRaisesRegex(ValueError, 'Scope reuse (must be a list|record must be an object)'):
                    validate_case(self.package, self.graph, '2026-10-26')
        self.package['scopeReuse'] = original

    def test_scope_reuse_supplementary_decision_requires_known_distinct_evidence(self):
        reuse = self.package['scopeReuse'][0]
        reuse.update(Decision='supplementary-evidence-needed',
                     SupplementaryEvidenceKeys=['missing-evidence'])
        with self.assertRaisesRegex(ValueError, 'distinct supplementary evidence versions'):
            validate_case(self.package, self.graph, '2026-10-26')
        reuse['SupplementaryEvidenceKeys'] = ['ev3']
        with self.assertRaisesRegex(ValueError, 'distinct supplementary evidence versions'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_scope_reuse_accepts_a_known_supplementary_version_distinct_from_mapping(self):
        reuse = self.package['scopeReuse'][0]
        reuse.update(Decision='supplementary-evidence-needed',
                     SupplementaryEvidenceKeys=['ev1'],
                     DecisionRef='fixture:decision:reuse-more-evidence',
                     ActorIdentityRef='fixture:role:reviewer',
                     DecidedAt='2026-05-03')
        result = validate_case(self.package, self.graph, '2026-10-26')
        self.assertEqual(result['counts']['scopeReuseDecisions'], 1)

    def test_scope_reuse_human_decision_requires_identity_and_date(self):
        reuse = self.package['scopeReuse'][0]
        reuse.update(Decision='applicable', ActorIdentityRef='reviewer1',
                     DecidedAt='2026-10-27')
        with self.assertRaisesRegex(ValueError, 'Human scope reuse decision needs DecisionRef'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_restricted_principal_gets_no_title_snippet_or_reverse_links(self):
        view = evidence_view(self.package, self.graph,
                             'restricted1', 'ev3')
        self.assertEqual(view, {
            'access': 'restricted', 'title': None, 'snippet': None,
        })
        self.assertEqual(reverse_navigation(
            self.package, self.graph, 'restricted1', 'ev3'), view)

    def test_malformed_principal_identity_fails_closed(self):
        expected = {'access': 'restricted', 'title': None, 'snippet': None}
        self.assertEqual(evidence_view(
            self.package, self.graph, [], 'ev3'), expected)
        self.assertEqual(evidence_view(
            self.package, self.graph, '   ', 'ev3'), expected)

    def test_malformed_evidence_version_key_fails_closed(self):
        expected = {'access': 'restricted', 'title': None, 'snippet': None}
        for key in (None, [], '   '):
            with self.subTest(key=key):
                self.assertEqual(evidence_view(
                    self.package, self.graph, 'reviewer1', key), expected)
                self.assertEqual(reverse_navigation(
                    self.package, self.graph, 'reviewer1', key), expected)

    def test_malformed_access_allowlist_fails_closed_without_title_or_snippet(self):
        self.package['principalEvidenceAccess']['restricted1'] = 'ev30'
        expected = {'access': 'restricted', 'title': None, 'snippet': None}
        self.assertEqual(evidence_view(
            self.package, self.graph, 'restricted1', 'ev3'), expected)
        self.assertEqual(reverse_navigation(
            self.package, self.graph, 'restricted1', 'ev3'), expected)

        self.package['principalEvidenceAccess'] = ['malformed-map']
        self.assertEqual(evidence_view(
            self.package, self.graph, 'reviewer1', 'ev3'), expected)

    def test_whitespace_access_key_fails_closed_without_title_or_snippet(self):
        self.package['principalEvidenceAccess']['reviewer1'].append('   ')
        expected = {'access': 'restricted', 'title': None, 'snippet': None}
        self.assertEqual(evidence_view(
            self.package, self.graph, 'reviewer1', 'ev3'), expected)

    def test_malformed_principal_access_map_is_rejected_as_contract_error(self):
        original = self.package['principalEvidenceAccess']
        for malformed in (None, ['not-a-map'], {'   ': ['ev3']},
                          {'reviewer1': [['ev3']]},
                          {'reviewer1': ['   ']},
                          {'reviewer1': ['missing-evidence-version']}):
            with self.subTest(malformed=malformed):
                self.package['principalEvidenceAccess'] = malformed
                with self.assertRaisesRegex(ValueError, 'principal access fixture|unknown evidence version'):
                    validate_case(self.package, self.graph, '2026-10-26')
        self.package['principalEvidenceAccess'] = original

    def test_timestamped_observation_requires_utc_offset(self):
        self.package['observations'][0]['ObservedAt'] = '2026-10-10T09:00:00'
        with self.assertRaisesRegex(ValueError, 'Invalid date ObservedAt'):
            validate_case(self.package, self.graph, '2026-10-26')

    def test_restricted_principal_cannot_distinguish_missing_source_key(self):
        view = evidence_view(self.package, self.graph,
                             'restricted1', 'missing-source-version')
        self.assertEqual(view, {
            'access': 'restricted', 'title': None, 'snippet': None,
        })
        self.assertEqual(reverse_navigation(
            self.package, self.graph, 'restricted1', 'missing-source-version'), view)

    def test_authorized_missing_source_reference_is_reported_without_fabrication(self):
        self.package['principalEvidenceAccess']['reviewer1'].append(
            'missing-source-version')
        with self.assertRaisesRegex(ValueError, 'missing from the source graph'):
            evidence_view(self.package, self.graph,
                          'reviewer1', 'missing-source-version')

    def test_authorized_reverse_navigation_returns_exact_chain_keys(self):
        result = reverse_navigation(self.package, self.graph, 'reviewer1', 'ev3')
        self.assertEqual(result['access'], 'available')
        self.assertEqual(result['findingKeys'], ['find1'])
        self.assertEqual(result['actionReferenceKeys'], ['actref1'])
        self.assertEqual(set(result['measurementKeys']), {
            'm2',
        })
        self.assertEqual(result['judgementKeys'], ['judge1'])

    def test_nonfictional_or_mutating_package_is_rejected(self):
        self.package['fixtureOnly'] = False
        with self.assertRaisesRegex(ValueError, 'fictional fixture'):
            validate_case(self.package, self.graph, '2026-10-26')
        self.package['fixtureOnly'] = True
        self.package['nativeWrites'] = True
        with self.assertRaisesRegex(ValueError, 'cannot mutate'):
            validate_case(self.package, self.graph, '2026-10-26')


    def test_unperformed_effectiveness_remains_unknown_without_invented_actor(self):
        judgement = self.package['effectivenessJudgements'][0]
        judgement.update(Outcome='unknown', JudgementState='not-performed',
                         ActorIdentityRef=None, JudgedAt=None,
                         Rationale='Effectiveness review has not been performed.')
        result = validate_case(self.package, self.graph, '2026-10-26')
        self.assertEqual(result['humanEffectivenessOutcome'], 'unknown')
        self.assertEqual(result['effectivenessJudgementState'], 'not-performed')
        self.assertFalse(result['humanJudgementPerformed'])
        self.assertFalse(result['assessmentOutcomeChanges'])

    def test_unperformed_effectiveness_requires_explicit_nulls_and_unknown(self):
        original = copy.deepcopy(self.package)
        for field, value in [('ActorIdentityRef', 'invented-reviewer'),
                             ('JudgedAt', '2026-10-25'),
                             ('Outcome', 'effective')]:
            with self.subTest(field=field):
                self.package = copy.deepcopy(original)
                judgement = self.package['effectivenessJudgements'][0]
                judgement.update(Outcome='unknown', JudgementState='not-performed',
                                 ActorIdentityRef=None, JudgedAt=None)
                judgement[field] = value
                with self.assertRaisesRegex(ValueError, 'explicit null actor/date'):
                    validate_case(self.package, self.graph, '2026-10-26')
        judgement = self.package['effectivenessJudgements'][0]
        judgement.update(Outcome='unknown', ActorIdentityRef=None, JudgedAt=None)
        del judgement['ActorIdentityRef']
        with self.assertRaisesRegex(ValueError, 'explicit null actor/date'):
            validate_case(self.package, self.graph, '2026-10-26')


    def test_optional_completion_dates_do_not_treat_false_or_blank_as_absent(self):
        for value in (False, '', 0):
            with self.subTest(value=value):
                package = copy.deepcopy(self.package)
                package['actionReferences'][0]['CompletedAt'] = value
                with self.assertRaisesRegex(ValueError, 'Invalid date CompletedAt'):
                    validate_case(package, self.graph, '2026-10-26')


if __name__ == '__main__':
    unittest.main()
