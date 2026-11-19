"""Validate a local, fictional practice-to-improvement evidence chain."""
from datetime import date, datetime, timezone

from scripts.ppg_accreditation_contract import validate_graph
from scripts.ppg_source_standards import digest


def _explicit_limitations(row):
    limitations = row.get('Limitations')
    if (not isinstance(limitations, list) or not limitations
            or any(not isinstance(value, str) or not value.strip()
                   for value in limitations)):
        raise ValueError('Limitations must be explicit nonblank text')


def _day(value, field):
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


def _precedes(value, earlier):
    day, earlier_day = _day(value, 'event'), _day(earlier, 'predecessor')
    if len(value) > 10 and len(earlier) > 10:
        return (datetime.fromisoformat(value.replace('Z', '+00:00'))
                < datetime.fromisoformat(earlier.replace('Z', '+00:00')))
    return day < earlier_day


def validate_case(package, graph, as_of):
    base = validate_graph(graph)
    today = _day(as_of, 'asOf')
    if (not isinstance(package, dict) or type(package.get('contractVersion')) is not int
            or package.get('contractVersion') != 1 or package.get('fixtureOnly') is not True):
        raise ValueError('Improvement case must remain a local fictional fixture')
    if package.get('nativeWrites') is not False:
        raise ValueError('Improvement case cannot mutate native records')
    for name in ('observations', 'findings', 'actionReferences', 'measurements',
                 'effectivenessJudgements'):
        rows = package.get(name)
        if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
            raise ValueError(name+' must be a list of objects')

    contexts = {r['ReviewContextKey']: r for r in graph['contexts']}
    assessments = {r['AssessmentKey']: r for r in graph['assessments']}
    requirements = {r['RequirementKey']: r for r in graph['requirements']}
    mappings = {r['MappingKey']: r for r in graph['mappings']}
    evidence = {r['EvidenceVersionKey']: r for r in graph['evidenceVersions']}

    observations = {}
    for row in package.get('observations', []):
        for field in ('ObservationKey', 'EvidenceVersionKey', 'Method', 'ObservedAt',
                      'AccessClass'):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError('Missing observation field '+field)
        if row['ObservationKey'] in observations or row['EvidenceVersionKey'] not in evidence:
            raise ValueError('Duplicate observation or unresolved evidence version')
        if type(row.get('SampleSize')) is not int or row['SampleSize'] < 1:
            raise ValueError('Observation needs an explicit positive sample size')
        _explicit_limitations(row)
        observed_at = _day(row['ObservedAt'], 'ObservedAt')
        if observed_at > today:
            raise ValueError('Observation date is in the future')
        if row['AccessClass'] not in {'fictional', 'internal', 'restricted'}:
            raise ValueError('Unknown observation access class')
        observations[row['ObservationKey']] = row

    findings = {}
    for row in package.get('findings', []):
        for field in ('FindingKey', 'AssessmentKey', 'RequirementKey', 'ScopeKey',
                      'ReviewContextKey', 'ObservationKey', 'FindingText', 'State'):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError('Missing finding field '+field)
        if row['FindingKey'] in findings:
            raise ValueError('Duplicate finding key')
        assessment = assessments.get(row['AssessmentKey'])
        observation = observations.get(row['ObservationKey'])
        if (assessment is None or observation is None
                or row['RequirementKey'] not in requirements
                or row['ReviewContextKey'] not in contexts
                or assessment['RequirementKey'] != row['RequirementKey']
                or assessment['ScopeKey'] != row['ScopeKey']
                or assessment['ReviewContextKey'] != row['ReviewContextKey']):
            raise ValueError('Finding assessment or source identity mismatch')
        if assessment.get('outcome') != 'unknown' or assessment.get('applicability') != 'unknown':
            raise ValueError('Improvement evidence cannot change assessment state')
        if not any(mappings[key]['EvidenceVersionKey'] == observation['EvidenceVersionKey']
                   for key in assessment.get('MappingKeys', [])):
            raise ValueError('Observation evidence is not mapped to the finding assessment')
        if not isinstance(row.get('EvidenceLocators'), list) or not row['EvidenceLocators']:
            raise ValueError('Finding needs exact source locators')
        for locator in row['EvidenceLocators']:
            if (not isinstance(locator, dict)
                    or locator.get('EvidenceVersionKey') != observation['EvidenceVersionKey']
                    or not isinstance(locator.get('Locator'), str)
                    or not locator['Locator'].strip()):
                raise ValueError('Finding locator does not resolve exact observation evidence')
        findings[row['FindingKey']] = row

    actions = {}
    for row in package.get('actionReferences', []):
        for field in ('ActionReferenceKey', 'FindingKey', 'SourceSystem', 'RecordType',
                      'RecordKey', 'RecordVersion', 'OwnerRoleRef', 'DueDate', 'State'):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError('Missing action reference field '+field)
        if row['ActionReferenceKey'] in actions or row['FindingKey'] not in findings:
            raise ValueError('Duplicate action reference or unresolved finding')
        if row['State'] not in {'open', 'in-progress', 'completed', 'cancelled'}:
            raise ValueError('Unknown referenced action state')
        due = _day(row['DueDate'], 'DueDate')
        if due < today and row['State'] != 'completed' and row.get('Overdue') is not True:
            raise ValueError('Overdue action must remain explicit')
        if row.get('CompletedAt') is not None:
            completed_at = _day(row['CompletedAt'], 'CompletedAt')
            if completed_at > today:
                raise ValueError('Action completion date is in the future')
            if row.get('CompletionEvidenceVersionKey') not in evidence:
                raise ValueError('Completed action needs exact completion evidence version')
            if row['State'] != 'completed':
                raise ValueError('Only a completed action can have completion evidence')
        elif row.get('CompletionEvidenceVersionKey') is not None:
            raise ValueError('Open action cannot claim completion evidence')
        elif row['State'] == 'completed':
            raise ValueError('Completed action needs completion date and evidence')
        actions[row['ActionReferenceKey']] = row

    measurements = {}
    paired = {}
    phases_seen = set()
    for row in package.get('measurements', []):
        for field in ('MeasurementKey', 'FindingKey', 'ActionReferenceKey',
                      'IndicatorVersionKey', 'EvidenceVersionKey', 'Phase',
                      'PeriodStart', 'PeriodEnd'):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError('Missing measurement field '+field)
        if row['MeasurementKey'] in measurements:
            raise ValueError('Duplicate measurement key')
        action = actions.get(row['ActionReferenceKey'])
        if row['FindingKey'] not in findings or action is None:
            raise ValueError('Measurement trace reference missing')
        if action['FindingKey'] != row['FindingKey']:
            raise ValueError('Measurement finding/action reference mismatch')
        if row['EvidenceVersionKey'] not in evidence:
            raise ValueError('Measurement source evidence version missing')
        if row['Phase'] not in {'baseline', 'follow-up'}:
            raise ValueError('Unknown measurement phase')
        phase_identity = (row['FindingKey'], row['ActionReferenceKey'],
                          row['IndicatorVersionKey'], row['Phase'])
        if phase_identity in phases_seen:
            raise ValueError('Duplicate baseline/follow-up phase')
        phases_seen.add(phase_identity)
        start, end = _day(row['PeriodStart'], 'PeriodStart'), _day(row['PeriodEnd'], 'PeriodEnd')
        if end < start or end > today:
            raise ValueError('Invalid measurement period')
        numerator, denominator = row.get('Numerator'), row.get('Denominator')
        if (type(numerator) is not int or type(denominator) is not int
                or denominator < 1 or numerator < 0 or numerator > denominator):
            raise ValueError('Measurement needs an explicit valid numerator and denominator')
        _explicit_limitations(row)
        measurements[row['MeasurementKey']] = row
        paired.setdefault((row['FindingKey'], row['ActionReferenceKey'],
                           row['IndicatorVersionKey']), {})[row['Phase']] = row

    if any(set(phases) != {'baseline', 'follow-up'} for phases in paired.values()):
        raise ValueError('Every improvement measurement series needs baseline and follow-up')
    for phases in paired.values():
        if _day(phases['follow-up']['PeriodStart'], 'PeriodStart') <= _day(
                phases['baseline']['PeriodEnd'], 'PeriodEnd'):
            raise ValueError('Follow-up must start after the baseline period')

    judgements = package.get('effectivenessJudgements', [])
    if len(judgements) != 1:
        raise ValueError('One explicit effectiveness disposition required')
    judgement = judgements[0]
    for field in ('JudgementKey', 'FindingKey', 'ActionReferenceKey',
                  'BaselineMeasurementKey', 'FollowUpMeasurementKey', 'Outcome',
                  'Rationale'):
        if not isinstance(judgement.get(field), str) or not judgement[field].strip():
            raise ValueError('Missing effectiveness judgement field '+field)
    baseline = measurements.get(judgement['BaselineMeasurementKey'])
    followup = measurements.get(judgement['FollowUpMeasurementKey'])
    if (baseline is None or followup is None or baseline['Phase'] != 'baseline'
            or followup['Phase'] != 'follow-up'
            or baseline['FindingKey'] != judgement['FindingKey']
            or followup['FindingKey'] != judgement['FindingKey']
            or baseline['ActionReferenceKey'] != judgement['ActionReferenceKey']
            or followup['ActionReferenceKey'] != judgement['ActionReferenceKey']
            or baseline['IndicatorVersionKey'] != followup['IndicatorVersionKey']):
        raise ValueError('Effectiveness judgement baseline/follow-up mismatch')
    if judgement['FindingKey'] not in findings or judgement['ActionReferenceKey'] not in actions:
        raise ValueError('Effectiveness judgement target missing')
    if judgement['Outcome'] not in {'effective', 'not-effective', 'inconclusive', 'unknown'}:
        raise ValueError('Unknown human effectiveness outcome')
    judgement_state = judgement.get('JudgementState', 'recorded')
    if (not isinstance(judgement_state, str)
            or judgement_state not in {'recorded', 'not-performed'}):
        raise ValueError('Unknown effectiveness judgement state')
    if judgement_state == 'not-performed':
        if (judgement['Outcome'] != 'unknown'
                or 'ActorIdentityRef' not in judgement or 'JudgedAt' not in judgement
                or judgement['ActorIdentityRef'] is not None
                or judgement['JudgedAt'] is not None):
            raise ValueError('Unperformed effectiveness judgement requires unknown and explicit null actor/date')
    else:
        for field in ('ActorIdentityRef', 'JudgedAt'):
            if not isinstance(judgement.get(field), str) or not judgement[field].strip():
                raise ValueError('Missing effectiveness judgement field '+field)
        judged_at = _day(judgement['JudgedAt'], 'JudgedAt')
        if judged_at > today:
            raise ValueError('Effectiveness judgement date is in the future')
        if _precedes(judgement['JudgedAt'], followup['PeriodEnd']):
            raise ValueError('Effectiveness judgement precedes follow-up completion')

    reuse = package.get('scopeReuse', [])
    if not isinstance(reuse, list):
        raise ValueError('Scope reuse must be a list')
    for row in reuse:
        if not isinstance(row, dict):
            raise ValueError('Scope reuse record must be an object')
        source, target = mappings.get(row.get('SourceMappingKey')), mappings.get(row.get('TargetMappingKey'))
        for field in ('SourceScopeKey', 'TargetScopeKey', 'RequirementKey',
                      'EvidenceVersionKey', 'Decision', 'Rationale'):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError('Missing scope reuse field '+field)
        if (row.get('AutoInherited') is not False or source is None or target is None
                or row.get('SourceScopeKey') == row.get('TargetScopeKey')
                or source['ScopeKey'] != row.get('SourceScopeKey')
                or target['ScopeKey'] != row.get('TargetScopeKey')
                or source['RequirementKey'] != row['RequirementKey']
                or target['RequirementKey'] != row['RequirementKey']
                or source['EvidenceVersionKey'] != row.get('EvidenceVersionKey')
                or target['EvidenceVersionKey'] != row.get('EvidenceVersionKey')
                or row.get('Decision') not in {'applicable', 'supplementary-evidence-needed', 'unknown'}):
            raise ValueError('Scope reuse needs explicit source and target mappings')
        if row['Decision'] == 'supplementary-evidence-needed':
            supplementary = row.get('SupplementaryEvidenceKeys')
            if (not isinstance(supplementary, list) or not supplementary
                    or any(not isinstance(key, str) or not key.strip()
                           or key not in evidence
                           or key == row['EvidenceVersionKey']
                           for key in supplementary)
                    or len(supplementary) != len(set(supplementary))):
                raise ValueError('Scope reuse needs distinct supplementary evidence versions')
        if row['Decision'] != 'unknown':
            for field in ('DecisionRef', 'ActorIdentityRef', 'DecidedAt'):
                if not isinstance(row.get(field), str) or not row[field].strip():
                    raise ValueError('Human scope reuse decision needs '+field)
            if _day(row['DecidedAt'], 'DecidedAt') > today:
                raise ValueError('Scope reuse decision date is in the future')

    access = package.get('principalEvidenceAccess', {})
    if not isinstance(access, dict):
        raise ValueError('Invalid fictional principal access fixture')
    for principal, allowed in access.items():
        if (not isinstance(principal, str) or not principal.strip()
                or not isinstance(allowed, list)):
            raise ValueError('Invalid fictional principal access fixture')
        if any(not isinstance(key, str) or not key.strip() or key not in evidence
               for key in allowed):
            raise ValueError('Access fixture references unknown evidence version')

    return {
        'baseGraphSha256': base['graphSha256'],
        'packageSha256': digest(package),
        'counts': {'observations': len(observations), 'findings': len(findings),
                   'actionReferences': len(actions), 'measurements': len(measurements),
                   'scopeReuseDecisions': len(reuse)},
        'humanEffectivenessOutcome': judgement['Outcome'],
        'effectivenessJudgementState': judgement_state,
        'humanJudgementPerformed': judgement_state == 'recorded',
        'actorAuthorityVerified': False,
        'assessmentOutcomeChanges': False,
        'readinessScoreComputed': False,
        'nativeWrites': 0,
        'fixtureOnly': True,
    }


