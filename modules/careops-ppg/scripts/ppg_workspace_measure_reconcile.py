# Copyright 2026 PPG Workbench contributors
# SPDX-License-Identifier: Apache-2.0
"""Reconcile bounded owner-read workspace records without updating SharePoint."""
import argparse
import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path


def exact_source_identity(assertion, file_id, file_version, sha256):
    """Match complete identity values, not prefixes of different values."""
    values = (file_id, file_version, sha256)
    if any(not isinstance(value, str) or not value for value in values):
        return False
    return all(re.search(pattern, assertion) for pattern in (
        r'(?<![\w])UniqueId ' + re.escape(file_id) + r'(?![\w-])',
        r'(?<![\w])file version ' + re.escape(file_version) + r'(?![\w.])',
        r'(?<![\w])SHA-256 ' + re.escape(sha256) + r'(?![\w])',
    ))


def reconcile(receipt, *, edition, framework, capture):
    """Derive only measures supported by complete, internally consistent reads."""
    if (receipt.get('readOnly') is not True or receipt.get('nativeWrites') != 0
            or receipt.get('identityVerified') is not True or receipt.get('siteAdminVerified') is not True):
        raise ValueError('An identity-qualified owner read-only receipt is required')
    try:
        as_of = datetime.fromisoformat(receipt['observedAt'].replace('Z', '+00:00'))
        if as_of.tzinfo is None or as_of.utcoffset() is None:
            raise ValueError('Read time must include a timezone')
        as_of = as_of.astimezone(timezone.utc)
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise ValueError('Invalid or timezone-naive read time') from exc
    scope = receipt['scope']
    if any(not isinstance(value, str) or not value for value in (scope, edition, framework, capture)):
        raise ValueError('Explicit scope, edition, framework and capture are required')
    requirements = set(receipt['reqKeys'])
    if not requirements or len(requirements) != len(receipt['reqKeys']):
        raise ValueError('Requirement keys must be nonempty and unique')
    queries = receipt['queries']
    def rows(name, key):
        query = queries[name]
        if (not isinstance(query, dict) or not isinstance(query.get('rows'), list)
                or query.get('pages', 0) < 1 or query.get('terminalPageReached') is not True):
            raise ValueError(f'Incomplete {name} query')
        items = query['rows']
        keys = [row.get(key) for row in items]
        if any(not isinstance(k, str) or not k for k in keys) or len(keys) != len(set(keys)):
            raise ValueError(f'Missing or duplicate {name} keys')
        return items
    native_requirements = rows('requirements', 'RequirementKey')
    if {r['RequirementKey'] for r in native_requirements} != requirements:
        raise ValueError('Requirement universe mismatch')
    if any(r.get('EditionKey') != edition or r.get('FrameworkKey') != framework
           or r.get('CaptureKey') != capture or not r.get('SourceLocator')
           or r.get('RequirementKind') != 'Action' for r in native_requirements):
        raise ValueError('Requirement source identity, locator or kind mismatch')
    contexts = rows('context', 'ReviewContextKey')
    if len(contexts) != 1 or contexts[0]['ReviewContextKey'] != scope:
        raise ValueError('Context identity mismatch')
    if not contexts[0].get('PeriodStart') or not contexts[0].get('PeriodEnd'):
        raise ValueError('Context period missing')
    try:
        start = datetime.fromisoformat(contexts[0]['PeriodStart'].replace('Z', '+00:00'))
        end = datetime.fromisoformat(contexts[0]['PeriodEnd'].replace('Z', '+00:00'))
        if start >= end:
            raise ValueError('Context period is empty or reversed')
    except (TypeError, AttributeError) as exc:
        raise ValueError('Invalid or inconsistent context period') from exc
    assessments = rows('assessments', 'AssessmentKey')
    mappings = rows('mappings', 'MappingKey')
    versions = rows('versions', 'EvidenceVersionKey')
    by_requirement = {}
    for row in assessments:
        key = row.get('RequirementKey')
        if key not in requirements or row.get('ReviewContextKey') != scope or key in by_requirement:
            raise ValueError('Assessment scope or cardinality mismatch')
        by_requirement[key] = row
    if set(by_requirement) != requirements:
        raise ValueError('Missing assessment')
    versions_by_key = {v['EvidenceVersionKey']: v for v in versions}
    version_keys = set(versions_by_key)
    mapping_requirements = set()
    proposed = set()
    for row in mappings:
        key = row.get('RequirementKey')
        if key not in requirements or row.get('ReviewContextKey') != scope or row.get('EvidenceVersionKey') not in version_keys:
            raise ValueError('Mapping scope or exact version mismatch')
        if row.get('MappingState') not in ('Proposed', 'Unknown', 'Reviewed', 'Rejected', 'Superseded'):
            raise ValueError('Missing or unsupported mapping state')
        mapping_requirements.add(key)
        if row.get('MappingState') in ('Proposed', 'Unknown'):
            proposed.add(key)
    applicable = {k for k, v in by_requirement.items() if v.get('Applicability') == 'Applicable'}
    unknown = {k for k, v in by_requirement.items() if v.get('Applicability') == 'Unknown'}
    known_states = {'Applicable', 'Unknown', 'NotApplicable'}
    if any(row.get('Applicability') not in known_states for row in assessments):
        raise ValueError('Missing or unsupported applicability')
    # Period matching is not established in this receipt. With applicable rows,
    # do not mistake a key join for a period-qualified evidence mapping.
    missing = ({'numerator': 0, 'denominator': 0} if not applicable else
               {'status': 'unavailable', 'reason': 'Mapping period not qualified'})
    currency = {'status': 'unavailable', 'reason': 'Catalogue pagination not qualified'}
    if 'catalogueQueries' in queries:
        ppg = [row for row in mappings if row['EvidenceVersionKey'].startswith('evidence:ppg:')]
        expected_documents = {row.get('DocumentUID') for row in ppg}
        if None in expected_documents or '' in expected_documents:
            raise ValueError('PPG mapping document identity missing')
        catalogue = {}
        for query in queries['catalogueQueries']:
            doc = query.get('documentUID')
            if (doc in catalogue or doc not in expected_documents or query.get('terminalPageReached') is not True
                    or query.get('pages', 0) < 1 or not isinstance(query.get('rows'), list)
                    or len(query['rows']) != 1 or query['rows'][0].get('DocumentUID') != doc):
                raise ValueError('Catalogue query identity or pagination mismatch')
            catalogue[doc] = query['rows'][0]
        if set(catalogue) != expected_documents:
            raise ValueError('Catalogue query coverage mismatch')
        evaluated, stale, unknown_currency = set(), set(), set()
        for row in mappings:
            key = row['MappingKey']
            if row not in ppg:
                unknown_currency.add(key)
                continue
            version = versions_by_key[row['EvidenceVersionKey']]
            doc = row['DocumentUID']
            mapping_version = re.search(r'native file version (\d+(?:\.\d+)*)', row.get('DocumentVersion') or '', re.I)
            exact_version = re.search(r'Current native file version (\d+(?:\.\d+)*)', version.get('ExactVersion') or '', re.I)
            if (not mapping_version or not exact_version or mapping_version.group(1) != exact_version.group(1)
                    or f'DocumentUID:{doc}' not in [part.strip() for part in (version.get('SourceItemKey') or '').split(';')]):
                raise ValueError('Mapped current file version or document identity mismatch')
            entry = catalogue[doc]
            month = entry.get('sourceNextReviewMonth')
            if entry.get('sourceStatus') != 'OVERDUE' or not isinstance(month, str) or not re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])', month):
                unknown_currency.add(key)
                continue
            if month >= as_of.strftime('%Y-%m'):
                raise ValueError('Overdue status contradicts review month')
            evaluated.add(key)
            stale.add(key)
        currency = {'numerator': len(stale), 'denominator': len(evaluated),
                    'numeratorKeys': sorted(stale), 'denominatorKeys': sorted(evaluated),
                    'unknownCurrencyMappingKeys': sorted(unknown_currency)}
    return {'observedAt': receipt['observedAt'], 'observedAtUtc': as_of.isoformat().replace('+00:00', 'Z'),
            'scope': scope, 'edition': edition,
            'framework': framework, 'capture': capture,
            'period': {'start': contexts[0]['PeriodStart'], 'end': contexts[0]['PeriodEnd']}, 'nativeWrites': 0,
            'missingEvidenceCandidate': missing,
            'staleEvidence': currency,
            'overdueActions': {'status': 'unavailable', 'reason': 'Complete action universe not qualified'},
            'outstandingConditions': {'status': 'unavailable', 'reason': 'Complete source-backed condition universe not qualified'},
            'pendingMappings': {'numerator': len(proposed), 'denominator': len(mapping_requirements), 'mappingRows': len(mappings),
                                'numeratorKeys': sorted(proposed), 'denominatorKeys': sorted(mapping_requirements)},
            'unknownApplicability': {'numerator': len(unknown), 'denominator': len(requirements),
                                     'numeratorKeys': sorted(unknown), 'denominatorKeys': sorted(requirements)},
            'limitations': ['Sequential read is not an atomic snapshot.',
                            'Current file version is a stored assertion unless an independent file readback is attached.',
                            'Actions and source-backed conditions require separate qualification.',
                            'No page, permission or native state was changed.']}


