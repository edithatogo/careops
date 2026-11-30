"""Library-backed external catalogue contract. Offline; no native mutation or auth."""
from __future__ import annotations

import argparse
import hashlib
import json
import copy
import re
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.parse import parse_qs, urlencode, urlunsplit

from bs4 import BeautifulSoup
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry
if __package__:
    from .ppg_external_source_urls import official_source_url
else:
    from ppg_external_source_urls import official_source_url

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 8 * 1024 * 1024
HOST = 'www.safetyandquality.gov.au'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def official_url(value):
    return official_source_url(value)


def native_url(value, *, related=False, publication=None, document_uid=None):
    parsed = urlsplit(value)
    if (parsed.scheme != 'https' or not parsed.hostname or not parsed.hostname.endswith('.sharepoint.com')
            or parsed.username or parsed.password or parsed.port not in (None, 443)
            or parsed.fragment or any(ord(c) < 32 for c in value)):
        raise ValueError('Stable HTTPS SharePoint link required')
    if not related and parsed.query:
        raise ValueError('Stable original links cannot contain authentication/query parameters')
    if related:
        query = parse_qs(parsed.query)
        expected = ({'FilterField1': ['PublicationKey'], 'FilterValue1': [publication]}
                    if publication is not None else
                    {'FilterField1': ['DocumentUID'], 'FilterValue1': [document_uid]})
        if ('/Lists/' not in parsed.path or not parsed.path.endswith('.aspx')
                or not expected['FilterValue1'][0] or query != expected):
            raise ValueError('Exact publication or local-document navigation link required')


def filtered_list_url(list_url, field, value):
    """Return an exact SharePoint list filter URL for publication or PPG identity."""
    if field not in {'PublicationKey', 'DocumentUID', 'ReferringDocumentUID'} or not value:
        raise ValueError('Supported exact navigation filter required')
    parsed = urlsplit(list_url)
    if (parsed.scheme != 'https' or not parsed.hostname or not parsed.hostname.endswith('.sharepoint.com')
            or parsed.username or parsed.password or parsed.port not in (None, 443)
            or '/Lists/' not in parsed.path or not parsed.path.endswith('/AllItems.aspx')
            or parsed.query or parsed.fragment):
        raise ValueError('Stable SharePoint All Items view required')
    return urlunsplit((parsed.scheme, parsed.netloc, parsed.path,
                       urlencode({'FilterField1': field, 'FilterValue1': value}), ''))


