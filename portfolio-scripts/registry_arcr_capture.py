# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Extract selected ARCR records from a pinned local HTML capture.

This command does not fetch the page, infer local participation or write to a
tenant. Its private output is an input to registry_arcr_preview.py.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import hmac
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import registry_arcr_preview as preview

MAX_HTML_BYTES = 10 * 1024 * 1024


class Tables(HTMLParser):
    """Retain table cells and source links without interpreting site names."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables = []
        self.table = self.row = self.text = self.links = None

    def handle_starttag(self, tag, attrs):
        if tag == 'table':
            if self.table is not None:
                raise ValueError('Nested source tables are unsupported')
            self.table = []
        elif tag == 'tr' and self.table is not None:
            if self.row is not None:
                raise ValueError('Nested source rows are unsupported')
            self.row = []
        elif tag in ('th', 'td') and self.row is not None:
            if self.text is not None:
                raise ValueError('Nested source cells are unsupported')
            self.text, self.links = [], []
        elif self.text is not None and tag in ('li', 'p', 'br'):
            self.text.append('\n')
        elif tag == 'a' and self.links is not None:
            href = dict(attrs).get('href')
            if href and href.startswith(('https://', 'http://', 'mailto:')):
                self.links.append(href)

    def handle_data(self, data):
        if self.text is not None:
            self.text.append(data)

    def handle_endtag(self, tag):
        if tag in ('th', 'td') and self.text is not None:
            lines = [' '.join(line.split()) for line in ''.join(self.text).splitlines()]
            self.row.append({'text': '\n'.join(line for line in lines if line),
                             'links': list(dict.fromkeys(self.links))})
            self.text = self.links = None
        elif tag == 'tr' and self.row is not None:
            if self.text is not None:
                raise ValueError('Unclosed source cell')
            self.table.append(self.row)
            self.row = None
        elif tag == 'table' and self.table is not None:
            if self.row is not None or self.text is not None:
                raise ValueError('Unclosed source row')
            self.tables.append(self.table)
            self.table = None


def extract(html_bytes, target, observed_at):
    """Return source cells for target IDs; missing records remain missing."""
    preview._time(observed_at)
    selected = {row['RegistrySourceID'].lower() for row in preview._target_rows(target)}
    if len(html_bytes) > MAX_HTML_BYTES:
        raise ValueError('ARCR HTML capture exceeds the size limit')
    parser = Tables()
    parser.feed(html_bytes.decode('utf-8-sig'))
    parser.close()
    if parser.table is not None:
        raise ValueError('Unclosed source table')
    matches = []
    for table in parser.tables:
        for index, row in enumerate(table):
            if row and row[0]['text'] == 'Registry ID':
                if [cell['text'] for cell in row] != list(preview.COLUMNS):
                    raise ValueError('ARCR column order or schema changed')
                matches.append((table, index))
    if len(matches) != 1:
        raise ValueError('Expected exactly one ARCR table header')
    table, header = matches[0]
    seen, records = set(), []
    for row in table[header + 1:]:
        if not row:
            continue
        registry_id = row[0]['text'].lower()
        if not registry_id.startswith('acsqhc-arcr-'):
            continue
        if not preview.REGISTRY_ID.fullmatch(registry_id) or len(row) != len(preview.COLUMNS):
            raise ValueError('Invalid ARCR registry row')
        if registry_id in seen:
            raise ValueError('Duplicate source registry ID')
        seen.add(registry_id)
        fields = dict(zip(preview.COLUMNS, row, strict=True))
        preview._cells(fields, registry_id)
        if registry_id in selected:
            records.append({'registryId': registry_id, 'fields': fields})
    if not records:
        raise ValueError('No selected registry found in the capture')
    return {'sourceUrl': preview.SOURCE_URL, 'observedAtUtc': observed_at,
            'arcrSha256': sha256(html_bytes).hexdigest(),
            'sourceColumns': list(preview.COLUMNS),
            'registries': sorted(records, key=lambda record: record['registryId'])}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', required=True, type=Path, help='Private saved ARCR HTML')
    parser.add_argument('--html-sha256', required=True)
    parser.add_argument('--observed-at', required=True, help='Actual source capture time with timezone')
    parser.add_argument('--target', required=True, type=Path, help='Private complete registry snapshot')
    parser.add_argument('--target-sha256', required=True)
    parser.add_argument('--output', required=True, type=Path, help='New private output below .local')
    args = parser.parse_args(argv)
    html_bytes, target_bytes = args.html.read_bytes(), args.target.read_bytes()
    for expected, content in ((args.html_sha256, html_bytes), (args.target_sha256, target_bytes)):
        if not re.fullmatch(r'[0-9a-f]{64}', expected) or not hmac.compare_digest(expected, sha256(content).hexdigest()):
            raise ValueError('Input hash does not match the independent pin')
    target = preview._json(target_bytes)
    source = extract(html_bytes, target, args.observed_at)
    output = preview._private_output(args.output)
    fd = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0), 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as stream:
        json.dump(source, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    selected = {row['RegistrySourceID'].lower() for row in preview._target_rows(target)}
    print(json.dumps({'selected': len(selected), 'captured': len(source['registries']),
                      'missing': len(selected) - len(source['registries']), 'native_write': False}))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f'ARCR extraction refused: {exc}', file=sys.stderr)
        raise SystemExit(2) from exc
