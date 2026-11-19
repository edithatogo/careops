"""Native capture never invents or substitutes an authentication route."""
import unittest
from unittest.mock import patch
from types import SimpleNamespace
from contextlib import redirect_stderr
from io import StringIO
from scripts import capture_report_bound_source_union, capture_retained_canary_acceptance
from scripts.capture_retained_canary_acceptance import _token_for


class CaptureProviderBoundaryTests(unittest.TestCase):
    def test_missing_provider_refuses_before_any_authentication(self):
        with self.assertRaisesRegex(ValueError, 'already-qualified VS Code'):
            _token_for('https://api.fabric.microsoft.com')

    def test_exact_resource_is_forwarded_once_and_denial_is_not_retried(self):
        calls = []
        def provider(resource):
            calls.append(resource)
            raise PermissionError('qualified resource denial')
        with self.assertRaises(PermissionError):
            _token_for('https://api.fabric.microsoft.com', provider)
        self.assertEqual(calls, ['https://api.fabric.microsoft.com'])

    def test_empty_result_or_unlisted_resource_is_not_a_token(self):
        with self.assertRaises(ValueError):
            _token_for('https://api.fabric.microsoft.com', lambda _: '')
        calls = []
        with self.assertRaises(ValueError):
            _token_for('https://example.invalid', calls.append)
        self.assertEqual(calls, [])

    def test_token_is_returned_in_memory_only(self):
        supplied = 'fictional-provider-result'
        self.assertEqual(_token_for('https://api.fabric.microsoft.com', lambda _: supplied), supplied)

    def test_offline_projection_has_no_native_capture_entrypoint(self):
        self.assertFalse(hasattr(capture_report_bound_source_union, 'main'))
        self.assertTrue(callable(capture_report_bound_source_union.project_current_pubmed_efetch))

    def test_offline_projection_accepts_a_dtd_declaration_but_rejects_entities(self):
        article = b'<PubmedArticle><MedlineCitation><PMID>1</PMID><Article/></MedlineCitation></PubmedArticle>'
        xml = (b'<!DOCTYPE PubmedArticleSet SYSTEM "https://example.invalid/pubmed.dtd">'
               b'<PubmedArticleSet>' + article + b'</PubmedArticleSet>')
        result = capture_report_bound_source_union.project_current_pubmed_efetch(xml)
        self.assertEqual(set(result), {'1'})
        for declaration in (b'<!ENTITY value "expanded">',
                            b'<!ENTITY value SYSTEM "file:///etc/passwd">'):
            attack = (b'<!DOCTYPE PubmedArticleSet [' + declaration + b']>'
                      b'<PubmedArticleSet>' + article + b'</PubmedArticleSet>')
            with self.subTest(declaration=declaration), self.assertRaisesRegex(ValueError, 'entity declarations'):
                capture_report_bound_source_union.project_current_pubmed_efetch(attack)
        utf16_attack = ('<?xml version="1.0" encoding="UTF-16"?>'
                        '<!DOCTYPE PubmedArticleSet [<!ENTITY value "expanded">]>'
                        '<PubmedArticleSet/>').encode('utf-16')
        with self.assertRaisesRegex(ValueError, 'entity declarations'):
            capture_report_bound_source_union.project_current_pubmed_efetch(utf16_attack)

    def test_retained_capture_refuses_before_reading_files_or_authentication(self):
        with redirect_stderr(StringIO()), patch(
                'argparse.ArgumentParser.parse_args', return_value=SimpleNamespace()):
            with self.assertRaises(SystemExit) as error:
                capture_retained_canary_acceptance.main()
            self.assertEqual(error.exception.code, 2)
