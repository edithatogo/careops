"""Prepare QH HHS-directive index metadata without opening linked documents.

Offline parser/CLI. Public HTTP collection is a separate, explicitly bounded
operation. This command does not authenticate, write native records or resolve
publication identity, editions or local applicability. Apache-2.0.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime
import hashlib
import json
from pathlib import Path
from urllib.parse import parse_qs, urljoin, urlsplit

from bs4 import BeautifulSoup

if __package__:
    from .ppg_external_source_urls import policy_directory_url
else:
    from ppg_external_source_urls import policy_directory_url
HEADERS = ['Title', 'Document type', 'Document number', 'Applies to', 'Topic']
FIELDS = ['title', 'documentType', 'documentNumber', 'publisherStatedAppliesTo', 'topic']


def text(node):
    return ' '.join(node.get_text(' ', strip=True).split())


def parse_index(raw, receipt, *, directory_url=None):
    """Account for every selected table row; do not infer missing metadata."""
    index = policy_directory_url(directory_url) + '/health-service-directives'
    if receipt.get('requestedURL') != index or receipt.get('finalURL') != index or receipt.get('status') != 200:
        raise ValueError('Exact successful QH index receipt required')
    if not isinstance(raw, bytes) or not 0 < len(raw) <= 8 * 1024 * 1024:
        raise ValueError('Bounded nonempty index bytes required')
    digest = hashlib.sha256(raw).hexdigest()
    if receipt.get('sha256') != digest or receipt.get('bytes') != len(raw):
        raise ValueError('Index byte receipt differs')
    if not str(receipt.get('headers', {}).get('Content-Type', '')).startswith('text/html'):
        raise ValueError('HTML index response required')
    observed = datetime.fromisoformat(receipt['observedAt'].replace('Z', '+00:00'))
    if observed.tzinfo is None:
        raise ValueError('Observation timezone required')
    soup = BeautifulSoup(raw, 'html.parser')
    main = soup.find('main')
    if (b'</html>' not in raw.lower() or main is None or main.find('h1') is None
            or text(main.find('h1')) != 'Health service directives'):
        raise ValueError('Missing, truncated or changed QH index structure')
    tables = [t for t in main.find_all('table')
              if [text(th) for th in t.select('thead th')] == HEADERS]
    if len(tables) != 1 or len(tables[0].find_all('tbody', recursive=False)) != 1:
        raise ValueError('Exactly one known directive table required')
    table = tables[0]
    candidates = []
    for ordinal, row in enumerate(table.find('tbody').find_all('tr', recursive=False), 1):
        cells = row.find_all('td', recursive=False)
        if len(cells) != len(FIELDS) or any(c.has_attr('rowspan') or c.has_attr('colspan') for c in cells):
            raise ValueError('Changed directive table row layout')
        values = {name: text(cell) or None for name, cell in zip(FIELDS, cells)}
        links = [{'rawHref': a['href'], 'observedURL': urljoin(index, a['href']),
                  'label': text(a)} for a in cells[0].find_all('a', href=True)]
        identifier = values['documentNumber']
        # Source-entry keys are observation identities, never PublicationKeys.
        key = 'qh-directive-entry:' + (identifier if identifier else digest + ':' + str(ordinal))
        candidates.append({
            'sourceEntryKey': key, 'ordinal': ordinal, 'observedFields': values,
            'fieldEvidence': {name: {'value': value, 'state': 'observed' if value is not None else 'not-stated-in-index',
                                      'sourceURL': index, 'sourceSHA256': digest,
                                      'observedAt': receipt['observedAt'],
                                      'locator': f'table/tbody/tr[{ordinal}]/td[{position}]'}
                              for position, (name, value) in enumerate(values.items(), 1)},
            'observedLinks': links,
            'linkEvidence': {'sourceURL': index, 'sourceSHA256': digest,
                             'observedAt': receipt['observedAt'], 'locator': f'table/tbody/tr[{ordinal}]/td[1]/a'},
            'publicationKey': None, 'editionKey': None, 'issuerIdentity': None,
            'edition': None, 'publicationDate': None, 'effectiveDate': None,
            'reviewDate': None, 'withdrawalDate': None, 'publisherStatus': None,
            'requiredRepresentations': None, 'rightsReuseBasis': None,
            'metadataDisposition': 'source-index-candidate-only',
            'unknownFieldReason': 'Not established by this index; later qualified source evidence required',
            'clinicalApplicabilityAccepted': False, 'identityAccepted': False,
        })
    if not candidates:
        raise ValueError('Empty directive collection is not a complete snapshot')
    numbers = Counter(r['observedFields']['documentNumber'] for r in candidates
                      if r['observedFields']['documentNumber'] is not None)
    for row in candidates:
        if row['observedFields']['documentNumber'] is None:
            row['metadataDisposition'] = 'held-missing-official-identifier'
        elif numbers[row['observedFields']['documentNumber']] > 1:
            row['metadataDisposition'] = 'held-duplicate-official-identifier'
            row['sourceEntryKey'] = f'qh-directive-observation:{digest}:{row["ordinal"]}'
        if len(row['observedLinks']) != 1:
            row['linkState'] = 'missing-or-ambiguous-index-links'
        else:
            u = urlsplit(row['observedLinks'][0]['observedURL'])
            row['linkState'] = ('official-QH-link-observation-only' if u.scheme == 'https'
                                and u.hostname == urlsplit(index).hostname and not u.username
                                and not u.password and u.port in (None, 443) else 'held-unqualified-link')
    pagination = []
    for a in main.find_all('a', href=True):
        url = urljoin(index, a['href'])
        if (set(parse_qs(urlsplit(url).query)) & {'page', 'pagenum', 'offset', 'cursor'}
                or set(a.get('rel', [])) & {'next', 'prev'}):
            pagination.append(url)
    pagers = main.select('.pagination, .pager, [data-drupal-views-infinite-scroll-pager]')
    return {
        'version': 1, 'sourceURL': index, 'sourceSHA256': digest, 'observedAt': receipt['observedAt'],
        'scope': 'All rows in the captured official HHS-directive table, including linked implementation rows',
        'entries': candidates, 'entryCount': len(candidates),
        'documentTypes': dict(Counter(r['observedFields']['documentType'] for r in candidates)),
        'duplicateIdentifiers': sorted(k for k, n in numbers.items() if n > 1),
        'paginationLeads': sorted(set(pagination)), 'unresolvedPagerElements': len(pagers),
        'capturedTableEnumerationComplete': not pagination and not pagers,
        'publisherDeclaredTotal': None, 'completeQHPublicationUniverse': False,
        'referenceScope': {'state': 'no-qualified-QH-occurrence-denominator-supplied',
                           'inspectedReferences': None, 'completeReferenceCoverage': False},
        'nativeWrites': 0, 'linkedDocumentRequests': 0, 'metadataMilestonePassed': False,
    }


def reconcile_index(baseline_raw, baseline_receipt, *, raw=None, receipt=None, failure=None, directory_url=None):
    """Prepare review leads only; failed/incomplete/older polls hold the baseline."""
    directory_url = policy_directory_url(directory_url)
    index = directory_url + '/health-service-directives'
    baseline = parse_index(baseline_raw, baseline_receipt, directory_url=directory_url)
    if not baseline['capturedTableEnumerationComplete']:
        raise ValueError('Complete qualified baseline required')
    result = {'baselineSHA256': baseline['sourceSHA256'], 'baselineAdvanced': False,
              'candidateSnapshotSHA256': None, 'reviewLeads': [], 'nativeWrites': 0,
              'catalogueStatusChanges': 0, 'identityEditionApplicabilityAccepted': False}
    if failure is not None:
        if raw is not None or receipt is not None or failure.get('requestedURL') != index:
            raise ValueError('One exact failed poll without success bytes required')
        return {**result, 'state': 'held-retrieval-failure', 'failure': failure}
    if not isinstance(raw, bytes) or not isinstance(receipt, dict):
        return {**result, 'state': 'held-invalid-snapshot', 'reason': 'Missing bytes or receipt'}
    try:
        current = parse_index(raw, receipt, directory_url=directory_url)
    except (ValueError, KeyError, TypeError) as error:
        return {**result, 'state': 'held-invalid-snapshot', 'reason': str(error)}
    if not current['capturedTableEnumerationComplete']:
        return {**result, 'state': 'held-incomplete-snapshot'}
    if datetime.fromisoformat(current['observedAt'].replace('Z', '+00:00')) < datetime.fromisoformat(baseline['observedAt'].replace('Z', '+00:00')):
        return {**result, 'state': 'held-out-of-order-snapshot'}
    if current['sourceSHA256'] == baseline['sourceSHA256']:
        return {**result, 'state': 'unchanged'}
    before = {e['sourceEntryKey']: e for e in baseline['entries']}
    after = {e['sourceEntryKey']: e for e in current['entries']}
    leads = [{'sourceEntryKey': k, 'kind': 'addition-observed'} for k in sorted(after.keys() - before.keys())]
    leads += [{'sourceEntryKey': k, 'kind': 'apparent-removal-not-withdrawal'} for k in sorted(before.keys() - after.keys())]
    for key in sorted(before.keys() & after.keys()):
        for field in ['observedFields', 'observedLinks']:
            if before[key][field] != after[key][field]:
                leads.append({'sourceEntryKey': key, 'kind': field + '-changed-review-only',
                              'before': before[key][field], 'after': after[key][field]})
    return {**result, 'state': 'changed-bytes-review-only', 'reviewLeads': leads,
            'candidateSnapshotSHA256': current['sourceSHA256']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', type=Path, required=True)
    parser.add_argument('--receipt', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = parse_index(args.html.read_bytes(), json.loads(args.receipt.read_bytes()))
    with args.output.open('x', encoding='utf-8') as handle:
        json.dump(result, handle, indent=2, ensure_ascii=False)
        handle.write('\n')


if __name__ == '__main__':
    main()
