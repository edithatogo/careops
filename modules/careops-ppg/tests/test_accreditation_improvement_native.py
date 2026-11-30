import copy
import hashlib
import json
from pathlib import Path
import unittest
from uuid import UUID
from scripts.ppg_accreditation_improvement_native import build_native_fixture


class NativeImprovementFixtureTests(unittest.TestCase):
    def setUp(self):
        self.body = Path('tests/fixtures/accreditation/native-improvement-source.json').read_bytes()
        self.receipt = {'actualHash': hashlib.sha256(self.body).hexdigest(),
            'file': {'UniqueId': str(UUID(int=1)),
                     'ServerRelativeUrl': '/sites/test/Evidence/fixture.json', 'UIVersionLabel': '1.0'},
            'item': {'Id': 7}}
        self.parents = {'siteUrl': 'https://example.sharepoint.com/sites/test',
            'context': {'Id': 1, 'ScopeKey': 'scope:synthetic-fixture', 'ReviewContextKey': 'context'},
            'assessment': {'Id': 2, 'AssessmentKey': 'assessment', 'ReviewContextKey': 'context',
                           'RequirementKey': 'requirement', 'Applicability': 'Unknown', 'Outcome': 'Unknown'},
            'requirement': {'Id': 3, 'RequirementKey': 'requirement'}}

    def test_counts_come_from_exact_native_fixture_rows_and_unknown_is_not_a_judgement(self):
        before = copy.deepcopy(self.parents)
        result = build_native_fixture(self.body, self.receipt, self.parents)
        self.assertEqual(result['sourceCounts'], {'baseline': (2, 5), 'followUp': (3, 5)})
        self.assertEqual(self.parents, before)
        self.assertEqual(result['mapping']['MappingState'], 'Proposed')
        self.assertEqual(result['assessmentWrites'], 0)
        self.assertFalse(result['humanJudgementPerformed'])
        self.assertIsNone(result['case']['ActorIdentityRef'])
        self.assertIsNone(result['case']['JudgedAt'])
        self.assertEqual(result['package']['effectivenessJudgements'][0]['JudgementState'], 'not-performed')
        self.assertIn(self.receipt['actualHash'], result['evidence']['ExactVersion'])
        self.assertEqual(result['package']['actionReferences'][0]['RecordVersion'], '1')

    def test_byte_identity_and_no_real_service_claims_are_required(self):
        with self.assertRaisesRegex(ValueError, 'bytes differ'):
            build_native_fixture(self.body+b' ', self.receipt, self.parents)
        data = json.loads(self.body)
        data['realServiceActivity'] = True
        changed = json.dumps(data).encode()
        receipt = {**self.receipt, 'actualHash': hashlib.sha256(changed).hexdigest()}
        with self.assertRaisesRegex(ValueError, 'nonclinical'):
            build_native_fixture(changed, receipt, self.parents)

    def test_promoted_or_mismatched_assessment_and_ambiguous_rows_refuse(self):
        for change in [lambda p: p['assessment'].update(Outcome='Met'),
                       lambda p: p['context'].update(ScopeKey='real-service'),
                       lambda p: p['assessment'].update(RequirementKey='other')]:
            parents = copy.deepcopy(self.parents)
            change(parents)
            with self.assertRaises(ValueError):
                build_native_fixture(self.body, self.receipt, parents)
        data = json.loads(self.body)
        data['baseline']['records'][0]['fieldPresent'] = 1
        changed = json.dumps(data).encode()
        receipt = {**self.receipt, 'actualHash': hashlib.sha256(changed).hexdigest()}
        with self.assertRaisesRegex(ValueError, 'boolean observations'):
            build_native_fixture(changed, receipt, self.parents)


if __name__ == '__main__':
    unittest.main()
