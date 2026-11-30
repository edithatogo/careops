"""Validate a local, non-delivery AC-11 evidence-request workflow."""
from copy import deepcopy
from datetime import date, datetime, timezone

from scripts.ppg_accreditation_contract import validate_graph
from scripts.ppg_source_standards import digest


RESPONSE_STATES = {'received', 'reviewed', 'accepted', 'rejected'}
REQUEST_STATES = {'open', 'completed', 'cancelled'}


def _date(value, field):
    if not isinstance(value, str):
        raise ValueError('Invalid date '+field)
    try:
        if len(value) == 10:
            return date.fromisoformat(value)
        if len(value) > 10 and value[10] == 'T':
            parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
            if parsed.tzinfo is None:
                raise ValueError('Timestamp must include a UTC offset')
            parsed = parsed.astimezone(timezone.utc)
            return parsed.date()
    except ValueError as exc:
        raise ValueError('Invalid date '+field) from exc
    raise ValueError('Invalid date '+field)


def _instant(value):
    """Return a UTC instant for a timezone-qualified ISO timestamp."""
    if not isinstance(value, str) or len(value) <= 10 or value[10] != 'T':
        return None
    parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


def _history_sort_key(row, field):
    day = _date(row[field], field)
    instant = _instant(row[field])
    if instant is None:
        return day.toordinal(), 0, 0
    seconds = instant.hour * 3600 + instant.minute * 60 + instant.second
    return day.toordinal(), seconds, instant.microsecond


def _precedes(value, earlier):
    day, earlier_day = _date(value, 'event'), _date(earlier, 'predecessor')
    instant, earlier_instant = _instant(value), _instant(earlier)
    if instant is not None and earlier_instant is not None:
        return instant < earlier_instant
    return day < earlier_day


def request_identity(row):
    return {
        name: row[name] for name in (
            'RequestKey', 'RequestDedupeKey', 'ReviewContextKey', 'AssessmentKey',
            'ExpectationVersionKey', 'RequirementKey', 'ScopeKey', 'DueDate',
        )
    }


def fingerprint(row):
    return digest(request_identity(row))


