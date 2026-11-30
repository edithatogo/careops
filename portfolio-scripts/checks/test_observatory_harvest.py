import sys, unittest, tempfile, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from research_observatory import harvest,transport

class HarvestTests(unittest.TestCase):
    def test_exact_doi_endpoint_and_contact_required(self):
        p=harvest.request('crossref',{'doi':'10.1234/A'},{});self.assertIn('10.1234%2Fa',p['url'])
        with self.assertRaises(transport.AccessBlocked):harvest.request('unpaywall',{'doi':'10.1234/a'}, {})
    def test_dimensions_access_not_assumed_free_bulk(self):
        with self.assertRaises(transport.AccessBlocked):harvest.request('dimensions_analytics',{'doi':'10.1234/a'}, {})
    def test_orcid_requires_token_and_checksum(self):
        with self.assertRaises(transport.AccessBlocked):harvest.request('orcid',{'orcid':'0000-0002-1825-0097'}, {})
        with self.assertRaises(ValueError):harvest.request('orcid',{'orcid':'0000-0002-1825-0098'}, {'ORCID_TOKEN':'secret'})
    def test_openalex_pagination_is_exhaustive_only_with_matching_count(self):
        with tempfile.TemporaryDirectory() as temp:
            pages=[{'meta':{'count':2,'next_cursor':'abc'},'results':[{'id':'https://openalex.org/W1','publication_year':2020}]},{'meta':{'count':2,'next_cursor':None},'results':[{'id':'https://openalex.org/W2','publication_year':2021}]}]
            def fetch(url,headers):return 200,{},json.dumps(pages.pop(0)).encode()
            r=harvest.run('openalex',{'institution':'I2800926667'},Path(temp),client=transport.Client(fetch=fetch,sleep=lambda x:None),credentials={'OPENALEX_API_KEY':'secret'},max_pages=2)
            self.assertTrue(r['complete']);self.assertEqual(r['normalised_records'],2)
            manifest=(Path(temp)/'manifest.json').read_text();self.assertNotIn('secret',manifest)
            self.assertTrue(list((Path(temp)/'raw').glob('*.json')))
    def test_budget_stops_without_complete_claim(self):
        with tempfile.TemporaryDirectory() as temp:
            def fetch(url,headers):return 200,{},b'{"meta":{"count":3,"next_cursor":"abc"},"results":[{"id":"https://openalex.org/W1"}]}'
            r=harvest.run('openalex',{'institution':'I2800926667'},Path(temp),client=transport.Client(fetch=fetch,sleep=lambda x:None),credentials={'OPENALEX_API_KEY':'x'},max_pages=1)
            self.assertFalse(r['complete']);self.assertEqual(r['stop_reason'],'page_budget')
    def test_blocked_request_is_not_empty_success(self):
        with tempfile.TemporaryDirectory() as temp:
            def fetch(url,headers):return 403,{},b'{}'
            r=harvest.run('crossref',{'doi':'10.1234/a'},Path(temp),client=transport.Client(fetch=fetch,sleep=lambda x:None))
            self.assertFalse(r['complete']);self.assertEqual(r['stop_reason'],'blocked');self.assertEqual(r['normalised_records'],0)
    def test_registry_not_required(self):
        p=harvest.request('pubmed',{'pmids':['123','456']},{})
        self.assertIn('efetch.fcgi',p['url']);self.assertNotIn('RIMS',str(p))
    def test_provider_error_does_not_admit_record(self):
        with tempfile.TemporaryDirectory() as temp:
            def fetch(url,headers):return 200,{},b'{"error":"not a source record"}'
            r=harvest.run('openalex',{'openalex':'W1'},Path(temp),client=transport.Client(fetch=fetch,sleep=lambda x:None),credentials={'OPENALEX_API_KEY':'x'})
            self.assertEqual(r['stop_reason'],'invalid_source');self.assertFalse(r['complete'])

if __name__=='__main__':unittest.main()
