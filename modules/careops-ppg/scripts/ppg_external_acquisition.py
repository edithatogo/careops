"""Validate bounded acquisition plans and original representation containers.

This module performs no network, authentication or native writes.
Project-owned code is licensed under Apache-2.0.
"""
from __future__ import annotations

import re
from datetime import datetime
from urllib.parse import urlsplit, unquote


def official_url(value):
    """T1 Commission source boundary; this planner never fetches the URL."""
    if not isinstance(value, str) or any(ord(c) < 32 for c in value):
        raise ValueError("Official HTTPS source URL required")
    u = urlsplit(value)
    if (u.scheme != "https" or u.hostname != "www.safetyandquality.gov.au"
            or u.username or u.password or u.port not in (None, 443) or u.fragment):
        raise ValueError("Official HTTPS source URL required")


def _evidence(value):
    if not isinstance(value, dict):
        raise ValueError('Source evidence required')
    official_url(value.get('sourceURL', ''))
    if not re.fullmatch(r'[a-f0-9]{64}', value.get('sourceSHA256', '')):
        raise ValueError('Source hash required')
    if not value.get('locator') or not value.get('observedAt'):
        raise ValueError('Source locator and observation time required')
    try:
        observed = datetime.fromisoformat(value['observedAt'].replace('Z', '+00:00'))
    except (TypeError, ValueError):
        raise ValueError('Qualified observation timestamp required') from None
    if observed.tzinfo is None:
        raise ValueError('Qualified observation timezone required')


def validate_acquisition_matrix(matrix, records, *, expected_targets, no_retrieval_ids):
    """Unknown edition is permissible; unknown publication/permission is not.

    `expected_targets` and `no_retrieval_ids` come from the preserved predecessor,
    not from this candidate. Native byte/access/replay proof remains N12/N15 work.
    This low-level check does not bind all source rows; use qualify_scope in
    ppg_external_acquisition_scope for the complete frozen inventory gate.
    """
    index = {r['key']: r for r in records}
    if len(index) != len(records):
        raise ValueError('Ambiguous catalogue identity')
    targets = matrix['targets']
    keys = [t['targetKey'] for t in targets]
    if len(set(keys)) != len(keys) or set(keys) != set(expected_targets):
        raise ValueError('Changed or duplicate acquisition cohort')
    rows = matrix['sourceRows']
    ids = [r['sourceEntryId'] for r in rows]
    if len(set(ids)) != len(ids):
        raise ValueError('Duplicate source occurrence')
    held = {r['sourceEntryId'] for r in rows
            if r['acquisitionState'] == 'held-no-retrieval-human-instruction'}
    if held != set(no_retrieval_ids):
        raise ValueError('No-retrieval decisions changed')
    for row in rows:
        if row['sourceEntryId'] in held and (not row['noRetrieval'] or row.get('proposedTargetKeys')):
            raise ValueError('No-retrieval source promoted')
    for t in targets:
        pub = index.get(t['publicationKey'])
        if not pub or pub['kind'] != 'Publication':
            raise ValueError('Qualified publication identity required')
        official_url(t['requestedSourceURL'])
        if t.get('noRetrievalOverlapEntryIds'):
            raise ValueError('No-retrieval source selected')
        if not t.get('expectedRepresentation') or not t.get('verification'):
            raise ValueError('Representation and verification requirements required')
        association = t.get('publicationAssociation') or {}
        if association.get('publicationKey') != pub['key']:
            raise ValueError('Publication association differs')
        if association.get('relationship') not in {'official-landing-provenance', 'publisher-offered-resource-download'}:
            raise ValueError('Unsupported publication relationship')
        evidence = association.get('evidence')
        _evidence(evidence)
        sources = {a['sourceURL'] for a in pub['assertions']}
        sources.add(pub['data'].get('sourceURL'))
        if evidence['sourceURL'] not in sources:
            raise ValueError('Publication evidence subject differs')
        if association.get('observedTargetURL') != t['requestedSourceURL']:
            raise ValueError('Selected representation differs from source observation')
        edition_key = t.get('targetEditionKey')
        if edition_key is None:
            uncertainty = t.get('editionUncertainty') or {}
            if t.get('editionResolution') != 'unverified' or uncertainty.get('reason') not in {'not-identified-in-inspected-publisher-evidence', 'multiple-editions-in-source-page'}:
                raise ValueError('Unknown edition requires explicit reason')
            if not uncertainty.get('scope') or not uncertainty.get('evidence'):
                raise ValueError('Unknown edition requires checked-source provenance')
            for item in uncertainty['evidence']:
                _evidence(item)
        else:
            edition = index.get(edition_key)
            if not edition or edition['kind'] != 'Edition' or edition['publicationKey'] != pub['key'] or edition['editionKey'] != edition_key:
                raise ValueError('Unknown or cross-publication edition')
            if re.search(r'(?:^|[:_-])(?:unknown|unverified|not-stated)(?:$|[:_-])', edition_key):
                raise ValueError('Placeholder edition refused')
            if t.get('editionResolution') != 'verified':
                raise ValueError('Known edition state differs')
        rights = t.get('rights') or {}
        if rights.get('state') != 'conditional-publisher-default-observed' or not rights.get('intendedUse') or not rights.get('limits'):
            raise ValueError('Rights/reuse basis required')
        # Preserve the existing publisher default and its exceptions; not legal approval.
        if not rights.get('evidence', {}).get('sha256'):
            raise ValueError('Rights provenance required')
        if not t.get('storage', {}).get('owner') or not t.get('storage', {}).get('accessExpectation'):
            raise ValueError('Assigned storage owner and access expectations required')
    storage = matrix.get('storageQualification') or {}
    if not all(storage.get(k) for k in ['exactLibraryVerified', 'versioningEnabled', 'addListItems', 'viewListItems', 'readbackEvidence']):
        raise ValueError('Qualified storage/access route required')
    known = sum(t['targetEditionKey'] is not None for t in targets)
    return {'targets': len(targets), 'editionEvidenced': known,
            'editionExplicitlyUnverified': len(targets)-known,
            'noRetrievalPreserved': len(held), 'planningGatePassed': True,
            'completeSourceInventoryBound': False,
            'captureVerificationProven': False, 'applicabilityAccepted': False}