def prepare_reference_records(local_references, local_catalogue, *, observed_at,
                              local_catalogue_url, external_catalogue_url):
    """Prepare proposed native Reference rows from the hash-bound local ledger.

    Literal matches remain Proposed. This function never creates an edition match
    from publication-only evidence and never accepts clinical applicability.
    """
    identities = {}
    for row in local_catalogue:
        uid = row.get('DocumentUID')
        item_id = row.get('ID', row.get('Id'))
        if not uid or type(item_id) is not int or item_id <= 0 or uid in identities:
            raise ValueError('Unique native local-catalogue identity and item ID required')
        identities[uid] = item_id
    occurrences = local_references.get('occurrences')
    if not isinstance(occurrences, list) or len(occurrences) != local_references.get('occurrenceCount'):
        raise ValueError('Reference occurrence denominator mismatch')
    records = []
    seen = set()
    for occurrence in occurrences:
        key = occurrence.get('key')
        uid = occurrence.get('documentUID')
        if not isinstance(key, str) or not key.startswith('reference:') or key in seen:
            raise ValueError('Stable unique reference occurrence key required')
        seen.add(key)
        if uid not in identities:
            raise ValueError('Reference source is absent from native local catalogue')
        text_hash = occurrence.get('textSHA256')
        original_hash = occurrence.get('originalSHA256')
        start, end = occurrence.get('start'), occurrence.get('end')
        if (not re.fullmatch(r'[a-f0-9]{64}', text_hash or '')
                or not re.fullmatch(r'[a-f0-9]{64}', original_hash or '')
                or type(start) is not int or type(end) is not int or end <= start
                or type(occurrence.get('page')) is not int or occurrence['page'] < 1
                or type(occurrence.get('line')) is not int or occurrence['line'] < 1
                or not occurrence.get('sourceVersion') or not occurrence.get('literal')):
            raise ValueError('Complete hash-bound citation provenance required')
        ppg_url = filtered_list_url(local_catalogue_url, 'DocumentUID', uid)
        candidates = sorted(set(occurrence.get('candidatePublicationKeys') or []))
        resolution = occurrence.get('resolution')
        pub = candidates[0] if resolution == 'publication-only' and len(candidates) == 1 else None
        if resolution == 'publication-only' and pub is None:
            raise ValueError('Publication-only candidate must identify one publication')
        if resolution != 'publication-only' and pub is not None:
            raise ValueError('Unsupported candidate promotion')
        related = filtered_list_url(external_catalogue_url, 'PublicationKey', pub) if pub else None
        locator = f"text-offset:{start}-{end};page:{occurrence['page']};line:{occurrence['line']}"
        records.append({
            'key': key, 'kind': 'Reference',
            'title': 'NSQHS reference occurrence ' + key.removeprefix('reference:')[:12],
            'issuer': 'Local PPG source', 'publicationKey': pub, 'editionKey': None,
            'frameworkKeys': [], 'sourceStatus': 'Unknown', 'role': 'Unclassified',
            'requiredCapture': False,
            'assertions': [{'field': 'citationOccurrence', 'value': occurrence['literal'],
                'sourceURL': ppg_url, 'sourceSHA256': text_hash, 'locator': locator,
                'observedAt': observed_at}],
            'data': {'referringDocumentUID': uid,
                'referringDocumentListItemId': identities[uid],
                'referringDocumentURL': ppg_url,
                'sourceVersion': occurrence['sourceVersion'],
                'originalSHA256': original_hash, 'textSHA256': text_hash,
                'start': start, 'end': end, 'page': occurrence['page'], 'line': occurrence['line'],
                'literal': occurrence['literal'], 'context': occurrence.get('context', ''),
                'matchMethod': occurrence.get('method'),
                'candidatePublicationKeys': candidates,
                'resolutionState': 'Proposed' if pub else 'Unresolved',
                'resolutionLevel': 'publication' if pub else 'unresolved',
                'editionKey': None,
                'editionResolution': occurrence.get('editionResolution', 'not-established'),
                'versionConflict': occurrence.get('versionConflict', False),
                'relatedRecordsURL': related,
                'clinicalApplicabilityAccepted': False}})
    return {'records': records, 'summary': {
        'occurrences': len(records),
        'publicationOnlyProposals': sum(r['publicationKey'] is not None for r in records),
        'unresolved': sum(r['publicationKey'] is None for r in records),
        'exactEditionMatches': sum(r['editionKey'] is not None for r in records),
        'nativeWrites': 0, 'clinicalApplicabilityAccepted': False}}