def attach_file_readback(result, source_receipt, file_receipt, source_sha256):
    """Bind an independent exact-file read to the same captured mapping input."""
    if (file_receipt.get('inputSha256') != source_sha256 or file_receipt.get('nativeWrites') != 0
            or file_receipt.get('terminalPageReached') is not True or file_receipt.get('pages', 0) < 1
            or any(file_receipt.get(k) is not True for k in ('versionMatches', 'hashMatches', 'lengthMatches'))):
        raise ValueError('File readback is incomplete, mismatched or bound to another input')
    mappings = [r for r in source_receipt['queries']['mappings']['rows']
                if r['EvidenceVersionKey'].startswith('evidence:ppg:')]
    keys = {r['EvidenceVersionKey'] for r in mappings}
    versions = [v for v in source_receipt['queries']['versions']['rows'] if v['EvidenceVersionKey'] in keys]
    if not mappings or len(keys) != 1 or len(versions) != 1:
        raise ValueError('File readback requires one exact mapped version')
    source_item = versions[0].get('SourceItemKey') or ''
    file_id = file_receipt.get('fileId')
    if not isinstance(file_id, str) or f'fileUniqueId:{file_id}'.lower() not in [part.strip().lower() for part in source_item.split(';')]:
        raise ValueError('File identity mismatch')
    assertion = versions[0].get('ExactVersion') or ''
    match_version = re.search(r'Current native file version (\d+(?:\.\d+)*)', assertion, re.I)
    match_hash = re.search(r'SHA-256 ([0-9a-f]{64})', assertion, re.I)
    if (not match_version or not match_hash or file_receipt.get('actualVersion') != match_version.group(1)
            or file_receipt.get('assertedVersion') != match_version.group(1)
            or file_receipt.get('actualSha256') != match_hash.group(1).lower()
            or file_receipt.get('assertedSha256', '').lower() != match_hash.group(1).lower()
            or file_receipt.get('byteCount') != file_receipt.get('metadataLength')
            or not isinstance(file_receipt.get('byteCount'), int) or file_receipt['byteCount'] < 1):
        raise ValueError('File bytes or version do not match source assertion')
    result['nativeFileReadback'] = {'observedAt': file_receipt['observedAt'],
                                    'fileId': file_id, 'version': file_receipt['actualVersion'],
                                    'sha256': file_receipt['actualSha256'],
                                    'inputSha256': source_sha256, 'terminalPageReached': True}
    result['limitations'].append('File and workspace reads were sequential, not an atomic snapshot.')
    return result


