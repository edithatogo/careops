import copy
import unittest

from scripts.ppg_sourcing_signal_receipt import prepare
from tests.test_sourcing_discovery import snapshot
from tests.test_source_discovery import BASE, ORIGINS, rss


class SignalReceiptTests(unittest.TestCase):
    def test_cross_channel_receipt_preserves_occurrences_and_replays(self):
        inputs = snapshot()
        receipt = prepare(inputs, inputs, ORIGINS, ['publication'], BASE + '/publication')
        self.assertEqual(receipt, prepare(inputs, inputs, ORIGINS, ['publication'], BASE + '/publication'))
        self.assertEqual(receipt['lead']['channels'], ['authoritative-index', 'rss', 'sitemap'])
        self.assertEqual(len(receipt['lead']['occurrences']), 3)
        self.assertFalse(receipt['sourceInputsAuthenticated'])
        self.assertFalse(receipt['nativeAcquisitionQualified'])
        self.assertEqual(receipt['catalogueWrites'], 0)

    def test_changed_signal_and_baseline_bind_distinct_receipts(self):
        old = snapshot()
        changed = copy.deepcopy(old)
        changed['rss']['raw'] = rss([('Changed', 'Wed, 21 Oct 2020 10:00:00 GMT')])
        first = prepare(old, old, ORIGINS, ['publication'], BASE + '/publication')
        second = prepare(changed, old, ORIGINS, ['publication'], BASE + '/publication')
        no_baseline = prepare(old, None, ORIGINS, ['publication'], BASE + '/publication')
        self.assertNotEqual(first['receiptKey'], second['receiptKey'])
        self.assertNotEqual(first['receiptKey'], no_baseline['receiptKey'])
        self.assertEqual(old, snapshot())

    def test_unobserved_or_equivalent_looking_url_is_refused(self):
        inputs = snapshot()
        for url in (BASE + '/publication/', BASE + '/missing', None):
            with self.subTest(url=url), self.assertRaises(ValueError):
                prepare(inputs, inputs, ORIGINS, ['publication'], url)


if __name__ == '__main__':
    unittest.main()