def prepare_exact_candidate_records(exact_ledger, local_references, local_catalogue,
                                    existing_records, *, observed_at,
                                    local_catalogue_url, external_catalogue_url):
    """Bind exact title/code findings to citation occurrences and keep resolution level explicit.

    Existing broad-scan references are reused only when their source identity and byte
    range overlap exactly. Other findings receive a separate hash-bound Reference row.
    Every outcome is a Proposed Resolution; no applicability decision is made here.
    """
    candidates = exact_ledger.get('occurrences')
    if not isinstance(candidates, list) or len(candidates) != sum(
            exact_ledger.get('summary', {}).get(k, 0) for k in (
                'resolvedExactPublicationTitleOccurrences', 'advisoryCodePublicationMatches',
                'actionCodeRegisterMatches')):
        raise ValueError('Exact-candidate denominator mismatch')
    local_by_uid = {row['DocumentUID']: row for row in local_catalogue
                    if row.get('DocumentUID') and type(row.get('ID', row.get('Id'))) is int}
    inspected_uids = {row.get('documentUID') for row in local_references.get('identityLedger', [])
                      if row.get('state') == 'all-retained-texts-inspected'}
    ref_index = {}
    initial_reference_keys = set()
    for ref in existing_records:
        if ref.get('kind') == 'Reference':
            d = ref['data']
            initial_reference_keys.add(ref['key'])
            ref_index.setdefault((d['referringDocumentUID'], d['originalSHA256'], d['textSHA256']), []).append(ref)
    record_index = {r['key']: r for r in existing_records}
    new_references, resolutions = [], []
    used_candidate_ids = set()
    overlap_counts = {'existing': 0, 'no_existing': 0, 'within_batch': 0, 'new': 0}
    for candidate in candidates:
        uid = candidate.get('sourceDocumentUID')
        original_hash, text_hash = candidate.get('originalSHA256'), candidate.get('textSHA256')
        start, end = candidate.get('offsetStart'), candidate.get('offsetEnd')
        literal, target = candidate.get('exactMatch'), candidate.get('target') or {}
        target_key, target_type = target.get('key'), target.get('type')
        edition_target = candidate.get('editionTarget')
        edition_key = edition_target.get('editionKey') if isinstance(edition_target, dict) else None
        if (uid not in local_by_uid or not re.fullmatch(r'[a-f0-9]{64}', original_hash or '')
                or not re.fullmatch(r'[a-f0-9]{64}', text_hash or '')
                or type(start) is not int or type(end) is not int or end <= start
                or type(candidate.get('lineNumber')) is not int or not literal
                or target_type not in {'Publication', 'Action'} or not target_key
                or uid not in inspected_uids
                or candidate.get('sourceVersion') != 'retained-sha256:' + original_hash):
            raise ValueError('Exact candidate lacks hash-bound local citation provenance')
        if candidate.get('applicabilityAccepted') is not False:
            raise ValueError('Exact-candidate ledger must not accept applicability')
        uid_refs = ref_index.get((uid, original_hash, text_hash), [])
        overlaps = [r for r in uid_refs if r['data']['start'] < end and start < r['data']['end']]
        initial_overlaps = [r for r in overlaps if r['key'] in initial_reference_keys]
        batch_overlaps = [r for r in overlaps if r['key'] not in initial_reference_keys]
        if len(initial_overlaps) > 1 or len(batch_overlaps) > 1:
            raise ValueError('Exact citation range overlaps multiple Reference identities')
        if initial_overlaps:
            ref = initial_overlaps[0]
            ref_key = ref['key']
            overlap_counts['existing'] += 1
        elif batch_overlaps:
            ref = batch_overlaps[0]
            ref_key = ref['key']
            overlap_counts['no_existing'] += 1
            overlap_counts['within_batch'] += 1
        else:
            overlap_counts['no_existing'] += 1
            raw_key = '\0'.join((uid, original_hash, text_hash, str(start), str(end))).encode()
            ref_key = 'reference:' + digest(raw_key)
            if ref_key in record_index:
                raise ValueError('Exact citation Reference identity already exists outside overlap')
            row = local_by_uid[uid]
            item_id = row.get('ID', row.get('Id'))
            ppg_url = filtered_list_url(local_catalogue_url, 'DocumentUID', uid)
            ref = {'key': ref_key, 'kind': 'Reference',
                'title': 'NSQHS exact citation ' + ref_key.removeprefix('reference:')[:12],
                'issuer': 'Local PPG source', 'publicationKey': None, 'editionKey': None,
                'frameworkKeys': [], 'sourceStatus': 'Unknown', 'role': 'Unclassified',
                'requiredCapture': False,
                'assertions': [{'field': 'citationOccurrence', 'value': literal,
                    'sourceURL': ppg_url, 'sourceSHA256': text_hash,
                    'locator': f'text-offset:{start}-{end};page:unresolved;line:{candidate["lineNumber"]}',
                    'observedAt': observed_at}],
                'data': {'referringDocumentUID': uid, 'referringDocumentListItemId': item_id,
                    'referringDocumentURL': ppg_url, 'sourceVersion': candidate['sourceVersion'],
                    'originalSHA256': original_hash, 'textSHA256': text_hash,
                    'start': start, 'end': end, 'page': None, 'line': candidate['lineNumber'],
                    'literal': literal, 'context': candidate.get('context', ''),
                    'matchMethod': candidate.get('matchKind'), 'candidatePublicationKeys': [],
                    'resolutionState': 'Proposed', 'resolutionLevel': 'unresolved',
                    'editionKey': None, 'editionResolution': 'not-established-by-literal-match',
                    'versionConflict': False, 'relatedRecordsURL': None,
                    'clinicalApplicabilityAccepted': False}}
            new_references.append(ref)
            record_index[ref_key] = ref
            ref_index.setdefault((uid, original_hash, text_hash), []).append(ref)
            overlap_counts['new'] += 1

        publication_key = target_key if target_type == 'Publication' else None
        level = ('action' if target_type == 'Action' else 'edition' if edition_key else 'publication')
        if target_type == 'Publication' and record_index.get(target_key, {}).get('kind') != 'Publication':
            raise ValueError('Exact publication candidate is not in the catalogue')
        if edition_key:
            edition = record_index.get(edition_key)
            if (not isinstance(edition_target, dict) or not edition_target.get('basis')
                    or target_type != 'Publication' or not edition or edition.get('kind') != 'Edition'
                    or edition.get('publicationKey') != publication_key):
                raise ValueError('Exact edition candidate is absent or belongs to another publication')
        if target_type == 'Action' and edition_key:
            raise ValueError('Action target cannot be promoted to an edition match')
        ppg_url = filtered_list_url(local_catalogue_url, 'DocumentUID', uid)
        related = (filtered_list_url(external_catalogue_url, 'PublicationKey', publication_key)
                   if publication_key else None)
        assertion = {'field': 'exactCitationResolution', 'value': literal,
            'sourceURL': ppg_url, 'sourceSHA256': text_hash,
            'locator': f'text-offset:{start}-{end};line:{candidate["lineNumber"]};match:{candidate["matchKind"]}',
            'observedAt': observed_at}
        resolution_identity = '\0'.join((uid, original_hash, text_hash, str(start), str(end),
            target_key, str(edition_key or ''), level, str(candidate.get('matchKind') or ''),
            str(candidate.get('status') or ''))).encode()
        key = 'resolution:' + digest(resolution_identity)
        if key in used_candidate_ids or key in record_index:
            raise ValueError('Duplicate exact-candidate resolution identity')
        used_candidate_ids.add(key)
        resolutions.append({'key': key, 'kind': 'Resolution',
            'title': f'{level.title()} match: {literal[:160]}',
            'issuer': 'Local PPG source', 'publicationKey': publication_key,
            'editionKey': edition_key if level == 'edition' else None,
            'frameworkKeys': [], 'sourceStatus': 'Unknown', 'role': 'Unclassified',
            'requiredCapture': False, 'assertions': [assertion],
            'data': {'referringDocumentUID': uid, 'referringDocumentURL': ppg_url,
                'referenceKey': ref_key, 'sourceVersion': candidate['sourceVersion'],
                'originalSHA256': original_hash, 'textSHA256': text_hash,
                'start': start, 'end': end, 'line': candidate['lineNumber'],
                'literal': literal, 'context': candidate.get('context', ''),
                'matchKind': candidate.get('matchKind'), 'level': level,
                'targetKey': edition_key or target_key, 'publicationCandidateKey': publication_key,
                'targetType': target_type, 'targetTitle': target.get('title'),
                'resolutionStatus': candidate.get('status'),
                'editionCandidateKey': edition_key,
                'editionEvidenceBasis': edition_target.get('basis') if edition_key else None,
                'pageResolution': 'not-recorded-in-exact-ledger',
                'relatedRecordsURL': related, 'clinicalApplicabilityAccepted': False}})
    return {'references': new_references, 'resolutions': resolutions,
        'summary': {'exactCandidates': len(resolutions),
            'existingReferenceMatches': overlap_counts['existing'],
            'candidateSpansWithoutExistingReference': overlap_counts['no_existing'],
            'reusedWithinBatch': overlap_counts['within_batch'],
            'newReferences': overlap_counts['new'],
            'publicationMatches': sum(r['data']['level'] == 'publication' for r in resolutions),
            'editionMatches': sum(r['data']['level'] == 'edition' for r in resolutions),
            'actionMatches': sum(r['data']['level'] == 'action' for r in resolutions),
            'nativeWrites': 0, 'clinicalApplicabilityAccepted': False}}