def evidence_view(package, graph, principal, evidence_version_key):
    """Return evidence details only to a principal allowed by the fixture."""
    restricted = {'access': 'restricted', 'title': None, 'snippet': None}
    if (not isinstance(evidence_version_key, str)
            or not evidence_version_key.strip()):
        return restricted
    access = package.get('principalEvidenceAccess')
    allowed = (access.get(principal, [])
               if isinstance(access, dict) and isinstance(principal, str)
               and principal.strip() else None)
    if (not isinstance(allowed, list)
            or any(not isinstance(key, str) or not key.strip() for key in allowed)
            or evidence_version_key not in allowed):
        return restricted
    evidence = {r['EvidenceVersionKey']: r for r in graph['evidenceVersions']}
    row = evidence.get(evidence_version_key)
    if row is None:
        raise ValueError('Allowed evidence version is missing from the source graph')
    return {
        'access': 'available',
        'evidenceVersionKey': evidence_version_key,
        'title': row.get('FixtureTitle'),
        'snippet': row.get('FixtureSnippet'),
    }


def reverse_navigation(package, graph, principal, evidence_version_key):
    """Follow one accessible evidence version back through its improvement chain."""
    view = evidence_view(package, graph, principal, evidence_version_key)
    if view['access'] != 'available':
        return view
    observation_keys = [row['ObservationKey'] for row in package.get('observations', [])
                        if row['EvidenceVersionKey'] == evidence_version_key]
    direct_measurements = [row for row in package.get('measurements', [])
                           if row['EvidenceVersionKey'] == evidence_version_key]
    finding_keys = [row['FindingKey'] for row in package.get('findings', [])
                    if row['ObservationKey'] in observation_keys
                    or any(measurement['FindingKey'] == row['FindingKey']
                           for measurement in direct_measurements)]
    action_keys = [row['ActionReferenceKey'] for row in package.get('actionReferences', [])
                   if row['FindingKey'] in finding_keys]
    measurement_keys = [row['MeasurementKey'] for row in direct_measurements
                        if row['ActionReferenceKey'] in action_keys]
    judgement_keys = [row['JudgementKey'] for row in package.get('effectivenessJudgements', [])
                      if row['ActionReferenceKey'] in action_keys]
    return {
        'access': 'available',
        'evidenceVersionKey': evidence_version_key,
        'observationKeys': observation_keys,
        'findingKeys': finding_keys,
        'actionReferenceKeys': action_keys,
        'measurementKeys': measurement_keys,
        'judgementKeys': judgement_keys,
    }
