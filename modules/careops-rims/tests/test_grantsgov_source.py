import unittest,json
from scripts.grantsgov_source import validate_search,validate_detail

class GrantsGovTests(unittest.TestCase):
    def test_complete_scope_and_duplicate_or_truncated_pages(self):
        request={'keyword':'fictional','oppStatuses':'forecasted|posted','rows':100,'startRecordNum':0};hit={'id':'1','number':'FIC-1','oppStatus':'posted'};value={'errorcode':0,'data':{'hitCount':1,'startRecord':0,'searchParams':request,'oppHits':[hit]}}
        self.assertEqual(validate_search(json.dumps(value).encode(),request)[0],1)
        with self.assertRaises(ValueError):validate_search(json.dumps(value).encode(),request,2)
        value['data']['oppHits']=[]
        with self.assertRaises(ValueError):validate_search(json.dumps(value).encode(),request)

    def test_detail_identity_and_provider_failure_are_not_empty_success(self):
        hit={'id':'1','number':'FIC-1'};value={'errorcode':0,'data':{'id':1,'opportunityNumber':'FIC-1','unknown':{'eligible':None}}}
        self.assertIsNone(validate_detail(json.dumps(value).encode(),hit)['unknown']['eligible'])
        value['data']['id']=2
        with self.assertRaises(ValueError):validate_detail(json.dumps(value).encode(),hit)
        value['errorcode']=1
        with self.assertRaises(ValueError):validate_detail(json.dumps(value).encode(),hit)

    def test_capture_reuses_seed_and_prior_detail_and_keeps_unknown_fields(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from scripts.grantsgov_source import capture
        query={'keyword':'fictional','oppStatuses':'forecasted|posted','rows':100,'startRecordNum':0}
        hits=[{'id':'1','number':'FIC-1','oppStatus':'posted'},{'id':'2','number':'FIC-2','oppStatus':'forecasted'}]
        raw=json.dumps({'errorcode':0,'data':{'hitCount':2,'startRecord':0,'searchParams':query,'oppHits':hits}}).encode()
        def detail(i):return json.dumps({'errorcode':0,'data':{'id':i,'opportunityNumber':'FIC-'+str(i),'unknown':{'keep':True}}}).encode()
        calls=[]
        class Response:
            status=200
            headers={}
            def __enter__(self):return self
            def __exit__(self,*args):return False
            def read(self,*args):return detail(2)
        def opener(request,timeout):
            calls.append(json.loads(request.data));return Response()
        root=Path(__file__).resolve().parents[1]/'private/ops';root.mkdir(parents=True,exist_ok=True)
        with TemporaryDirectory(dir=root) as folder:
            output=Path(folder)/'capture'
            result=capture(query,output,seed={'request':query,'raw':raw,'headers':{}},retained={'1':{'raw':detail(1),'headers':{},'provenance':{'fixture':True}}},opener=opener,workers=1)
            self.assertEqual(calls,[{'opportunityId':2}])
            self.assertTrue(result['complete'])
            self.assertEqual(len(result['reused_details']),1)
            self.assertTrue(all(row['unknown']['keep'] for row in json.loads((output/'opportunities.json').read_text())))

    def test_http_failure_retains_receipt_and_never_commits_or_retries(self):
        import io
        from urllib.error import HTTPError
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from scripts.grantsgov_source import capture
        query={'keyword':'fictional','oppStatuses':'forecasted|posted','rows':100,'startRecordNum':0}
        hit={'id':'1','number':'FIC-1','oppStatus':'posted'}
        raw=json.dumps({'errorcode':0,'data':{'hitCount':1,'startRecord':0,'searchParams':query,'oppHits':[hit]}}).encode()
        calls=[]
        def opener(request,timeout):
            calls.append(request.full_url)
            raise HTTPError(request.full_url,503,'fixture',{},io.BytesIO(b'fixture unavailable'))
        root=Path(__file__).resolve().parents[1]/'private/ops'
        with TemporaryDirectory(dir=root) as folder:
            output=Path(folder)/'capture'
            with self.assertRaisesRegex(ValueError,'503'):
                capture(query,output,seed={'request':query,'raw':raw,'headers':{}},opener=opener,workers=1)
            self.assertEqual(len(calls),1)
            self.assertFalse((output/'manifest.json').exists())
            self.assertFalse(json.loads((output/'failure.json').read_text())['complete'])
            receipt=json.loads((output/'receipt-detail-1.json').read_text())
            self.assertEqual(receipt['http'],503)
            self.assertEqual((output/'detail-1.json').read_bytes(),b'fixture unavailable')
