import base64,unittest
from scripts.prepare_opencitations_consumer_reader import prepare,SCHEMAS
from scripts.deploy_report_definition import parts,fingerprint

class OpenCitationsReaderTests(unittest.TestCase):
 def fixture(self):
  data={'definition/model.tmdl':'model Existing\n','definition/relationships.tmdl':'','definition/tables/Publication.tmdl':'protected canonical metadata',
        'definition/tables/DiscoveryRecords.tmdl':'\tpartition DiscoveryRecords = m\n\t\tsource =\n'+ '\t'*8+'let\n'+'\t'*4+'                Combined = Table.Buffer(Table.Combine({Grants,Activities,Publications,Assertions,QGIP,ARDCTyped,DoRAProjectReferences}))\n'+'\t'*8+'in RelevanceProjection protected'}
  model={'definition':{'format':'TMDL','parts':[{'path':p,'payloadType':'InlineBase64','payload':base64.b64encode(v.encode()).decode()}for p,v in data.items()]}}
  marker={'doi_count':48,'unique_bindings':47,'ambiguous_dois':['10.1/fixture'],'incoming_observations':344,'metadata_candidates':46,'confirmed_relationships':0,'files':[],'doi_bindings':[]}
  target={'site':'https://example.sharepoint.com/personal/example_operator','parent':'/Documents/Fictional archive','child':'opencitations-consumer-'+'a'*24}
  return model,marker,target
 def test_preserved_publication_and_relevance_and_new_relationships(self):
  m,marker,t=self.fixture();profile={'archiveSite':t['site'],'archiveFolder':t['parent']};p=prepare(m,expected_sha256=fingerprint(m),target=t,marker=marker,profile=profile);r=parts(p['candidate']);self.assertEqual(r['definition/tables/Publication.tmdl'],b'protected canonical metadata')
  self.assertNotIn(b'\n        [RecordScope=',r['definition/tables/DiscoveryRecords.tmdl']);self.assertIn(b'\n\t\t\t\t\t\t\t\t        [RecordScope=',r['definition/tables/DiscoveryRecords.tmdl']);self.assertIn(b'RelevanceProjection protected',r['definition/tables/DiscoveryRecords.tmdl']);self.assertEqual(r['definition/relationships.tmdl'].count(b'relationship '),4)
  self.assertTrue(all('definition/tables/'+n+'.tmdl'in r for n in SCHEMAS));self.assertIn(b'ExpectedBindings',r['definition/tables/OpenCitationsIncoming.tmdl']);self.assertIn(b'AuthorSelfCitationRaw',r['definition/tables/DiscoveryRecords.tmdl'])
 def test_changed_preimage_or_second_application_refused(self):
  m,marker,t=self.fixture()
  profile={'archiveSite':t['site'],'archiveFolder':t['parent']}
  with self.assertRaises(ValueError):prepare(m,expected_sha256='wrong',target=t,marker=marker,profile=profile)
  with self.assertRaises(ValueError):prepare(m,expected_sha256=fingerprint(m),target=t,marker=marker,profile={**profile,'archiveSite':'https://example.sharepoint.com/personal/dev'})
  with self.assertRaises(ValueError):prepare(m,expected_sha256=fingerprint(m),target={**t,'child':'opencitations-consumer-../other'},marker=marker,profile=profile)
  c=prepare(m,expected_sha256=fingerprint(m),target=t,marker=marker,profile=profile)['candidate']
  with self.assertRaises(ValueError):prepare(c,expected_sha256=fingerprint(c),target=t,marker=marker,profile=profile)
