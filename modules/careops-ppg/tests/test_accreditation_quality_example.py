import copy
import json
from pathlib import Path
import unittest

from scripts.ppg_accreditation_contract import change_leads
from scripts.ppg_accreditation_improvement import evidence_view
from scripts.ppg_accreditation_quality_example import validate_example, freeze_example, restore_example


class QualityExampleTests(unittest.TestCase):
    def setUp(self):
        fixture = json.loads(Path('tests/fixtures/accreditation/second-example.json').read_text())
        self.graph, self.package = fixture['graph'], fixture['package']

    def test_cycle_free_second_example_preserves_independent_unknown_judgements(self):
        before = copy.deepcopy((self.package, self.graph))
        result = validate_example(self.package, self.graph)
        self.assertEqual(result['observationState'], 'recorded')
        self.assertFalse(result['nativeWorkflowQualified'])
        self.assertIsNone(result['accreditationDecision'])
        self.assertEqual((self.package, self.graph), before)
        self.assertEqual(len(self.graph['assessments']), 2)

    def test_no_fake_cycle_award_or_accreditor(self):
        for field in ('CycleKey', 'AwardKey', 'AccreditorRef'):
            self.graph['contexts'][0][field] = 'invented'
            with self.subTest(field=field):
                with self.assertRaisesRegex(ValueError, 'Cycle-free'):
                    validate_example(self.package, self.graph)
            del self.graph['contexts'][0][field]

    def test_shared_evidence_does_not_transfer_acceptance(self):
        self.graph['assessments'][-1]['MappingKeys'] = ['map3']
        with self.assertRaises(ValueError):
            validate_example(self.package, self.graph)

    def test_missing_data_is_explicit_without_invented_result(self):
        row = self.package['indicatorObservation']
        row['Numerator'] = None
        with self.assertRaisesRegex(ValueError, 'Missing data'):
            validate_example(self.package, self.graph)
        row['MissingDataReason'] = 'Fictional sample unavailable'
        result = validate_example(self.package, self.graph)
        self.assertEqual(result['observationState'], 'missing-data')
        self.assertNotIn('value', result)
        self.assertIsNone(row['Numerator'])

    def test_denominator_counts_units_and_definition_version_are_exact(self):
        original = copy.deepcopy(self.package)
        for field, value in (('Denominator', 0), ('Denominator', True),
                             ('Numerator', 6), ('Unit', 'days'),
                             ('IndicatorDefinitionVersionKey', 'different')):
            self.package = copy.deepcopy(original)
            self.package['indicatorObservation'][field] = value
            with self.subTest(field=field, value=value):
                with self.assertRaises(ValueError):
                    validate_example(self.package, self.graph)

    def test_targets_and_ratings_cannot_be_added_to_measurement(self):
        for field in ('Target', 'ComplianceRating', 'ReadinessScore', 'AccreditationDecision'):
            self.package['indicatorObservation'][field] = None
            with self.subTest(field=field):
                with self.assertRaisesRegex(ValueError, 'fabricated targets'):
                    validate_example(self.package, self.graph)
            del self.package['indicatorObservation'][field]

    def test_observation_period_cannot_escape_the_context(self):
        for start in ('2026-09-01', '20261001'):
            self.package['indicatorObservation']['PeriodStart'] = start
            with self.subTest(start=start):
                with self.assertRaisesRegex(ValueError, 'period must match'):
                    validate_example(self.package, self.graph)

    def test_evidence_change_leads_do_not_rewrite_previous_mappings(self):
        before = copy.deepcopy(self.graph['mappings'])
        version = copy.deepcopy(self.graph['evidenceVersions'][1])
        version.update(EvidenceVersionKey='fixture:audit:v2', sourceVersion='2')
        self.graph['evidenceVersions'].append(version)
        leads = change_leads(self.graph, 'fixture-audit', version['EvidenceVersionKey'])
        self.assertEqual(len(leads), 2)
        self.assertEqual(leads, change_leads(self.graph, 'fixture-audit', version['EvidenceVersionKey']))
        self.assertEqual(self.graph['mappings'], before)
        self.assertTrue(all(row['outcome'] == 'unknown' for row in self.graph['assessments']))

    def test_combined_snapshot_replay_preserves_human_text_and_observation(self):
        self.graph['assessments'][-1]['narrative'] = 'Human edit preserved as unknown'
        snapshot = freeze_example(self.package, self.graph)
        expected = snapshot['sha256']
        package, graph = restore_example(snapshot, expected_sha256=expected)
        self.assertEqual((package, graph), (self.package, self.graph))
        self.assertEqual(freeze_example(package, graph), snapshot)
        package['indicatorObservation']['Numerator'] = 4
        self.assertEqual(snapshot['payload']['package']['indicatorObservation']['Numerator'], 2)
        snapshot['payload']['package']['indicatorObservation']['Numerator'] = 4
        with self.assertRaisesRegex(ValueError, 'integrity conflict'):
            restore_example(snapshot, expected_sha256=expected)

    def test_restricted_fixture_exposes_no_title_snippet(self):
        self.graph['evidenceVersions'][1]['FixtureTitle'] = 'Protected fictional title'
        expected = {'access': 'restricted', 'title': None, 'snippet': None}
        self.assertEqual(evidence_view(self.package, self.graph, 'fixture-restricted', 'ev3'), expected)
        self.assertEqual(evidence_view(self.package, self.graph, 'fixture-restricted', 'missing'), expected)
