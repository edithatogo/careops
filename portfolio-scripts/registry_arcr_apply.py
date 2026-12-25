# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Conditional ARCR update and recovery logic for a qualified adapter.

The request adapter takes a separately qualified site-bound transport.
It does not authenticate or open a connection. Native qualification remains separate.
"""
from __future__ import annotations

import hmac
import json
import os
import re
from collections import defaultdict
from copy import deepcopy
from datetime import UTC, datetime
from hashlib import sha256

import registry_arcr_preview as preview
import registry_arcr_stage as stage

ALLOWED_FIELDS = frozenset(preview.SOURCE_FIELDS.values()) | {'ARCRFullRecord', 'ARCRChecked'}


class Conflict(Exception):
    """A version or preimage differs; no write is assumed for this request."""


class Uncertain(Exception):
    """A write may have occurred and must be reconciled before retry."""


class FileJournal:
    """Exclusive private JSONL journal, fsynced before and after each write."""

    def __init__(self, path, ready_sha256):
        if not isinstance(ready_sha256, str) or not re.fullmatch(r'[0-9a-f]{64}', ready_sha256):
            raise ValueError('The exact staging manifest hash is required')
        destination = preview._private_output(path)
        fd = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0), 0o600)
        self._file = os.fdopen(fd, 'w', encoding='utf-8')
        self.ready_sha256 = ready_sha256
        try:
            self.append({'event': 'started', 'ready_sha256': ready_sha256})
        except Exception:
            self._file.close()
            raise

    def append(self, event):
        record = {**event, 'atUtc': datetime.now(UTC).isoformat().replace('+00:00', 'Z')}
        self._file.write(json.dumps(record, ensure_ascii=False, separators=(',', ':')) + '\n')
        self._file.flush()
        os.fsync(self._file.fileno())

    def close(self):
        self._file.close()


def load_verified(bundle_dir, ready_sha256, *, clock=None):
    """Load only target and proposal bytes bound to a freshly verified bundle."""
    options = {} if clock is None else {'clock': clock}
    stage.verify_bundle(bundle_dir, ready_sha256, **options)
    directory = preview._private_output(bundle_dir)
    ready = stage._read_regular(directory / 'ready.json', 65536)
    if not hmac.compare_digest(sha256(ready).hexdigest(), ready_sha256):
        raise ValueError('Staging manifest changed after verification')
    manifest = preview._json(ready)
    values = []
    for name in ('target.json', 'proposal.json'):
        data = stage._read_regular(directory / name, stage.MAX_TARGET_BYTES)
        if not hmac.compare_digest(sha256(data).hexdigest(), manifest['files'][name]):
            raise ValueError('Staged content changed after verification')
        values.append(preview._json(data))
    validate(values[0], values[1])
    return tuple(values)


def _etag(row):
    versions = [row[key] for key in ('odata.etag', '@odata.etag') if key in row]
    if isinstance(row.get('__metadata'), dict) and 'etag' in row['__metadata']:
        versions.append(row['__metadata']['etag'])
    if versions and all(value == versions[0] for value in versions):
        return versions[0]
    return None


def _safe_etag(value):
    return isinstance(value, str) and bool(preview.ETAG.fullmatch(value)) and value.isprintable()


def _unchanged_local_fields(before, after, changed):
    managed = {'__metadata', 'odata.etag', '@odata.etag', 'Modified', 'EditorId',
               'EditorStringId', 'OData__UIVersionString', 'odata.editLink'}
    return all(k in after and after[k] == v for k, v in before.items()
               if k not in managed and k not in changed)


class SharePointItems:
    """Bind one List to an injected, site-pinned request function.

    The caller owns authentication, the origin and actual transport policy.
    The request returns (status, decoded JSON) without retries or redirects.
    Only execute_verified supplies approved changes. No native CLI is exposed.
    """

    def __init__(self, list_id, send_once):
        from registry_arcr_normalize import GUID
        if not isinstance(list_id, str) or not GUID.fullmatch(list_id) or not callable(send_once):
            raise ValueError('An exact List and guarded request function are required')
        self._items = f"/_api/web/lists(guid'{list_id}')/items"
        self._request = send_once
        self._attempted = set()

    def _item(self, item_id):
        if type(item_id) is not int or item_id <= 0:
            raise ValueError('Invalid item ID')
        return f'{self._items}({item_id})'

    def _read(self, path):
        status, payload = self._request(
            'GET', path, headers={'Accept': 'application/json;odata=verbose'},
            body=None, redirects=False, retries=0)
        if status != 200 or not isinstance(payload, dict) or not isinstance(payload.get('d'), dict):
            raise ValueError('Expected a complete verbose SharePoint response')
        return payload['d']

    def list_registry(self, registry_id):
        from urllib.parse import urlencode
        if not isinstance(registry_id, str) or not preview.REGISTRY_ID.fullmatch(registry_id):
            raise ValueError('Invalid registry identifier')
        query = urlencode({'$filter': f"RegistrySourceID eq '{registry_id}'"})
        data = self._read(f'{self._items}?{query}')
        if any(key in data for key in ('__next', 'odata.nextLink', '@odata.nextLink', 'value')):
            raise ValueError('Incomplete or ambiguous registry collection')
        return {'value': data.get('results')}

    def get_item(self, item_id):
        row = self._read(self._item(item_id))
        if type(row.get('Id')) is not int or row['Id'] != item_id:
            raise ValueError('SharePoint returned a different item')
        return row

    def merge(self, item_id, if_match, fields):
        path = self._item(item_id)
        if (not _safe_etag(if_match) or not isinstance(fields, dict) or not fields
                or not fields.keys() <= ALLOWED_FIELDS):
            raise ValueError('Unsafe update scope or version')
        identity = (item_id, if_match)
        if identity in self._attempted:
            raise Conflict('Attempted item version requires reconciliation')
        self._attempted.add(identity)
        status, _ = self._request(
            'POST', path, headers={'X-HTTP-Method': 'MERGE', 'If-Match': if_match,
                                   'Content-Type': 'application/json;odata=nometadata'},
            body=deepcopy(fields), redirects=False, retries=0)
        if status == 412:
            raise Conflict('Item version changed')
        if status != 204:
            raise Uncertain('Unexpected MERGE response. Reconcile before further writes.')


def validate(target, plan):
    """Refuse a malformed, widened or baseline-inconsistent proposal."""
    rows = {row['Id']: row for row in preview._target_rows(target)}
    if (not isinstance(plan, dict) or plan.get('operation') != 'arcr-proposal-only'
            or plan.get('native_write') is not False or not isinstance(plan.get('proposed_updates'), list)
            or not isinstance(plan.get('held_registries'), list)):
        raise ValueError('An offline ARCR proposal is required')
    preview._time(plan.get('source_observed_at'))
    seen = set()
    reverse = {field: column for column, field in preview.SOURCE_FIELDS.items()}
    for update in plan['proposed_updates']:
        if not isinstance(update, dict):
            raise TypeError('Invalid proposed update')
        item_id = update.get('item_id')
        row = rows.get(item_id)
        fields, before = update.get('fields'), update.get('preimage')
        if (type(item_id) is not int or item_id in seen or row is None
                or update.get('registry_id') != row['RegistrySourceID'].lower()
                or not _safe_etag(update.get('if_match')) or update['if_match'] != _etag(row)
                or not isinstance(fields, dict) or not {'ARCRFullRecord', 'ARCRChecked'} <= fields.keys()
                or not fields.keys() <= ALLOWED_FIELDS or not isinstance(before, dict)
                or before.keys() != fields.keys()):
            raise ValueError('Proposal identity, version or field boundary is invalid')
        if any(before[name] != row.get(name) for name in before):
            raise ValueError('Proposal preimage differs from the target snapshot')
        if fields['ARCRChecked'] != plan['source_observed_at']:
            raise ValueError('Proposal observation timestamp differs')
        cells = preview._cells(preview._json(fields['ARCRFullRecord']), update['registry_id'])
        for name in fields.keys() - {'ARCRFullRecord', 'ARCRChecked'}:
            if fields[name] != (cells[reverse[name]]['text'] or None):
                raise ValueError('A projected field differs from the captured source')
        seen.add(item_id)
    held_ids = set()
    for held in plan['held_registries']:
        if (not isinstance(held, dict) or not isinstance(held.get('registry_id'), str)
                or not preview.REGISTRY_ID.fullmatch(held['registry_id'])
                or held['registry_id'] in held_ids or not isinstance(held.get('reasons'), list)
                or not held['reasons'] or any(not isinstance(reason, str) or not reason for reason in held['reasons'])):
            raise ValueError('Invalid held registry')
        held_ids.add(held['registry_id'])
    if held_ids.intersection(update['registry_id'] for update in plan['proposed_updates']):
        raise ValueError('A held registry cannot also have proposed writes')
    return rows


def _same_snapshot(expected, actual):
    """A complete group and all captured item versions must still match."""
    try:
        current = preview._target_rows(actual)
    except (TypeError, ValueError):
        return False
    by_id = {row['Id']: row for row in current}
    if set(by_id) != {row['Id'] for row in expected}:
        return False
    for before in expected:
        after = by_id[before['Id']]
        if not _safe_etag(_etag(before)) or _etag(after) != _etag(before):
            return False
        if any(after.get(key) != value for key, value in before.items()
               if key not in {'__metadata', 'odata.etag', '@odata.etag'}):
            return False
    return True


def execute_verified(bundle_dir, ready_sha256, client, journal, *, clock=None):
    """Apply a pinned staging bundle through a separately qualified adapter."""
    if isinstance(journal, FileJournal) and journal.ready_sha256 != ready_sha256:
        raise ValueError('Journal and staging manifest hashes differ')
    target, plan = load_verified(bundle_dir, ready_sha256, clock=clock)
    return _execute(target, plan, client, journal)


def _execute(target, plan, client, journal):
    """Apply a validated plan through a separately qualified one-send adapter."""
    rows = validate(target, plan)
    groups = defaultdict(list)
    for update in plan['proposed_updates']:
        groups[update['registry_id']].append(update)
    applied, held = 0, len(plan['held_registries'])
    for item in plan['held_registries']:
        journal.append({'event': 'hold', 'registry_id': item['registry_id'], 'reason': 'source_held'})
    for registry_id, updates in sorted(groups.items()):
        expected = [row for row in rows.values() if row['RegistrySourceID'].lower() == registry_id]
        try:
            current = client.list_registry(registry_id)
        except Exception as exc:
            journal.append({'event': 'preflight_error', 'registry_id': registry_id, 'error': type(exc).__name__})
            if not isinstance(exc, (ValueError, OSError, Conflict, Uncertain)):
                raise
            return {'status': 'stopped', 'applied': applied, 'held': held}
        if not _same_snapshot(expected, current):
            journal.append({'event': 'hold', 'registry_id': registry_id, 'reason': 'registry_preflight_changed'})
            held += 1
            continue
        for update in sorted(updates, key=lambda item: item['item_id']):
            item_id, match, fields = update['item_id'], update['if_match'], deepcopy(update['fields'])
            journal.append({'event': 'intent', 'registry_id': registry_id, 'item_id': item_id,
                            'if_match': match, 'fields': sorted(fields)})
            try:
                client.merge(item_id, match, fields)
            except Conflict:
                journal.append({'event': 'conflict', 'registry_id': registry_id, 'item_id': item_id})
                return {'status': 'partial' if applied else 'conflict', 'applied': applied, 'held': held}
            except Exception as exc:
                journal.append({'event': 'uncertain', 'registry_id': registry_id, 'item_id': item_id,
                                'error': type(exc).__name__})
                if not isinstance(exc, (ValueError, OSError, Conflict, Uncertain)):
                    raise Uncertain('Unexpected adapter failure. Reconcile the recorded intent.') from exc
                return {'status': 'uncertain', 'applied': applied, 'held': held}
            try:
                result = client.get_item(item_id)
                post_etag = _etag(result)
                if (not _safe_etag(post_etag) or post_etag == match
                        or not _unchanged_local_fields(rows[item_id], result, fields)
                        or any(name not in result or result[name] != value for name, value in fields.items())):
                    raise Uncertain('Post-write readback differs')
            except Exception as exc:
                journal.append({'event': 'uncertain', 'registry_id': registry_id, 'item_id': item_id,
                                'error': type(exc).__name__})
                if not isinstance(exc, (ValueError, OSError, Conflict, Uncertain)):
                    raise Uncertain('Unexpected adapter failure. Reconcile the recorded intent.') from exc
                return {'status': 'uncertain', 'applied': applied, 'held': held}
            journal.append({'event': 'verified', 'registry_id': registry_id, 'item_id': item_id,
                            'post_etag': post_etag})
            applied += 1
    result = {'status': 'holds' if held else 'complete', 'applied': applied, 'held': held}
    journal.append({'event': 'finished', **result})
    return result


def _rollback_one(plan, verified, client, journal):
    """Restore only touched source fields, conditional on the post-write ETag."""
    if not isinstance(verified, dict) or verified.get('event') != 'verified' or not _safe_etag(verified.get('post_etag')):
        raise ValueError('A verified post-write version is required')
    matches = [item for item in plan.get('proposed_updates', [])
               if item.get('item_id') == verified.get('item_id') and item.get('registry_id') == verified.get('registry_id')]
    if len(matches) != 1:
        raise ValueError('Verified write does not identify exactly one proposal')
    update = matches[0]
    fields, before = update.get('fields'), update.get('preimage')
    if (not isinstance(fields, dict) or not fields.keys() <= ALLOWED_FIELDS
            or not isinstance(before, dict) or before.keys() != fields.keys()):
        raise ValueError('Recovery field boundary is invalid')
    current = client.get_item(update['item_id'])
    if (type(current.get('Id')) is not int or current['Id'] != update['item_id']
            or current.get('RegistrySourceID', '').lower() != update['registry_id']
            or _etag(current) != verified['post_etag']
            or any(k not in current or current[k] != v for k, v in fields.items())):
        raise Conflict('The item changed after the verified write')
    journal.append({'event': 'rollback_intent', 'registry_id': update['registry_id'],
                    'item_id': update['item_id'], 'if_match': verified['post_etag'], 'fields': sorted(before)})
    try:
        client.merge(update['item_id'], verified['post_etag'], deepcopy(before))
        restored = client.get_item(update['item_id'])
        if (not _safe_etag(_etag(restored)) or _etag(restored) == verified['post_etag']
                or not _unchanged_local_fields(current, restored, before)
                or any(k not in restored or restored[k] != v for k, v in before.items())):
            raise Uncertain('Recovery readback differs')
    except Conflict:
        journal.append({'event': 'rollback_conflict', 'registry_id': update['registry_id'], 'item_id': update['item_id']})
        raise
    except Exception as exc:
        journal.append({'event': 'rollback_uncertain', 'registry_id': update['registry_id'],
                        'item_id': update['item_id'], 'error': type(exc).__name__})
        raise Uncertain('Recovery outcome requires reconciliation') from exc
    journal.append({'event': 'rollback_verified', 'registry_id': update['registry_id'],
                    'item_id': update['item_id'], 'post_etag': _etag(restored)})
