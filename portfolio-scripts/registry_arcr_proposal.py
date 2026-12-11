# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Prepare a private ARCR update proposal; never contact SharePoint.

Only a conflict-free group with a captured ETag yields proposed source-owned
fields. The proposal is not a native request or authority to apply it.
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


def propose(source, target):
    """Build source-only proposed values and preimages for eligible groups."""
    comparison = preview.compare(source, target)
    records = {record['registryId']: record['fields'] for record in source['registries']}
    rows = {row['Id']: row for row in target['value']}
    proposed, held = [], []
    for group in comparison['groups']:
        if group['disposition'] == 'hold':
            held.append({'registry_id': group['registry_id'], 'reasons': group['reasons']})
            continue
        if group['disposition'] != 'changed':
            continue
        cells = records[group['registry_id']]
        clearing = False
        for row_summary in group['rows']:
            if row_summary['source_columns_changed']:
                old = preview._json(rows[row_summary['item_id']]['ARCRFullRecord'])
                clearing |= any(old[column]['text'] and not cells[column]['text']
                                for column in preview.SOURCE_FIELDS)
        if clearing:
            held.append({'registry_id': group['registry_id'], 'reasons': ['source_value_cleared_needs_review']})
            continue
        by_field = {field: cells[column]['text'] or None for column, field in preview.SOURCE_FIELDS.items()}
        full_record = json.dumps(cells, ensure_ascii=False, separators=(',', ':'))
        for row_summary in group['rows']:
            if not row_summary['source_columns_changed']:
                continue
            row = rows[row_summary['item_id']]
            etag = row.get('odata.etag', row.get('@odata.etag'))
            if not isinstance(etag, str) or not preview.ETAG.fullmatch(etag):
                raise ValueError('A changed row has no safe ETag')
            fields = {field: by_field[field] for field in row_summary['changed_fields']}
            fields['ARCRFullRecord'] = full_record
            fields['ARCRChecked'] = source['observedAtUtc']
            # Exact preimages stay private; a later restore requires the ETag
            # from the successful native write, not the old ETag below.
            before = {field: row.get(field) for field in fields}
            proposed.append({
                'registry_id': group['registry_id'], 'item_id': row['Id'], 'if_match': etag,
                'fields': fields, 'preimage': before,
                'site_change_needs_review': row_summary['site_change_needs_review'],
                'website_change_needs_review': row_summary['website_change_needs_review'],
            })
    return {
        'schemaVersion': 1, 'operation': 'arcr-proposal-only', 'native_write': False,
        'source_observed_at': source['observedAtUtc'],
        'proposed_updates': proposed, 'held_registries': held,
        'source_only_registry_ids': comparison['source_only_registry_ids'],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--source-sha256', required=True)
    parser.add_argument('--target', required=True, type=Path)
    parser.add_argument('--target-sha256', required=True)
    parser.add_argument('--target-observed-at', required=True)
    parser.add_argument('--output', required=True, type=Path, help='New private output below .local')
    args = parser.parse_args(argv)
    preview._time(args.target_observed_at)
    source_bytes, target_bytes = args.source.read_bytes(), args.target.read_bytes()
    for expected, data in ((args.source_sha256, source_bytes), (args.target_sha256, target_bytes)):
        if not re.fullmatch(r'[0-9a-f]{64}', expected) or not hmac.compare_digest(expected, sha256(data).hexdigest()):
            raise ValueError('Input hash does not match the independent pin')
    result = propose(preview._json(source_bytes), preview._json(target_bytes))
    result.update(source_sha256=sha256(source_bytes).hexdigest(),
                  target_sha256=sha256(target_bytes).hexdigest(), target_observed_at=args.target_observed_at)
    destination = preview._private_output(args.output)
    fd = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0), 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print(json.dumps({'proposed_updates': len(result['proposed_updates']),
                      'held_registries': len(result['held_registries']), 'native_write': False}))
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f'ARCR proposal refused: {exc}', file=sys.stderr)
        raise SystemExit(2)
