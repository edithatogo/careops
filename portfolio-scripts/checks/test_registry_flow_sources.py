# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Self-contained checks for two fictional preview flow sources."""
import copy
import json
from pathlib import Path
import sys
import unittest

from jsonschema import Draft4Validator


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'portfolio-scripts'))
import registry_arcr_preview as arcr_preview
import registry_review_preview as review_preview

FLOW_DIR = ROOT / 'portfolio/clinical-registry/flows'
FILES = ('arcr-refresh-preview.source.json', 'annual-review-preview.source.json')


class FlowSourceTests(unittest.TestCase):
    def test_workflow_shape_and_no_side_effect_actions(self):
        for filename in FILES:
            with self.subTest(filename=filename):
                artifact = json.loads((FLOW_DIR / filename).read_text())
                self.assertTrue(artifact['sourceOnly'])
                self.assertFalse(artifact['deployable'])
                self.assertEqual(artifact['connectionReferences'], {})
                definition = artifact['definition']
                self.assertEqual(definition['$schema'], 'https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#')
                self.assertEqual(definition['triggers']['manual']['kind'], 'Button')
                self.assertEqual(definition['triggers']['manual']['type'], 'Request')
                actions = definition['actions']
                self.assertTrue(actions)
                for action in actions.values():
                    self.assertIn(action['type'], {'ParseJson', 'Query', 'Compose'})
                    self.assertNotIn('authentication', action.get('inputs', {}))
                    self.assertTrue(set(action['runAfter']).issubset(actions))

    def test_preview_input_contracts_refuse_write_or_send_claims(self):
        source = json.loads((FLOW_DIR / FILES[0]).read_text())
        arcr_schema = source['definition']['actions']['Read_Offline_Comparison']['inputs']['schema']
        arcr = {'schemaVersion': 1, 'operation': 'offline-preview-only', 'native_write': False,
                'source_sha256': 'a' * 64, 'target_sha256': 'b' * 64,
                'source_observed_at': '2026-12-01T00:00:00Z',
                'target_observed_at': '2026-12-01T01:00:00Z', 'source_only_registry_ids': [],
                'groups': [{'registry_id': 'fictional', 'disposition': 'hold', 'reasons': ['conflict'], 'rows': []}]}
        Draft4Validator(arcr_schema).validate(arcr)
        arcr['native_write'] = True
        self.assertTrue(list(Draft4Validator(arcr_schema).iter_errors(arcr)))

        source = json.loads((FLOW_DIR / FILES[1]).read_text())
        review_schema = source['definition']['actions']['Read_Review_Preview']['inputs']['schema']
        review = {'schemaVersion': 1, 'operation': 'annual-review-preview-only', 'asOf': '2026-12-07',
                  'native_write': False, 'email_send': False, 'input_sha256': 'c' * 64,
                  'groups': [{'areaKey': 'fictional-area', 'contactRefs': ['fictional-person'],
                              'minorDue': True, 'majorDue': False, 'records': [{'siteKey': 'fictional-site'}]}],
                  'exceptions': []}
        Draft4Validator(review_schema).validate(review)
        unsafe = copy.deepcopy(review)
        unsafe['email_send'] = True
        self.assertTrue(list(Draft4Validator(review_schema).iter_errors(unsafe)))
        unsafe = copy.deepcopy(review)
        unsafe['groups'][0]['contactRefs'] = []
        self.assertTrue(list(Draft4Validator(review_schema).iter_errors(unsafe)))

    def test_actual_fictional_preview_outputs_fit_flow_inputs(self):
        cells = {name: {'text': f'Example {i}', 'links': []}
                 for i, name in enumerate(arcr_preview.COLUMNS)}
        cells['Registry ID']['text'] = 'ACSQHC-ARCR-999'
        source = {'sourceUrl': arcr_preview.SOURCE_URL, 'observedAtUtc': '2026-12-01T00:00:00Z',
                  'sourceColumns': list(arcr_preview.COLUMNS),
                  'registries': [{'registryId': 'acsqhc-arcr-999', 'fields': cells}]}
        row = {'Id': 1, 'RegistrySourceID': 'acsqhc-arcr-999', 'ARCRFullRecord': json.dumps(cells),
               'ARCRChecked': '2026-12-01T00:00:00Z', 'odata.etag': '"1"'}
        row.update({field: cells[column]['text'] for column, field in arcr_preview.SOURCE_FIELDS.items()})
        result = arcr_preview.compare(source, {'value': [row]})
        result.update(source_sha256='a' * 64, target_sha256='b' * 64,
                      source_observed_at=source['observedAtUtc'], target_observed_at='2026-12-01T01:00:00Z')
        artifact = json.loads((FLOW_DIR / FILES[0]).read_text())
        schema = artifact['definition']['actions']['Read_Offline_Comparison']['inputs']['schema']
        Draft4Validator(schema).validate(result)
        self.assertEqual(result['groups'][0]['disposition'], 'unchanged')

        observation = {'schemaVersion': 1, 'asOf': '2026-12-07', 'records': [
            {'registryKey': 'fictional-registry', 'siteKey': 'fictional-site',
             'areaKey': 'fictional-area', 'contactRefs': ['fictional-person'],
             'lastMinorCompleted': '2025-12-01', 'lastMajorCompleted': '2023-12-01'}]}
        result = review_preview.prepare(observation)
        result['input_sha256'] = 'c' * 64
        artifact = json.loads((FLOW_DIR / FILES[1]).read_text())
        schema = artifact['definition']['actions']['Read_Review_Preview']['inputs']['schema']
        Draft4Validator(schema).validate(result)
        self.assertTrue(result['groups'][0]['majorDue'])

if __name__ == '__main__':
    unittest.main()