def validate_representation_bytes(raw, expected_type):
    """Inspect original container/metadata only; never execute or convert content."""
    import io
    import zipfile
    from html.parser import HTMLParser
    from xml.etree import ElementTree as ET
    if __package__:
        from .ppg_workbook_xml import checked_xml_bytes
    else:
        from ppg_workbook_xml import checked_xml_bytes

    if not isinstance(raw, bytes) or not 0 < len(raw) <= 128*1024*1024:
        raise ValueError('Bounded nonempty original bytes required')
    if expected_type == 'application/pdf':
        if not raw.startswith(b'%PDF-'):
            raise ValueError('Expected PDF original, not an error or challenge body')
        return {'format': 'PDF', 'originalBytesPreserved': True}
    if expected_type == 'text/html':
        text = raw.decode('utf-8-sig')
        if '<html' not in text[:4096].lower():
            raise ValueError('Expected HTML publisher page')

        class Titles(HTMLParser):
            def __init__(self):
                super().__init__(); self.active = None; self.titles = {'title': [], 'h1': []}

            def handle_starttag(self, tag, attrs):
                if tag in self.titles:
                    self.active = tag

            def handle_endtag(self, tag):
                if tag == self.active:
                    self.active = None

            def handle_data(self, data):
                if self.active:
                    self.titles[self.active].append(data)

        parser = Titles(); parser.feed(text)
        title = ' '.join(' '.join(parser.titles['title']).split())
        h1 = ' '.join(' '.join(parser.titles['h1']).split())
        if not h1 or re.search(r'(?i)^(?:access denied|sign in|log in|403|404|not found|just a moment)', h1 or title):
            raise ValueError('Publisher heading required; error/challenge page refused')
        return {'format': 'HTML', 'title': title, 'h1': h1, 'originalBytesPreserved': True}
    docx = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    if expected_type != docx or not raw.startswith(b'PK'):
        raise ValueError('Expected original DOCX package')
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as package:
            members = package.infolist(); names = [x.filename for x in members]
            if (len(names) != len(set(names)) or len(names) > 5000
                    or sum(x.file_size for x in members) > 128*1024*1024
                    or any(n.startswith('/') or '..' in n.split('/') for n in names)
                    or any('vbaproject' in n.lower() for n in names)):
                raise ValueError('Unsafe or unexpected DOCX package')
            if not {'[Content_Types].xml', 'word/document.xml'} <= set(names):
                raise ValueError('Word package parts required')

            def xml(name):
                data = package.read(name)
                if len(data) > 16*1024*1024 or b'<!DOCTYPE' in data.upper() or b'<!ENTITY' in data.upper():
                    raise ValueError('Unsafe or oversized metadata XML')
                return checked_xml_bytes(data)

            types = xml('[Content_Types].xml')
            if not any(x.get('PartName') == '/word/document.xml' and x.get('ContentType') == 'application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml' for x in types):
                raise ValueError('DOCX main-part content type differs')
            document = xml('word/document.xml')
            ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
            paragraphs = [''.join(p.itertext()).strip() for p in document.findall('.//w:p', ns)]
            paragraphs = [p for p in paragraphs if p]
            if not paragraphs:
                raise ValueError('Readable Word document text required')
            title = None
            if 'docProps/core.xml' in names:
                core = xml('docProps/core.xml')
                title = core.findtext('{http://purl.org/dc/elements/1.1/}title')
            rights = [p[:1000] for p in paragraphs if re.search(r'(?i)copyright|creative commons|licen[cs]ed|attribution|all rights reserved', p)][:12]
            return {'format': 'DOCX', 'coreTitle': title, 'leadingParagraphs': [p[:500] for p in paragraphs[:12]],
                    'rightsStatements': rights, 'packageParts': len(names), 'originalBytesPreserved': True}
    except (zipfile.BadZipFile, KeyError, ET.ParseError, RuntimeError) as error:
        raise ValueError('Invalid original DOCX package') from error