def page_inventory(raw, url):
    """Keep link occurrences, including repeated URLs; never mint publication IDs."""
    official_url(url)
    if not isinstance(raw, bytes) or not 0 < len(raw) <= MAX_BYTES:
        raise ValueError('Bounded HTML bytes required')
    text = raw.decode('utf-8-sig')
    if '\x00' in text:
        raise ValueError('NUL HTML refused')
    soup = BeautifulSoup(text, 'html.parser')
    main = soup.find('main')
    if main is None or not main.find(['h1', 'h2']):
        raise ValueError('Expected publisher main content required')
    entries, outside = [], []
    for i, link in enumerate(main.find_all('a', href=True)):
        target = urljoin(url, link['href'])
        u = urlsplit(target)
        if u.fragment or u.scheme != 'https' or u.hostname != HOST:
            outside.append(dict(occurrence=i, rawHref=link['href'], label=link.get_text(' ', strip=True),
                                reason='Outside selected same-origin publication-link scope'))
            continue
        official_url(target)
        label = link.get_text(' ', strip=True)
        if label:
            entries.append(dict(occurrence=i, url=target, rawHref=link['href'], label=label,
                                sourceURL=url, sourceSHA256=digest(raw)))
    return dict(sourceURL=url, sourceSHA256=digest(raw), occurrences=entries,
                outsideSelectedScope=outside,
                text=main.get_text(' ', strip=True))


