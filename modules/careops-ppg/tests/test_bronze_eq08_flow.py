"""Dedicated stopped EQ08 metadata flow, source URI and preimage pins.

SPDX-License-Identifier: Apache-2.0
"""
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from ppg_bronze_eq08_flow import build


class Eq08FlowTests(unittest.TestCase):
    def test_separate_stopped_standard_flow_retains_dynamic_release_and_preimage(self):
        c=json.loads((ROOT/'config/bronze/abs_lfs_occupation_quarterly.json').read_text())
        binding={'listId':'00000001-0000-0000-0000-000000000000','site':'https://fictional.invalid',
            'sitePath':'/sites/fictional','libraryFolder':'/sites/fictional/eq08',
            'sharepoint':{'id':'/providers/Microsoft.PowerApps/apis/shared_sharepointonline',
                'source':'Embedded','connectionName':'fictional'}}
        p=build(c,binding)['properties'];self.assertEqual(p['state'],'Stopped');self.assertFalse(p['flowFailureAlertSubscribed'])
        self.assertEqual(p['displayName'],'bronze_abs_lfs_occupation_quarterly_intake')
        definition=p['definition'];loop=definition['actions']['For_each_capture'];actions=loop['actions'];text=json.dumps(actions)
        self.assertEqual(loop['runtimeConfiguration']['concurrency']['repetitions'],1)
        valid=actions['Validate_capture']['inputs']['content']['valid']
        self.assertIn(c['download_base'],valid);self.assertIn("'/EQ08.xlsx'",valid)
        self.assertIn("equals(length(first(split(last(split(",valid)
        self.assertIn("'jan','feb','mar'",valid)
        for field in ['BatchId','CaptureSHA256','SourceLink','SourceSheetSchema','SourceContractSHA256','WorkbookExecutionPolicy']:
            self.assertIn(field,valid);self.assertIn(field,actions['Guard_preimage']['inputs']['content']['valid'])
        self.assertIn('.xlsx.source',text);self.assertNotIn('MYH0006',text)
        self.assertNotIn('triggerBody()',text);self.assertNotIn('PublicationEdition',text)
        for action in [definition['actions']['Read_acquired_queue'],*actions.values()]:
            self.assertIn(action['type'],['OpenApiConnection','ParseJson'])
            if action['type']=='OpenApiConnection':
                self.assertEqual(action['inputs']['host']['apiId'],'/providers/Microsoft.PowerApps/apis/shared_sharepointonline')
                self.assertEqual(action['inputs']['retryPolicy'],{'type':'none'})


if __name__=='__main__':unittest.main()
