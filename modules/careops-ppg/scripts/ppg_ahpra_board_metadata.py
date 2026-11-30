"""Apache-2.0. Offline Ahpra/Medical Board index observations, not assessment."""
from collections import Counter
from datetime import datetime
import hashlib
import json

AH_INDEX = 'https://www.ahpra.gov.au/Registration/Registration-Standards'
AH_CODES = AH_INDEX + '/codes-guidelines'
MED_INDEX = 'https://www.medicalboard.gov.au/Registration-Standards'
MED_CODES = 'https://www.medicalboard.gov.au/Codes-Guidelines-Policies'
TITLES = {AH_INDEX: 'Registration Standards', AH_CODES: 'Codes and guidelines',
          MED_INDEX: 'Registration Standards', MED_CODES: 'Codes, Guidelines and Policies'}
SECTIONS = {
    MED_INDEX: {'Mandatory registration standards', 'Limited registration', 'General registration',
                'Specialist registration', 'Endorsement of registration for cosmetic surgery',
                'Endorsement of registration for acupuncture', 'Retired versions'},
    MED_CODES: {'Codes', 'Guidelines', 'Guidance', 'Position statements', 'Frameworks',
                'Policies', 'Retired versions'},
}


def normalized(value):
    return ' '.join(value.split())


def snapshot(raw, expected_hash):
    if (not isinstance(raw, bytes) or not 0 < len(raw) <= 8 * 1024 * 1024
            or hashlib.sha256(raw).hexdigest() != expected_hash):
        raise ValueError('Exact bounded derived source evidence required')
    data = json.loads(raw)
    if (not isinstance(data, dict) or data.get('url') not in TITLES
            or data.get('title') != TITLES[data['url']]
            or data.get('evidenceKind') != 'browser-visible-DOM-index-not-HTTP-body'):
        raise ValueError('Qualified index URL, heading and derived evidence kind required')
    if not isinstance(data.get('observedAt'), str):
        raise ValueError('Observation timestamp required')
    if datetime.fromisoformat(data['observedAt'].replace('Z', '+00:00')).tzinfo is None:
        raise ValueError('Observation timezone required')
    if data['url'] != AH_CODES and data.get('visibleSourceBodies') != 1:
        raise ValueError('Unique visible source body required; duplicate IDs are not a source boundary')
    return data


def board_directory(raw, expected_hash):
    data = snapshot(raw, expected_hash)
    if data['url'] == AH_INDEX:
        sections = data['sections']
        if [s['heading'] for s in sections] != ['Common registration standards',
                                               'Profession-specific registration standards',
                                               'Codes and guidelines']:
            raise ValueError('Complete known standards-directory sections required')
        links = sections[1]['links']
        shared_claim = sections[0]  # Preserve exact wording and exceptions, never make an adoption map.
    elif data['url'] == AH_CODES:
        if data.get('visibleBoardLists') != 1:
            raise ValueError('Unique visible Board list required, excluding page widgets')
        links, shared_claim = data['boardLinks'], None
    else:
        raise ValueError('Ahpra directory source required')
    if not links or sum(normalized(l['label']) == 'Medical' for l in links) != 1:
        raise ValueError('Nonempty Board directory with unique Medical selection required')
    medical_url = MED_INDEX if data['url'] == AH_INDEX else MED_CODES
    if next(l['url'] for l in links if normalized(l['label']) == 'Medical') != medical_url:
        raise ValueError('Medical directory target differs; qualify the observed route first')
    rows = [{'ordinal': i, 'observedLabel': l['label'], 'observedURL': l['url'],
             'rawHref': l.get('rawHref'), 'disposition': ('selected-Medical-source-index' if
             normalized(l['label']) == 'Medical' else 'held-Board-profession-reference-scope-needed'),
             'issuerIdentityAccepted': False, 'adoptionAccepted': False}
            for i, l in enumerate(links, 1)]
    return {'sourceURL': data['url'], 'observedAt': data['observedAt'], 'evidenceSHA256': expected_hash,
            'evidenceKind': data['evidenceKind'], 'boardLinkObservations': rows,
            'sharedStandardPublisherStatement': shared_claim, 'HTTPStatus': None,
            'rawHTTPBodySHA256': None, 'completeT4Scope': False}