def validate(bundle, known_frameworks=(), capture_root=None):
    if not {'date-time', 'uri'} <= FormatChecker.checkers.keys():
        raise RuntimeError('Hash-locked jsonschema format profile required')
    schema = json.loads((ROOT / 'config/external-publication.schema.json').read_text())
    # No remote schema retrieval: the checked-in schema has only local references.
    validator = Draft202012Validator(schema, format_checker=FormatChecker(), registry=Registry())
    validator.validate(bundle)
    records = bundle['records']
    index = {r['key']: r for r in records}
    if len(index) != len(records):
        raise ValueError('Duplicate external record identity')
    c = bundle['coverage']
    if c['collectionEntries'] != c['included'] + c['excluded'] + c['unresolved']:
        raise ValueError('Collection denominator does not reconcile')
    if c['fullCollectionComplete'] and c['unresolved']:
        raise ValueError('Unresolved collection cannot be complete')
    frameworks = set(known_frameworks)
    for r in records:
        if not set(r['frameworkKeys']) <= frameworks:
            raise ValueError('Unknown existing framework key')
        for a in r['assertions']:
            if r['kind'] in {'Reference', 'Resolution'}:
                native_url(a['sourceURL'], related=True,
                           document_uid=r['data'].get('referringDocumentUID'))
            else:
                official_url(a['sourceURL'])
        data = r['data']
        if data.get('sourceURL'):
            official_url(data['sourceURL'])
        if data.get('nativeURL'):
            native_url(data['nativeURL'])
        if data.get('relatedRecordsURL'):
            native_url(data['relatedRecordsURL'], related=True, publication=r['publicationKey'])
        if data.get('referringDocumentURL'):
            native_url(data['referringDocumentURL'], related=True,
                       document_uid=data.get('referringDocumentUID'))
        pub, edition = r['publicationKey'], r['editionKey']
        if r['kind'] == 'Publication' and (pub != r['key'] or edition is not None):
            raise ValueError('Publication identity must be edition-independent')
        if pub is not None and index.get(pub, {}).get('kind') != 'Publication':
            raise ValueError('Unknown publication endpoint')
        if r['kind'] == 'Edition':
            if not pub or edition != r['key']:
                raise ValueError('Edition must bind a publication and itself')
        elif edition is not None:
            e = index.get(edition)
            if not e or e['kind'] != 'Edition' or e['publicationKey'] != pub:
                raise ValueError('Cross-publication or unknown edition')
        if r['kind'] == 'Capture':
            data = r['data']
            if not pub or (not edition and data.get('editionResolution') != 'unverified'):
                raise ValueError('Capture requires a publication and explicit edition resolution')
            if (not isinstance(data.get('sha256'), str) or len(data['sha256']) != 64
                    or any(x not in '0123456789abcdef' for x in data['sha256'])
                    or type(data.get('bytes')) is not int or data['bytes'] <= 0):
                raise ValueError('Capture hash and size required')
            official_url(data['sourceURL'])
            if capture_root is not None:
                root = Path(capture_root).resolve()
                path = root / data['file']
                if (path.is_symlink() or not path.is_file() or root not in path.resolve().parents
                        or any(p.is_symlink() for p in path.parents if p != root and root in p.parents)):
                    raise ValueError('Capture must be a regular file inside the pinned root')
                if path.stat().st_size != data['bytes'] or data['bytes'] > 128 * 1024 * 1024:
                    raise ValueError('Capture original bytes differ or exceed bounds')
                raw = path.read_bytes()
                if len(raw) != data['bytes'] or digest(raw) != data['sha256']:
                    raise ValueError('Capture original bytes differ')
        if r['kind'] == 'Resolution':
            ref = index.get(r['data'].get('referenceKey'))
            data = r['data']
            if (not ref or ref['kind'] != 'Reference'
                    or data.get('referringDocumentUID') != ref['data'].get('referringDocumentUID')
                    or data.get('originalSHA256') != ref['data'].get('originalSHA256')
                    or data.get('textSHA256') != ref['data'].get('textSHA256')
                    or type(data.get('start')) is not int or type(data.get('end')) is not int
                    or data['start'] >= ref['data']['end'] or ref['data']['start'] >= data['end']):
                raise ValueError('Unknown reference occurrence')
            level = data.get('level')
            if level == 'publication' and (edition is not None or pub != data.get('targetKey')
                    or data.get('targetType') != 'Publication'
                    or data.get('publicationCandidateKey') != pub
                    or data.get('editionCandidateKey') is not None):
                raise ValueError('Publication-only resolution cannot select an edition')
            if level == 'edition' and (not edition or edition != data.get('targetKey')
                    or edition != data.get('editionCandidateKey')
                    or data.get('targetType') != 'Publication'
                    or data.get('publicationCandidateKey') != pub):
                raise ValueError('Edition resolution must bind its exact edition target')
            if level == 'action' and (pub is not None or edition is not None
                    or data.get('targetType') != 'Action'
                    or not re.fullmatch(r'[a-z0-9][a-z0-9:._-]{0,199}', data.get('targetKey') or '')
                    or data.get('publicationCandidateKey') is not None
                    or data.get('editionCandidateKey') is not None):
                raise ValueError('Action resolution must remain separate from publication and edition identities')
            if level not in {'publication', 'edition', 'action'}:
                raise ValueError('Resolution level must be explicit')
        if r['kind'] == 'Reference':
            data = r['data']
            if (not data.get('referringDocumentUID')
                    or not data.get('sourceVersion')
                    or not re.fullmatch(r'[a-f0-9]{64}', data.get('originalSHA256', ''))
                    or not re.fullmatch(r'[a-f0-9]{64}', data.get('textSHA256', ''))
                    or type(data.get('start')) is not int or type(data.get('end')) is not int
                    or data['end'] <= data['start'] or not data.get('literal')
                    or data.get('editionKey') is not None):
                raise ValueError('Hash-bound local reference provenance required')
            candidates = data.get('candidatePublicationKeys', [])
            if r['publicationKey'] is not None and r['publicationKey'] not in candidates:
                raise ValueError('Reference publication must remain an evidenced candidate')
            if r['editionKey'] is not None:
                raise ValueError('Local literal reference cannot infer an exact edition')
        if r['data'].get('clinicalApplicabilityAccepted', False) is not False:
            raise ValueError('Source ingestion cannot accept clinical applicability')
    return dict(records=len(records), kinds={k: sum(r['kind'] == k for r in records)
                 for k in sorted({r['kind'] for r in records})}, coverage=c)


