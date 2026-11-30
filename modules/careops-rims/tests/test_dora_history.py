from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from collect_dora_history import Page, parse_record

class HistoryTests(unittest.TestCase):
    def body(self, fields):
        return ('<table class="itemDisplayTable">' + ''.join('<tr><td>'+k+'</td><td>'+v+'</td></tr>' for k,v in fields) + '</table>').encode()
    def test_explicit_metadata_only_and_year_precision(self):
        url='https://dora.health.qld.gov.au/qldresearchjspui/handle/1/7'
        row=parse_record(self.body([('dc.title','Synthetic title'),('dc.identifier.uri',url),('dc.date.issued','2024'),('dc.identifier.pmid','123'),('dc.description','Affiliated author: A'),('dc.description.abstract','Do not retain')]),url)
        self.assertEqual(row['publication_date_parts'],{'Year':'2024'})
        self.assertEqual(row['pmid'],'123')
        self.assertNotIn('Do not retain',str(row))
    def test_legacy_http_handle_requires_same_item(self):
        url='https://dora.health.qld.gov.au/qldresearchjspui/handle/1/7'
        body=self.body([('dc.title','Synthetic'),('dc.identifier.uri',url.replace('https:','http:'))])
        self.assertEqual(parse_record(body,url)['url'],url)
        with self.assertRaises(ValueError):parse_record(body,url+'8')

    def test_identity_and_conflicting_identifiers_fail(self):
        for fields in [[('dc.title','A')],[('dc.title','A'),('dc.identifier.uri','u'),('dc.identifier.pmid','1'),('dc.identifier.pmid','2')]]:
            with self.assertRaises(ValueError):parse_record(self.body(fields),'u')
    def test_index_ignores_navigation_and_pdf(self):
        p=Page();p.feed('<a href="/qldresearchjspui/handle/1/849">Collection</a><table summary="This table browses all dspace content"><a href="/qldresearchjspui/handle/1/7">Item</a></table>')
        self.assertEqual(p.items,['https://dora.health.qld.gov.au/qldresearchjspui/handle/1/7'])

