"""Relevance by exception, independent of source acquisition and link review.

SPDX-License-Identifier: Apache-2.0
"""
import copy
import hashlib
import json
from datetime import datetime


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                    ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def identity(scope, key):
    """Keep literal source identities: a new source version is not a new record."""
    for value in (scope, key):
        if not isinstance(value, str) or not value or value != value.strip() or any(ord(c) < 32 for c in value):
            raise ValueError('Exact nonempty scope and stable record key required')
    return json.dumps([scope, key], ensure_ascii=False, separators=(',', ':'))


def project(history):
    if not isinstance(history, list):
        raise ValueError('Complete relevance history required')
    decisions = {}
    previous = None
    for event in history:
        required = {'scope', 'record_key', 'excluded', 'reason', 'actor', 'observed_utc', 'previous', 'revision'}
        if not isinstance(event, dict) or set(event) != required:
            raise ValueError('Exact relevance event required')
        key = identity(event['scope'], event['record_key'])
        if type(event['excluded']) is not bool:
            raise ValueError('Explicit exclusion boolean required')
        for name in ('reason', 'actor'):
            if not isinstance(event[name], str) or not event[name].strip():
                raise ValueError('Reason and actor required for exclusion and undo')
        try:
            stamp = datetime.fromisoformat(event['observed_utc'].replace('Z', '+00:00'))
            if not event['observed_utc'].endswith('Z') or stamp.utcoffset().total_seconds() != 0:
                raise ValueError('UTC required')
        except (AttributeError, TypeError, ValueError) as error:
            raise ValueError('Explicit UTC event timestamp required') from error
        body = {k: v for k, v in event.items() if k != 'revision'}
        if event['previous'] != previous or event['revision'] != digest(body):
            raise ValueError('Relevance history drift or fork')
        previous = event['revision']
        decisions[key] = copy.deepcopy(event)
    return {'history_sha256': digest(history), 'head': previous,
            'decisions': [decisions[k] for k in sorted(decisions)]}


def append(history, *, scope, record_key, excluded, reason, actor, observed_utc, expected_head):
    current = project(history)
    if expected_head != current['head']:
        raise ValueError('Stale relevance head; reconcile without retry')
    event = dict(scope=scope, record_key=record_key, excluded=excluded, reason=reason,
                 actor=actor, observed_utc=observed_utc, previous=expected_head)
    event['revision'] = digest(event)
    updated = [*copy.deepcopy(history), event]
    project(updated)
    return updated


def display(records, history, *, scope, key_field, include_excluded=False):
    """Project a complete source selection; never delete retained decisions.

    Review status and relationship status are preserved literally. This function
    does not construct confirmed relationships or infer source coverage.
    """
    decisions = {identity(e['scope'], e['record_key']): e for e in project(history)['decisions']}
    seen = set()
    result = []
    for record in records:
        if not isinstance(record, dict):
            raise ValueError('Typed source record required')
        key = identity(scope, record.get(key_field))
        if key in seen:
            raise ValueError('Deduplicate source records before display')
        seen.add(key)
        decision = decisions.get(key)
        excluded = decision['excluded'] if decision else False
        if include_excluded or not excluded:
            row = copy.deepcopy(record)
            row.update(DashboardExcluded=excluded, RelevanceReason=decision['reason'] if decision else None,
                       RelevanceRevision=decision['revision'] if decision else None)
            result.append(row)
    return result
