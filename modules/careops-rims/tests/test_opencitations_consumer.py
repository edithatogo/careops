import copy
import unittest
from scripts.prepare_opencitations_consumer import prepare

class OpenCitationsConsumerTests(unittest.TestCase):
 def inputs(self):
  counts={};meta={};incoming={}
  for d in ['10.1/unique','10.1/ambiguous']:
   base={'doi':d,'http_status':200,'observed_utc':'2026-10-24T00:00:00Z','request_url':'https://example.invalid/'+d}
   counts[d]=({**base,'count':2,'response':[{'count':'2'}]},{'sha256':'a'*64})
   meta[d]=({**base,'disposition':'no_hit','response':[]},{'sha256':'b'*64})
   incoming[d]=({**base,'response':[{'oci':d,'citing':'doi:'+d,'cited':'doi:'+d,'author_sc':'yes','journal_sc':'no','unknown':'preserved'}]},{'sha256':'c'*64})
  pubs=[{'CanonicalKey':'one','DOI':'10.1/unique'},{'CanonicalKey':'two','DOI':'10.1/ambiguous'},{'CanonicalKey':'three','DOI':'10.1/ambiguous'}]
  return counts,meta,incoming,pubs
 def test_ambiguity_retained_and_self_citation_not_filtered(self):
  a=self.inputs();old=copy.deepcopy(a);p=prepare(*a);self.assertEqual(a,old)
  rows=p['tables']['observations.json'];amb=next(r for r in rows if r['DOI'].endswith('ambiguous'));self.assertIsNone(amb['CanonicalKey']);self.assertEqual(amb['CanonicalCandidatesJSON'],'["three","two"]')
  self.assertEqual(len(p['tables']['incoming.json']),2);self.assertTrue(all(r['DOISelfCitation']for r in p['tables']['incoming.json']))
  self.assertIn('preserved',p['tables']['incoming.json'][0]['RawRecordJSON']);self.assertEqual(p['marker']['metadata_candidates'],0)
 def test_count_bool_missing_generation_and_duplicate_oci_refused(self):
  a=self.inputs();a[0]['10.1/unique'][0]['count']=True
  with self.assertRaises(ValueError):prepare(*a)
  a=self.inputs();del a[1]['10.1/unique']
  with self.assertRaises(ValueError):prepare(*a)
  a=self.inputs();a[2]['10.1/unique'][0]['response'][0]['oci']='same';a[2]['10.1/ambiguous'][0]['response'][0]['oci']='same'
  with self.assertRaises(ValueError):prepare(*a)
 def test_metadata_candidates_keep_source_fields_without_selection(self):
  a=self.inputs();b=a[1]['10.1/unique'][0];b['disposition']='multiple_matches_unadjudicated';b['response']=[{'id':'doi:10.1/unique','title':'A','unknown':1},{'id':'doi:10.1/unique','title':'B','pub_date':'uncertain'}]
  p=prepare(*a);rows=p['tables']['metadata.json'];self.assertEqual(len(rows),2);self.assertIn('"unknown":1',rows[0]['RawCandidateJSON']);self.assertEqual(rows[1]['PublicationDateRaw'],'uncertain');self.assertFalse(any(r['ConfirmedRelationship']for r in rows))
