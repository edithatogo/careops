import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from research_observatory import translation,adapters,harvest
from test_observatory_tier1 import NOW

class TranslationTests(unittest.TestCase):
 def test_trial_results_not_background_links(self):
  data={'protocolSection':{'identificationModule':{'nctId':'NCT01234567','briefTitle':'Synthetic trial'},'statusModule':{'overallStatus':'COMPLETED'},'referencesModule':{'references':[{'pmid':'123','type':'RESULT'},{'pmid':'456','type':'BACKGROUND'}]}}}
  r=translation.trial(data,NOW);self.assertEqual(len(r['links']),1)
  self.assertEqual(r['links'][0]['source_id'],'pmid:123');self.assertEqual(r['links'][0]['target_id'],'nct:NCT01234567')
  self.assertFalse(r['links'][0]['causal_effect_claim'])
 def test_trial_status_not_proof_of_clinical_benefit(self):
  r=translation.trial({'protocolSection':{'identificationModule':{'nctId':'NCT01234567'},'statusModule':{'overallStatus':'COMPLETED'}}},NOW)
  self.assertIsNone(r['clinical_benefit']);self.assertEqual(r['links'],[])
 def test_clinicaltrials_parser_and_request_are_connected(self):
  p=harvest.request('clinicaltrials',{'nct':'NCT01234567'},{});self.assertIn('/api/v2/studies/NCT01234567',p['url'])
  r=adapters.parse('clinicaltrials',{'protocolSection':{'identificationModule':{'nctId':'NCT01234567'}}},NOW,p['url'])[0]
  self.assertEqual(r['kind'],'trial');self.assertEqual(r['identifiers']['nct'],'NCT01234567')
 def test_invalid_relation_direction_fails(self):
  with self.assertRaises(ValueError):translation.link('grant:G','work','doi:10.1234/a','grant','funds','crossref',NOW,'https://api.crossref.org/works/x')
 def test_self_link_rejected(self):
  with self.assertRaises(ValueError):translation.link('doi:10.1234/a','work','doi:10.1234/a','work','cites','crossref',NOW,'https://api.crossref.org/works/x')
 def test_same_award_number_different_funder_not_collapsed(self):
  r=[{'grant_id':'123','funder_id':'A','title':'Synthetic grant','amount':10,'currency':'AUD','source_url':'https://example.org/a'},{'grant_id':'123','funder_id':'B','title':'Synthetic grant','amount':20,'currency':'AUD','source_url':'https://example.org/b'}]
  grants=translation.grants(r,'nhmrc',NOW);self.assertNotEqual(grants[0]['entity_id'],grants[1]['entity_id'])
 def test_missing_funder_and_currency_fail(self):
  for r in [{'grant_id':'123','title':'x','amount':10,'currency':'AUD','source_url':'https://example.org'}, {'grant_id':'123','funder_id':'A','amount':10,'currency':'','source_url':'https://example.org'}]:
   with self.assertRaises(ValueError):translation.grants([r],'nhmrc',NOW)
 def test_grants_do_not_mix_currencies(self):
  rows=[{'grant_id':'1','funder_id':'A','amount':10,'currency':'AUD','source_url':'https://example.org'},{'grant_id':'2','funder_id':'A','amount':20,'currency':'USD','source_url':'https://example.org'}]
  with self.assertRaises(ValueError):translation.award_total(translation.grants(rows,'nhmrc',NOW))
 def test_link_evidence_insecure_url_rejected(self):
  with self.assertRaises(ValueError):translation.link('doi:10.1234/a','work','doi:10.1234/b','work','cites','crossref',NOW,'javascript:alert(1)')

if __name__=='__main__':unittest.main()
