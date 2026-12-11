"""Apache-2.0. Offline QH directory/index observations, never policy review."""
from collections import Counter
from datetime import datetime
import hashlib
import json
import re

if __package__:
    from .ppg_external_source_urls import policy_directory_url
else:
    from ppg_external_source_urls import policy_directory_url

HEADERS = ['Domain', 'Sub-domain', 'Document Type', 'Scope', 'Document Title', 'Document ID']
FIELDS = ['domain', 'subdomain', 'documentType', 'publisherScope', 'title', 'documentIdentifier']
DEFAULTS = {'Select Domain', 'Select Sub-domain', 'Select Document Type', 'Select Scope'}


def normalized(value):
    return ' '.join(value.split())


def evidence(raw, expected_hash, url, kind, title):
    if (not isinstance(raw, bytes) or not 0 < len(raw) <= 8 * 1024 * 1024
            or hashlib.sha256(raw).hexdigest() != expected_hash):
        raise ValueError('Exact bounded derived evidence bytes required')
    data = json.loads(raw)
    if (not isinstance(data, dict) or data.get('url') != url
            or data.get('evidenceKind') != kind or data.get('title') != title):
        raise ValueError('Exact source, evidence kind and publisher heading required')
    if datetime.fromisoformat(data['observedAt'].replace('Z', '+00:00')).tzinfo is None:
        raise ValueError('Observation timezone required')
    return data


def policy_inventory(raw, expected_hash, *, directory_url=None):
    index = policy_directory_url(directory_url) + '/doh-policy'
    data = evidence(raw, expected_hash, index, 'browser-visible-DOM-index-not-HTTP-body',
                    'Department of Health policies')
    if data.get('headers') != HEADERS:
        raise ValueError('Changed policy-index columns')
    filters = data.get('visibleSelects', [])
    defaults = [f for f in filters if f.get('selectedLabel') in DEFAULTS]
    lengths = [f for f in filters if f.get('id') == 'dt-length-0']
    if (len(defaults) != 4 or {f['selectedLabel'] for f in defaults} != DEFAULTS
            or any(f.get('value') != '' for f in defaults) or len(filters) != 5
            or len(lengths) != 1 or lengths[0].get('value') != '-1'
            or data.get('pageLength') != '-1' or data.get('tableSearch') != ''):
        raise ValueError('Unfiltered All-rows view required')
    count = re.fullmatch(r'Showing:\s*1-(\d+) of\s*(\d+) entries', data.get('displayedCount', ''))
    rows = data.get('rows')
    if (not isinstance(rows, list) or not rows or not count
            or int(count[1]) != len(rows) or int(count[2]) != len(rows)):
        raise ValueError('Publisher total and every visible row must reconcile')
    observations = []
    for ordinal, row in enumerate(rows, 1):
        if (len(row.get('cells', [])) != 6 or not all(isinstance(v, str) for v in row['cells'])
                or not isinstance(row.get('links'), list)):
            raise ValueError('Changed row layout or missing offered-link inventory')
        fields = dict(zip(FIELDS, (normalized(v) or None for v in row['cells'])))
        scope = fields['publisherScope']
        selected = scope in {'HHS', 'HHS/DoH'}
        observations.append({
            'observationKey': f'qh-policy-index:{expected_hash}:{ordinal}', 'ordinal': ordinal,
            'observedFields': fields, 'observedLinks': row['links'],
            'disposition': ('selected-HHS-labelled-metadata-candidate' if selected else
                            'held-reference-or-scope-evidence-needed'),
            'selectionEvidence': 'Literal publisher Scope cell only; not local applicability',
            'fieldEvidence': {name: {'value': value, 'sourceURL': index,
                                   'evidenceKind': data['evidenceKind'], 'evidenceSHA256': expected_hash,
                                   'observedAt': data['observedAt'],
                                   'locator': f'visible-table/tr[{ordinal}]/td[{column}]'}
                              for column, (name, value) in enumerate(fields.items(), 1)},
            'publicationKey': None, 'editionKey': None, 'identityAccepted': False,
            'issuerIdentity': None, 'requiredRepresentations': None, 'rightsReuseBasis': None,
            'clinicalApplicabilityAccepted': False,
        })
    identifiers = Counter(o['observedFields']['documentIdentifier'] for o in observations)
    for observation in observations:
        identifier = observation['observedFields']['documentIdentifier']
        if identifier is None or identifiers[identifier] > 1:
            observation['disposition'] = 'held-missing-or-duplicate-identifier'
    return {'sourceURL': index, 'evidenceKind': data['evidenceKind'], 'evidenceSHA256': expected_hash,
            'observedAt': data['observedAt'], 'observations': observations,
            'counts': dict(Counter(o['disposition'] for o in observations)),
            'publisherScopeCounts': dict(Counter(o['observedFields']['publisherScope'] for o in observations)),
            'rowCount': len(rows), 'fieldObservationCount': 6 * len(rows),
            'capturedTableEnumerationComplete': True, 'completeT3SourceUniverse': False,
            'rawHTTPBodySHA256': None, 'HTTPStatus': None, 'policyOriginalRequests': 0, 'nativeWrites': 0}