def validate_package(package, graph, as_of):
    base = validate_graph(graph)
    today = _date(as_of, 'asOf')
    if package.get('contractVersion') != 1 or package.get('nativeWrites') is not False:
        raise ValueError('Unsupported or mutating request package')
    if package.get('fixtureOnly') is not True:
        raise ValueError('This local request fixture cannot qualify operational identities')
    delivery = package.get('delivery', {})
    if (delivery.get('enabled') is not False or delivery.get('emailEnabled') is not False
            or delivery.get('mode') != 'manual'
            or delivery.get('directAlertPaths') != []
            or delivery.get('indirectAlertPaths') != []):
        raise ValueError('Request delivery or alert path is not fail-closed')

    contexts = {r['ReviewContextKey']: r for r in graph['contexts']}
    requirements = {r['RequirementKey']: r for r in graph['requirements']}
    scopes = {r['ScopeKey']: r for r in graph['scopes']}
    assessments = {r['AssessmentKey']: r for r in graph['assessments']}
    mappings = {r['MappingKey']: r for r in graph['mappings']}
    versions = {r['EvidenceVersionKey']: r for r in graph['evidenceVersions']}
    expectations = {r['ExpectationVersionKey']: r
                    for r in package.get('expectations', [])}
    if len(expectations) != len(package.get('expectations', [])):
        raise ValueError('Duplicate expectation version key')

    requests = {}
    dedupe = set()
    overdue = 0
    for row in package.get('requests', []):
        for field in ('RequestKey', 'RequestDedupeKey', 'ReviewContextKey',
                      'AssessmentKey', 'ExpectationVersionKey', 'RequirementKey',
                      'ScopeKey', 'ResponsibleRoleRef', 'RequestedAt', 'DueDate',
                      'RequestState'):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError('Missing request field '+field)
        if row['RequestKey'] in requests:
            raise ValueError('Duplicate request key')
        if row['RequestDedupeKey'] in dedupe:
            raise ValueError('Duplicate open/reissued request identity')
        if row['RequestState'] not in REQUEST_STATES:
            raise ValueError('Unknown request state')
        if row.get('RequestFingerprint') != fingerprint(row):
            raise ValueError('Request fingerprint mismatch')
        assessment = assessments.get(row['AssessmentKey'])
        expectation = expectations.get(row['ExpectationVersionKey'])
        context = contexts.get(row['ReviewContextKey'])
        if (assessment is None or expectation is None or context is None
                or row['RequirementKey'] not in requirements
                or row['ScopeKey'] not in scopes):
            raise ValueError('Request reference missing')
        if (assessment['ReviewContextKey'] != row['ReviewContextKey']
                or assessment['RequirementKey'] != row['RequirementKey']
                or assessment['ScopeKey'] != row['ScopeKey']):
            raise ValueError('Request assessment scope mismatch')
        if (expectation['RequirementKey'] != row['RequirementKey']
                or expectation['ScopeKey'] != row['ScopeKey']):
            raise ValueError('Request expectation scope mismatch')
        if row['ScopeKey'] not in context['ScopeKeys']:
            raise ValueError('Request outside review context scope')
        requested = _date(row['RequestedAt'], 'RequestedAt')
        due = _date(row['DueDate'], 'DueDate')
        if requested > today:
            raise ValueError('Request date is in the future')
        if due < requested:
            raise ValueError('Request due date precedes request')
        if not isinstance(row.get('DelegateRoleRefs'), list):
            raise ValueError('Delegate references must be an explicit list')
        if due < today and row['RequestState'] == 'open':
            overdue += 1
        if row['RequestState'] == 'completed':
            for field in ('CompletedAt', 'CompletedByIdentityRef',
                          'CompletionDecisionRef', 'CompletionRationale'):
                if not isinstance(row.get(field), str) or not row[field].strip():
                    raise ValueError('Completed request lacks human closure detail')
            if _date(row['CompletedAt'], 'CompletedAt') > today:
                raise ValueError('Request completion date is in the future')
        requests[row['RequestKey']] = row
        dedupe.add(row['RequestDedupeKey'])

    assignments = {}
    assignment_ids = set()
    for event in package.get('assignmentEvents', []):
        for field in ('AssignmentEventKey', 'RequestKey', 'OwnerIdentityRef',
                      'EffectiveAt', 'Reason'):
            if not isinstance(event.get(field), str) or not event[field].strip():
                raise ValueError('Missing assignment event field '+field)
        if event['AssignmentEventKey'] in assignment_ids:
            raise ValueError('Duplicate assignment event key')
        assignment_ids.add(event['AssignmentEventKey'])
        if event['RequestKey'] not in requests:
            raise ValueError('Assignment request missing')
        effective_at = _date(event['EffectiveAt'], 'EffectiveAt')
        if effective_at > today:
            raise ValueError('Assignment event date is in the future')
        if _precedes(event['EffectiveAt'], requests[event['RequestKey']]['RequestedAt']):
            raise ValueError('Assignment precedes request')
        if not isinstance(event.get('DelegateRoleRefs', []), list):
            raise ValueError('Assignment delegates must be a list')
        assignments.setdefault(event['RequestKey'], []).append(event)
    for request_key, row in requests.items():
        history = assignments.get(request_key, [])
        if not history:
            raise ValueError('Request has no assignment history')
        history.sort(key=lambda event: _history_sort_key(event, 'EffectiveAt'))
        for index, event in enumerate(history):
            expected_previous = history[index - 1]['AssignmentEventKey'] if index else None
            if event.get('PreviousAssignmentEventKey') != expected_previous:
                raise ValueError('Assignment history chain mismatch')
        current = history[-1]
        if (current['OwnerIdentityRef'] != row['ResponsibleRoleRef']
                or current.get('DelegateRoleRefs', []) != row['DelegateRoleRefs']):
            raise ValueError('Request owner/delegate differs from latest assignment')

    response_events = {}
    response_ids = set()
    for event in package.get('responseEvents', []):
        for field in ('ResponseEventKey', 'RequestKey', 'EvidenceVersionKey',
                      'MappingKey', 'State', 'OccurredAt', 'ActorIdentityRef'):
            if not isinstance(event.get(field), str) or not event[field].strip():
                raise ValueError('Missing response event field '+field)
        if event['ResponseEventKey'] in response_ids:
            raise ValueError('Duplicate response event key')
        response_ids.add(event['ResponseEventKey'])
        request = requests.get(event['RequestKey'])
        version = versions.get(event['EvidenceVersionKey'])
        mapping = mappings.get(event['MappingKey'])
        if request is None or version is None or mapping is None:
            raise ValueError('Response evidence reference missing')
        if (mapping['RequirementKey'] != request['RequirementKey']
                or mapping['ReviewContextKey'] != request['ReviewContextKey']
                or mapping['ScopeKey'] != request['ScopeKey']
                or mapping['EvidenceVersionKey'] != event['EvidenceVersionKey']
                or event['MappingKey'] not in assessments[request['AssessmentKey']].get('MappingKeys', [])):
            raise ValueError('Response mapping identity/version mismatch')
        if event['State'] not in RESPONSE_STATES:
            raise ValueError('Unknown response state')
        occurred_at = _date(event['OccurredAt'], 'OccurredAt')
        if occurred_at > today:
            raise ValueError('Response event date is in the future')
        if _precedes(event['OccurredAt'], request['RequestedAt']):
            raise ValueError('Response precedes request')
        if event['State'] != 'received':
            for field in ('DecisionRef', 'Rationale'):
                if not isinstance(event.get(field), str) or not event[field].strip():
                    raise ValueError('Reviewed response lacks decision rationale')
        response_events.setdefault(event['RequestKey'], []).append(event)

    accepted = 0
    accepted_requests = set()
    for request_key, events in response_events.items():
        events.sort(key=lambda event: _history_sort_key(event, 'OccurredAt'))
        for index, event in enumerate(events):
            expected_previous = events[index - 1]['ResponseEventKey'] if index else None
            if event.get('PreviousResponseEventKey') != expected_previous:
                raise ValueError('Response history chain mismatch')
            if index == 0 and event['State'] != 'received':
                raise ValueError('Response history must begin with receipt')
            if index:
                previous = events[index - 1]
                allowed = {
                    'received': {'reviewed', 'rejected'},
                    'reviewed': {'accepted', 'rejected'},
                    'rejected': {'received'},
                    'accepted': set(),
                }
                if event['State'] not in allowed[previous['State']]:
                    raise ValueError('Invalid response state transition')
                if (event['State'] in {'reviewed', 'accepted'}
                        and (event['EvidenceVersionKey'] != previous['EvidenceVersionKey']
                             or event['MappingKey'] != previous['MappingKey'])):
                    raise ValueError('Review state changed evidence version')
        if events[-1]['State'] == 'accepted':
            accepted += 1
            accepted_requests.add(request_key)
        if requests[request_key]['RequestState'] == 'completed' and events[-1]['State'] != 'accepted':
            raise ValueError('Completed request needs accepted response evidence')
        if (requests[request_key]['RequestState'] == 'completed'
                and _precedes(requests[request_key]['CompletedAt'], events[-1]['OccurredAt'])):
            raise ValueError('Request completion precedes accepted response')

    if any(row['RequestState'] == 'completed' and key not in accepted_requests
           for key, row in requests.items()):
        raise ValueError('Completed request needs accepted response evidence')

    for row in requests.values():
        assessment = assessments[row['AssessmentKey']]
        if assessment.get('outcome') != 'unknown' or assessment.get('applicability') != 'unknown':
            raise ValueError('Evidence request cannot change assessment state')

    return {
        'contractVersion': 1,
        'baseGraphSha256': base['graphSha256'],
        'packageSha256': digest(package),
        'counts': {'requests': len(requests), 'assignmentEvents': len(assignment_ids),
                   'responseEvents': len(response_ids)},
        'acceptedResponses': accepted,
        'overdueOpenRequests': overdue,
        'assessmentOutcomeChanges': False,
        'emailEnabled': False,
        'directAlertPaths': 0,
        'indirectAlertPaths': 0,
        'nativeWrites': 0,
        'fixtureOnly': True,
    }


