"""Exercise actual urllib redirect handling without sockets or native writes."""
import contextlib
from email.message import Message
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit
from urllib.request import BaseHandler, build_opener
from urllib.response import addinfourl

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import ppg_bronze_jsa_ivi4 as jsa
import ppg_bronze_myhospitals as myhospitals
import ppg_bronze_qld as qld
import ppg_bronze_utilisation as utilisation


class ScriptedTransport(BaseHandler):
    handler_order = 0

    def __init__(self, status=200, header='Location', destination='/other', body=b'{}', content_type='application/json'):
        self.calls = []
        self.status, self.header, self.destination = status, header, destination
        self.body, self.content_type = body, content_type

    def respond(self, request):
        self.calls.append(request.full_url)
        headers = Message()
        headers['Content-Type'] = self.content_type
        status = self.status if len(self.calls) == 1 else 200
        if status != 200 and self.header is not None:
            headers[self.header] = self.destination
        body = self.body(request, len(self.calls)) if callable(self.body) else self.body
        response = addinfourl(io.BytesIO(body), headers, request.full_url, status)
        response.msg = 'fixture'
        return response

    https_open = respond
    http_open = respond


@contextlib.contextmanager
def fake_network(transport):
    # The old urlopen and the new local opener both use the same fake transport.
    # A no-network sandbox is also used when running these tests.
    original = build_opener
    fake_default = original(transport)
    with contextlib.ExitStack() as stack:
        stack.enter_context(patch('urllib.request._opener', fake_default))
        stack.enter_context(patch.object(utilisation, 'build_opener', side_effect=lambda *handlers: original(transport, *handlers)))
        for module in (qld, jsa, myhospitals):
            stack.enter_context(patch.object(module, 'build_opener', side_effect=lambda *handlers: original(transport, *handlers), create=True))
        yield


def fixture_contract():
    return {'dataset_id':'qld_hospital_facilities', 'flow_name':'bronze_qld_hospital_facilities_intake',
            'source':{'resource_id':'fictional-resource'}}


def fixture_page():
    return json.dumps({'success':True,'result':{'resource_id':'fictional-resource',
        'fields':[{'id':'_id'},{'id':'FacilityCode'}], 'total':1,
        'records':[{'_id':1,'FacilityCode':'001'}]}}).encode()


