# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Fictional native snapshot completeness and provenance cases."""
import copy
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'portfolio-scripts'))
import registry_arcr_normalize as normalize

LIST_ID = '11111111-2222-3333-4444-555555555555'


def inspection():
    target = json.loads((ROOT / 'portfolio/clinical-registry/flows/examples/arcr-target.fictional.json').read_text())
    rows = []
    for row in target['value']:
        row = dict(row)
        row['__metadata'] = {'etag': row.pop('odata.etag')}
        rows.append(row)
    return {'at': '2026-12-08T11:50:00Z', 'list': {'Id': LIST_ID, 'Title': 'Fictional registry',
            'ItemCount': len(rows)}, 'item': {'data': {'results': rows}}}


class NormalizeTests(unittest.TestCase):
    def test_extracts_exact_versions_and_writes_private_receipt(self):
        raw = json.dumps(inspection()).encode()
        with tempfile.TemporaryDirectory(dir=ROOT / '.local') as folder:
            out = Path(folder) / 'snapshot'
            receipt = normalize.prepare(raw, sha256(raw).hexdigest(), LIST_ID, out)
            target = json.loads((out / 'target.json').read_text())
            self.assertEqual(receipt['itemCount'], 2)
            self.assertEqual(target['value'][0]['odata.etag'], '"1"')
            self.assertEqual(receipt['targetSha256'], sha256((out / 'target.json').read_bytes()).hexdigest())
            self.assertEqual((out / 'target.json').stat().st_mode & 0o777, 0o600)
            with self.assertRaises(FileExistsError):
                normalize.prepare(raw, sha256(raw).hexdigest(), LIST_ID, out)

    def test_refuses_wrong_pin_list_partial_and_unsafe_versions(self):
        original = inspection()
        bad = []
        x = copy.deepcopy(original); x['list']['ItemCount'] += 1; bad.append(x)
        x = copy.deepcopy(original); x['item']['data']['__next'] = 'https://example.invalid/next'; bad.append(x)
        x = copy.deepcopy(original); x['item']['data']['value'] = []; bad.append(x)
        x = copy.deepcopy(original); x['item']['data']['results'][0]['__metadata']['etag'] = '*'; bad.append(x)
        x = copy.deepcopy(original); x['item']['data']['results'][1]['Id'] = x['item']['data']['results'][0]['Id']; bad.append(x)
        with tempfile.TemporaryDirectory(dir=ROOT / '.local') as folder:
            out = Path(folder) / 'snapshot'
            for candidate in bad:
                raw = json.dumps(candidate).encode()
                with self.subTest(candidate=candidate), self.assertRaises(ValueError):
                    normalize.prepare(raw, sha256(raw).hexdigest(), LIST_ID, out)
            raw = json.dumps(original).encode()
            for pin, list_id in [('0' * 64, LIST_ID), (sha256(raw).hexdigest(), 'aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee')]:
                with self.assertRaises(ValueError):
                    normalize.prepare(raw, pin, list_id, out)
            self.assertFalse(out.exists())


if __name__ == '__main__':
    unittest.main()
