"""Offline exact-URL guard tests; no authentication or native operations."""
import copy
import unittest

from scripts.ppg_page_link_guard import (
    PAGE_TITLE,
    PAGE_EXACT_HEADING,
    PAGE_URL,
    selected_page_profile,
    page_link_guard_expression,
    page_copy_action,
    parse_selected_publication,
    validate_page_binding,
)


LINKED_URL = (
    'https://www.safetyandquality.gov.au/sites/default/files/resources/additional//'
    'national_safety_and_quality_health_service_nsqhs_standards_second_edition_-_updated_may_2021.pdf'
)
REQUESTED_URL = LINKED_URL.replace('additional//', 'additional/')
def page():
    return selected_page_profile()


PAGE_SHA256 = page()['expectedPageSHA256']
DOCUMENT_SHA256 = page()['selectedDocumentSHA256']


def flow_profile():
    return {'sourceURL': REQUESTED_URL}


def capture_record():
    return {
        'kind': 'Capture',
        'data': {
            'sourceURL': LINKED_URL,
            'bytes': 2794382,
            'sha256': DOCUMENT_SHA256,
        },
    }


class PageLinkGuardTests(unittest.TestCase):
    def test_selected_page_parser_uses_full_heading_and_refuses_wrong_page(self):
        def html(heading):
            return ('<html><main><h1>' + heading + '</h1>'
                    '<a href="/fictional.pdf">Fictional PDF</a></main></html>').encode()

        result = parse_selected_publication(html(PAGE_EXACT_HEADING))
        self.assertEqual(result['title'], PAGE_EXACT_HEADING)
        self.assertEqual(len(result['downloads']), 1)
        for heading in (PAGE_TITLE, 'Access denied', 'Other publication'):
            with self.assertRaises(ValueError):
                parse_selected_publication(html(heading))

    def test_page_copy_action_is_fixed_standard_no_overwrite_and_no_retry(self):
        action = page_copy_action(page(), '/Owned source/page.html',
                                  'shared_onedriveforbusiness',
                                  {'Require_selected_source': ['Succeeded']})
        self.assertEqual(action['type'], 'OpenApiConnection')
        self.assertEqual(action['runAfter'], {'Require_selected_source': ['Succeeded']})
        inputs = action['inputs']
        self.assertEqual(inputs['host']['apiId'],
                         '/providers/Microsoft.PowerApps/apis/shared_onedriveforbusiness')
        self.assertEqual(inputs['host']['operationId'], 'CopyFile')
        self.assertEqual(inputs['parameters'], {
            'source': PAGE_URL,
            'destination': '/Owned source/page.html',
            'overwrite': False,
        })
        self.assertEqual(inputs['retryPolicy'], {'type': 'none'})

    def test_page_copy_action_refuses_dynamic_or_unowned_bindings(self):
        for destination, connection in (
            ("/Owned source/@{triggerBody()?['name']}.html", 'shared_onedriveforbusiness'),
            ('/Owned source/../page.html', 'shared_onedriveforbusiness'),
            ('/Owned source/page.html', "@{triggerBody()?['connection']}"),
        ):
            with self.subTest(destination=destination), self.assertRaises(ValueError):
                page_copy_action(page(), destination, connection)
        with self.assertRaises(ValueError):
            page_copy_action(page(), '/Owned source/page.html',
                             'shared_onedriveforbusiness', {'Dynamic': ["@{triggerBody()}"]})

    def test_preserves_catalogue_link_and_flow_request_as_distinct_urls(self):
        result = validate_page_binding(page(), flow_profile(), capture_record())
        self.assertEqual(result['linkedDocumentURL'], LINKED_URL)
        self.assertEqual(result['catalogueSourceURL'], LINKED_URL)
        self.assertEqual(result['existingRequestedSourceURL'], REQUESTED_URL)
        self.assertIs(result['requestedURLMatchesLinkedDocument'], False)
        self.assertIs(result['ownerDecisionRequired'], True)

    def test_changed_capture_url_bytes_or_digest_refuses_binding(self):
        for field, value in (
            ('sourceURL', REQUESTED_URL),
            ('bytes', 1),
            ('sha256', '0' * 64),
        ):
            record = capture_record()
            record['data'][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate_page_binding(page(), flow_profile(), record)

    def test_page_guard_checks_hash_representation_and_single_exact_href(self):
        expr = page_link_guard_expression(page(), html_action='Read_page_html',
                                         hash_action='Check_page_hash')
        self.assertTrue(expr.startswith('@and('))
        self.assertIn("outputs('Check_page_hash')?['actualBytes'],324072", expr)
        self.assertIn(PAGE_SHA256, expr)
        self.assertIn("contains(outputs('Read_page_html'),'<main')", expr)
        self.assertIn("contains(outputs('Read_page_html'),'<h1')", expr)
        self.assertIn(PAGE_TITLE, expr)
        self.assertIn(LINKED_URL, expr)
        self.assertIn("length(split(outputs('Read_page_html')", expr)
        self.assertIn("'href=\"'", expr)
        self.assertIn("'\"')", expr)

    def test_page_guard_rejects_dynamic_action_references(self):
        for field, value in (
            ('html_action', "Page_html');outputs('Injected"),
            ('hash_action', "@{triggerBody()?['hash']}"),
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                page_link_guard_expression(page(), **{field: value})

    def test_dynamic_or_altered_urls_and_unbounded_profile_refuse(self):
        for field, value in (
            ('pageURL', PAGE_URL + '?x=1'),
            ('pageURL', "@{triggerBody()?['url']}"),
            ('linkedDocumentURL', REQUESTED_URL + '#fragment'),
            ('expectedPageBytes', 3 * 1024 * 1024 + 1),
            ('expectedPageSHA256', 'x' * 64),
        ):
            p = page(); p[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                page_link_guard_expression(p)


if __name__ == '__main__':
    unittest.main()
