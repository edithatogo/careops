"""Separate serial standard-only admission definitions.

SPDX-License-Identifier: Apache-2.0
"""
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from ppg_bronze_ihacpa_weights import DATASETS
from ppg_bronze_ihacpa_weights_flow import build


class WeightFlowTests(unittest.TestCase):
    def test_each_literal_table_has_a_serial_standard_only_queue(self):
        for dataset in DATASETS:
            c=json.loads(Path('config/bronze/'+dataset+'.json').read_text())
            binding={'site':'https://example.sharepoint.com/sites/bronze','sitePath':'/sites/bronze','listId':'11111111-1111-1111-1111-111111111111','libraryFolder':'/sites/bronze/own','sharepoint':{'connectionName':'existing','source':'Embedded','id':'/providers/Microsoft.PowerApps/apis/shared_sharepointonline'}}
            f=build(c,binding);d=f['properties']['definition']
            self.assertEqual(f['properties']['displayName'],'bronze_'+dataset+'_intake')
            self.assertEqual(f['properties']['state'],'Stopped');self.assertFalse(f['properties']['flowFailureAlertSubscribed'])
            self.assertEqual(d['triggers']['Queue_check']['runtimeConfiguration']['concurrency']['runs'],1)
            loop=d['actions']['For_each_capture'];self.assertEqual(loop['runtimeConfiguration']['concurrency']['repetitions'],1)
            body=json.dumps(d);self.assertIn(c['download_url'],body);self.assertIn(dataset.removeprefix('ihacpa_nwau_weights_'),body);self.assertIn('32000000',body);self.assertNotIn('Parse_original',body)
            for action in loop['actions'].values():
                self.assertIn(action['type'],['Compose','ParseJson','OpenApiConnection'])
                if action['type']=='OpenApiConnection':self.assertEqual(action['inputs']['host']['apiId'],'/providers/Microsoft.PowerApps/apis/shared_sharepointonline')


if __name__=='__main__':unittest.main()
