"""Separate stopped geography metadata flows; no native activation.

SPDX-License-Identifier: Apache-2.0
"""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / 'scripts'))
from ppg_bronze_geography_flow import build


class GeographyFlowTests(unittest.TestCase):
    def test_six_serial_stopped_flows_pin_source_crs_contract_and_preimage(self):
        for i, file in enumerate(sorted((ROOT / 'config/bronze').glob('geography_*.json')), 1):
            c = json.loads(file.read_text()); dataset = c['dataset_id']
            binding = {'listId': str(i) * 8 + '-0000-0000-0000-000000000000',
                'site': 'https://fictional.invalid', 'sitePath': '/sites/fictional',
                'libraryFolder': '/sites/fictional/' + dataset,
                'sharepoint': {'id': '/providers/Microsoft.PowerApps/apis/shared_sharepointonline',
                    'source': 'Embedded', 'connectionName': 'fictional'}}
            p = build(c, binding)['properties']; definition = p['definition']
            loop = definition['actions']['For_each_capture']; actions = loop['actions']; text = json.dumps(actions)
            self.assertEqual(p['displayName'], c['flow_name']); self.assertEqual(p['state'], 'Stopped')
            self.assertFalse(p['flowFailureAlertSubscribed'])
            self.assertEqual(definition['triggers']['Queue_check']['recurrence'], {'frequency': 'Hour', 'interval': 1})
            self.assertEqual(loop['runtimeConfiguration']['concurrency']['repetitions'], 1)
            self.assertIn(c['download_url'], text); self.assertIn('.zip.source', text)
            self.assertNotIn('triggerBody()', text); self.assertNotIn('MYH0006', text)
            self.assertNotIn('ReadFile', text)
            for field in ['GeoParquetVersion', 'LayerCount', 'LayerName', 'SourceCrsSHA256', 'SourceContractSHA256']:
                self.assertIn(field, actions['Validate_capture']['inputs']['content']['valid'])
                self.assertIn(field, actions['Guard_preimage']['inputs']['content']['valid'])
            for action in [definition['actions']['Read_acquired_queue'], *actions.values()]:
                self.assertIn(action['type'], ['OpenApiConnection', 'ParseJson'])
                if action['type'] == 'OpenApiConnection':
                    self.assertEqual(action['inputs']['host']['apiId'], '/providers/Microsoft.PowerApps/apis/shared_sharepointonline')
                    self.assertEqual(action['inputs']['retryPolicy'], {'type': 'none'})


if __name__ == '__main__':
    unittest.main()
