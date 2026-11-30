"""Validate AC-10 scoped evidence expectations, currency and reuse fixtures.

This local contract performs no native writes and makes no clinical judgement.
"""
from datetime import date
import re
from urllib.parse import urlsplit

from scripts.ppg_accreditation_contract import validate_graph
from scripts.ppg_source_standards import digest


EXPECTATION_PROVENANCE = {'official-guidance', 'local-expectation'}
RESPONSIBILITY_TYPES = {'accountable-owner', 'evidence-custodian', 'delegate'}
SUFFICIENCY = {
    'unknown', 'not-assessed', 'human-judged-sufficient',
    'human-judged-insufficient', 'more-evidence-requested',
}
REUSE_DECISIONS = {'applicable', 'supplementary-evidence-needed', 'unknown'}


def _date(value, field):
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        raise ValueError('Invalid date '+field)
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError('Invalid date '+field) from exc


def _interval(row, start='EffectiveFrom', end='EffectiveTo'):
    first = _date(row.get(start), start)
    last = _date(row[end], end) if row.get(end) is not None else None
    if last is not None and last < first:
        raise ValueError('Invalid effective interval')
    return first, last


def _required_text(row, *fields):
    if not isinstance(row, dict):
        raise ValueError('Record must be an object')
    if any(not isinstance(row.get(name), str) or not row[name].strip()
           for name in fields):
        raise ValueError('Missing required text')