def attach_action_source(result, source_receipt, action_receipt, source_sha256):
    """Verify the selected fictional action reference against captured source bytes."""
    if (action_receipt.get('inputSha256') != source_sha256 or action_receipt.get('nativeWrites') != 0
            or action_receipt.get('actionLocator') != '/action'):
        raise ValueError('Action source read is not bound to this input')
    query = source_receipt['queries']['improvements']
    if query.get('terminalPageReached') is not True or query.get('pages', 0) < 1:
        raise ValueError('Incomplete improvement-case query')
    actions = []
    for row in query['rows']:
        if row.get('ReviewContextKey') != source_receipt['scope']:
            raise ValueError('Improvement case outside selected scope')
        case = json.loads(row['ContractCaseJSON'])
        singular = case.get('actionReference')
        plural = case.get('actionReferences', [])
        if (singular is not None and not isinstance(singular, dict)) or not isinstance(plural, list):
            raise ValueError('Unrecognized action reference shape')
        actions.extend(([singular] if singular else []) + plural)
    if len(actions) != 1 or not isinstance(actions[0], dict):
        raise ValueError('Expected exactly one selected action reference')
    action, source = actions[0], action_receipt.get('action')
    if not isinstance(source, dict):
        raise ValueError('Source action missing')
    fields = ('recordKey', 'recordVersion', 'recordType', 'ownerRoleRef', 'state', 'dueDate', 'completedAt')
    if (any(not isinstance(source.get(f), str) or not source[f] for f in fields)
            or any(source.get(f) != action.get(f[0].upper() + f[1:]) for f in fields)):
        raise ValueError('Action reference differs from source')
    if (action.get('RecordType') != 'FictionalAction' or action.get('State') != 'completed'
            or action.get('SourceLocator') not in ('/action', 'JSON Pointer /action')):
        raise ValueError('Action is outside selected fictional scope')
    version = action.get('SourceDocumentExactVersion') or ''
    if not exact_source_identity(version, action_receipt.get('fileId'),
                                 action_receipt.get('fileVersion'), action_receipt.get('sha256')):
        raise ValueError('Action source version identity mismatch')
    result['selectedActionSource'] = {'observedAt': action_receipt['observedAt'], 'recordKey': source['recordKey'],
                                      'state': source['state'], 'dueDate': source['dueDate'],
                                      'completedAt': source['completedAt'], 'sha256': action_receipt['sha256']}
    result['limitations'].append('Selected fictional action source verified; complete action universe not established.')
    return result


