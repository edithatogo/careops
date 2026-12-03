"""Pure projection of one explicitly fictional native improvement source."""
from copy import deepcopy
from hashlib import sha256
import json
from urllib.parse import urlsplit, quote
from uuid import UUID


def build_native_fixture(source_bytes, file_receipt, parents):
    actual_hash = sha256(source_bytes).hexdigest()
    if actual_hash != file_receipt.get('actualHash'):
        raise ValueError('Native fixture bytes differ from the captured source')
    fixture = json.loads(source_bytes)
    if (fixture.get('fixtureOnly') is not True
            or fixture.get('realServiceActivity') is not False
            or fixture.get('humanReviewClaimed') is not False):
        raise ValueError('Source must be explicitly fictional and nonclinical')
    context, assessment, requirement = [parents[k] for k in
                                        ('context', 'assessment', 'requirement')]
    if (not context['ScopeKey'].startswith('scope:synthetic-')
            or assessment['Applicability'] != 'Unknown'
            or assessment['Outcome'] != 'Unknown'
            or assessment['ReviewContextKey'] != context['ReviewContextKey']
            or assessment['RequirementKey'] != requirement['RequirementKey']):
        raise ValueError('Exact synthetic Unknown assessment context required')
    for row in (context, assessment, requirement):
        if type(row.get('Id')) is not int or row['Id'] < 1:
            raise ValueError('Exact native parent ID required')
    file = file_receipt['file']
    UUID(file['UniqueId'])
    site = urlsplit(parents['siteUrl'])
    if (site.scheme != 'https' or site.username or site.password
            or not file['ServerRelativeUrl'].startswith(site.path+'/')
            or not file['UIVersionLabel']):
        raise ValueError('Exact native fixture file location required')
    uri = site.scheme+'://'+site.netloc+quote(file['ServerRelativeUrl'], safe='/')
    key = 'fixture:nsqhs-improvement-cli-20261028'
    evidence_key = key+':evidence'
    version_key = evidence_key+':version:1'
    mapping_key = key+':mapping'
    case_key = key+':case'
    exact_version = ('SharePoint file version '+file['UIVersionLabel']
                     +'; UniqueId '+file['UniqueId']+'; SHA-256 '+actual_hash)
    evidence = {'Title': 'SYNTHETIC improvement fixture; no service activity',
                'EvidenceKey': evidence_key, 'EvidenceVersionKey': version_key,
                'SourceSystem': 'SharePoint',
                'SourceItemKey': 'fileUniqueId:'+file['UniqueId']
                                 +'; listItemId:'+str(file_receipt['item']['Id']),
                'ExactVersion': exact_version, 'SourceURI': uri}
    mapping = {'Title': 'SYNTHETIC proposed improvement fixture mapping',
               'MappingKey': mapping_key, 'DocumentUID': evidence_key,
               'DocumentVersion': file['UIVersionLabel'],
               'RequirementKey': requirement['RequirementKey'],
               'ReviewContextKey': context['ReviewContextKey'],
               'EvidenceVersionKey': version_key, 'MappingState': 'Proposed',
               'Rationale': 'Fictional technical workflow evidence only. No service practice, applicability or sufficiency judgement is inferred.'}
    limits = fixture['limitations']
    if (not isinstance(limits, list) or not limits
            or any(not isinstance(v, str) or not v.strip() for v in limits)):
        raise ValueError('Fictional source limitations required')
    counts = {}
    for phase in ('baseline', 'followUp'):
        rows = fixture[phase]['records']
        if (not isinstance(rows, list) or not rows
                or len({r['key'] for r in rows}) != len(rows)
                or any(type(r.get('fieldPresent')) is not bool for r in rows)):
            raise ValueError('Explicit distinct fictional rows and boolean observations required')
        counts[phase] = (sum(r['fieldPresent'] for r in rows), len(rows))
    action = fixture['action']
    if (action['recordType'] != 'FictionalAction'
            or not action['ownerRoleRef'].startswith('role:synthetic-')
            or action['state'] != 'completed'
            or action['recordVersion'] != '1'):
        raise ValueError('Exact fictional action source required')
    observation_key, finding_key, action_key = [key+':'+v for v in
                                               ('observation', 'finding', 'action-reference')]
    measurements = []
    for source_phase, phase in [('baseline', 'baseline'), ('followUp', 'follow-up')]:
        n, d = counts[source_phase]
        measurements.append({'MeasurementKey': key+':'+phase,
            'FindingKey': finding_key, 'ActionReferenceKey': action_key,
            'IndicatorVersionKey': fixture['indicator']['key'],
            'EvidenceVersionKey': version_key, 'Phase': phase,
            'PeriodStart': fixture[source_phase]['start'],
            'PeriodEnd': fixture[source_phase]['end'], 'Numerator': n,
            'Denominator': d, 'SourceLocator': 'JSON Pointer /'+source_phase+'/records',
            'Limitations': deepcopy(limits)})
    package = {'contractVersion': 1, 'fixtureOnly': True, 'nativeWrites': False,
        'humanReviewClaimed': False,
        'observations': [{'ObservationKey': observation_key,
            'EvidenceVersionKey': version_key,
            'Method': 'Fictional field-completeness check of constructed JSON records; not a clinical audit.',
            'ObservedAt': fixture['baseline']['end'],
            'SampleSize': counts['baseline'][1], 'Limitations': deepcopy(limits),
            'AccessClass': 'fictional'}],
        'findings': [{'FindingKey': finding_key,
            'AssessmentKey': assessment['AssessmentKey'],
            'RequirementKey': requirement['RequirementKey'],
            'ScopeKey': context['ScopeKey'], 'ReviewContextKey': context['ReviewContextKey'],
            'ObservationKey': observation_key,
            'EvidenceLocators': [{'EvidenceVersionKey': version_key,
                                 'Locator': 'JSON Pointer /baseline/records'}],
            'FindingText': 'Fictional field omissions exercise technical traceability only.',
            'State': 'fictional-recorded'}],
        'actionReferences': [{'ActionReferenceKey': action_key,
            'FindingKey': finding_key, 'SourceSystem': 'SharePoint JSON fixture',
            'RecordType': action['recordType'], 'RecordKey': action['recordKey'],
            'RecordVersion': action['recordVersion'], 'OwnerRoleRef': action['ownerRoleRef'],
            'SourceDocumentURI': uri, 'SourceDocumentExactVersion': exact_version,
            'SourceLocator': 'JSON Pointer /action', 'DueDate': action['dueDate'],
            'State': action['state'], 'Overdue': False,
            'CompletedAt': action['completedAt'], 'CompletionEvidenceVersionKey': version_key}],
        'measurements': measurements,
        'effectivenessJudgements': [{'JudgementKey': key+':effectiveness-disposition',
            'FindingKey': finding_key, 'ActionReferenceKey': action_key,
            'BaselineMeasurementKey': measurements[0]['MeasurementKey'],
            'FollowUpMeasurementKey': measurements[1]['MeasurementKey'],
            'Outcome': 'unknown', 'JudgementState': 'not-performed',
            'ActorIdentityRef': None, 'JudgedAt': None,
            'Rationale': 'No effectiveness review has been performed. Constructed test counts do not establish benefit, causality or service readiness.'}],
        'scopeReuse': [], 'principalEvidenceAccess': {'fixture:technical-reader': [version_key]}}
    details = {'fixtureOnly': True, 'realServiceActivity': False,
               'humanReviewClaimed': False, 'sourceSHA256': actual_hash,
               'sourceURI': uri, 'sourceExactVersion': exact_version,
               'indicatorDefinition': fixture['indicator']}
    case = {'Title': 'SYNTHETIC improvement workflow; effectiveness not assessed',
            'ImprovementCaseKey': case_key, 'ReviewContextKey': context['ReviewContextKey'],
            'AssessmentKey': assessment['AssessmentKey'], 'RequirementKey': requirement['RequirementKey'],
            'ScopeKey': context['ScopeKey'], 'ObsEvidenceVersionKey': version_key,
            'BaseEvidenceVersionKey': version_key, 'FollowUpEvidenceVersionKey': version_key,
            'IndicatorVersionKey': fixture['indicator']['key'], 'EffectivenessOutcome': 'unknown',
            'TargetScopeMappingKey': None, 'ObservationKey': observation_key, 'FindingKey': finding_key,
            'ActionReferenceKey': action_key, 'MeasurementKeysJSON': json.dumps([m['MeasurementKey'] for m in measurements]),
            'JudgementKey': package['effectivenessJudgements'][0]['JudgementKey'],
            'ActorIdentityRef': None, 'JudgedAt': None,
            'Rationale': package['effectivenessJudgements'][0]['Rationale'],
            'CaseDetailsJSON': json.dumps(details, ensure_ascii=False),
            'ContractCaseJSON': json.dumps(package, ensure_ascii=False),
            'ReviewContextLinkId': context['Id'], 'AssessmentLinkId': assessment['Id'],
            'RequirementLinkId': requirement['Id']}
    return {'evidence': evidence, 'mapping': mapping, 'case': case,
            'package': package, 'sourceCounts': counts, 'sourceSHA256': actual_hash,
            'assessmentWrites': 0, 'humanJudgementPerformed': False}
