"""Prepare an explicit fictional purpose hold using the existing assurance schema.

Offline preparation only. A recorded hold is not automatic expiry, a human
assessment, a cancellation of a real approval, or permission to publish.
"""
from datetime import datetime, timezone
import json
import re
from scripts.ppg_assurance import CONFIG, validate


def _moment(value):
    match = re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.(\d{1,7}))?(Z|[+-]\d{2}:\d{2})', value) if isinstance(value, str) else None
    if not match:
        raise ValueError('Explicit timezone-qualified timestamp required')
    offset = match.group(2)
    if offset != 'Z' and (int(offset[1:3]) > 23 or int(offset[4:6]) > 59):
        raise ValueError('Invalid timestamp offset')
    result = datetime.fromisoformat(value.replace('Z', '+00:00'))
    utc = result.astimezone(timezone.utc)
    fraction = match.group(1) or ''
    delta = utc - datetime(1970, 1, 1, tzinfo=timezone.utc)
    # Native timestamps support 100 ns; datetime alone would truncate digit seven.
    ticks = ((delta.days * 86400 + delta.seconds) * 10_000_000
             + utc.microsecond * 10 + (int(fraction[6]) if len(fraction) == 7 else 0))
    canonical = utc.strftime('%Y-%m-%dT%H:%M:%S')
    if fraction.rstrip('0'):
        canonical += '.' + fraction.rstrip('0')
    return ticks, canonical + 'Z'


def prepare(target, request, *, as_of):
    """Append a linked Rejected/Deferred assertion; never overwrite the target."""
    if not isinstance(target, dict):
        raise ValueError('Complete recorded fictional purpose target required')
    required = {'kind', 'EventUID', 'EvidenceReference', 'DecisionReference', 'reason'}
    if not isinstance(request, dict) or request.get('kind') not in ('cancellation', 'expiry'):
        raise ValueError('Explicit fictional cancellation or expiry required')
    expected = required | ({'expiresAt'} if request['kind'] == 'expiry' else set())
    if set(request) != expected or any(not isinstance(request[k], str) or not request[k].strip()
                                       for k in expected):
        raise ValueError('Complete bounded explicit disposition contract required')
    if (target.get('FictionalTest') is not True or not str(target.get('CaseUID', '')).startswith('LC-FICTIONAL-')
            or target.get('Stage') != 'Decision' or target.get('RecordState') != 'Recorded'
            or target.get('DecisionOutcome') not in ('Approved (recorded)', 'Endorsed (recorded)')
            or target.get('SupersedesEventUID') or validate(target)):
        raise ValueError('Complete recorded fictional purpose target required')
    now, recorded_at = _moment(as_of)
    original, _ = _moment(target['OccurredOn'])
    if original > now:
        raise ValueError('Future target cannot support a present disposition')
    if not request['EventUID'].startswith('LC03-PURPOSE-DISPOSITION-') or request['EventUID'] == target['EventUID']:
        raise ValueError('Distinct fictional disposition identity required')
    if request['kind'] == 'expiry':
        expiry, _ = _moment(request['expiresAt'])
        if not original <= expiry <= now:
            raise ValueError('Explicit expiry must follow the assertion and be reached as of recording')
        note = 'FICTIONAL explicitly recorded expiry at ' + request['expiresAt'] + '; ' + request['reason']
    else:
        note = 'FICTIONAL explicitly recorded cancellation; ' + request['reason']
    names = {f['name'] for f in json.loads(CONFIG.read_text())['fields']}
    result = {k: v for k, v in target.items() if k in names}
    result.update(Title='FICTIONAL purpose ' + request['kind'], EventUID=request['EventUID'],
        ParentEventUID=target['EventUID'], SupersedesEventUID=target['EventUID'],
        RecordState='Recorded', DecisionOutcome='Rejected' if request['kind'] == 'cancellation' else 'Deferred',
        ConditionsState='Open', ConditionsNotes=note, Summary='FICTIONAL ' + request['kind'] + ': ' + request['reason'],
        ActorName='FICTIONAL technical qualification operator; no real authority',
        OccurredOn=recorded_at,
        EvidenceReference=request['EvidenceReference'], DecisionReference=request['DecisionReference'],
        NextAction='FICTIONAL hold progression; retain the earlier assertion and seek explicit resolution.',
        FictionalTest=True)
    issues = validate(result, [target])
    if issues:
        raise ValueError('Disposition violates the retained assurance contract: ' + ','.join(issues))
    return result
