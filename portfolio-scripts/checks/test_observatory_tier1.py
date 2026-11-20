import sys, unittest, tempfile, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from research_observatory import model, adapters, reconcile, transport

NOW='2026-11-19T03:30:00Z'

def obs(provider='crossref', record_id='10.1234/a', doi='10.1234/a', pmid=None, year=2023):
    x=model.observation(provider,record_id,NOW,'https://api.crossref.org/works/10.1234/a',b'{}')
    x['identifiers']={'doi':doi} if doi else {}
    if pmid: x['identifiers']['pmid']=pmid
    x['title']='Synthetic paper'
    x['dates']=[{'role':'publication','value':str(year),'precision':'year'}]
    return x

class IdentityTests(unittest.TestCase):
    def test_doi_normalisation(self):
        self.assertEqual(model.identifier('doi','https://doi.org/10.1234/ABC'),'10.1234/abc')
        self.assertIsNone(model.identifier('doi','0'))
        self.assertIsNone(model.identifier('pmid','0'))
        self.assertEqual(model.identifier('pmid','https://pubmed.ncbi.nlm.nih.gov/123/'),'123')
    def test_orcid_checksum(self):
        self.assertEqual(model.identifier('orcid','0000-0002-1825-0097'),'0000-0002-1825-0097')
        self.assertIsNone(model.identifier('orcid','0000-0002-1825-0098'))
    def test_identity_joins_exact_ids_not_titles(self):
        a=obs();b=obs('openalex','W123','10.1234/a');c=obs('pubmed','321',None,'321')
        r=reconcile.resolve([a,b,c]);self.assertEqual(len(r['works']),2)
        self.assertEqual(len(r['quarantine']),0)
    def test_transitive_conflicting_ids_are_quarantined(self):
        a=obs(pmid='123');b=obs('pubmed','123','10.1234/b','123')
        r=reconcile.resolve([a,b]);self.assertEqual(len(r['works']),0);self.assertEqual(len(r['quarantine']),1)
    def test_conflicting_source_identity_without_shared_identifiers(self):
        a=obs();b=obs(doi='10.1234/b')
        with self.assertRaises(ValueError):reconcile.resolve([a,b])
    def test_distinct_kinds_never_merge(self):
        a=obs();b=obs('orcid','0000-0002-1825-0097');b['kind']='person'
        r=reconcile.resolve([a,b]);self.assertEqual(len(r['works']),1);self.assertEqual(len(r['other_entities']),1)
    def test_time_and_nonfinite_metrics_rejected(self):
        a=obs();a['metrics']=[{'name':'fwci','value':float('nan'),'definition':'x'}]
        with self.assertRaises(ValueError):model.validate(a)
        a=obs();a['observed_at']='2026-11-19';
        with self.assertRaises(ValueError):model.validate(a)
    def test_candidates_are_never_verified_by_provider(self):
        a=obs();self.assertEqual(a['attribution']['status'],'candidate')
        a['attribution']['status']='verified'
        with self.assertRaises(ValueError):model.validate(a)
    def test_affiliation_geography_same_assertion(self):
        p={'aliases':['Mareeba Hospital'],'country_code':'AU','region_terms':['queensland','qld'],'excluded_terms':["mareeba babies",'adelaide']}
        self.assertEqual(reconcile.affiliation_evidence([{'raw':"Mareeba Babies Hospital, Adelaide"}],p)['status'],'excluded')
        self.assertEqual(reconcile.affiliation_evidence([{'raw':'Mareeba Hospital, Queensland'}],p)['status'],'source_supported')
        self.assertEqual(reconcile.affiliation_evidence([{'raw':'Mareeba Hospital'},{'raw':'Other centre, Queensland'}],p)['status'],'ambiguous')
    def test_credential_scrubbing(self):
        a=obs();a['request_url']='https://api.openalex.org/works?api_key=secret'
        with self.assertRaises(ValueError):model.validate(a)
        self.assertNotIn('secret',transport.safe_url(a['request_url']))