def work_view(package, actor_identity_ref):
    """Return only keys and work state to the named owner or delegate."""
    if not isinstance(actor_identity_ref, str) or not actor_identity_ref.strip():
        return []
    rows = []
    for row in package.get('requests', []):
        if (actor_identity_ref == row.get('ResponsibleRoleRef')
                or actor_identity_ref in row.get('DelegateRoleRefs', [])):
            rows.append({key: row[key] for key in (
                'RequestKey', 'AssessmentKey', 'ExpectationVersionKey', 'DueDate',
                'RequestState',
            )})
    return sorted(rows, key=lambda row: row['RequestKey'])


def validate_narratives(rows, graph):
    """Validate append-only narrative versions and exact evidence citations."""
    assessments = {r['AssessmentKey']: r for r in graph['assessments']}
    mappings = {r['MappingKey']: r for r in graph['mappings']}
    versions = {r['EvidenceVersionKey']: r for r in graph['evidenceVersions']}
    by_narrative = {}
    version_keys = set()
    for row in rows:
        for field in ('NarrativeKey', 'NarrativeVersionKey', 'AssessmentKey',
                      'RequirementKey', 'ScopeKey', 'ReviewContextKey', 'Body',
                      'EditedByIdentityRef', 'EditedAt'):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError('Missing narrative field '+field)
        if type(row.get('VersionNumber')) is not int or row['VersionNumber'] < 1:
            raise ValueError('Invalid narrative version number')
        _date(row['EditedAt'], 'EditedAt')
        if row['NarrativeVersionKey'] in version_keys:
            raise ValueError('Duplicate narrative version key')
        version_keys.add(row['NarrativeVersionKey'])
        assessment = assessments.get(row['AssessmentKey'])
        if (assessment is None or assessment['RequirementKey'] != row['RequirementKey']
                or assessment['ScopeKey'] != row['ScopeKey']
                or assessment['ReviewContextKey'] != row['ReviewContextKey']):
            raise ValueError('Narrative assessment identity mismatch')
        citations = row.get('Citations')
        if not isinstance(citations, list) or not citations:
            raise ValueError('Narrative needs exact evidence citations')
        for citation in citations:
            if not isinstance(citation, dict):
                raise ValueError('Narrative citation must be a structured reference')
            mapping = mappings.get(citation.get('MappingKey'))
            version = versions.get(citation.get('EvidenceVersionKey'))
            if (mapping is None or version is None
                    or citation.get('MappingKey') not in assessment.get('MappingKeys', [])
                    or mapping['RequirementKey'] != row['RequirementKey']
                    or mapping['ScopeKey'] != row['ScopeKey']
                    or mapping['ReviewContextKey'] != row['ReviewContextKey']
                    or mapping['EvidenceVersionKey'] != citation['EvidenceVersionKey']
                    or not isinstance(citation.get('Locator'), str)
                    or not citation['Locator'].strip()):
                raise ValueError('Narrative citation identity/version/locator mismatch')
        for field in ('GapRefs', 'ImprovementRefs'):
            if (not isinstance(row.get(field), list)
                    or any(not isinstance(value, str) or not value.strip()
                           for value in row[field])):
                raise ValueError('Narrative '+field+' must be explicit')
        if row.get('HumanEdited') is not True:
            raise ValueError('Narrative version must preserve human edit state')
        by_narrative.setdefault(row['NarrativeKey'], []).append(row)

    for history in by_narrative.values():
        history.sort(key=lambda row: row.get('VersionNumber', 0))
        for index, row in enumerate(history):
            if row.get('VersionNumber') != index + 1:
                raise ValueError('Narrative version sequence gap')
            expected_previous = history[index - 1]['NarrativeVersionKey'] if index else None
            if row.get('SupersedesVersionKey') != expected_previous:
                raise ValueError('Narrative version chain mismatch')
            if index:
                previous = history[index - 1]
                if any(row[field] != previous[field] for field in (
                        'AssessmentKey', 'RequirementKey', 'ScopeKey', 'ReviewContextKey')):
                    raise ValueError('Narrative version changed assessment identity')
                if _precedes(row['EditedAt'], previous['EditedAt']):
                    raise ValueError('Narrative edit chronology reversed')
    return {
        'narratives': len(by_narrative),
        'narrativeVersions': len(version_keys),
        'citations': sum(len(row['Citations']) for row in rows),
        'gapReferences': sum(len(row['GapRefs']) for row in rows),
        'improvementReferences': sum(len(row['ImprovementRefs']) for row in rows),
        'assessmentOutcomeChanges': False,
    }