class CollectionTests(unittest.TestCase):
    def test_redirects_never_make_a_second_request_or_archive_a_response(self):
        import io,json,tempfile
        from email.message import Message
        from urllib.error import HTTPError
        from urllib.request import BaseHandler,ProxyHandler,build_opener
        from urllib.response import addinfourl
        from unittest.mock import patch
        from collect_dora_history import collect,COLLECTION
        from source_http_retry import _NoRedirect

        class FakeTransport(BaseHandler):
            handler_order=100
            def __init__(self,status):self.status=status;self.requests=[]
            def respond(self,request):
                self.requests.append(request.full_url);headers=Message()
                status=self.status if len(self.requests)==1 else 200
                if status!=200:headers['Location']='http://127.0.0.1:9/synthetic'
                response=addinfourl(io.BytesIO(b'synthetic'),headers,request.full_url,status)
                response.msg='Found' if status!=200 else 'OK'
                return response
            https_open=respond
            http_open=respond

        for status in (301,302,303,307,308):
            with self.subTest(status=status),tempfile.TemporaryDirectory() as tmp:
                transport=FakeTransport(status)
                unguarded=build_opener(ProxyHandler({}),transport)
                guarded=build_opener(ProxyHandler({}),transport,_NoRedirect())
                folder=Path(tmp)/'archive'
                with patch('urllib.request._opener',unguarded),patch('source_http_retry.build_opener',return_value=guarded),patch('collect_dora_history.time.sleep'):
                    with self.assertRaises(HTTPError):collect(folder)
                self.assertEqual(transport.requests,[COLLECTION])
                receipt=json.loads((folder/'receipt.json').read_text())
                self.assertEqual(receipt['status'],'failed')
                self.assertEqual(receipt['files'],{})

    def test_resume_reuses_only_hash_verified_retained_index(self):
        import io,json,tempfile
        from unittest.mock import patch
        from collect_dora_history import collect
        url='https://dora.health.qld.gov.au/qldresearchjspui/handle/1/7'
        index=('<p>Items (Sorted by Submit Date in Descending order): 1 to 1 of 1</p><table summary="This table browses all dspace content"><a href="'+url+'">A</a></table>').encode()
        metadata=HistoryTests().body([('dc.title','Synthetic'),('dc.identifier.uri',url),('dc.date.issued','2024')])
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)/'archive'
            with patch('collect_dora_history.time.sleep'),patch('collect_dora_history.urlopen',side_effect=[io.BytesIO(index),OSError('synthetic interruption')]):
                with self.assertRaises(OSError):collect(folder)
            receipt=json.loads((folder/'receipt.json').read_text());self.assertEqual(receipt['status'],'failed')
            with patch('collect_dora_history.time.sleep'),patch('collect_dora_history.urlopen',return_value=io.BytesIO(metadata)) as request:
                collect(folder)
            self.assertEqual(request.call_count,1)
            self.assertEqual(json.loads((folder/'receipt.json').read_text())['status'],'succeeded')

    def test_legacy_failed_archive_cannot_be_resumed_without_origin_evidence(self):
        import hashlib,json,tempfile
        from unittest.mock import patch
        from collect_dora_history import collect,COLLECTION
        body=b'synthetic retained index';name=hashlib.sha256(COLLECTION.encode()).hexdigest()+'.html'
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)/'archive';folder.mkdir();(folder/name).write_bytes(body)
            path=folder/'receipt.json'
            path.write_text(json.dumps({'status':'failed','files':{COLLECTION:{'file':name,'sha256':hashlib.sha256(body).hexdigest()}}}))
            before=path.read_bytes()
            with patch('collect_dora_history.urlopen') as request:
                with self.assertRaisesRegex(ValueError,'origin'):collect(folder)
            request.assert_not_called()
            self.assertEqual(path.read_bytes(),before);self.assertEqual((folder/name).read_bytes(),body)

    def test_legacy_completed_archive_cannot_be_staged_without_origin_evidence(self):
        import hashlib,json,tempfile
        from collect_dora_history import COLLECTION
        from stage_collected_publications import stage
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);pubmed=root/'pubmed';pubmed.mkdir();dora=root/'dora';dora.mkdir()
            empty=b'[]';digest=hashlib.sha256(empty).hexdigest()
            (pubmed/'candidate-records.json').write_bytes(empty)
            (pubmed/'manifest.json').write_text(json.dumps({'status':'succeeded','files':[],
                'candidates_sha256':digest,'expected_count':0,'retrieved_count':0}))
            name=hashlib.sha256(COLLECTION.encode()).hexdigest()+'.html';body=b'synthetic retained index'
            (dora/name).write_bytes(body);(dora/'candidate-records.json').write_bytes(empty);(dora/'collection-keys.json').write_bytes(empty)
            (dora/'receipt.json').write_text(json.dumps({'status':'succeeded','files':{COLLECTION:{
                'file':name,'sha256':hashlib.sha256(body).hexdigest()}},'candidates_sha256':digest,
                'expected_count':0,'retrieved_count':0,'started_at':'fictional'}))
            with self.assertRaisesRegex(ValueError,'origin'):
                stage(pubmed,dora,root/'registry.sqlite',root/'output','fictional',history=True)
            self.assertFalse((root/'registry.sqlite').exists());self.assertFalse((root/'output').exists())

    def test_full_collection_count_and_archive_integrity(self):
        import io,json,tempfile
        from unittest.mock import patch
        from collect_dora_history import collect,COLLECTION,validate_history_receipt,DIRECT_HTTPS
        url='https://dora.health.qld.gov.au/qldresearchjspui/handle/1/7'
        index=('<p>Items (Sorted by Submit Date in Descending order): 1 to 1 of 1</p><table summary="This table browses all dspace content"><a href="'+url+'">A</a></table>').encode()
        metadata=HistoryTests().body([('dc.title','Synthetic'),('dc.identifier.uri',url),('dc.date.issued','2024')])
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)/'archive'
            with patch('collect_dora_history.time.sleep'),patch('collect_dora_history.urlopen',side_effect=[io.BytesIO(index),io.BytesIO(metadata)]):
                collect(folder)
            receipt=json.loads((folder/'receipt.json').read_text())
            self.assertEqual(receipt['status'],'succeeded')
            self.assertEqual(receipt['retrieved_count'],1)
            self.assertEqual(len(receipt['files']),2)
            self.assertTrue(all(item['transport_policy']==DIRECT_HTTPS for item in receipt['files'].values()))
            validate_history_receipt(receipt,folder,require_collection=True)
            retained=folder/receipt['files'][COLLECTION]['file'];original=retained.read_bytes()
            retained.write_bytes(original+b'tampered')
            with self.assertRaisesRegex(ValueError,'hash'):validate_history_receipt(receipt,folder,require_collection=True)
            retained.write_bytes(original)
            with self.assertRaises(ValueError):collect(folder)
