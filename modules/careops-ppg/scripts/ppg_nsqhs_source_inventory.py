"""Offline, lossless NSQHS index and visible publisher-metadata observations.

No fetch, original download, native write or identity/edition promotion.
Project-owned code is licensed under Apache-2.0.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime
import hashlib
import re
from urllib.parse import parse_qs, urljoin, urlsplit

from bs4 import BeautifulSoup

HOST = 'www.safetyandquality.gov.au'
HUB = f'https://{HOST}/national-standards/nsqhs-standards/resource-hub'
ADVISORIES = f'https://{HOST}/accreditation/advisories'
SUMMARY = HUB + '/summary-advisories-fact-sheets-and-guides'
SOURCES = {HUB, ADVISORIES, SUMMARY}
HEADINGS = {HUB: 'NSQHS Standards resource hub', ADVISORIES: 'Advisories',
            SUMMARY: 'Summary of advisories, fact sheets and guides'}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def normalized(value):
    return ' '.join(value.split())


def request_locator(url):
    """Conservative hold comparison only; never a publication alias decision."""
    return url.split('#', 1)[0].rstrip('/')


def index_inventory(pages):
    urls = [p['receipt']['requestedURL'] for p in pages]
    if len(urls) != 3 or set(urls) != SOURCES:
        raise ValueError('All three exact selected indexes required without duplicates')
    observations, pagination = [], []
    for page in pages:
        raw, receipt = page['raw'], page['receipt']
        url = receipt['requestedURL']
        if receipt.get('status') != 200 or receipt.get('finalURL') != url:
            raise ValueError('Exact successful index receipt required')
        if (not isinstance(raw, bytes) or not 0 < len(raw) <= 4 * 1024 * 1024
                or len(raw) != receipt.get('byteCount') or digest(raw) != receipt.get('sha256')):
            raise ValueError('Index bytes differ from receipt')
        if not (receipt.get('contentType') or '').startswith('text/html'):
            raise ValueError('Publisher HTML required')
        at = datetime.fromisoformat(receipt['observedAtUtc'].replace('Z', '+00:00'))
        if at.tzinfo is None:
            raise ValueError('Observation timezone required')
        soup = BeautifulSoup(raw, 'html.parser')
        main = soup.find('main')
        if main is None or main.find('h1') is None or b'</html>' not in raw.lower():
            raise ValueError('Missing/truncated publisher main; not qualified metadata')
        if normalized(main.find('h1').get_text(' ', strip=True)) != HEADINGS[url] or not main.find('a', href=True):
            raise ValueError('Changed/empty selected index or interstitial')
        for ordinal, a in enumerate(main.find_all('a', href=True)):
            target = urljoin(url, a['href'])
            u = urlsplit(target)
            if (set(parse_qs(u.query)) & {'page', 'pagenum', 'offset', 'cursor'}
                    or set(a.get('rel', [])) & {'next', 'prev'}):
                pagination.append(target)
            if a.find_parent(['nav', 'footer']):
                category = 'navigation-control'
            elif u.scheme in {'mailto', 'tel'}:
                category = 'contact-link-no-send'
            elif (u.scheme != 'https' or u.hostname != HOST or u.username or u.password):
                category = 'outside-qualified-origin-lead-only'
            elif request_locator(target) == url and (u.fragment or a['href'].startswith('#')):
                category = 'same-page-control-or-section-anchor'
            elif u.fragment:
                category = 'fragment-locator-lead-no-edition-binding'
            elif u.path.startswith('/webform/'):
                category = 'feedback-control'
            else:
                category = 'publisher-link-observation-only'
            observations.append({
                'observationKey': f'nsqhs-index:{receipt["sha256"]}:a:{ordinal}',
                'sourceURL': url, 'sourceSHA256': receipt['sha256'],
                'observedAt': receipt['observedAtUtc'], 'locator': f'main/a[{ordinal}]',
                'kind': 'anchor', 'ordinal': ordinal, 'label': normalized(a.get_text(' ', strip=True)),
                'rawHref': a['href'], 'observedTargetURL': target, 'category': category,
                'publicationIdentityAccepted': False, 'editionAccepted': False,
            })
        if main.select('.pager, .pagination, [data-drupal-views-infinite-scroll-pager]'):
            pagination.append(url + '#unresolved-pager')
        if url == ADVISORIES:
            heading = next((h for h in main.find_all(['h2', 'h3'])
                            if normalized(h.get_text(' ', strip=True)) == 'Rescinded advisories'), None)
            if heading is None:
                raise ValueError('Known unlinked-advisory section missing')
            listing = heading.find_next('ul')
            if listing is None or listing.find_previous(['h1', 'h2', 'h3']) != heading:
                raise ValueError('Unlinked-advisory list boundary changed')
            for ordinal, li in enumerate(listing.find_all('li')):
                if li.find('a', href=True):
                    continue  # Already accounted for as an anchor, not an unlinked label.
                observations.append({
                    'observationKey': f'nsqhs-index:{receipt["sha256"]}:text:{ordinal}',
                    'sourceURL': url, 'sourceSHA256': receipt['sha256'],
                    'observedAt': receipt['observedAtUtc'],
                    'locator': f'main/Rescinded advisories/li[{ordinal}]',
                    'kind': 'unlinked-label', 'ordinal': ordinal,
                    'label': normalized(li.get_text(' ', strip=True)),
                    'rawHref': None, 'observedTargetURL': None,
                    'category': 'publisher-listed-unlinked-label',
                    'publicationIdentityAccepted': False, 'editionAccepted': False,
                })
    return {'observations': observations, 'pages': 3,
            'counts': dict(Counter(r['kind'] for r in observations)),
            'categories': dict(Counter(r['category'] for r in observations)),
            'paginationUnresolved': sorted(set(pagination)),
            'capturedIndexEnumerationComplete': not pagination,
            'completeNSQHSSourceUniverse': False, 'originalRequests': 0, 'nativeWrites': 0}


def visible_metadata(snapshot, *, requested_url, saved_at, protected_urls=()):
    """Hash AX evidence as AX evidence, never as original HTTP response bytes."""
    if datetime.fromisoformat(saved_at.replace('Z', '+00:00')).tzinfo is None:
        raise ValueError('Snapshot observation timezone required')
    first = snapshot.splitlines()[0] if snapshot else ''
    match = re.search(r'URL: "([^"]+)"', first)
    actual = match.group(1) if match else None
    protected = {request_locator(u) for u in protected_urls}
    state = 'held-no-publisher-heading'
    def qualified(url):
        u = urlsplit(url or '')
        return (u.hostname == HOST and u.scheme == 'https' and not u.username
                and not u.password and u.port in (None, 443))
    if not qualified(requested_url):
        state = 'held-unqualified-requested-route'
    elif request_locator(requested_url) in protected:
        state = 'held-protected-requested-route'
    elif not qualified(actual):
        state = 'held-unqualified-final-route'
    elif request_locator(actual) in protected:
        state = 'held-protected-final-route'
    fields = {}
    evidence = digest(snapshot.encode())
    if actual and state == 'held-no-publisher-heading':
        for line_no, line in enumerate(snapshot.splitlines(), 1):
            heading = re.search(r'\bheading (.*), Value: 1\s*$', line)
            alternate = re.search(r'\bheading Value: 1, (.*)$', line)
            if heading or alternate:
                title = (heading or alternate).group(1)
                if re.search(r'^(access denied|page not found|not found|sign in|just a moment|verify you are human)\b', title, re.I):
                    state = 'held-browser-error-or-challenge'
                else:
                    fields['pageTitle'] = {'value': title, 'locator': f'AX-line:{line_no}'}
                    state = 'visible-publisher-metadata-observed'
                break
        for label in ['Publication Year', 'Resource Type', 'Edition', 'Version', 'Publication date']:
            pattern = (r'container ' + re.escape(label) + r':\s*\n\s*\d+ text '
                       + re.escape(label) + r':\s*\n\s*\d+ text ([^\n]+)')
            found = re.search(pattern, snapshot)
            if found and state == 'visible-publisher-metadata-observed':
                fields[label] = {'value': found.group(1).strip(),
                                 'locator': 'AX-label:' + label}
    for value in fields.values():
        value.update(sourceURL=actual, evidenceKind='browser-accessibility-snapshot',
                     evidenceSHA256=evidence, snapshotSavedAt=saved_at)
    return {'requestedURL': requested_url, 'observedURL': actual, 'state': state,
            'fieldEvidence': fields, 'evidenceKind': 'browser-accessibility-snapshot',
            'evidenceSHA256': evidence, 'snapshotSavedAt': saved_at,
            'HTTPStatus': None, 'rawHTTPBodySHA256': None,
            'publicationKey': None, 'editionKey': None,
            'publicationIdentityAccepted': False, 'editionAccepted': False,
            'originalDownloads': 0, 'nativeWrites': 0}
