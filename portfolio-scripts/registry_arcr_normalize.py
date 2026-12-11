# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Normalize one pinned, complete guarded SharePoint inspection for ARCR staging.

This command does not contact SharePoint. Its input must be a private inspection
created by the selected exact-target read route, with the native List count.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import hmac
import json
import os
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import registry_arcr_preview as preview
import registry_arcr_stage as stage

GUID = re.compile(r'[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}\Z')


def prepare(raw, inspection_sha256, expected_list_id, output_dir):
    if (not isinstance(raw, bytes) or not raw or len(raw) > stage.MAX_TARGET_BYTES
            or not isinstance(inspection_sha256, str) or not re.fullmatch(r'[0-9a-f]{64}', inspection_sha256)
            or not hmac.compare_digest(sha256(raw).hexdigest(), inspection_sha256)):
        raise ValueError('Inspection or independent hash is invalid')
    if not isinstance(expected_list_id, str) or not GUID.fullmatch(expected_list_id.lower()):
        raise ValueError('An exact List ID is required')
    data = preview._json(raw)
    if not isinstance(data, dict) or not isinstance(data.get('list'), dict) or not isinstance(data.get('item'), dict):
        raise ValueError('Invalid native inspection')
    meta = data['list']
    if (not isinstance(meta.get('Id'), str) or meta['Id'].lower() != expected_list_id.lower()
            or not isinstance(meta.get('Title'), str) or not meta['Title']
            or type(meta.get('ItemCount')) is not int or meta['ItemCount'] <= 0):
        raise ValueError('Native List identity or item count differs')
    preview._time(data.get('at'))
    result = data['item'].get('data')
    if not isinstance(result, dict) or result.get('__next') or result.get('odata.nextLink') or result.get('@odata.nextLink'):
        raise ValueError('Native inspection is incomplete or paginated')
    if ('results' in result) == ('value' in result):
        raise ValueError('Native inspection must contain one item collection')
    rows = result.get('results', result.get('value'))
    if not isinstance(rows, list) or len(rows) != meta['ItemCount']:
        raise ValueError('Native List item count differs from the inspection')
    normalized = []
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get('__metadata'), dict):
            raise ValueError('Native item metadata is missing')
        etag = row['__metadata'].get('etag')
        if not isinstance(etag, str) or not preview.ETAG.fullmatch(etag):
            raise ValueError('Native item version is missing or unsafe')
        if any(key in row and row[key] != etag for key in ('odata.etag', '@odata.etag')):
            raise ValueError('Native item versions disagree')
        normalized.append({**row, 'odata.etag': etag})
    target = {'value': normalized}
    preview._target_rows(target)
    target_bytes = stage._json_bytes(target)
    receipt = {'schemaVersion': 1, 'status': 'normalized', 'listId': meta['Id'].lower(),
               'listTitle': meta['Title'], 'observedAtUtc': data['at'], 'itemCount': meta['ItemCount'],
               'inspectionSha256': inspection_sha256, 'targetSha256': sha256(target_bytes).hexdigest(),
               'nativeWrite': False}
    destination = preview._private_output(output_dir)
    if destination.exists() or destination.is_symlink():
        raise FileExistsError('Normalized snapshot already exists')
    os.mkdir(destination, 0o700)
    stage._write_new(destination / 'target.json', target_bytes)
    stage._write_new(destination / 'receipt.json', stage._json_bytes(receipt))
    return receipt


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inspection', type=Path, required=True)
    parser.add_argument('--inspection-sha256', required=True)
    parser.add_argument('--expected-list-id', required=True)
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args(argv)
    result = prepare(args.inspection.read_bytes(), args.inspection_sha256, args.expected_list_id, args.output_dir)
    print(json.dumps({key: result[key] for key in ('status', 'observedAtUtc', 'itemCount', 'targetSha256', 'nativeWrite')}))
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as exc:
        print(f'ARCR snapshot refused: {exc}', file=sys.stderr)
        raise SystemExit(2) from exc