def replay_narratives(existing, proposed):
    """Append new narrative versions; preserve existing versions verbatim."""
    result = deepcopy(existing)
    by_version = {row['NarrativeVersionKey']: row for row in result}
    if len(by_version) != len(result):
        raise ValueError('Existing narrative version key is duplicated')
    histories = {}
    for row in result:
        if type(row.get('VersionNumber')) is not int or row['VersionNumber'] < 1:
            raise ValueError('Invalid existing narrative version number')
        for field in ('NarrativeKey', 'NarrativeVersionKey', 'AssessmentKey',
                      'RequirementKey', 'ScopeKey', 'ReviewContextKey', 'EditedAt'):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError('Missing existing narrative identity '+field)
        _date(row['EditedAt'], 'EditedAt')
        histories.setdefault(row['NarrativeKey'], []).append(row)
    for history in histories.values():
        history.sort(key=lambda row: row['VersionNumber'])
        for index, row in enumerate(history):
            if row['VersionNumber'] != index + 1:
                raise ValueError('Existing narrative version sequence gap')
            previous = history[index - 1] if index else None
            if row.get('SupersedesVersionKey') != (previous['NarrativeVersionKey'] if previous else None):
                raise ValueError('Existing narrative version chain mismatch')
            if previous:
                if any(row[field] != previous[field] for field in (
                        'AssessmentKey', 'RequirementKey', 'ScopeKey', 'ReviewContextKey')):
                    raise ValueError('Existing narrative changed assessment identity')
                if _precedes(row['EditedAt'], previous['EditedAt']):
                    raise ValueError('Existing narrative edit chronology reversed')
    receipts = []
    for row in proposed:
        current = by_version.get(row['NarrativeVersionKey'])
        if current is not None:
            if current != row:
                raise ValueError('Conditional narrative version conflict')
            receipts.append({'NarrativeVersionKey': row['NarrativeVersionKey'],
                             'result': 'unchanged-replay'})
            continue
        latest = [item for item in result
                  if item['NarrativeKey'] == row['NarrativeKey']]
        expected_previous = max(latest, key=lambda item: item['VersionNumber'])[
            'NarrativeVersionKey'] if latest else None
        if row.get('SupersedesVersionKey') != expected_previous:
            raise ValueError('Narrative append does not extend current version')
        latest_row = max(latest, key=lambda item: item['VersionNumber']) if latest else None
        if (type(row.get('VersionNumber')) is not int
                or row['VersionNumber'] != (latest_row['VersionNumber'] + 1 if latest_row else 1)):
            raise ValueError('Narrative version sequence gap')
        if latest_row:
            if any(row.get(field) != latest_row.get(field) for field in (
                    'AssessmentKey', 'RequirementKey', 'ScopeKey', 'ReviewContextKey')):
                raise ValueError('Narrative version changed assessment identity')
            if _precedes(row['EditedAt'], latest_row['EditedAt']):
                raise ValueError('Narrative edit chronology reversed')
        created = deepcopy(row)
        result.append(created)
        by_version[row['NarrativeVersionKey']] = created
        receipts.append({'NarrativeVersionKey': row['NarrativeVersionKey'],
                         'result': 'appended-once'})
    return result, receipts