def medical_table_inventory(raw, expected_hash):
    data = snapshot(raw, expected_hash)
    url = data['url']
    if url not in SECTIONS or {t.get('section') for t in data['tables']} != SECTIONS[url]:
        raise ValueError('Every known current and retired table section required')
    if len(data['tables']) != len(SECTIONS[url]):
        raise ValueError('Duplicate or missing table sections must be reconciled')
    rows = []
    for table_no, table in enumerate(data['tables'], 1):
        headers = [normalized(h) for h in table['headers']]
        if not headers or headers[0] not in {'Document', 'Document name'} or not table['rows']:
            raise ValueError('Changed or empty publisher document table')
        for row_no, row in enumerate(table['rows'], 1):
            cells = row['cells']
            if not cells or any(not isinstance(c.get('text'), str) or not isinstance(c.get('links'), list)
                                or type(c.get('colSpan')) is not int or c['colSpan'] < 1
                                or type(c.get('rowSpan')) is not int or c['rowSpan'] < 1 for c in cells):
                raise ValueError('Exact cell text, spans and offered links required')
            aligned = sum(c['colSpan'] for c in cells) == len(headers) and all(c['rowSpan'] == 1 for c in cells)
            observed_cells, column = [], 0
            for cell_no, cell in enumerate(cells, 1):
                observed_cells.append({**cell, 'headerBinding': headers[column:column+cell['colSpan']] if aligned else None,
                                       'sourceURL': url, 'evidenceKind': data['evidenceKind'],
                                       'evidenceSHA256': expected_hash, 'observedAt': data['observedAt'],
                                       'locator': f'visible-table[{table_no}]/tr[{row_no}]/cell[{cell_no}]'})
                column += cell['colSpan']
            rows.append({'observationKey': f'board-index:{expected_hash}:{table_no}:{row_no}',
                         'tableOrdinal': table_no, 'rowOrdinal': row_no, 'publisherSection': table['section'],
                         'titleCellText': cells[0]['text'], 'headers': headers, 'cells': observed_cells,
                         'columnBindingState': 'qualified-header-span' if aligned else 'held-ambiguous-grid',
                         'rowToPublicationCardinality': 'unverified', 'publicationKey': None, 'editionKey': None,
                         'itemIssuerIdentity': None, 'boardContext': 'Medical Board of Australia source index',
                         'sharedAdoptionAccepted': False, 'clinicalApplicabilityAccepted': False,
                         'requiredRepresentations': None, 'rightsReuseBasis': None})
    return {'sourceURL': url, 'observedAt': data['observedAt'], 'evidenceSHA256': expected_hash,
            'evidenceKind': data['evidenceKind'], 'tableCount': len(data['tables']), 'rows': rows,
            'rowCount': len(rows), 'sectionCounts': dict(Counter(r['publisherSection'] for r in rows)),
            'ambiguousGridRows': sum(r['columnBindingState'] != 'qualified-header-span' for r in rows),
            'offeredLinkObservations': sum(len(c['links']) for r in rows for c in r['cells']),
            'nonTableLinks': data['nonTableLinks'], 'HTTPStatus': None, 'rawHTTPBodySHA256': None,
            'documentCount': None, 'captureDenominator': None, 'originalDocumentRequests': 0}


def reconcile_medical_tables(before_raw, before_hash, *, after_raw=None, after_hash=None,
                             retrieval_failure=None):
    """Review-only changes; failed, malformed and older observations hold baseline."""
    before = medical_table_inventory(before_raw, before_hash)
    result = {'baselineEvidenceSHA256': before_hash, 'baselineAdvanced': False,
              'reviewLeads': [], 'nativeWrites': 0, 'acceptedIdentityEditionAdoptionChanges': 0}
    if retrieval_failure is not None:
        if (after_raw is not None or after_hash is not None
                or retrieval_failure.get('requestedURL') != before['sourceURL']):
            raise ValueError('One exact failed source poll without success evidence required')
        return {**result, 'state': 'held-retrieval-failure'}
    try:
        after = medical_table_inventory(after_raw, after_hash)
    except (ValueError, TypeError, KeyError) as error:
        return {**result, 'state': 'held-invalid-or-incomplete-snapshot', 'reason': str(error)}
    if after['sourceURL'] != before['sourceURL']:
        raise ValueError('Same source-index scope required')
    if datetime.fromisoformat(after['observedAt'].replace('Z', '+00:00')) < datetime.fromisoformat(before['observedAt'].replace('Z', '+00:00')):
        return {**result, 'state': 'held-out-of-order-snapshot'}
    def items(inventory):
        return Counter(json.dumps({'section': r['publisherSection'], 'headers': r['headers'],
                        'cells': [{k: c[k] for k in ['text', 'colSpan', 'rowSpan', 'links']} for c in r['cells']]},
                        sort_keys=True) for r in inventory['rows'])
    old, new = items(before), items(after)
    if old == new:
        return {**result, 'state': 'unchanged-observations'}
    leads = [{'kind': 'new-or-changed-source-row-review-only', 'observation': json.loads(v)}
             for v in sorted((new-old).elements())]
    leads += [{'kind': 'missing-or-changed-row-not-withdrawal', 'observation': json.loads(v)}
              for v in sorted((old-new).elements())]
    return {**result, 'state': 'changed-observations-review-only', 'reviewLeads': leads}