def validate_refinements(package, graph, as_of):
    """Validate the additive AC-10 record shapes against a portable base graph."""
    base = validate_graph(graph)
    now = _date(as_of, 'asOf')
    if not isinstance(package, dict):
        raise ValueError('Refinement package must be an object')
    fixture_only = package.get('fixtureOnly')
    if type(fixture_only) is not bool:
        raise ValueError('fixtureOnly must be a boolean')
    if (type(package.get('contractVersion')) is not int
            or package['contractVersion'] not in {1, 2}
            or package.get('nativeWrites') is not False):
        raise ValueError('Unsupported or mutating refinement package')
    for name in ['expectations', 'responsibilities', 'evidenceReviews', 'scopeReuse']:
        if not isinstance(package.get(name, []), list):
            raise ValueError(name+' must be a list')
    frameworks = {x['FrameworkKey']: x for x in graph['frameworks']}
    requirements = {x['RequirementKey']: x for x in graph['requirements']}
    scopes = {x['ScopeKey']: x for x in graph['scopes']}
    versions = {x['EvidenceVersionKey']: x for x in graph['evidenceVersions']}
    mappings = {x['MappingKey']: x for x in graph['mappings']}

    expectations = package.get('expectations', [])
    version_keys = set()
    expectation_intervals = {}
    for row in expectations:
        _required_text(row, 'ExpectationKey', 'ExpectationVersionKey',
                       'RequirementKey', 'ScopeKey',
                       'Provenance', 'Title', 'Rationale')
        if row['ExpectationVersionKey'] in version_keys:
            raise ValueError('Duplicate expectation version key')
        version_keys.add(row['ExpectationVersionKey'])
        req = requirements.get(row['RequirementKey'])
        if req is None or row['ScopeKey'] not in scopes:
            raise ValueError('Expectation reference missing')
        if frameworks[req['FrameworkKey']] is None:
            raise ValueError('Expectation edition missing')
        if row['Provenance'] not in EXPECTATION_PROVENANCE:
            raise ValueError('Unknown expectation provenance')
        if row.get('PublisherObligation') is not False:
            raise ValueError('Expectation cannot create publisher obligation')
        if row.get('RecordNature') == 'synthetic-fixture':
            if (row['Provenance'] != 'local-expectation'
                    or row.get('Source') is not None
                    or row.get('SourceKind') != 'SyntheticFixture'
                    or not fixture_only):
                raise ValueError('Synthetic record requires local fixture provenance')
        elif row.get('SourceKind') == 'SyntheticFixture':
            raise ValueError('Synthetic source requires synthetic record nature')
        start, end = _interval(row)
        for old_start, old_end in expectation_intervals.setdefault(row['ExpectationKey'], []):
            if (end is None or old_start <= end) and (old_end is None or start <= old_end):
                raise ValueError('Overlapping expectation versions')
        expectation_intervals[row['ExpectationKey']].append((start, end))
        if row['Provenance'] == 'official-guidance':
            source = row.get('Source') or {}
            _required_text(source, 'PublicationKey', 'CaptureKey',
                           'SHA256', 'SourceURL', 'Locator')
            # Guidance is its own publication/edition; its applicability binding
            # must not overwrite or guess the normative requirement's edition.
            if package['contractVersion'] == 2:
                _required_text(source, 'AppliesToFrameworkKey')
                if source['AppliesToFrameworkKey'] != req['FrameworkKey']:
                    raise ValueError('Guidance framework binding mismatch')
                if 'EditionKey' not in source:
                    raise ValueError('Guidance EditionKey must be explicit, including null')
                if source.get('EditionKey') is None:
                    if source.get('EditionState') != 'unknown':
                        raise ValueError('Unknown guidance edition must remain explicit')
                else:
                    _required_text(source, 'EditionKey')
            elif source.get('EditionKey') != frameworks[req['FrameworkKey']]['EditionKey']:
                raise ValueError('Guidance edition mismatch')
            parsed = urlsplit(source['SourceURL'])
            if (parsed.scheme != 'https' or not parsed.hostname
                    or parsed.username or parsed.password
                    or any(char.isspace() for char in source['SourceURL'])
                    or '\\' in source['SourceURL']):
                raise ValueError('Guidance source must be an access-safe HTTPS locator')
            if (len(source['SHA256']) != 64
                    or any(c not in '0123456789abcdef' for c in source['SHA256'])):
                raise ValueError('Invalid guidance hash')
        elif row.get('Source') is not None:
            raise ValueError('Local expectation cannot masquerade as publisher source')
        if row['Provenance'] == 'local-expectation':
            _required_text(row, 'AuthorIdentityRef')
            if not fixture_only and row.get('AuthorIdentityVerified') is not True:
                raise ValueError('Expectation author identity is not verified')
    by_expectation_version = {r['ExpectationVersionKey']: r for r in expectations}
    for row in expectations:
        prior_key = row.get('SupersedesVersionKey')
        if prior_key:
            prior = by_expectation_version.get(prior_key)
            if prior is None or prior['ExpectationKey'] != row['ExpectationKey']:
                raise ValueError('Expectation version predecessor mismatch')
    for key in expectation_intervals:
        history = sorted((row for row in expectations if row['ExpectationKey'] == key),
                         key=lambda row: _date(row['EffectiveFrom'], 'EffectiveFrom'))
        for index, row in enumerate(history):
            if index == 0:
                if row.get('SupersedesVersionKey'):
                    raise ValueError('First expectation version cannot supersede another')
                continue
            prior = history[index - 1]
            identity = ('RequirementKey', 'ScopeKey', 'Provenance')
            if any(row[field] != prior[field] for field in identity):
                raise ValueError('Expectation version identity changed')
            if row.get('SupersedesVersionKey') != prior['ExpectationVersionKey']:
                raise ValueError('Expectation version history gap')

    responsibilities = package.get('responsibilities', [])
    responsibility_keys = set()
    owner_intervals = {}
    responsibility_states = {'active': 0, 'future': 0, 'expired': 0}
    active_assigned = []
    active_unknown = []
    for row in responsibilities:
        _required_text(row, 'ResponsibilityKey', 'RequirementKey', 'ScopeKey',
                       'ResponsibilityType', 'Disposition')
        if row['ResponsibilityKey'] in responsibility_keys:
            raise ValueError('Duplicate responsibility key')
        responsibility_keys.add(row['ResponsibilityKey'])
        if row['RequirementKey'] not in requirements or row['ScopeKey'] not in scopes:
            raise ValueError('Responsibility reference missing')
        if row['ResponsibilityType'] not in RESPONSIBILITY_TYPES:
            raise ValueError('Unknown responsibility type')
        start, end = _interval(row)
        if row['Disposition'] == 'assigned':
            _required_text(row, 'IdentityRef', 'IdentityKind')
            if not fixture_only and row.get('IdentityVerified') is not True:
                raise ValueError('Operational identity is not verified')
        elif row['Disposition'] == 'unknown':
            _required_text(row, 'UnknownReason')
            if (row.get('IdentityRef') is not None
                    or row.get('IdentityKind') is not None
                    or (row.get('IdentityVerified') is not None
                        and row.get('IdentityVerified') is not False)):
                raise ValueError('Unknown owner cannot carry an identity')
        else:
            raise ValueError('Unknown responsibility disposition')
        if row['ResponsibilityType'] == 'accountable-owner':
            key = (row['RequirementKey'], row['ScopeKey'])
            for old_start, old_end in owner_intervals.setdefault(key, []):
                if (end is None or old_start <= end) and (old_end is None or start <= old_end):
                    raise ValueError('Overlapping accountable owners')
            owner_intervals[key].append((start, end))
        state = 'future' if start > now else ('expired' if end is not None and end < now else 'active')
        responsibility_states[state] += 1
        if state == 'active':
            target = active_assigned if row['Disposition'] == 'assigned' else active_unknown
            target.append(row['ResponsibilityKey'])

    reviews = package.get('evidenceReviews', [])
    review_keys = set()
    due_count = 0
    for row in reviews:
        _required_text(row, 'EvidenceReviewKey', 'EvidenceVersionKey', 'ScopeKey',
                       'ObservationStart', 'ObservationEnd', 'ReviewBy', 'Sufficiency')
        if row['EvidenceReviewKey'] in review_keys:
            raise ValueError('Duplicate evidence review key')
        review_keys.add(row['EvidenceReviewKey'])
        if row['EvidenceVersionKey'] not in versions or row['ScopeKey'] not in scopes:
            raise ValueError('Evidence review reference missing')
        observed_start = _date(row['ObservationStart'], 'ObservationStart')
        observed_end = _date(row['ObservationEnd'], 'ObservationEnd')
        review_by = _date(row['ReviewBy'], 'ReviewBy')
        if observed_end < observed_start:
            raise ValueError('Invalid observation period')
        if row['Sufficiency'] not in SUFFICIENCY:
            raise ValueError('Unknown sufficiency state')
        limitations = row.get('Limitations')
        if (not isinstance(limitations, list) or not limitations
                or any(not isinstance(value, str) or not value.strip()
                       for value in limitations)):
            raise ValueError('Evidence limitations must be explicit')
        human = row['Sufficiency'].startswith('human-judged-') or row['Sufficiency'] == 'more-evidence-requested'
        if human:
            _required_text(row, 'ActorIdentityRef', 'DecisionRef', 'JudgedAt', 'Rationale')
            _date(row['JudgedAt'], 'JudgedAt')
            if not fixture_only and row.get('ActorVerified') is not True:
                raise ValueError('Sufficiency actor is not verified')
        if review_by <= now:
            due_count += 1

    reuse_keys = set()
    for row in package.get('scopeReuse', []):
        _required_text(row, 'ReuseDecisionKey', 'SourceScopeKey', 'TargetScopeKey',
                       'RequirementKey', 'EvidenceVersionKey', 'MappingKey',
                       'Decision', 'Rationale')
        if row['ReuseDecisionKey'] in reuse_keys:
            raise ValueError('Duplicate reuse decision key')
        reuse_keys.add(row['ReuseDecisionKey'])
        if row['SourceScopeKey'] not in scopes or row['TargetScopeKey'] not in scopes:
            raise ValueError('Reuse scope missing')
        if row['SourceScopeKey'] == row['TargetScopeKey']:
            raise ValueError('Reuse must name distinct scopes')
        mapping = mappings.get(row['MappingKey'])
        if mapping is None or mapping['ScopeKey'] != row['TargetScopeKey']:
            raise ValueError('Reuse mapping must explicitly target destination scope')
        if (mapping['RequirementKey'] != row['RequirementKey']
                or mapping['EvidenceVersionKey'] != row['EvidenceVersionKey']):
            raise ValueError('Reuse mapping identity mismatch')
        if versions[row['EvidenceVersionKey']].get('SourceScopeKey') != row['SourceScopeKey']:
            raise ValueError('Reuse source scope mismatch')
        if row['Decision'] not in REUSE_DECISIONS:
            raise ValueError('Unknown scope reuse decision')
        if row.get('AutoInherited') is not False:
            raise ValueError('Scope reuse cannot be automatic')
        if row['Decision'] == 'supplementary-evidence-needed':
            supplementary_keys = row.get('SupplementaryEvidenceKeys')
            if (not isinstance(supplementary_keys, list) or not supplementary_keys
                    or any(not isinstance(key, str) or not key.strip()
                           or key not in versions
                           or key == row['EvidenceVersionKey']
                           for key in supplementary_keys)
                    or len(supplementary_keys) != len(set(supplementary_keys))):
                raise ValueError('Supplementary evidence must be identified')
        if row['Decision'] != 'unknown':
            _required_text(row, 'DecisionRef', 'ActorIdentityRef', 'DecidedAt')
            _date(row['DecidedAt'], 'DecidedAt')
            if not fixture_only and row.get('ActorVerified') is not True:
                raise ValueError('Reuse decision actor is not verified')

    migration = package.get('migration', {})
    if (not isinstance(migration, dict)
            or migration.get('mode') != 'additive-conditional-only'
            or migration.get('preserveExistingKeys') is not True
            or migration.get('preserveHumanEdits') is not True
            or migration.get('preserveNativeVersionHistory') is not True
            or migration.get('rewriteExistingRecords') is not False):
        raise ValueError('Unsafe migration contract')

    return {
        'contractVersion': package['contractVersion'],
        'packageSha256': digest(package),
        'baseGraphSha256': base['graphSha256'],
        'counts': {'expectations': len(expectations), 'responsibilities': len(responsibilities),
                   'evidenceReviews': len(reviews), 'scopeReuse': len(reuse_keys)},
        'reviewDueCount': due_count,
        'responsibilityAsOf': as_of,
        'responsibilityStateCounts': responsibility_states,
        'activeAssignedResponsibilityKeys': sorted(active_assigned),
        'activeUnknownResponsibilityKeys': sorted(active_unknown),
        'actorAuthorityVerified': False,
        'reviewDueChangesOutcome': False,
        'scopeInheritance': False,
        'nativeWrites': 0,
        'fixtureOnly': fixture_only,
    }
