# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Validate the central portfolio contract index."""
from __future__ import annotations

import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
INDEX_PATH = ROOT / 'portfolio' / 'contract-index.v1.json'


class ContractIndexTests(unittest.TestCase):
    def test_contract_index_entries_exist_and_are_unique(self):
        data = json.loads(INDEX_PATH.read_text(encoding='utf-8'))
        self.assertEqual(data['schemaVersion'], 1)
        contracts = data['contracts']
        self.assertGreaterEqual(len(contracts), 10)
        seen_ids = set()
        for entry in contracts:
            cid = entry['id']
            self.assertNotIn(cid, seen_ids)
            seen_ids.add(cid)
            target = ROOT / entry['path']
            self.assertTrue(target.exists(), f'Missing contract path: {entry["path"]}')


if __name__ == '__main__':
    unittest.main()
