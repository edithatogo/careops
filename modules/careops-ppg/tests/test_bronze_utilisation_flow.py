# SPDX-License-Identifier: Apache-2.0
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from ppg_bronze_utilisation_flow import build


class UtilisationFlowTests(unittest.TestCase):
    def test_each_flow_has_separate_serial_queue_metadata_and_preimage_guards(self):
        for n, dataset in enumerate(['mbs_item_monthly', 'pbs_item_monthly'], 1):
            contract = json.loads((ROOT / 'config/bronze' / (dataset + '.json')).read_text())
            binding = {'listId': str(n) * 8 + '-0000-0000-0000-000000000000',
                'site': 'https://fictional.invalid', 'sitePath': '/sites/fictional',
                'libraryFolder': '/sites/fictional/' + dataset,
                'firstQueueCheckUtc': '2026-11-07T00:00:00Z',
                'sharepoint': {'id': '/providers/Microsoft.PowerApps/apis/shared_sharepointonline',
                    'source': 'Embedded', 'connectionName': 'fictional'}}
            props = build(contract, binding)['properties']; definition = props['definition']
            self.assertEqual(props['displayName'], 'bronze_' + dataset + '_intake')
            self.assertEqual(props['state'], 'Stopped'); self.assertFalse(props['flowFailureAlertSubscribed'])
            trigger = definition['triggers']['Queue_check']
            self.assertEqual(trigger['recurrence'], {'frequency': 'Hour', 'interval': 1, 'startTime': binding['firstQueueCheckUtc']})
            self.assertEqual(trigger['runtimeConfiguration']['concurrency']['runs'], 1)
            queue = definition['actions']['Read_acquired_queue']['inputs']['parameters']['parameters/uri']
            self.assertIn(binding['listId'], queue)
            loop = definition['actions']['For_each_capture']
            self.assertEqual(loop['runtimeConfiguration']['concurrency']['repetitions'], 1)
            actions = loop['actions']; text = json.dumps(actions)
            for field in ['CaptureSHA256', 'CapturePath', 'CaptureFileId', 'CaptureByteCount', 'RecordCount', 'SourceLink', 'BatchId', 'ResourceJson', 'ResourceId', 'MetadataSHA256']:
                self.assertIn(field, actions['Guard_preimage']['inputs']['content']['valid'])
            self.assertIn(binding['libraryFolder'], text)
            self.assertIn('.csv.source', text); self.assertIn('67108864', text)
            self.assertNotIn('triggerBody()', text); self.assertNotIn('MYH0006', text)
            self.assertNotIn('jobsandskills.gov.au', text)
            self.assertEqual(actions['Read_original']['inputs']['host']['operationId'], 'HttpRequest')
            for action in [definition['actions']['Read_acquired_queue'], *actions.values()]:
                self.assertIn(action['type'], ['OpenApiConnection', 'ParseJson'])
                if action['type'] == 'OpenApiConnection':
                    self.assertEqual(action['inputs']['host']['apiId'], '/providers/Microsoft.PowerApps/apis/shared_sharepointonline')
                    self.assertEqual(action['inputs']['retryPolicy'], {'type': 'none'})


if __name__ == '__main__':
    unittest.main()
