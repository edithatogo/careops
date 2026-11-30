import copy
import json
from pathlib import Path
import unittest

from scripts.ppg_accreditation_decisions_native import project_native_case


class NativeDecisionProjectionTests(unittest.TestCase):
    def setUp(self):
        root = Path('tests/fixtures/accreditation')
        self.package = json.loads((root/'decision-case.json').read_text())
        self.graph = json.loads((root/'minimal-graph.json').read_text())

    def project(self):
        return project_native_case(self.package, self.graph, '2026-10-26')

    def test_exact_source_contract_and_human_fields_survive_projection(self):
        before = copy.deepcopy(self.package)
        result = self.project()
        self.assertEqual(len(result['decisions']), 2)
        for original, planned in zip(self.package['decisions'], result['decisions']):
            self.assertEqual(json.loads(planned['fields']['ContractDecisionJSON']), original)
            self.assertEqual(planned['lookupKeys']['SourceEvidenceVersionLink'],
                             original['SourceEvidenceVersionKey'])
            self.assertFalse(json.loads(planned['fields']['DecisionDetailsJSON'])[
                'realIssuerAuthorityVerified'])
        for original, planned in zip(self.package['conditions']+self.package['changes'],
                                     result['events']):
            self.assertEqual(json.loads(planned['fields']['ContractEventJSON']), original)
        self.assertEqual(self.package, before)
        self.assertFalse(result['sourceCaptureVerified'])
        self.assertFalse(result['lookupIdsResolved'])
        self.assertEqual(result['nativeWrites'], 0)

    def test_shared_native_event_namespace_collision_is_rejected(self):
        self.package['changes'][0]['ChangeKey'] = self.package['conditions'][0]['ConditionKey']
        with self.assertRaisesRegex(ValueError, 'native event namespace'):
            self.project()

    def test_projection_is_deterministic_and_preserves_null_dates(self):
        self.assertEqual(self.project(), self.project())
        result = self.project()
        self.assertIsNone(result['decisions'][1]['fields']['EffectiveTo'])
        self.assertIsNone(result['events'][1]['fields']['EffectiveAt'])
        self.assertEqual(result['events'][0]['fields']['DueDate'], '2026-05-01T00:00:00Z')

    def test_invalid_contract_cannot_be_projected(self):
        self.package['changes'][0]['SubmissionState'] = 'submitted'
        with self.assertRaisesRegex(ValueError, 'external submission'):
            self.project()

    def test_staged_native_source_has_no_real_award_or_completed_impact_review(self):
        source = json.loads(Path(
            'tests/fixtures/accreditation/native-decisions-source.json').read_text())
        self.assertTrue(source['fixtureOnly'])
        self.assertFalse(source['realServiceActivity'])
        self.assertFalse(source['humanReviewClaimed'])
        self.assertFalse(source['realIssuerAuthorityVerified'])
        package = source['package']
        for decision in package['decisions']:
            self.assertIn('no accreditation award', decision['DecisionOutcome'])
            self.assertTrue(decision['IssuerRef'].startswith('role:synthetic-'))
            self.assertTrue(decision['AuthorityRef'].startswith('authority:fictional-'))
        for change in package['changes']:
            self.assertEqual(change['ImpactState'], 'pending')
            self.assertEqual(change['NotificationDetermination'], 'unknown')
            self.assertEqual(change['SubmissionState'], 'not-submitted')
            self.assertEqual(change['ExternalResponseState'], 'not-received')
            self.assertNotIn('ImpactReviewerRef', change)
        for index, decision in enumerate(package['decisions']):
            self.assertEqual(decision['SourceLocator'],
                             'JSON Pointer /package/decisions/'+str(index))