def replay_requests(existing, proposed):
    """Idempotent local replay that never overwrites human-edited request fields."""
    result = deepcopy(existing)
    by_key = {row['RequestKey']: row for row in result}
    by_dedupe = {row['RequestDedupeKey']: row for row in result}
    if len(by_key) != len(result) or len(by_dedupe) != len(result):
        raise ValueError('Existing request key or semantic identity is duplicated')
    receipts = []
    for row in proposed:
        if row.get('RequestFingerprint') != fingerprint(row):
            raise ValueError('Proposed request fingerprint mismatch')
        current = by_key.get(row['RequestKey'])
        if current is not None:
            if current.get('RequestFingerprint') != fingerprint(current):
                raise ValueError('Conditional request conflict: existing identity drift')
            if current.get('RequestFingerprint') != row['RequestFingerprint']:
                raise ValueError('Conditional request conflict')
            receipts.append({'RequestKey': row['RequestKey'], 'result': 'unchanged-replay'})
            continue
        collision = by_dedupe.get(row['RequestDedupeKey'])
        if collision is not None:
            raise ValueError('Duplicate request semantic identity')
        created = deepcopy(row)
        result.append(created)
        by_key[row['RequestKey']] = created
        by_dedupe[row['RequestDedupeKey']] = created
        receipts.append({'RequestKey': row['RequestKey'], 'result': 'created-once'})
    return result, receipts
