# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Validate registry review events and derive due-work input without sending.

This local domain logic does not connect to SharePoint or persist records. Native
forms, flow actions and their access controls require separate qualification.
"""
from __future__ import annotations

from copy import deepcopy
from hashlib import sha256
import json
from urllib.parse import urlsplit

from registry_review_preview import _date, _key, prepare

RESPONSE_STATES = frozenset({'pending', 'no_change', 'changed', 'unknown', 'no_response'})
REPORT_STATES = frozenset({'unknown', 'available', 'none_available'})
PURPOSE = 'Keep the clinical registry register accurate and support local oversight.'
MINOR_QUESTIONS = (
    'Confirm participation and the local site relationships.',
    'Provide a link to the latest available registry report, or say if it is unavailable or unknown.',
    'Identify changes, corrections and additional people to consider for future reviews.',
    'Respond no change, changed or unknown; no response is not a completed review.',
)
MAJOR_QUESTIONS = (
    'Review the registry scope, benefits, agreements and governance.',
    'Review data quality, reporting and information security.',
)
SYSTEM_QUESTION = 'Separately confirm who uses, maintains and is responsible for the register system.'


def _link(value, name):
    if value is None:
        return None
    if (not isinstance(value, str) or not value.strip() or value != value.strip() or len(value) > 2048
            or any(ord(char) < 32 for char in value)):
        raise ValueError(f'{name} must be a bounded, trimmed link')
    parsed = urlsplit(value)
    if parsed.scheme not in {'https', 'http'} or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError(f'{name} must be an absolute HTTP(S) link without credentials')
    return value


def validate_event(event, as_of):
    """Check one explicit response; blank dates and unknown reports stay blank."""
    if not isinstance(event, dict):
        raise ValueError('Review event must be an object')
    today = _date(as_of, 'asOf')
    for field in ('eventKey', 'participationId', 'registryKey', 'siteKey'):
        _key(event.get(field), field)
    _key(event.get('requestKey'), 'requestKey', optional=True)
    kind, state, report = event.get('reviewType'), event.get('responseState'), event.get('reportState')
    if kind not in {'minor', 'major'} or state not in RESPONSE_STATES or report not in REPORT_STATES:
        raise ValueError('Unknown review, response or report state')
    due = _date(event.get('responseDue'), 'responseDue', optional=True)
    responded = _date(event.get('responseDate'), 'responseDate', optional=True)
    completed = _date(event.get('completionDate'), 'completionDate', optional=True)
    if any(value is not None and value > today for value in (responded, completed)):
        raise ValueError('An actual response or completion date cannot be in the future')
    reviewer = _key(event.get('reviewerRef'), 'reviewerRef', optional=True)
    source = _key(event.get('responseSource'), 'responseSource', optional=True)
    if state in {'pending', 'no_response'}:
        if responded is not None or completed is not None:
            raise ValueError('An outstanding response is not a completed review')
        if state == 'no_response' and (due is None or due >= today):
            raise ValueError('No response can be recorded only after the response deadline')
    elif responded is None or reviewer is None or source is None:
        raise ValueError('A response needs its actual date, reviewer and source')
    report_link = _link(event.get('reportLink'), 'reportLink')
    _link(event.get('evidenceLink'), 'evidenceLink')
    _link(event.get('registryItemLink'), 'registryItemLink')
    if (report == 'available') != (report_link is not None):
        raise ValueError('A report link requires an explicitly available report')
    return deepcopy(event)


def append_event(history, event, as_of):
    """Append once, allow an identical replay, and refuse changed duplicate IDs."""
    if not isinstance(history, list):
        raise ValueError('Review history must be a list')
    checked = validate_event(event, as_of)
    seen = set()
    replay = False
    for prior in history:
        validate_event(prior, as_of)
        if prior['eventKey'] in seen:
            raise ValueError('Duplicate review event ID in history')
        seen.add(prior['eventKey'])
        if prior.get('eventKey') == checked['eventKey']:
            if prior != checked:
                raise ValueError('Review event identity already has different content')
            replay = True
    if replay:
        return deepcopy(history), False
    return [*deepcopy(history), checked], True


def due_work(subjects, history, as_of):
    """Derive minor and major dates separately from explicit completion events."""
    if not isinstance(subjects, list) or not subjects or not isinstance(history, list):
        raise ValueError('Explicit subjects and review history are required')
    by_id = {}
    for subject in subjects:
        if not isinstance(subject, dict):
            raise ValueError('Review subject must be an object')
        ident = _key(subject.get('participationId'), 'participationId')
        _key(subject.get('registryKey'), 'registryKey')
        _key(subject.get('siteKey'), 'siteKey')
        if ident in by_id:
            raise ValueError('Duplicate participation ID')
        by_id[ident] = {'subject': subject, 'minor': None, 'major': None}
    seen = set()
    for raw in history:
        event = validate_event(raw, as_of)
        if event['eventKey'] in seen:
            raise ValueError('Duplicate review event ID in history')
        seen.add(event['eventKey'])
        selected = by_id.get(event['participationId'])
        if selected is None:
            raise ValueError('Review event references an unknown participation')
        subject = selected['subject']
        if (event['registryKey'], event['siteKey']) != (subject['registryKey'], subject['siteKey']):
            raise ValueError('Review event does not match its registry and site')
        completed = event.get('completionDate')
        kind = event['reviewType']
        if completed is not None and (selected[kind] is None or completed > selected[kind]):
            selected[kind] = completed
    records = []
    for item in by_id.values():
        subject = item['subject']
        records.append({'participationId': subject['participationId'], 'registryKey': subject['registryKey'],
                        'siteKey': subject['siteKey'], 'areaKey': subject.get('areaKey'),
                        'contactRefs': subject.get('contactRefs'), 'lastMinorCompleted': item['minor'],
                        'lastMajorCompleted': item['major']})
    return prepare({'schemaVersion': 1, 'asOf': as_of, 'records': records})


def plan_requests(subjects, history, existing, as_of):
    """Plan manual grouped requests; identical replay is a no-op, drift is held."""
    if not isinstance(existing, list):
        raise ValueError('An explicit request observation is required')
    due = due_work(subjects, history, as_of)
    subjects_by_id = {s['participationId']: s for s in subjects}
    prior = {}
    for request in existing:
        if not isinstance(request, dict):
            raise ValueError('Each existing request must be an object')
        key = _key(request.get('requestKey'), 'requestKey')
        if key in prior:
            raise ValueError('Duplicate existing request key')
        prior[key] = request
    proposals, replayed, held = [], [], []
    for group in due['groups']:
        identity = {'year': as_of[:4], 'areaKey': group['areaKey'], 'contactRefs': group['contactRefs']}
        encoded = json.dumps(identity, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')
        key = 'registry-review-' + sha256(encoded).hexdigest()
        subject_refs = []
        for row in group['records']:
            item = subjects_by_id[row['participationId']]
            link = _link(item.get('registryItemLink'), 'registryItemLink')
            subject_refs.append({**row, 'registryItemLink': link})
        request = {'requestKey': key, 'asOf': as_of, 'areaKey': group['areaKey'],
                   'contactRefs': group['contactRefs'], 'subjects': subject_refs,
                   'purpose': PURPOSE, 'minorQuestions': list(MINOR_QUESTIONS),
                   'majorQuestions': list(MAJOR_QUESTIONS) if group['majorDue'] else [],
                   'majorScope': 'Apply major questions only to subjects flagged majorDue.',
                   'systemQuestion': SYSTEM_QUESTION,
                   'roles': 'Contact nominations do not grant access or assign formal ownership.',
                   'requestState': 'draft', 'delivery': 'manual', 'email_send': False}
        if key not in prior:
            proposals.append(request)
        elif prior[key] == request:
            replayed.append(key)
        else:
            held.append({'requestKey': key, 'reason': 'existing_request_differs'})
    return {'schemaVersion': 1, 'asOf': as_of, 'requests': proposals, 'replayed': replayed,
            'holds': held, 'exceptions': due['exceptions'], 'native_write': False, 'email_send': False}
