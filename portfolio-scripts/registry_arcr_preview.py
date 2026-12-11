# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Compare an ARCR capture with a frozen registry read; never contact a tenant.

The output is a private change summary, not an import package or a flow. It
contains no source cell contents and cannot write to SharePoint. A missing
registry, invalid baseline or conflicting source-owned field holds that
registry; it never creates or ends a site relationship.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import datetime
from hashlib import sha256
import hmac
import json
import os
from pathlib import Path
import re
import subprocess
import sys


COLUMNS = (
    'Registry ID', 'Condition', 'Prioritised clinical domain', 'Name',
    'Abbreviation', 'Weblink', 'Registry contact', 'Year established',
    'Description', 'Lead organisation', 'Ethics approval reference',
    'Reporting process', 'Patient Reported Outcome Measures (PROMs)',
    'Patient Reported Experience Measures (PREMs)', 'Participating sites',
)
SOURCE_FIELDS = {
    'Condition': 'ARCRCondition',
    'Prioritised clinical domain': 'ARCRDomain',
    'Name': 'ARCRName',
    'Abbreviation': 'ARCRAbbreviation',
    'Registry contact': 'ARCRContact',
    'Year established': 'ARCRYear',
    'Description': 'ARCRDescription',
    'Lead organisation': 'ARCRLead',
    'Ethics approval reference': 'ARCREthics',
    'Reporting process': 'ARCRReporting',
    'Patient Reported Outcome Measures (PROMs)': 'ARCRPROM',
    'Patient Reported Experience Measures (PREMs)': 'ARCRPREM',
    'Participating sites': 'ARCRSites',
}
REGISTRY_ID = re.compile(r'acsqhc-arcr-\d{3,}\Z')
ETAG = re.compile(r'(?:W/)?"[^"\r\n]+"\Z')
SOURCE_URL = 'https://www.safetyandquality.gov.au/data-and-measurement/clinical-quality-registries/australian-register-clinical-registries'


def _time(value):
    if not isinstance(value, str):
        raise ValueError('An observation timestamp with timezone is required')
    result = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if result.utcoffset() is None:
        raise ValueError('An observation timestamp with timezone is required')
    return result


def _json(value):
    def object_pairs(pairs):
        result = {}
        for key, item in pairs:
            if key in result:
                raise ValueError('Duplicate JSON key')
            result[key] = item
        return result
    def invalid_number(_value):
        raise ValueError('Non-finite JSON number')
    return json.loads(value, object_pairs_hook=object_pairs, parse_constant=invalid_number)


def _cells(value, registry_id):
    if not isinstance(value, dict) or set(value) != set(COLUMNS):
        raise ValueError('ARCR record must contain the exact 15 source columns')
    for cell in value.values():
        if (not isinstance(cell, dict) or set(cell) != {'text', 'links'}
                or not isinstance(cell['text'], str) or '\x00' in cell['text']
                or not isinstance(cell['links'], list)
                or any(not isinstance(link, str) or '\x00' in link for link in cell['links'])):
            raise ValueError('Invalid ARCR source cell')
    if value['Registry ID']['text'].lower() != registry_id:
        raise ValueError('Source record ID differs from its registry key')
    return value


def _source_records(source):
    if not isinstance(source, dict) or source.get('sourceColumns') != list(COLUMNS):
        raise ValueError('ARCR column order or schema changed')
    if source.get('sourceUrl') != SOURCE_URL:
        raise ValueError('Unexpected source URL')
    _time(source.get('observedAtUtc'))
    if not isinstance(source.get('registries'), list) or not source['registries']:
        raise ValueError('A nonempty ARCR capture is required')
    records = {}
    for record in source['registries']:
        if not isinstance(record, dict):
            raise ValueError('Invalid ARCR registry')
        registry_id = record.get('registryId')
        if not isinstance(registry_id, str) or not REGISTRY_ID.fullmatch(registry_id):
            raise ValueError('Invalid source registry ID')
        if registry_id in records:
            raise ValueError('Duplicate source registry ID')
        records[registry_id] = _cells(record.get('fields'), registry_id)
    return records


def _target_rows(target):
    if not isinstance(target, dict) or not isinstance(target.get('value'), list):
        raise ValueError('A complete SharePoint item snapshot is required')
    if target.get('odata.nextLink') or target.get('@odata.nextLink') or target.get('__next'):
        raise ValueError('A paginated target snapshot cannot be treated as complete')
    if not target['value']:
        raise ValueError('An empty target is not a selected registry baseline')
    ids = set()
    for row in target['value']:
        if not isinstance(row, dict) or type(row.get('Id')) is not int or row['Id'] <= 0:
            raise ValueError('Every target needs a positive item ID')
        if row['Id'] in ids:
            raise ValueError('Duplicate target item ID')
        ids.add(row['Id'])
        if not isinstance(row.get('RegistrySourceID'), str) or not REGISTRY_ID.fullmatch(row['RegistrySourceID'].lower()):
            raise ValueError('Every target needs a source-qualified registry ID')
    return target['value']