def payloads(bundle, known_frameworks=(), capture_root=None):
    validate(bundle, known_frameworks, capture_root)
    return [dict(Title=r['title'][:255], RecordKey=r['key'], RecordKind=r['kind'],
                 PublicationKey=r['publicationKey'], EditionKey=r['editionKey'],
                 ReferringDocumentUID=r['data'].get('referringDocumentUID'),
                 Issuer=r['issuer'], SourceStatus=r['sourceStatus'], SourceRole=r['role'],
                 TrancheKey=bundle['tranche'], RecordJSON=canonical(r),
                 PayloadSHA256=digest(canonical(r).encode()), ReviewState='Proposed',
                 OfficialURL=(None if r['kind'] in {'Reference', 'Resolution'} else
                              r['data'].get('sourceURL') or r['assertions'][0]['sourceURL']),
                 EvidenceURL=r['data'].get('nativeURL') or r['data'].get('referringDocumentURL'),
                 RelatedRecordsURL=r['data'].get('relatedRecordsURL'))
            for r in bundle['records']]


def snapshot(bundle, native_rows, capture_root, known_frameworks=()):
    """Bind native current-row readback and downloaded originals into one export."""
    expected = payloads(bundle, known_frameworks, capture_root)
    index = {r['RecordKey']: r for r in native_rows}
    if len(index) != len(native_rows) or len(index) != len(expected):
        raise ValueError('Native population count/key mismatch')
    for row in expected:
        actual = index.get(row['RecordKey'], {})
        if any(actual.get(k) != value for k, value in row.items()):
            raise ValueError('Native row drift; preserve edits before export')
    return dict(exportVersion=1, bundle=copy.deepcopy(bundle),
                nativeRecords=copy.deepcopy(native_rows),
                knownFrameworkKeys=list(known_frameworks))