class BronzeRedirectTests(unittest.TestCase):
    def invoke(self, collector, directory):
        root = Path(directory)
        if collector == 'qld':
            return qld.acquire(fixture_contract(), root/'qld')
        if collector == 'jsa':
            return jsa.get('https://www.jobsandskills.gov.au/data/internet-vacancy-index', 1000)
        contract = root/'contract.json'
        contract.write_text(json.dumps({'measure_code':'MYH0001',
            'endpoint':'https://myhospitalsapi.aihw.gov.au/api/v1/measures/MYH0001/data-items'}))
        argv = ['collector','--contract',str(contract),'--output',str(root/'out')]
        with patch.object(sys, 'argv', argv), patch.object(myhospitals, 'prepare', return_value={'fixture':'prepared'}) as prepare, contextlib.redirect_stdout(io.StringIO()):
            myhospitals.main()
        return prepare

    def test_redirects_are_refused_before_a_second_request(self):
        cases = [(code, 'Location', 'http://127.0.0.1:9/internal') for code in (301,302,303,307,308)]
        cases += [(302, 'URI', 'https://outside.example/'), (302, 'Location', '//outside.example/'),
                  (302, 'Location', '/same-origin'), (302, 'Location', 'https://outside.example/'),
                  (302, None, None)]
        for collector in ('qld','jsa','myhospitals'):
            for code, header, destination in cases:
                with self.subTest(collector=collector,code=code,header=header,destination=destination), tempfile.TemporaryDirectory() as directory:
                    transport = ScriptedTransport(code,header,destination,fixture_page())
                    with fake_network(transport), self.assertRaises(ValueError):
                        self.invoke(collector,directory)
                    self.assertEqual(len(transport.calls),1)
                    self.assertFalse(list(Path(directory).rglob('*.parquet')))
                    self.assertFalse(list(Path(directory).rglob('manifest.json')))

    def test_valid_first_party_responses_still_work(self):
        for collector in ('qld','jsa','myhospitals'):
            with self.subTest(collector=collector), tempfile.TemporaryDirectory() as directory:
                body = fixture_page() if collector == 'qld' else b'{"fixture":true}'
                transport = ScriptedTransport(body=body)
                with fake_network(transport):
                    result = self.invoke(collector,directory)
                self.assertEqual(len(transport.calls),1)
                if collector == 'qld':
                    self.assertEqual(result['rows'],1)
                    self.assertFalse(result['native_verified'])
                elif collector == 'jsa':
                    self.assertEqual(result,body)
                else:
                    result.assert_called_once()
                    self.assertEqual(result.call_args.args[1],body)

    def test_qld_offline_capture_never_opens_a_network_transport(self):
        with tempfile.TemporaryDirectory() as directory:
            source=Path(directory)/'source.json'; source.write_bytes(fixture_page())
            with patch.object(qld,'open_no_redirect',side_effect=AssertionError('network'),create=True), \
                    patch.object(qld,'urlopen',side_effect=AssertionError('network'),create=True):
                result=qld.acquire(fixture_contract(),Path(directory)/'out',source)
            self.assertEqual(result['rows'],1)

    def test_ordinary_http_errors_remain_http_errors(self):
        for collector in ('qld','jsa','myhospitals'):
            with self.subTest(collector=collector), tempfile.TemporaryDirectory() as directory:
                transport=ScriptedTransport(404,body=b'not found')
                with fake_network(transport), self.assertRaises(HTTPError) as caught:
                    self.invoke(collector,directory)
                caught.exception.close()
                self.assertEqual(len(transport.calls),1)

    def test_qld_pagination_remains_available(self):
        def page(request, call):
            offset=int(parse_qs(urlsplit(request.full_url).query)['offset'][0])
            self.assertEqual(offset, 0 if call == 1 else 2000)
            records=[{'_id':i,'FacilityCode':'001'} for i in range(offset, min(offset+2000,2001))]
            return json.dumps({'success':True,'result':{'resource_id':'fictional-resource',
                'fields':[{'id':'_id'},{'id':'FacilityCode'}],'total':2001,'records':records}}).encode()
        with tempfile.TemporaryDirectory() as directory:
            transport=ScriptedTransport(body=page)
            with fake_network(transport):
                result=self.invoke('qld',directory)
            self.assertEqual((result['rows'],result['pages'],len(transport.calls)),(2001,2,2))

    def test_jsa_response_size_limit_still_applies(self):
        with tempfile.TemporaryDirectory() as directory:
            transport=ScriptedTransport(body=b'x'*1001)
            with fake_network(transport), self.assertRaisesRegex(ValueError,'Acquisition bound'):
                self.invoke('jsa',directory)

    def test_jsa_rejects_an_unqualified_initial_url_before_request(self):
        for url in ('http://127.0.0.1:9/internal', 'https://outside.example/data/internet-vacancy-index',
                    'https://www.jobsandskills.gov.au:443/data/internet-vacancy-index'):
            transport=ScriptedTransport(body=b'fictional')
            with self.subTest(url=url), fake_network(transport), self.assertRaises(ValueError):
                jsa.get(url,1000)
            self.assertEqual(transport.calls,[])

    def test_jsa_rejects_raw_or_encoded_path_traversal(self):
        contract=json.loads((Path(__file__).resolve().parents[1]/'config/bronze/jsa_ivi_anzsco4_state.json').read_text())
        filename=contract['filename_prefix']+'september_2026.xlsx'
        for segment in ('../../../admin/', '%2e%2e/%2e%2e/admin/', '%252e%252e/%252e%252e/admin/',
                        '%2f%2e%2e/admin/', '%5c..%5cadmin/'):
            url='https://www.jobsandskills.gov.au/sites/default/files/'+segment+filename
            with self.subTest(segment=segment), self.assertRaises(ValueError):
                jsa.source_release(contract,url)

    def test_jsa_unqualified_contract_never_requests_a_landing_page(self):
        contract=json.loads((Path(__file__).resolve().parents[1]/'config/bronze/jsa_ivi_anzsco4_state.json').read_text())
        contract['landing_url']='http://127.0.0.1:9/internal'
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);path=root/'contract.json';path.write_text(json.dumps(contract))
            with patch.object(sys,'argv',['collector','--contract',str(path),'--output',str(root/'out')]), \
                    patch.object(jsa,'get',side_effect=AssertionError('unqualified network request')) as get, \
                    self.assertRaises(ValueError):
                jsa.run_cli(path,lambda *args:None)
            get.assert_not_called()
            self.assertFalse((root/'out').exists())


if __name__ == '__main__':
    unittest.main()