def directory_inventory(raw, expected_hash, *, directory_url=None):
    root = policy_directory_url(directory_url)
    index = root + '/doh-policy'
    data = evidence(raw, expected_hash, root, 'browser-visible-DOM-directory-not-HTTP-body',
                    'Policies and standards')
    rows, seen = [], set()
    for ordinal, entry in enumerate(data['entries'], 1):
        if not entry.get('label') or not entry.get('url') or entry['url'] in seen:
            raise ValueError('Distinct labelled directory observations required')
        seen.add(entry['url'])
        alternatives = [v['url'] for v in data['navigationLinks']
                        if normalized(v['label']) == normalized(entry['label']) and v['url'] != entry['url']]
        state = ('selected-bounded-index-metadata' if entry['url'] == index else
                 'represented-by-T2-do-not-duplicate' if entry['url'] == root + '/health-service-directives' else
                 'directory-framework-control' if entry['url'] == root + '/framework' else
                 'held-membership-and-relevance-needed')
        rows.append({**entry, 'ordinal': ordinal, 'disposition': state,
                     'observedAlternativeNavigationURLs': sorted(set(alternatives)),
                     'alternativeURLIdentityAccepted': False, 'publicationKey': None, 'editionKey': None})
    if not rows or sum(r['disposition'] == 'selected-bounded-index-metadata' for r in rows) != 1:
        raise ValueError('Selected index missing from captured directory')
    return {'sourceURL': root, 'evidenceKind': data['evidenceKind'], 'evidenceSHA256': expected_hash,
            'observedAt': data['observedAt'], 'entries': rows, 'directoryEntries': len(rows),
            'completeT3SourceUniverse': False, 'rawHTTPBodySHA256': None, 'HTTPStatus': None}


def reconcile_policy_tables(before_raw, before_hash, *, after_raw=None, after_hash=None,
                            retrieval_failure=None, directory_url=None):
    """Prepare dated review leads; never advance a baseline or alter native state."""
    directory_url = policy_directory_url(directory_url)
    index = directory_url + '/doh-policy'
    before = policy_inventory(before_raw, before_hash, directory_url=directory_url)
    result = {'baselineEvidenceSHA256': before_hash, 'baselineAdvanced': False,
              'reviewLeads': [], 'nativeWrites': 0, 'catalogueStatusChanges': 0}
    if retrieval_failure is not None:
        if (after_raw is not None or after_hash is not None
                or retrieval_failure.get('requestedURL') != index):
            raise ValueError('One exact failed index poll without success evidence required')
        return {**result, 'state': 'held-retrieval-failure', 'failure': retrieval_failure}
    try:
        after = policy_inventory(after_raw, after_hash, directory_url=directory_url)
    except (ValueError, TypeError, KeyError) as error:
        return {**result, 'state': 'held-invalid-or-incomplete-snapshot', 'reason': str(error)}
    if datetime.fromisoformat(after['observedAt'].replace('Z', '+00:00')) < datetime.fromisoformat(before['observedAt'].replace('Z', '+00:00')):
        return {**result, 'state': 'held-out-of-order-snapshot'}
    # Compare observations, not wrapper timestamps or presumed publication identity.
    old = Counter(json.dumps({'fields': r['observedFields'], 'links': r['observedLinks']}, sort_keys=True)
                  for r in before['observations'])
    new = Counter(json.dumps({'fields': r['observedFields'], 'links': r['observedLinks']}, sort_keys=True)
                  for r in after['observations'])
    if old == new:
        return {**result, 'state': 'unchanged-visible-observations'}
    leads = [{'kind': 'new-or-changed-observation-review-only', 'observation': json.loads(r)}
             for r in sorted((new - old).elements())]
    leads += [{'kind': 'missing-or-changed-observation-not-withdrawal', 'observation': json.loads(r)}
              for r in sorted((old - new).elements())]
    return {**result, 'state': 'changed-observations-review-only', 'reviewLeads': leads}
