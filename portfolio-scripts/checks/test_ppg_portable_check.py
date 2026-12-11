# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Verify PPG check_portable_content regex, safe hosts, and batch blob reader."""
from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'modules' / 'careops-ppg' / 'scripts'))

import check_portable_content as cpc


class PpgPortableCheckTests(unittest.TestCase):
    def test_synthetic_sharepoint_hosts_and_emails_allowed(self):
        for host in ('example.sharepoint.com', 'fictional.sharepoint.com', 'other.sharepoint.com'):
            m = cpc.SHAREPOINT.search(f'https://{host}/sites/test')
            self.assertIsNotNone(m)
            self.assertIn(m.group(1).lower(), cpc.SAFE_SHAREPOINT_HOSTS)
        self.assertIsNone(cpc.SHAREPOINT.search('https://user@example.sharepoint.com/sites/test'))

    def test_batch_blob_reader_reads_committed_file(self):
        items = list(cpc._iter_index_blobs(['modules/careops-ppg/scripts/check_portable_content.py']))
        self.assertEqual(len(items), 1)
        self.assertIn(b'_iter_index_blobs', items[0][1])


if __name__ == '__main__':
    unittest.main()
