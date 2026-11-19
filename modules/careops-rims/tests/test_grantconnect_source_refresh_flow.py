# SPDX-License-Identifier: Apache-2.0
import copy, unittest
from scripts.grantconnect_ready_flow import build, with_source_refresh

class SourceRefreshFlowTests(unittest.TestCase):
    def test_refresh_preserves_trigger_creation_and_human_fields(self):
        original=build('https://example.invalid/site','lib','folder','register')
        before=copy.deepcopy(original)
        result=with_source_refresh(original,'https://example.invalid/site','register')
        self.assertEqual(original,before)
        self.assertEqual(result['triggers'],original['triggers'])
        self.assertEqual(result['actions']['Each_record']['actions']['Create_if_missing']['actions'],original['actions']['Each_record']['actions']['Create_if_missing']['actions'])
        branch=result['actions']['Each_record']['actions']['Create_if_missing']['else']['actions']['Exact_or_refresh']
        patch=branch['else']['actions']['Merge_source']['inputs']
        self.assertEqual(set(patch['parameters']['parameters/body']),{'Title','Description','URL','EvidenceHash','RetrievedUTC','RetrievedTimestampStatus'})
        self.assertEqual(patch['parameters']['parameters/headers']['IF-MATCH'],"@items('Each_record')['ExpectedETag']")
        self.assertEqual(patch['retryPolicy'],{'type':'none'})
        guard=branch['else']['actions']['Guard_refresh']['inputs']
        for field in ['ExpectedEvidenceHash','ExpectedETag','SourceID','GrantConnectRSS']:
            self.assertIn(field,guard)
        self.assertIn('Check_existing',branch['actions'])
