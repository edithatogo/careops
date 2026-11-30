"""Validate the immutable RSS recovery record before an adapter can resume.

Local envelope checks only; the existing RSS projection must separately verify
canonicalization and item validity. This module does not save or run a flow.
"""
from __future__ import annotations

import hashlib
import json
import re

from scripts.ppg_sourcing_rss_flow import URL

MAX_PAYLOAD_BYTES = 1048576
RUN_ID = re.compile(r'[A-Za-z0-9_-]{1,80}\Z', re.ASCII)
SHA256 = re.compile(r'[0-9a-f]{64}\Z', re.ASCII)
FIELDS = {'kind', 'sourceURL', 'snapshotKey', 'payloadBytes', 'originRunId', 'contentJSON'}


def make_record(content_json, origin_run_id):
    if not isinstance(content_json, str) or not isinstance(origin_run_id, str) or not RUN_ID.fullmatch(origin_run_id):
        raise ValueError('bounded literal origin and canonical payload required')
    try:
        payload = content_json.encode('utf-8')
    except UnicodeEncodeError as exc:
        raise ValueError('RSS payload must be valid UTF-8') from exc
    if not 0 < len(payload) <= MAX_PAYLOAD_BYTES:
        raise ValueError('RSS payload outside qualified size bound')
    try:
        data = json.loads(content_json)
    except (ValueError, RecursionError) as exc:
        raise ValueError('invalid RSS snapshot envelope') from exc
    if (not isinstance(data, dict) or set(data) != {'items', 'method', 'sourceURL'}
            or not isinstance(data['items'], list) or data['method'] != 'native-FeedItem-canonical-JSON-v1'
            or data['sourceURL'] != URL):
        raise ValueError('RSS snapshot scope differs')
    return {'kind': 'ppg-rss-recovery-record-v1', 'sourceURL': URL,
            'snapshotKey': hashlib.sha256(payload).hexdigest(), 'payloadBytes': len(payload),
            'originRunId': origin_run_id, 'contentJSON': content_json}


def validate_record(record, expected_key, expected_origin):
    if (not isinstance(record, dict) or set(record) != FIELDS
            or not isinstance(expected_key, str) or not SHA256.fullmatch(expected_key)
            or not isinstance(expected_origin, str) or not RUN_ID.fullmatch(expected_origin)):
        raise ValueError('exact recovery record and expected owner/key required')
    expected = make_record(record['contentJSON'], expected_origin)
    if record != expected or record['snapshotKey'] != expected_key:
        raise ValueError('RSS recovery record conflicts with expected payload or owner')
    return expected['contentJSON']