def attach_condition_source(result, native, source, native_sha256):
    """Reconcile the bounded fictional decision/condition source and native rows."""
    if (native.get('readOnly') is not True or native.get('identityVerified') is not True
            or native.get('siteAdminVerified') is not True or native.get('nativeWrites') != 0
            or native.get('scope') != result['scope'] or source.get('nativeWrites') != 0
            or source.get('inputSha256') != native_sha256):
        raise ValueError('Condition read identity, scope or input binding mismatch')
    q = native['queries']
    for name in ('decisions', 'events', 'versions'):
        if q[name].get('terminalPageReached') is not True or q[name].get('pages', 0) < 1:
            raise ValueError('Incomplete condition query')
    package = source['package']
    if package.get('fixtureOnly') is not True:
        raise ValueError('Condition package is not explicitly fictional')
    package_sha256 = hashlib.sha256(json.dumps(package, sort_keys=True, ensure_ascii=False,
                                              separators=(',', ':'), allow_nan=False).encode()).hexdigest()
    decisions = q['decisions']['rows']
    events = q['events']['rows']
    source_decisions = package['decisions']
    source_conditions = package['conditions']
    keys = [d.get('DecisionKey') for d in decisions]
    if not keys or None in keys or len(set(keys)) != len(keys):
        raise ValueError('Missing or duplicate decision keys')
    if {d.get('DecisionKey') for d in source_decisions} != set(keys) or len(source_decisions) != len(keys):
        raise ValueError('Decision source coverage mismatch')
    versions = {v['EvidenceVersionKey']: v for v in q['versions']['rows']}
    if len(versions) != len(q['versions']['rows']) or len(versions) != 1:
        raise ValueError('Condition source version cardinality mismatch')
    version = next(iter(versions.values()))
    exact = version.get('ExactVersion') or ''
    if not exact_source_identity(exact, source.get('fileId'), source.get('fileVersion'), source.get('sha256')):
        raise ValueError('Condition source version identity mismatch')
    for index, row in enumerate(source_decisions):
        native_row = next(d for d in decisions if d['DecisionKey'] == row['DecisionKey'])
        details = json.loads(native_row['DecisionDetailsJSON'])
        if (native_row.get('ReviewContextKey') != result['scope']
                or native_row.get('SourceEvidenceVersionKey') != version['EvidenceVersionKey']
                or native_row.get('SourceLocator') != f'JSON Pointer /package/decisions/{index}'
                or row.get('SourceLocator') != native_row['SourceLocator']
                or details.get('packageSha256') != package_sha256
                or details.get('fixtureOnly') is not True or details.get('realIssuerAuthorityVerified') is not False):
            raise ValueError('Fictional decision provenance mismatch')
    conditions = [event for event in events if event.get('EventKind') == 'condition']
    if (len(conditions) != len(source_conditions) or any(not e.get('ConditionKey') for e in conditions)
            or len({e.get('ConditionKey') for e in conditions}) != len(conditions)):
        raise ValueError('Condition source coverage mismatch')
    for event in conditions:
        matches = [c for c in source_conditions if c.get('ConditionKey') == event.get('ConditionKey')]
        details = json.loads(event['EventDetailsJSON'])
        if (len(matches) != 1 or event.get('DecisionKey') not in keys
                or matches[0].get('DecisionKey') != event.get('DecisionKey')
                or matches[0].get('ConditionState') != event.get('EventState')
                or details.get('packageSha256') != package_sha256
                or details.get('fixtureOnly') is not True or details.get('realIssuerAuthorityVerified') is not False):
            raise ValueError('Fictional condition reference or state mismatch')
    result['selectedFictionalConditions'] = {'observedAt': native['observedAt'], 'sourceObservedAt': source['observedAt'],
                                             'count': len(conditions), 'keys': sorted(e['ConditionKey'] for e in conditions),
                                             'sourceSha256': source['sha256']}
    result['limitations'].append('Fictional condition source verified; complete source-backed external condition universe not established.')
    return result