def reconstruct(export, downloaded_root, bindings=None):
    """Verify downloaded bytes before rebinding into an isolated recovery target.

    Native item IDs/times remain provenance in the export, not fabricated history.
    No old source/edition assertion or human state is changed.
    """
    if export.get('exportVersion') != 1:
        raise ValueError('Unknown export contract')
    original = export['bundle']
    snapshot(original, export['nativeRecords'], downloaded_root, export['knownFrameworkKeys'])
    result = copy.deepcopy(original)
    if bindings is not None:
        for key in ['folderURL', 'listURL']:
            parsed = urlsplit(bindings[key])
            if (parsed.scheme != 'https' or not parsed.hostname.endswith('.sharepoint.com')
                    or parsed.username or parsed.password or parsed.query or parsed.fragment):
                raise ValueError('Explicit isolated SharePoint recovery bindings required')
        for r in result['records']:
            data = r['data']
            if data.get('nativeURL'):
                data['originNativeURL'] = data['nativeURL']
                data['nativeURL'] = bindings['folderURL'].rstrip('/') + '/ECR-' + data['file']
            if r['publicationKey']:
                data['relatedRecordsURL'] = (bindings['listURL'] + '?FilterField1=PublicationKey&FilterValue1='
                    + r['publicationKey'].replace(':', '%3A'))
    validate(result, export['knownFrameworkKeys'], downloaded_root)
    return result


def write_new(path, value):
    with Path(path).open('x', encoding='utf-8') as f:
        f.write(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('command', choices=['validate', 'payloads', 'inventory', 'compare', 'snapshot', 'reconstruct'])
    p.add_argument('--input', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--frameworks', type=Path)
    p.add_argument('--capture-root', type=Path)
    p.add_argument('--url')
    p.add_argument('--previous', type=Path)
    p.add_argument('--native-rows', type=Path)
    p.add_argument('--bindings', type=Path)
    a = p.parse_args()
    if a.command == 'inventory':
        result = page_inventory(a.input.read_bytes(), a.url)
    elif a.command == 'snapshot':
        result = snapshot(json.loads(a.input.read_text()), json.loads(a.native_rows.read_text()),
                          a.capture_root, json.loads(a.frameworks.read_text()))
    elif a.command == 'reconstruct':
        result = reconstruct(json.loads(a.input.read_text()), a.capture_root,
                             json.loads(a.bindings.read_text()) if a.bindings else None)
    elif a.command == 'compare':
        old = json.loads(a.previous.read_text())
        new = json.loads(a.input.read_text())
        result = changes(old, new)
    else:
        frameworks = json.loads(a.frameworks.read_text()) if a.frameworks else []
        b = json.loads(a.input.read_text())
        result = (validate(b, frameworks, a.capture_root) if a.command == 'validate'
                  else payloads(b, frameworks, a.capture_root))
    write_new(a.output, result)


def changes(old, new):
    """No missing observation or changed bytes automatically withdraws an edition."""
    if not isinstance(old, dict) or not isinstance(new, dict):
        raise ValueError('Keyed observation snapshots required')
    if any(v is not None and not isinstance(v, dict) for v in [*old.values(), *new.values()]):
        raise ValueError('Observation entries must be objects or explicit missing values')
    def facts(value):
        # Capture clocks and HTTP metadata are not publication changes by themselves.
        return {k: v for k, v in value.items()
                if k not in {'observedAt', 'observedAtUtc', 'at', 'lastVerifiedAt', 'headers', 'httpHeaders'}}
    results = []
    for key in sorted(old.keys() | new.keys()):
        previous, current = old.get(key), new.get(key)
        state = ('not_observed' if current is None else 'retrieval_failed_baseline_held'
                 if current.get('error') else 'new_candidate' if previous is None
                 else 'unchanged' if facts(previous) == facts(current) else 'changed_review_required')
        results.append(dict(key=key, state=state, baselinePromoted=False,
                            applicabilityAccepted=False))
    return results


if __name__ == '__main__':
    main()
