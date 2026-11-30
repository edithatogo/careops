import base64
import copy
import hashlib
import unittest
from uuid import UUID

from scripts.ppg_page_integrated_acquisition import _run_after_scope_errors
from scripts.ppg_sourcing_signal_graph import build_with_signal
from scripts.ppg_sourcing_signal_receipt import _canonical, prepare
from tests.test_cloud_observation import persistence_actions, evaluate
from tests.test_ppg_page_integrated_acquisition import matching_fixture, page_for
from tests.test_source_discovery import BASE, publication, rss, sitemap
from urllib.parse import urlsplit


def receipt_for(page):
    parsed = urlsplit(page['pageURL'])
    origin = parsed.scheme + '://' + parsed.netloc
    index, child = origin + '/fictional-maps', origin + '/fictional-child'
    data = {'rss': {'sourceURL': origin + '/fictional-feed',
                    'raw': rss([('Fictional', None)]).replace((BASE + '/publication').encode(), page['pageURL'].encode())},
            'sitemap': {'sourceURL': index, 'raw': sitemap('sitemapindex', [child]),
                        'children': {child: sitemap('urlset', [page['pageURL']])}},
            'indexes': [{'sourceURL': origin + '/fictional-index', 'expectedTitle': 'Fictional framework',
                         'raw': publication('<a href="' + page['pageURL'] + '">Fictional</a>')}]}
    return prepare(data, data, [origin], ['standards'], page['pageURL'])


class SignalGraphTests(unittest.TestCase):
    def fixture(self):
        p, r, b = matching_fixture()
        page = page_for(p)
        receipt = receipt_for(page)
        pin = {'UniqueId': str(UUID(int=7, version=4)), 'ETag': '"fictional,1"',
               'Length': str(len(_canonical(receipt))), 'UIVersionLabel': '1.0',
               'ServerRelativeUrl': b['folder'] + '/signal.json'}
        return p, r, b, page, receipt, pin

    def test_native_reads_gate_observation_without_changing_existing_claim(self):
        args = self.fixture()
        graph = build_with_signal(*args)
        self.assertEqual(args[-2]['lead']['channels'], ['authoritative-index', 'rss', 'sitemap'])
        self.assertEqual(len(args[-2]['lead']['occurrences']), 3)
        actions = persistence_actions(graph)
        self.assertEqual(actions['Expected_observation']['runAfter'], {'Signal_require_exact': ['Succeeded']})
        self.assertEqual(actions['Signal_read_before']['runAfter'], {'Read_existing_observation': ['Succeeded']})
        self.assertEqual(actions['Signal_read_content']['inputs']['retryPolicy'], {'type': 'none'})
        self.assertIn('discoverySignal', actions['Expected_observation']['inputs'])
        self.assertIn('Create_processing_claim_if_missing', actions)
        self.assertEqual(actions['Association_observation_bytes']['runAfter'], {'Signal_require_final': ['Succeeded']})
        self.assertEqual(actions['Report_persisted_observation']['runAfter'], {'Signal_require_final': ['Succeeded']})
        self.assertEqual(_run_after_scope_errors(graph['properties']['definition']['actions']), [])
        pin = args[-1]
        bodies = {'Signal_read_before': pin, 'Signal_read_after': copy.deepcopy(pin),
                  'Signal_read_content': {'$content': base64.b64encode(_canonical(args[-2])).decode()}}
        expression = actions['Signal_require_exact']['expression']
        self.assertTrue(evaluate(expression, bodies, {}))
        bodies['Signal_read_after']['ETag'] = '"changed"'
        self.assertFalse(evaluate(expression, bodies, {}))
        final_bodies = {'Signal_final_before': pin, 'Signal_final_after': copy.deepcopy(pin),
                        'Signal_final_content': {'$content': base64.b64encode(_canonical(args[-2])).decode()}}
        self.assertTrue(evaluate(actions['Signal_require_final']['expression'], final_bodies, {}))
        final_bodies['Signal_final_content']['$content'] = base64.b64encode(b'changed').decode()
        self.assertFalse(evaluate(actions['Signal_require_final']['expression'], final_bodies, {}))

    def test_tampering_wrong_page_and_unstable_pin_refuse(self):
        for case in ('receipt', 'page', 'length', 'version', 'path'):
            args = list(self.fixture())
            if case == 'receipt': args[-2]['lead']['occurrences'].append({'channel': 'fake'})
            if case == 'page':
                args[-2]['lead']['fetchURL'] += '/other'
                unsigned = {k: v for k, v in args[-2].items() if k != 'receiptKey'}
                args[-2]['receiptKey'] = hashlib.sha256(_canonical(unsigned)).hexdigest()
            if case == 'length': args[-1]['Length'] = '1'
            if case == 'version': args[-1]['UIVersionLabel'] = '2.0'
            if case == 'path': args[-1]['ServerRelativeUrl'] += '/../other'
            with self.subTest(case=case), self.assertRaises(ValueError):
                build_with_signal(*args)

    def test_rehashed_receipt_cannot_hide_a_changed_occurrence_or_channel_summary(self):
        for case in ('occurrence', 'channels', 'discovery-key'):
            args = list(self.fixture())
            receipt = args[-2]
            if case == 'occurrence': receipt['lead']['occurrences'][0]['observation']['title'] = 'changed'
            if case == 'channels': receipt['lead']['channels'] = ['rss']
            if case == 'discovery-key': receipt['lead']['discoveryKey'] = '0' * 64
            unsigned = {k: v for k, v in receipt.items() if k != 'receiptKey'}
            receipt['receiptKey'] = hashlib.sha256(_canonical(unsigned)).hexdigest()
            args[-1]['Length'] = str(len(_canonical(receipt)))
            with self.subTest(case=case), self.assertRaises(ValueError):
                build_with_signal(*args)

    def test_rehashed_occurrence_must_match_lead_and_source(self):
        for channel, field, value in (
            ('rss', 'fetchURL', 'https://example.org/other'),
            ('rss', 'ordinal', 7),
            ('sitemap', 'discoveredIn', 'https://example.org/other-map'),
            ('sitemap', 'discoverySHA256', '0' * 64),
            ('authoritative-index', 'status', 'rejected-link'),
        ):
            args = list(self.fixture())
            receipt = args[-2]
            occurrence = next(o for o in receipt['lead']['occurrences'] if o['channel'] == channel)
            occurrence['observation'][field] = value
            occurrence['occurrenceKey'] = hashlib.sha256(_canonical(
                {k: v for k, v in occurrence.items() if k != 'occurrenceKey'})).hexdigest()
            receipt['receiptKey'] = hashlib.sha256(_canonical(
                {k: v for k, v in receipt.items() if k != 'receiptKey'})).hexdigest()
            args[-1]['Length'] = str(len(_canonical(receipt)))
            with self.subTest(channel=channel, field=field), self.assertRaises(ValueError):
                build_with_signal(*args)


if __name__ == '__main__':
    unittest.main()
