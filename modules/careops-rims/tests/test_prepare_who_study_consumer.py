# SPDX-License-Identifier: Apache-2.0
import base64,copy,unittest
from scripts.prepare_who_study_consumer import prepare,contract,OLD,PATH
from scripts.deploy_report_definition import fingerprint,parts

class ConsumerTests(unittest.TestCase):
    def rows(self):return [dict(source_key='who-ictrp:NCT12345678',target_source_key='clinicaltrials.gov:NCT12345678',target_payload_sha256='a'*64,secondary_registration=None,canonical_admission=False,confirmed_relationship=False)]
    def model(self):return {'definition':{'format':'TMDL','parts':[{'path':p,'payload':base64.b64encode(v.encode()).decode(),'payloadType':'InlineBase64'} for p,v in [(PATH,'table DiscoveryRecords\n\tpartition DiscoveryRecords = m\n\t\tsource =\n\t\t\tlet\n\t\t\t    '+OLD+'\n\t\t\t    Combined = Assertions\n\t\t\tin Combined'),('definition/tables/Study register.tmdl','table fixture'),('definition/relationships.tmdl','protected')]]}}
    def test_only_discovery_changes_and_inverse_is_exact(self):
        m=self.model();r=prepare(m,self.rows(),expected_sha256=fingerprint(m));self.assertEqual(r['recovery'],m)
        self.assertEqual(parts(r['candidate'])['definition/relationships.tmdl'],b'protected')
        t=parts(r['candidate'])[PATH].decode();self.assertIn('WHOStudyContractPresent',t);self.assertIn('WHO target payload changed',t);self.assertIn('no canonical study merge',t)
    def test_no_fuzzy_target_duplicate_or_confirmation(self):
        for field,value in [('target_source_key','clinicaltrials.gov:NCT87654321'),('canonical_admission',True),('confirmed_relationship',True)]:
            r=self.rows();r[0][field]=value
            with self.assertRaises(ValueError):contract(r)
        with self.assertRaises(ValueError):contract(self.rows()*2)
    def test_preimage_and_existing_marker_refused(self):
        with self.assertRaises(ValueError):prepare(self.model(),self.rows(),expected_sha256='0'*64)
        m=self.model();r=prepare(m,self.rows(),expected_sha256=fingerprint(m))['candidate']
        with self.assertRaises(ValueError):prepare(r,self.rows(),expected_sha256=fingerprint(r))
