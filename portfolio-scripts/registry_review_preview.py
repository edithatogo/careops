# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Prepare a private, no-send annual/major registry review preview.

Inputs are explicit observations, not a SharePoint connection. The program
never assigns an owner, modifies a record, opens a mailbox or sends a request.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import date
from hashlib import sha256
import hmac
import json
import os
from pathlib import Path
import re
import sys

# Isolated Python mode omits the script directory; add this checkout's fixed
# sibling path so the existing private-output and JSON guards are still reused.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from registry_arcr_preview import _json, _private_output


def _date(value, name, *, optional=False):
    if optional and value is None:
        return None
    if not isinstance(value, str):
        raise ValueError(f'{name} must be an ISO date' + (' or null' if optional else ''))
    try:
        result = date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f'{name} must be an ISO date') from exc
    if result.isoformat() != value:
        raise ValueError(f'{name} must use YYYY-MM-DD')
    return result


def _anniversary(completed, years):
    if completed is None:
        return None
    try:
        return completed.replace(year=completed.year + years)
    except ValueError:
        if completed.month == 2 and completed.day == 29:
            return completed.replace(year=completed.year + years, day=28)
        raise


def _key(value, name, *, optional=False):
    if optional and value is None:
        return None
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f'{name} must be a nonempty, trimmed identifier')
    if len(value) > 200 or any(ord(c) < 32 for c in value):
        raise ValueError(f'{name} contains invalid characters')
    return value


def prepare(observation):
    """Return due groups and exceptions without mutating the observation."""
    if not isinstance(observation, dict) or observation.get('schemaVersion') != 1:
        raise ValueError('Expected review observation schemaVersion 1')
    as_of = _date(observation.get('asOf'), 'asOf')
    records = observation.get('records')
    if not isinstance(records, list) or not records:
        raise ValueError('A nonempty explicit record observation is required')
    groups, exceptions, seen, scopes = defaultdict(list), [], set(), {}
    for row in records:
        if not isinstance(row, dict):
            raise ValueError('Each review record must be an object')
        registry = _key(row.get('registryKey'), 'registryKey')
        site = _key(row.get('siteKey'), 'siteKey')
        participation = _key(row.get('participationId'), 'participationId', optional=True)
        scope = (registry, site)
        identity = ('participation', participation) if participation else ('scope', *scope)
        if identity in seen:
            raise ValueError('Duplicate participation review record')
        if scope in scopes and (participation is None or not scopes[scope]):
            raise ValueError('Ambiguous registry-site review record without a participation ID')
        seen.add(identity)
        scopes[scope] = participation is not None
        subject = {'registryKey': registry, 'siteKey': site}
        if participation is not None:
            subject['participationId'] = participation
        area = _key(row.get('areaKey'), 'areaKey', optional=True)
        refs = row.get('contactRefs')
        if not isinstance(refs, list):
            raise ValueError('contactRefs must be an explicit list')
        refs = sorted({_key(ref, 'contactRef') for ref in refs})
        minor = _date(row.get('lastMinorCompleted'), 'lastMinorCompleted', optional=True)
        major = _date(row.get('lastMajorCompleted'), 'lastMajorCompleted', optional=True)
        if any(d is not None and d > as_of for d in (minor, major)):
            raise ValueError('A completion date cannot be after asOf')
        next_minor, next_major = _anniversary(minor, 1), _anniversary(major, 3)
        for value, reason in ((minor, 'minor_date_unknown'), (major, 'major_date_unknown')):
            if value is None:
                exceptions.append({**subject, 'reason': reason})
        due_minor = next_minor is not None and next_minor <= as_of
        due_major = next_major is not None and next_major <= as_of
        if not (due_minor or due_major):
            continue
        if area is None:
            exceptions.append({**subject, 'reason': 'area_unknown'})
        if not refs:
            exceptions.append({**subject, 'reason': 'contacts_unknown'})
        if area is None or not refs:
            continue
        # Do not combine records with different recipient sets: area membership
        # alone does not establish authority to see another registry's record.
        groups[(area, tuple(refs))].append({
            **subject,
            'nextMinor': next_minor.isoformat() if next_minor else None,
            'nextMajor': next_major.isoformat() if next_major else None,
            'minorDue': due_minor, 'majorDue': due_major,
        })
    return {
        'schemaVersion': 1, 'operation': 'annual-review-preview-only',
        'asOf': as_of.isoformat(), 'native_write': False, 'email_send': False,
        'groups': [
            {'areaKey': area, 'contactRefs': list(refs),
             'minorDue': any(row['minorDue'] for row in rows),
             'majorDue': any(row['majorDue'] for row in rows),
             'records': sorted(rows, key=lambda row: (row['registryKey'], row['siteKey'], row.get('participationId', '')))}
            for (area, refs), rows in sorted(groups.items())
        ],
        'exceptions': sorted(exceptions, key=lambda e: (e['registryKey'], e['siteKey'], e.get('participationId', ''), e['reason'])),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, type=Path, help='Private explicit review observation')
    parser.add_argument('--input-sha256', required=True, help='Independently recorded observation hash')
    parser.add_argument('--output', required=True, type=Path, help='New private output below .local')
    args = parser.parse_args(argv)
    raw = args.input.read_bytes()
    digest = sha256(raw).hexdigest()
    if not re.fullmatch(r'[0-9a-f]{64}', args.input_sha256) or not hmac.compare_digest(args.input_sha256, digest):
        raise ValueError('Input hash does not match the independent pin')
    result = prepare(_json(raw))
    result['input_sha256'] = digest
    destination = _private_output(args.output)
    fd = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0), 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print(json.dumps({'groups': len(result['groups']), 'exceptions': len(result['exceptions']),
                      'native_write': False, 'email_send': False}))
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f'Review preview refused: {exc}', file=sys.stderr)
        raise SystemExit(2)