class AdapterTests(unittest.TestCase):
    def test_crossref_missing_citations_not_zero(self):
        p={'message':{'DOI':'10.1234/a','title':['A'],'type':'journal-article','published-print':{'date-parts':[[2023,4]]},'author':[{'ORCID':'https://orcid.org/0000-0002-1825-0097','affiliation':[{'name':'Cairns Hospital, Queensland'}]}]}}
        a=adapters.parse('crossref',p,NOW,'https://api.crossref.org/works/10.1234/a')[0]
        self.assertIsNone(a['metrics'][0]['value']);self.assertEqual(a['dates'][0]['precision'],'month')
        self.assertEqual(a['authorships'][0]['orcid'],'0000-0002-1825-0097')
    def test_openalex_count_and_reference_direction(self):
        p={'id':'https://openalex.org/W12','doi':'https://doi.org/10.1234/a','publication_year':2023,'cited_by_count':0,'referenced_works':['https://openalex.org/W10'],'fwci':None}
        a=adapters.parse('openalex',p,NOW,'https://api.openalex.org/W12')[0]
        self.assertEqual(a['references'][0],{'scheme':'openalex','id':'W10'});self.assertEqual(a['metrics'][0]['value'],0)
        self.assertTrue(any(m['name']=='fwci' and m['value'] is None for m in a['metrics']))
    def test_pubmed_xml_mesh_dates_and_entity_protection(self):
        xml='<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>123</PMID><Article><ArticleTitle>Study</ArticleTitle><Journal><JournalIssue><PubDate><Year>2023</Year></PubDate></JournalIssue></Journal></Article><MeshHeadingList><MeshHeading><DescriptorName UI="D123">Infection</DescriptorName></MeshHeading></MeshHeadingList></MedlineCitation><PubmedData><ArticleIdList><ArticleId IdType="doi">10.1234/a</ArticleId></ArticleIdList></PubmedData></PubmedArticle></PubmedArticleSet>'
        a=adapters.parse('pubmed',xml,NOW,'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi')[0]
        self.assertEqual(a['identifiers']['pmid'],'123');self.assertEqual(a['topics'][0]['taxonomy'],'MeSH')
        with_doctype = '<!DOCTYPE PubmedArticleSet SYSTEM "pubmed.dtd">' + xml
        records = adapters.parse('pubmed', with_doctype, NOW, 'https://eutils.ncbi.nlm.nih.gov/')
        self.assertEqual(records[0]['identifiers'], a['identifiers'])
        with self.assertRaises(ValueError):adapters.parse('pubmed','<!DOCTYPE x [<!ENTITY a "bad">]><x/>',NOW,'https://eutils.ncbi.nlm.nih.gov/')
    def test_datacite_dataset_not_article(self):
        p={'data':{'id':'10.1234/d','attributes':{'doi':'10.1234/d','titles':[{'title':'Data'}],'publicationYear':2020,'types':{'resourceTypeGeneral':'Dataset'},'relatedIdentifiers':[{'relatedIdentifier':'10.1234/a','relatedIdentifierType':'DOI','relationType':'IsSupplementTo'}]}}}
        a=adapters.parse('datacite',p,NOW,'https://api.datacite.org/dois/10.1234/d')[0]
        self.assertEqual(a['work_type'],'dataset');self.assertEqual(a['relations'][0]['relation'],'IsSupplementTo')
    def test_europepmc_pmid_namespace_and_lag_dates(self):
        p={'resultList':{'result':[{'id':'123','source':'MED','doi':'10.1234/a','title':'A','pubYear':'2023','firstIndexDate':'2024-01-01'}]}}
        a=adapters.parse('europepmc',p,NOW,'https://www.ebi.ac.uk/europepmc/webservices/rest/search')[0]
        self.assertEqual(a['identifiers']['pmid'],'123');self.assertTrue(any(d['role']=='index' for d in a['dates']))
    def test_orcid_and_ror_are_not_publication_counts(self):
        p={'orcid-identifier':{'path':'0000-0002-1825-0097'},'activities-summary':{}}
        a=adapters.parse('orcid',p,NOW,'https://pub.orcid.org/v3.0/0000-0002-1825-0097/record')[0]
        self.assertEqual(a['kind'],'person');self.assertEqual(a['attribution']['status'],'candidate')
        r=adapters.parse('ror',{'id':'https://ror.org/029s9j634','names':[{'value':'Cairns Hospital','types':['ror_display']}],'status':'active'},NOW,'https://api.ror.org/v2/organizations/029s9j634')[0]
        self.assertEqual(r['kind'],'organisation')
    def test_unknown_provider_and_api_errors_fail(self):
        with self.assertRaises(ValueError):adapters.parse('unknown',{},NOW,'https://example.org')
        with self.assertRaises(ValueError):adapters.parse('openalex',{'error':'access denied'},NOW,'https://api.openalex.org/works')

class TransportTests(unittest.TestCase):
    def test_allowlist_blocks_untrusted_url_and_redirect(self):
        with self.assertRaises(ValueError):transport.validate_url('crossref','https://api.crossref.org.evil.example/works')
        with self.assertRaises(ValueError):transport.validate_url('crossref','http://api.crossref.org/works')
    def test_retry_and_partial_page_loop(self):
        status=[429,200]; delays=[]
        def get(url,headers):return status.pop(0),{'Retry-After':'1'},b'{"message":{"DOI":"10.1234/a"}}'
        c=transport.Client(fetch=get,sleep=delays.append)
        r=c.get('crossref','https://api.crossref.org/works/10.1234/a');self.assertEqual(r['http_status'],200);self.assertIn(1,delays)
        p=transport.PageLedger();p.add(['a','b'],total=3,next_cursor='x');
        with self.assertRaises(ValueError):p.add(['a','b'],total=3,next_cursor='x')
        self.assertFalse(p.complete)
    def test_auth_and_quota_do_not_retry(self):
        calls=[]
        def get(url,headers):calls.append(url);return 402,{},b'{}'
        c=transport.Client(fetch=get,sleep=lambda x:None)
        with self.assertRaises(transport.AccessBlocked):c.get('openalex','https://api.openalex.org/works')
        self.assertEqual(len(calls),1)
    def test_page_complete_requires_counts(self):
        p=transport.PageLedger();p.add(['a','b'],total=2,next_cursor=None);self.assertTrue(p.complete)
        p=transport.PageLedger();p.add(['a'],total=2,next_cursor=None);self.assertFalse(p.complete)
    def test_network_disabled_by_default(self):
        with self.assertRaises(transport.AccessBlocked):transport.Client().get('crossref','https://api.crossref.org/works')

if __name__=='__main__':unittest.main()
