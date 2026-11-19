"""MYH0021 metadata admission stays separate from full CLI validation.

SPDX-License-Identifier: Apache-2.0
"""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from ppg_bronze_myh_partition_flow import build
from ppg_bronze_aihw_partitioned import CODES


class PartitionFlowTests(unittest.TestCase):
    def test_every_prepared_measure_has_separate_stopped_flow_and_capture_scope(self):
        names = set()
        for number, code in enumerate(sorted(CODES), 1):
            with self.subTest(code=code):
                dataset = 'aihw_' + code.lower()
                c = json.loads((ROOT / 'config/bronze' / (dataset + '.json')).read_text())
                binding = {'listId': f'{number:08x}-0000-0000-0000-000000000000',
                    'site': 'https://fictional.invalid', 'sitePath': '/sites/fictional',
                    'libraryFolder': '/sites/fictional/' + dataset,
                    'sharepoint': {'id': '/providers/Microsoft.PowerApps/apis/shared_sharepointonline',
                        'source': 'Embedded', 'connectionName': 'fictional'}}
                p = build(c, binding)['properties']
                self.assertEqual(p['state'], 'Stopped')
                self.assertFalse(p['flowFailureAlertSubscribed'])
                names.add(p['displayName'])
                text = json.dumps(p['definition'])
                self.assertIn(c['endpoint'], text)
                self.assertIn(binding['listId'], text)
                self.assertIn(binding['libraryFolder'], text)
                self.assertNotIn('MYH0006', text)
        self.assertEqual(len(names), 23)

    def test_capture_identity_and_immutable_preimage_are_pinned(self):
        c = json.loads((ROOT / 'config/bronze/aihw_myh0021.json').read_text())
        binding = {'listId': '00000001-0000-0000-0000-000000000000',
            'site': 'https://fictional.invalid', 'sitePath': '/sites/fictional',
            'libraryFolder': '/sites/fictional/MYH0021',
            'sharepoint': {'id': '/providers/Microsoft.PowerApps/apis/shared_sharepointonline',
                'source': 'Embedded', 'connectionName': 'fictional'}}
        p = build(c, binding)['properties']
        self.assertEqual(p['state'], 'Stopped')
        self.assertFalse(p['flowFailureAlertSubscribed'])
        self.assertEqual(p['displayName'], c['flow_name'])
        loop = p['definition']['actions']['For_each_capture']
        self.assertEqual(loop['runtimeConfiguration']['concurrency']['repetitions'], 1)
        actions = loop['actions']
        for field in ['CaptureKey', 'SourceKey', 'BatchId', 'SourceContractSHA256',
                'SourceVersionSHA256', 'SourceScopeSHA256', 'OriginalResponseCount']:
            self.assertIn(field, actions['Validate_capture']['inputs']['content']['valid'])
            self.assertIn(field, actions['Guard_preimage']['inputs']['content']['valid'])
        text = json.dumps(actions)
        self.assertIn('.index.json.source', text)
        self.assertNotIn('MYH0006', text)
        self.assertNotIn('triggerBody()', text)
        for action in [p['definition']['actions']['Read_acquired_queue'], *actions.values()]:
            self.assertIn(action['type'], ['OpenApiConnection', 'ParseJson'])
            if action['type'] == 'OpenApiConnection':
                self.assertEqual(action['inputs']['host']['apiId'], '/providers/Microsoft.PowerApps/apis/shared_sharepointonline')
                self.assertEqual(action['inputs']['retryPolicy'], {'type': 'none'})


if __name__ == '__main__':
    unittest.main()