def compare(source, target):
    """Return changed names and holds; inputs and local fields stay untouched."""
    records = _source_records(source)
    source_time = _time(source['observedAtUtc'])
    grouped = defaultdict(list)
    for row in _target_rows(target):
        grouped[row['RegistrySourceID'].lower()].append(row)
    groups = []
    for registry_id, targets in sorted(grouped.items()):
        current = records.get(registry_id)
        if current is None:
            groups.append({'registry_id': registry_id, 'disposition': 'hold',
                           'reasons': ['source_registry_missing'], 'rows': []})
            continue
        reasons, previews = set(), []
        for row in sorted(targets, key=lambda x: x['Id']):
            try:
                baseline = _cells(_json(row['ARCRFullRecord']), registry_id)
            except (KeyError, TypeError, ValueError, json.JSONDecodeError):
                reasons.add('invalid_or_missing_source_baseline')
                previews.append({'item_id': row['Id'], 'changed_fields': [], 'source_columns_changed': []})
                continue
            changed_columns = [column for column in COLUMNS if baseline[column] != current[column]]
            if changed_columns:
                full_record = json.dumps(current, ensure_ascii=False, separators=(',', ':'))
                if (len(full_record) >= 60000
                        or any(len(cell['text']) >= 60000 for cell in current.values())
                        or any(len(current[column]['text']) > 255 for column in ('Name', 'Abbreviation'))):
                    reasons.add('source_exceeds_target_field_limit')
                try:
                    if source_time < _time(row.get('ARCRChecked')):
                        reasons.add('source_older_than_baseline')
                except ValueError:
                    reasons.add('missing_source_observation')
            changes, conflicts = [], []
            for column, field in SOURCE_FIELDS.items():
                if field not in row:
                    conflicts.append(field)
                    continue
                old, new = baseline[column]['text'] or None, current[column]['text'] or None
                actual = row[field] or None
                if actual not in (old, new):
                    conflicts.append(field)
                elif old != new and actual != new:
                    changes.append(field)
            if conflicts:
                reasons.add('source_field_conflict')
            etag = row.get('odata.etag', row.get('@odata.etag'))
            if changed_columns and (not isinstance(etag, str) or not ETAG.fullmatch(etag)):
                reasons.add('missing_or_unsafe_etag')
            previews.append({
                'item_id': row['Id'], 'etag_present': isinstance(etag, str) and bool(ETAG.fullmatch(etag)),
                'source_columns_changed': changed_columns, 'changed_fields': changes,
                'conflicting_fields': conflicts,
                'site_change_needs_review': 'Participating sites' in changed_columns,
                'website_change_needs_review': 'Weblink' in changed_columns,
            })
        changed = any(row['source_columns_changed'] for row in previews)
        groups.append({'registry_id': registry_id,
                       'disposition': 'hold' if reasons else 'changed' if changed else 'unchanged',
                       'reasons': sorted(reasons), 'rows': previews})
    return {
        'schemaVersion': 1,
        'operation': 'offline-preview-only',
        'registry_count': len(groups),
        'target_row_count': len(target['value']),
        'source_only_registry_ids': sorted(set(records) - set(grouped)),
        'groups': groups,
        'native_write': False,
    }


def _private_output(path):
    """Confine output to this worktree's ignored local directory, with no overwrite."""
    root = Path(__file__).resolve().parents[1]
    local = root / '.local'
    if not local.is_dir() or local.is_symlink():
        raise ValueError('The worktree .local directory is required')
    output = Path(path).absolute()
    parent = output.parent.resolve(strict=True)
    if not parent.is_relative_to(local.resolve()) or output.name in ('', '.', '..'):
        raise ValueError('Output must be below the worktree .local directory')
    result = parent / output.name
    ignored = subprocess.run(['git', '-C', str(root), 'check-ignore', '-q', '--', str(result)],
                             check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if ignored.returncode != 0:
        raise ValueError('Output must be ignored by the repository')
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path, help='Private captured ARCR JSON')
    parser.add_argument('--target', required=True, type=Path, help='Private complete SharePoint item snapshot')
    parser.add_argument('--source-sha256', required=True, help='Independently retained source capture hash')
    parser.add_argument('--target-sha256', required=True, help='Independently retained target snapshot hash')
    parser.add_argument('--target-observed-at', required=True, help='Target observation ISO timestamp with timezone')
    parser.add_argument('--output', required=True, type=Path, help='New private output below .local')
    args = parser.parse_args(argv)
    _time(args.target_observed_at)
    source_bytes, target_bytes = args.source.read_bytes(), args.target.read_bytes()
    for expected, content in ((args.source_sha256, source_bytes), (args.target_sha256, target_bytes)):
        if not re.fullmatch(r'[0-9a-f]{64}', expected) or not hmac.compare_digest(expected, sha256(content).hexdigest()):
            raise ValueError('Input hash does not match the independent pin')
    source, target = _json(source_bytes), _json(target_bytes)
    result = compare(source, target)
    result.update({'source_sha256': sha256(source_bytes).hexdigest(),
                   'target_sha256': sha256(target_bytes).hexdigest(),
                   'source_observed_at': source.get('observedAtUtc'),
                   'target_observed_at': args.target_observed_at})
    output = _private_output(args.output)
    fd = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0), 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    counts = {status: sum(group['disposition'] == status for group in result['groups'])
              for status in ('unchanged', 'changed', 'hold')}
    print(json.dumps({'registries': result['registry_count'], 'rows': result['target_row_count'],
                      'dispositions': counts, 'native_write': False}))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f'Preview refused: {error}', file=sys.stderr)
        raise SystemExit(2) from error