def render_snapshot(result):
    """Render a static owner report with unavailable measures left explicit."""
    def measure(value):
        if value.get('status') == 'unavailable':
            return 'Unavailable: ' + value['reason']
        return f"{value['numerator']}/{value['denominator']}"
    lines = ['# Owner workspace snapshot', '',
             'Read time (UTC): ' + result['observedAtUtc'],
             'Scope: ' + result['scope'], 'Edition: ' + result['edition'],
             'Capture: ' + result['capture'],
             'Period: ' + result['period']['start'] + ' to ' + result['period']['end'],
             'Input SHA-256: ' + result.get('inputSha256', 'not recorded'), '',
             '| Measure | Result |', '|---|---|']
    for label, key in (('Missing evidence candidates', 'missingEvidenceCandidate'),
                       ('Stale evidence mappings', 'staleEvidence'),
                       ('Pending mapped requirements', 'pendingMappings'),
                       ('Unknown applicability', 'unknownApplicability'),
                       ('Overdue actions', 'overdueActions'),
                       ('Outstanding external conditions', 'outstandingConditions')):
        lines.append(f'| {label} | {measure(result[key])} |')
    if 'unknownCurrencyMappingKeys' in result['staleEvidence']:
        lines.extend(['', f"Currency unknown for {len(result['staleEvidence']['unknownCurrencyMappingKeys'])} mappings; excluded from that denominator."])
    if 'nativeFileReadback' in result:
        lines.append('Mapped-file read time: ' + result['nativeFileReadback']['observedAt'])
    if 'selectedFictionalConditions' in result:
        lines.append('Fictional-condition read time: ' + result['selectedFictionalConditions']['observedAt'])
    lines.extend(['', f"Mapping rows: {result['pendingMappings']['mappingRows']}; counts use distinct requirement keys.",
                  'This is a static, owner-only technical snapshot from sequential reads. It is not a readiness score or accreditation decision.',
                  'The native workspace has not been refreshed by this report.', '', 'Limitations:', ''])
    lines.extend('- ' + item for item in result['limitations'])
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('receipt', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--edition', required=True)
    parser.add_argument('--framework', required=True)
    parser.add_argument('--capture', required=True)
    parser.add_argument('--file-readback', type=Path)
    parser.add_argument('--action-source', type=Path)
    parser.add_argument('--condition-native', type=Path)
    parser.add_argument('--condition-source', type=Path)
    parser.add_argument('--format', choices=('json', 'markdown'), default='json')
    args = parser.parse_args()
    raw = args.receipt.read_bytes()
    source_receipt = json.loads(raw)
    result = reconcile(source_receipt, edition=args.edition, framework=args.framework, capture=args.capture)
    result['inputSha256'] = hashlib.sha256(raw).hexdigest()
    if args.file_readback:
        result = attach_file_readback(result, source_receipt, json.loads(args.file_readback.read_text()), result['inputSha256'])
    if args.action_source:
        result = attach_action_source(result, source_receipt, json.loads(args.action_source.read_text()), result['inputSha256'])
    if bool(args.condition_native) != bool(args.condition_source):
        parser.error('--condition-native and --condition-source must be supplied together')
    if args.condition_native:
        condition_raw = args.condition_native.read_bytes()
        result = attach_condition_source(result, json.loads(condition_raw), json.loads(args.condition_source.read_text()),
                                         hashlib.sha256(condition_raw).hexdigest())
    fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'w') as output:
        if args.format == 'markdown':
            output.write(render_snapshot(result))
        else:
            json.dump(result, output, indent=2)
            output.write('\n')


if __name__ == '__main__':
    main()
