# Copyright (c) 2026 CareOps contributors.
# SPDX-License-Identifier: Apache-2.0
"""Read-only P5 recovered-source and gate assurance, never an activation engine.

Historical P5 packets remain on hold. This tool validates their *evidence record*
and can identify unsafe reporter claims, but cannot approve source rights, send
notifications, enable optional providers or authorise native operations.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from hashlib import sha256
from pathlib import PurePosixPath
import re


class P5Invalid(ValueError):
    """Malformed or falsely qualified P5 source/contract evidence."""


EXPECTED_P5 = {
    'P5-TOOLING': (7, 'prepared_for_existing_owner', (314,)),
    'P5-GATE-REPORTING': (2, 'prepared_for_existing_owner', (313,)),
    'P5-VERTICALS': (9, 'blocked_owner_nomination', ()),
}
HEX40 = re.compile(r'^[a-f0-9]{40}$')
HEX64 = re.compile(r'^[a-f0-9]{64}$')


def _map(value: object, label: str) -> Mapping:
    if not isinstance(value, Mapping):
        raise P5Invalid(f'{label}: mapping required')
    return value


def _clean_path(path: object) -> bool:
    if not isinstance(path, str) or not path or '\\' in path or '\x00' in path:
        return False
    if path.startswith('/') or path.startswith('./') or '\r' in path or '\n' in path:
        return False
    parts = PurePosixPath(path).parts
    return bool(parts) and all(p not in ('..', '.', '') for p in parts) and str(PurePosixPath(path)) == path


def audit_p5_record(reconciliation: object) -> dict:
    """Require all 18 original P5 exceptions to remain explicitly source-held.

    Checks schema identities, held decisions and owner routes. It DOES NOT verify
    recovered bytes or upstream copyright; use the already accepted P1 verifier
    for the original source comparison and separate owner clearance for rights.
    """
    d = _map(reconciliation, 'P1 reconciliation')
    packets = d.get('packets')
    paths = d.get('paths')
    if not isinstance(packets, list) or not isinstance(paths, list):
        raise P5Invalid('packets/paths arrays required')
    p5 = {}
    for item in packets:
        entry = _map(item, 'packet')
        id_ = entry.get('id')
        if id_ not in EXPECTED_P5:
            continue
        if id_ in p5:
            raise P5Invalid('duplicate P5 packet')
        expected_count, expected_status, expected_owners = EXPECTED_P5[id_]
        actual_paths = entry.get('source_paths')
        owners = entry.get('owner_prs')
        if (entry.get('phase') != 'P5' or entry.get('status') != expected_status
                or entry.get('source_imports_admitted') is not False
                or type(entry.get('latest_source_path_count')) is not int
                or entry['latest_source_path_count'] != expected_count
                or not isinstance(actual_paths, list) or len(actual_paths) != expected_count
                or not isinstance(owners, list) or tuple(owners) != expected_owners
                or len(set(actual_paths)) != expected_count
                or not all(_clean_path(p) for p in actual_paths)):
            raise P5Invalid(f'{id_}: ownership, hold, count or source-path mismatch')
        p5[id_] = set(actual_paths)
    if set(p5) != set(EXPECTED_P5):
        raise P5Invalid('P5 packet coverage incomplete')
    if len(set().union(*p5.values())) != sum(map(len, p5.values())):
        raise P5Invalid('a source path cannot belong to two distinct P5 packets')
    observed = {id_: set() for id_ in EXPECTED_P5}
    for raw in paths:
        path = _map(raw, 'path record')
        id_ = path.get('packet')
        if id_ not in observed:
            continue
        name = path.get('path')
        source = _map(path.get('source'), 'source identity')
        rights = path.get('rights_evidence_ids')
        if (not _clean_path(name) or name in observed[id_]
                or path.get('source_import_admitted') is not False
                or not isinstance(rights, list) or not rights
                or any(not isinstance(r, str) or not r for r in rights)
                or not isinstance(source.get('blob'), str) or not HEX40.fullmatch(source['blob'])
                or not isinstance(source.get('sha256'), str) or not HEX64.fullmatch(source['sha256'])
                or source.get('mode') not in ('100644', '100755')):
            raise P5Invalid(f'{id_}: path, identity, rights or admission flag invalid')
        observed[id_].add(name)
    if observed != p5:
        raise P5Invalid('P5 packet/source path coverage differs from reconciliation')
    return {'status': 'HELD', 'total_paths': sum(map(len, p5.values())),
            'counts': {id_: len(p5[id_]) for id_ in EXPECTED_P5},
            'source_imports_admitted': False, 'rights_qualified': False,
            'native_qualified': False, 'original_source_verified_here': False}


def verify_tooling_bytes(reconciliation: object, supplied: object) -> dict:
    """Compare selected candidate bytes with pinned P1 SHA-256 only.

    Passing a bytes comparison never verifies third-party licence parity,
    signing, availability, host installation, execution or legal admission.
    """
    audit_p5_record(reconciliation)
    supplied = _map(supplied, 'tooling content map')
    p1 = _map(reconciliation, 'P1 reconciliation')
    expected = {row['path']: row['source']['sha256']
                for row in p1['paths'] if row.get('packet') == 'P5-TOOLING'}
    if set(supplied) != set(expected):
        raise P5Invalid('all seven pinned tooling paths must be supplied exactly once')
    for path, expected_sha in expected.items():
        data = supplied[path]
        if not isinstance(data, bytes) or sha256(data).hexdigest() != expected_sha:
            raise P5Invalid(f'{path}: unverified source bytes')
    return {'status': 'HELD', 'bytes_matched': len(expected), 'rights_qualified': False,
            'host_installed': False, 'native_qualified': False}


def worked_hours_status(contract: object) -> dict:
    """Report policy status without treating a declaration as native authority."""
    d = _map(contract, 'worked-hours contract')
    c = _map(d.get('adapterContract'), 'adapterContract')
    value = c.get('ownerPolicyStatus', '')
    if not isinstance(value, str):
        raise P5Invalid('ownerPolicyStatus: string required')
    status = 'BLOCKED' if value.strip().casefold() in ('active', 'enabled', 'activated') else 'HELD'
    return {'gate': 'worked-hours', 'status': status,
            'native_qualified': False, 'policy_adopted_here': False,
            'reason': 'owner-policy or native authorisation unverified'}


def notification_status(flow: object) -> dict:
    """Inspect all nested notification actions; no approvals or sends occur."""
    d = _map(flow, 'notification flow')
    found: list[Mapping] = []
    visited: set[int] = set()

    def inspect(value: object, depth: int) -> None:
        if depth > 32:
            raise P5Invalid('notification nesting limit exceeded')
        if isinstance(value, dict):
            if id(value) in visited:
                raise P5Invalid('cyclic or reused notification structure')
            visited.add(id(value))
            step = value.get('stepId', '')
            connector = value.get('connector', '')
            operation = value.get('operationId', '')
            for field, fieldvalue in [('stepId', step), ('connector', connector), ('operationId', operation)]:
                if not isinstance(fieldvalue, str):
                    raise P5Invalid(f'{field}: text required')
            search = ' '.join([step, connector, operation]).casefold()
            if any(k in search for k in ('notify', 'email', 'office365', 'smtp', 'outlook', 'sendmessage')) or value.get('sendEnabled') is True:
                if value.get('state', 'MISSING') is not None and not isinstance(value.get('state', 'MISSING'), str):
                    raise P5Invalid('notification state must be text')
                found.append(value)
            for v in value.values():
                if isinstance(v, (dict, list)):
                    inspect(v, depth + 1)
        elif isinstance(value, list):
            for v in value:
                if isinstance(v, (dict, list)):
                    inspect(v, depth + 1)
        else:
            raise P5Invalid('notification action structure must be JSON object/list')

    inspect(d, 0)
    if not found:
        state = 'UNKNOWN'
    elif any(v.get('state') != 'disabled-until-approved' or v.get('sendEnabled') is True
             for v in found):
        state = 'BLOCKED'
    else:
        state = 'HELD'
    return {'gate': 'notification', 'status': state, 'send_actions': len(found),
            'native_qualified': False, 'email_approved': False, 'sent': False}


def optional_collector_status(admissions: object) -> dict:
    """Inspect two optional provider declarations without invoking an API.

    Design-time field classifications are not export evidence, consent, provider
    parity, authenticated source admission or a collector implementation.
    """
    data = _map(admissions, 'optional admissions')
    status = data.get('status', '')
    if not isinstance(status, str):
        raise P5Invalid('collector design status must be text')
    entries = data.get('admissions')
    if not isinstance(entries, list):
        raise P5Invalid('admission entries must be an array')
    known = {'trove', 'msgraph_directory'}
    seen: set[str] = set()
    for raw in entries:
        entry = _map(raw, 'admission entry')
        key = entry.get('sourceKey')
        if not isinstance(key, str) or key not in known or key in seen:
            raise P5Invalid('unknown or duplicate optional source')
        seen.add(key)
        requirements = _map(entry.get('admissionRequirements'), 'admission requirements')
        matrix = _map(requirements.get('fieldUtilisationMatrix'), 'field utilisation matrix')
        if matrix.get('status') != 'declared-empty-until-evidence':
            raise P5Invalid('field matrix is not qualified from declared-only evidence')
    if seen != known:
        raise P5Invalid('both optional admissions must be accounted for')
    claimed_active = any(word in status.casefold() for word in ('active', 'deployed', 'implemented', 'operational')) and 'no collector implemented' not in status.casefold()
    return {'gate': 'optional provider acquisition', 'status': 'BLOCKED' if claimed_active else 'HELD',
            'source_keys': sorted(seen), 'collector_qualified': False, 'field_matrix_qualified': False,
            'native_qualified': False, 'rights_qualified': False}