def validate_capture_receipts(matrix, receipts, records, *, native_site=None, native_folder=None):
    """Reconcile current verification associations without rewriting old captures.

    A native provenance manifest may add a qualified association while preserving
    the Capture row's historical edition assertion. Both states stay explicit.
    The caller supplies actual stable native readbacks; this is not a downloader.
    """
    index = {r['key']: r for r in records}
    targets = {t['targetKey']: t for t in matrix['targets']}
    if len(index) != len(records) or len(targets) != len(matrix['targets']):
        raise ValueError('Unique endpoint and target identities required')
    keys = [r['targetKey'] for r in receipts]
    if len(keys) != len(set(keys)) or set(keys) != set(targets):
        raise ValueError('Complete exact acquisition cohort required')
    for r in receipts:
        t = targets[r['targetKey']]
        capture = index.get(r.get('captureKey'), {})
        data = capture.get('data', {})
        if (r.get('state') != 'verified-native-original' or capture.get('kind') != 'Capture'
                or r.get('publicationKey') != t['publicationKey']
                or capture.get('publicationKey') != t['publicationKey']):
            raise ValueError('Verified qualified capture/publication association required')
        if (r.get('editionKey') != t['targetEditionKey']
                or r.get('editionResolution') != t['editionResolution']
                or r.get('editionUncertainty') != t.get('editionUncertainty')
                or r.get('captureMetadataEditionKey') != capture.get('editionKey')):
            raise ValueError('Edition association or preserved uncertainty differs')
        if r['editionKey'] is not None:
            edition = index.get(r['editionKey'], {})
            if edition.get('kind') != 'Edition' or edition.get('publicationKey') != t['publicationKey']:
                raise ValueError('Exact publication-owned edition endpoint required')
        if capture.get('editionKey') not in (None, r['editionKey']):
            raise ValueError('Historical edition conflict requires explicit resolution')
        if (not re.fullmatch(r'[a-f0-9]{64}', r.get('sha256', ''))
                or r['sha256'] != data.get('sha256') or type(r.get('bytes')) is not int
                or r['bytes'] <= 0 or r['bytes'] != data.get('bytes')
                or r.get('mimeType') != t['expectedRepresentation']
                or r['mimeType'] != data.get('mimeType')
                or r.get('requestedSourceURL') != t['requestedSourceURL']
                or data.get('sourceURL') != t['requestedSourceURL']):
            raise ValueError('Original representation provenance differs')
        official_url(r.get('finalURL', ''))
        pin = r.get('nativePin') or {}
        url = urlsplit(r.get('nativeURL', ''))
        if (r.get('nativeURL') != data.get('nativeURL') or url.scheme != 'https'
                or not (url.hostname or '').endswith('.sharepoint.com')
                or url.username or url.password or url.query or url.fragment
                or unquote(url.path) != pin.get('ServerRelativeUrl')
                or not re.fullmatch(r'[a-fA-F0-9]{8}-(?:[a-fA-F0-9]{4}-){3}[a-fA-F0-9]{12}', pin.get('UniqueId', ''))
                or not pin.get('ETag') or pin['ETag'] == '*'
                or not re.fullmatch(r'\d+\.\d+', pin.get('UIVersionLabel', ''))
                or str(pin.get('Length')) != str(r['bytes'])):
            raise ValueError('Stable native original access/readback required')
        if native_site is not None:
            bound = urlsplit(native_site)
            if url.netloc != bound.netloc or not url.path.startswith(bound.path + '/'):
                raise ValueError('Native file is outside qualified site')
        if native_folder is not None and unquote(url.path).rsplit('/', 1)[0] != native_folder:
            raise ValueError('Native file is outside qualified library folder')
        for clock in ['verifiedAt', 'sourceCapturedAt']:
            try:
                parsed = datetime.fromisoformat(r.get(clock, '').replace('Z', '+00:00'))
            except (TypeError, ValueError):
                raise ValueError('Qualified capture/verification timestamp required') from None
            if parsed.tzinfo is None:
                raise ValueError('Qualified capture/verification timezone required')
        if r.get('rights') != t['rights'] or not r.get('verifiedAt') or not r.get('sourceCapturedAt'):
            raise ValueError('Rights and capture/verification clocks required')
    known = sum(r['editionKey'] is not None for r in receipts)
    return {'verifiedTargets': len(receipts), 'editionEvidenced': known,
            'editionExplicitlyUnverified': len(receipts)-known,
            'clinicalApplicabilityAccepted': False}
