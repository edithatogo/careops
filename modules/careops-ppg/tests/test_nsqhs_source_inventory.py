"""Fictional complete-index and visible-metadata evidence checks; no network."""
import copy
import unittest

from scripts.ppg_nsqhs_source_inventory import (
    ADVISORIES, HEADINGS, HUB, SUMMARY, digest, index_inventory, visible_metadata,
)


def pages(extra='', labels='<li>AS99/01: Fictional rescinded advisory</li>'):
    result = []
    for url in [HUB, ADVISORIES, SUMMARY]:
        body = '<h1>' + HEADINGS[url] + '</h1><a href="/resources/fictional">Fixture</a>'
        if url == HUB:
            body += extra
        if url == ADVISORIES:
            body += '<h2>Rescinded advisories</h2><ul>' + labels + '</ul>'
        raw = ('<html><main>' + body + '</main></html>').encode()
        result.append({'raw': raw, 'receipt': {'requestedURL': url, 'finalURL': url, 'status': 200,
                      'sha256': digest(raw), 'byteCount': len(raw), 'contentType': 'text/html',
                      'observedAtUtc': '2026-10-28T00:00:00Z'}})
    return result


def ax(heading='heading Fictional resource, Value: 1', actual=HUB):
    return (f'Browser tab: 4, URL: "{actual}".\n'
            f'1 {heading}\n2 container Publication Year:\n3 text Publication Year:\n4 text 2026\n'
            '5 container Resource Type:\n6 text Resource Type:\n7 text Fact sheet\n')


class IndexClosure(unittest.TestCase):
    def test_every_anchor_including_fragments_external_contact_and_blank_is_accounted(self):
        p = pages('<a href="#section">Section</a><a href="/node/1#action">1.01</a>'
                  '<a href="https://elsewhere.example/a">External</a><a href="mailto:test@example.invalid">Email</a>'
                  '<a href="/resources/fictional"></a>')
        before = copy.deepcopy(p)
        result = index_inventory(p)
        self.assertEqual(result['counts'], {'anchor': 8, 'unlinked-label': 1})
        self.assertEqual(len({r['observationKey'] for r in result['observations']}), 9)
        self.assertTrue(all(not r['editionAccepted'] for r in result['observations']))
        self.assertEqual(p, before)
        self.assertFalse(result['completeNSQHSSourceUniverse'])

    def test_missing_or_duplicate_page_refused(self):
        p = pages()
        for invalid in [p[:2], [p[0], p[0], p[2]]]:
            with self.assertRaises(ValueError):
                index_inventory(invalid)

    def test_all_unlinked_labels_preserved_without_filtering_by_known_code_prefix(self):
        result = index_inventory(pages(labels='<li>AS99/01: One</li><li>Other publisher label</li>'))
        self.assertEqual(result['counts']['unlinked-label'], 2)

    def test_linked_advisory_is_an_anchor_without_an_extra_unlinked_label(self):
        result = index_inventory(pages(labels='<li><a href="/resources/fixture">Linked</a></li>'))
        self.assertEqual(result['counts'], {'anchor': 4})

    def test_changed_bytes_and_http_200_interstitial_refused(self):
        p = pages()
        p[0]['raw'] += b'changed'
        with self.assertRaises(ValueError):
            index_inventory(p)
        p = pages()
        p[0]['raw'] = b'<html><script>/* fictional interstitial */</script></html>'
        p[0]['receipt'].update(sha256=digest(p[0]['raw']), byteCount=len(p[0]['raw']))
        with self.assertRaisesRegex(ValueError, 'publisher main'):
            index_inventory(p)

    def test_pagination_holds_complete_enumeration(self):
        result = index_inventory(pages('<a href="?pagenum=2" rel="next">Next</a>'))
        self.assertFalse(result['capturedIndexEnumerationComplete'])
        self.assertTrue(result['paginationUnresolved'])

    def test_changed_rescinded_section_does_not_silently_disappear(self):
        p = pages()
        raw = p[1]['raw'].replace(b'Rescinded advisories', b'Changed section')
        p[1].update(raw=raw)
        p[1]['receipt'].update(sha256=digest(raw), byteCount=len(raw))
        with self.assertRaises(ValueError):
            index_inventory(p)

    def test_http_200_error_heading_is_not_a_complete_index(self):
        p = pages()
        raw = p[0]['raw'].replace(HEADINGS[HUB].encode(), b'Access denied')
        p[0].update(raw=raw)
        p[0]['receipt'].update(sha256=digest(raw), byteCount=len(raw))
        with self.assertRaises(ValueError):
            index_inventory(p)


class BrowserMetadata(unittest.TestCase):
    def parse(self, snapshot, **kwargs):
        return visible_metadata(snapshot, requested_url=kwargs.pop('requested_url', HUB),
                                saved_at='2026-10-28T00:00:00Z', **kwargs)

    def test_both_accessibility_heading_orders(self):
        for heading in ['heading Fictional resource, Value: 1', 'heading Value: 1, Fictional resource']:
            result = self.parse(ax(heading))
            self.assertEqual(result['fieldEvidence']['pageTitle']['value'], 'Fictional resource')
            self.assertEqual(result['state'], 'visible-publisher-metadata-observed')

    def test_year_and_title_do_not_invent_an_edition(self):
        result = self.parse(ax('heading Fictional resource third edition, Value: 1'))
        self.assertEqual(result['fieldEvidence']['Publication Year']['value'], '2026')
        self.assertNotIn('Edition', result['fieldEvidence'])
        self.assertIsNone(result['editionKey'])

    def test_accessibility_hash_is_not_original_http_body_hash(self):
        result = self.parse(ax())
        self.assertEqual(result['evidenceSHA256'], digest(ax().encode()))
        self.assertIsNone(result['rawHTTPBodySHA256'])
        self.assertIsNone(result['HTTPStatus'])

    def test_protected_requested_or_final_route_is_held_before_field_acceptance(self):
        for options in [{'requested_url': HUB, 'protected_urls': [HUB]},
                        {'requested_url': SUMMARY, 'protected_urls': [HUB]}]:
            result = self.parse(ax(), **options)
            self.assertTrue(result['state'].startswith('held-protected'))
            self.assertFalse(result['fieldEvidence'])

    def test_unqualified_actual_source_is_held(self):
        for source in ['http://www.safetyandquality.gov.au/a', 'https://elsewhere.example/a',
                       'https://user@www.safetyandquality.gov.au/a']:
            result = self.parse(ax(actual=source))
            self.assertEqual(result['state'], 'held-unqualified-final-route')
            self.assertFalse(result['fieldEvidence'])

    def test_no_heading_does_not_qualify_generic_browser_text(self):
        result = self.parse('Browser tab: 4, URL: "' + HUB + '".\n1 text Fictional loading page')
        self.assertEqual(result['state'], 'held-no-publisher-heading')
        self.assertFalse(result['fieldEvidence'])

    def test_browser_error_heading_is_not_publisher_metadata(self):
        result = self.parse(ax('heading Page not found, Value: 1'))
        self.assertEqual(result['state'], 'held-browser-error-or-challenge')
        self.assertFalse(result['fieldEvidence'])

    def test_missing_snapshot_timezone_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'timezone'):
            visible_metadata(ax(), requested_url=HUB, saved_at='2026-10-28T00:00:00')
