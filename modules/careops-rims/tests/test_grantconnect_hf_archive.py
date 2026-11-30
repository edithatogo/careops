# SPDX-License-Identifier: Apache-2.0
import unittest
from scripts.grantconnect_hf_archive import prepare, bundle

RAW = b'<rss><channel><item><guid>fixture-1</guid><title>Fictional</title><link>https://www.grants.gov.au/fixture</link></item></channel></rss>'

class ArchiveTests(unittest.TestCase):
    def manifest(self, raw=RAW):
        return prepare(raw, '2026-11-06T01:00:00Z', 'https://example.org/fixture-rights')

    def test_original_bytes_and_deterministic_generation(self):
        m = self.manifest()
        g, files = bundle(RAW, m)
        self.assertEqual(files['captures/' + g + '/source.xml'], RAW)
        self.assertEqual(bundle(RAW, m), (g, files))
        self.assertEqual(m['item_count'], 1)
        self.assertFalse(m['canonical_admission'])
        self.assertFalse(m['absence_means_withdrawn'])

    def test_no_html_empty_duplicate_or_external_capture(self):
        for raw in [b'<html/>', b'<rss><channel/></rss>', RAW.replace(b'</channel>', RAW[14:RAW.index(b'</channel>')] + b'</channel>'), RAW.replace(b'www.grants.gov.au', b'example.org'), b'<!DOCTYPE rss>' + RAW]:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                self.manifest(raw)

    def test_capture_time_and_rights_required(self):
        for timestamp, rights in [('2026-11-06', 'https://example.org'), ('2026-11-06T01:00:00Z', '')]:
            with self.assertRaises(ValueError):
                prepare(RAW, timestamp, rights)

    def test_observations_of_same_bytes_remain_separate(self):
        first = self.manifest()
        second = first | {'observed_utc': '2026-11-06T02:00:00Z'}
        self.assertNotEqual(bundle(RAW, first)[0], bundle(RAW, second)[0])

if __name__ == '__main__':
    unittest.main()
