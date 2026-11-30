"""A fake redirect response must never forward a credential to a second host."""
from email.message import Message
import io
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import HTTPHandler, Request, build_opener
from urllib.response import addinfourl

from scripts.capture_retained_canary_acceptance import NoRedirect
from scripts import capture_retained_canary_acceptance as canary


class RedirectTests(unittest.TestCase):
    def test_untrusted_powerbi_origin_is_refused_before_request(self):
        with patch.object(canary, 'urlopen') as transport:
            for value in ('https://other.invalid/read', canary.BASE + '.other.invalid/read', 'http://api.powerbi.com/v1.0/myorg/read'):
                with self.subTest(value=value), self.assertRaisesRegex(ValueError, 'Exact Power BI API origin required'):
                    canary._call(value, 'fictional')
            transport.assert_not_called()

    def test_redirect_never_issues_a_second_request(self):
        self.assertTrue(any(isinstance(handler, NoRedirect) for handler in canary.urlopen.__self__.handlers))
        seen = []

        class FakeHttp(HTTPHandler):
            def http_open(self, request):
                seen.append(request.full_url)
                headers = Message()
                headers['Location'] = 'https://other.invalid/credential-target'
                response = addinfourl(io.BytesIO(b'{}'), headers, request.full_url, 302)
                response.msg = 'Found'
                return response

        opener = build_opener(NoRedirect(), FakeHttp())
        request = Request('http://source.invalid/read', headers={'Authorization': 'Bearer fictional'})
        with self.assertRaises(HTTPError) as caught:
            opener.open(request)
        self.assertEqual(caught.exception.code, 302)
        caught.exception.close()
        self.assertEqual(seen, ['http://source.invalid/read'])
