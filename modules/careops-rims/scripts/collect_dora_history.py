"""Archive public collection pages and explicit full-record metadata, without PDFs."""
import argparse
from collections import defaultdict
import datetime as dt
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import time
from urllib.error import HTTPError
from urllib.parse import urljoin, urlparse
from collect_pubmed import atomic_json
from source_http_retry import guarded_urlopen as urlopen

BASE = 'https://dora.health.qld.gov.au'
COLLECTION = BASE + '/qldresearchjspui/handle/1/849'
DIRECT_HTTPS = 'https-no-redirect-v1'


def validate_history_receipt(receipt, folder, *, require_collection=False):
    """Verify retained bytes and the direct-origin policy before replay or staging."""
    files = receipt.get('files')
    if not isinstance(files, dict) or (require_collection and COLLECTION not in files):
        raise ValueError('DoRA archive origin evidence is incomplete')
    for url, item in files.items():
        valid_url = isinstance(url, str) and (
            url == COLLECTION or re.fullmatch(re.escape(COLLECTION) + r'\?offset=\d+', url)
            or re.fullmatch(re.escape(BASE) + r'/qldresearchjspui/handle/1/\d+\?mode=full', url)
        )
        if not valid_url or not isinstance(item, dict) or item.get('transport_policy') != DIRECT_HTTPS:
            raise ValueError('DoRA archive origin is unqualified; retain it and collect a fresh archive')
        name = hashlib.sha256(url.encode()).hexdigest() + '.html'
        digest = item.get('sha256')
        path = folder / name
        if (item.get('file') != name or not isinstance(digest, str) or not re.fullmatch(r'[a-f0-9]{64}', digest)
                or path.is_symlink() or not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest):
            raise ValueError('DoRA archive origin or retained hash is invalid')


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.table = None
        self.cell = False
        self.row = []
        self.fields = defaultdict(list)
        self.items = []
        self.links = []
        self.text = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'table':
            self.table = 'record' if 'itemDisplayTable' in attrs.get('class', '') else ('index' if attrs.get('summary') == 'This table browses all dspace content' else None)
        if tag == 'tr':
            self.row = []
        if self.table == 'record' and tag == 'td':
            self.cell = True
            self.row.append('')
        if tag == 'a' and attrs.get('href'):
            link = urljoin(BASE, attrs['href'])
            self.links.append(link)
            if self.table == 'index' and re.fullmatch(re.escape(BASE) + r'/qldresearchjspui/handle/1/\d+', link):
                self.items.append(link)

    def handle_data(self, value):
        self.text.append(value)
        if self.cell:
            self.row[-1] += value

    def handle_endtag(self, tag):
        if tag == 'td':
            self.cell = False
        if tag == 'tr' and self.table == 'record' and len(self.row) >= 2:
            self.fields[self.row[0].strip()].append(self.row[1].strip())
        if tag == 'table':
            self.table = None


def parse_record(body, url):
    page = Page()
    page.feed(body.decode('utf-8'))
    fields = page.fields
    def one(key):
        values = list(dict.fromkeys(fields.get(key, [])))
        if len(values) > 1:
            raise ValueError('Conflicting metadata: ' + key)
        return values[0] if values else None
    uri = one('dc.identifier.uri')
    # Older records retain an HTTP handle for the same verified HTTPS item.
    if uri not in {url, url.replace('https://', 'http://', 1)} or not one('dc.title'):
        raise ValueError('Record identity/title not verified')
    issued = one('dc.date.issued') or ''
    match = re.fullmatch(r'(\d{4})(?:-(\d{2})(?:-(\d{2}))?)?', issued)
    parts = {k: v for k, v in zip(('Year', 'Month', 'Day'), match.groups()) if v} if match else {}
    return {'source': 'dora', 'source_record_id': url, 'url': url,
            'title': one('dc.title'), 'doi': one('dc.identifier.doi'), 'pmid': one('dc.identifier.pmid'),
            'journal': one('dc.identifier.journaltitle') or one('dc.relation.ispartof'),
            'authors': [{'name': a, 'affiliations': []} for a in fields.get('dc.contributor.author', [])],
            'publication_date_parts': parts, 'publication_date_raw': issued, 'date_basis': 'publication_verified',
            'attribution_evidence': '; '.join(fields.get('dc.description', [])),
            'collection_evidence': COLLECTION, 'coverage_status': 'public_collection_snapshot',
            'identity_evidence': {key: fields[key] for key in ('dc.identifier.citation', 'dc.identifier.orcidwork',
                                  'dc.relation.url', 'local.relation.url', 'dc.description.pages',
                                  'dc.description.volume', 'dc.description.issue') if fields.get(key)}}


def collect(folder):
    folder.mkdir(parents=True, exist_ok=True)
    receipt_path = folder / 'receipt.json'
    receipt = json.loads(receipt_path.read_text()) if receipt_path.exists() else {
        'started_at': dt.datetime.now(dt.timezone.utc).isoformat(), 'status': 'running', 'files': {}}
    if receipt['status'] == 'succeeded':
        raise ValueError('Completed archive is immutable')
    validate_history_receipt(receipt, folder)
    lock = folder / '.writer.lock'
    lock.mkdir()
    receipt.update(status='running')
    receipt.pop('error_type', None)
    def fetch(url):
        parsed = urlparse(url)
        if parsed.scheme != 'https' or parsed.netloc != 'dora.health.qld.gov.au' or parsed.fragment:
            raise ValueError('Unexpected source host')
        name = hashlib.sha256(url.encode()).hexdigest() + '.html'
        path = folder / name
        if url in receipt['files']:
            if receipt['files'][url].get('transport_policy') != DIRECT_HTTPS:
                raise ValueError('DoRA archive origin is unqualified')
            body = path.read_bytes()
            if hashlib.sha256(body).hexdigest() != receipt['files'][url]['sha256']:
                raise ValueError('Archive hash mismatch')
            return body
        time.sleep(0.5)
        try:
            with urlopen(url, timeout=45) as response:
                body = response.read()
        except HTTPError as error:
            error.close()
            raise
        path.write_bytes(body)
        receipt['files'][url] = {'file': name, 'sha256': hashlib.sha256(body).hexdigest(), 'transport_policy': DIRECT_HTTPS}
        atomic_json(receipt_path, receipt)
        return body
    try:
        url, visited, items, expected = COLLECTION, set(), [], None
        while url:
            if url in visited:
                raise ValueError('Pagination cycle')
            visited.add(url)
            page = Page(); page.feed(fetch(url).decode('utf-8'))
            counts = re.findall(r'order\):\s*\d+\s+to\s+\d+\s+of\s+(\d+)', ' '.join(page.text))
            if not counts or len(set(counts)) != 1:
                raise ValueError('Collection count unavailable')
            count = int(counts[0])
            if expected is not None and expected != count:
                raise ValueError('Collection changed during traversal')
            expected = count
            items.extend(page.items)
            offset = int(urlparse(url).query.split('=')[-1]) if '?' in url else 0
            next_links = [x for x in page.links if x == COLLECTION + '?offset=' + str(offset + 20)]
            url = next_links[0] if next_links else None
        if len(items) != expected or len(set(items)) != expected:
            raise ValueError('Collection keys do not reconcile')
        atomic_json(folder / 'collection-keys.json', items)
        print('Collection keys:', len(items), flush=True)
        records = []
        for i, item in enumerate(items):
            records.append(parse_record(fetch(item + '?mode=full'), item))
            if (i + 1) % 50 == 0:
                print('Metadata:', i + 1, '/', expected, flush=True)
        atomic_json(folder / 'candidate-records.json', records)
        receipt.update(status='succeeded', expected_count=expected, retrieved_count=len(records),
                       candidates_sha256=hashlib.sha256((folder/'candidate-records.json').read_bytes()).hexdigest(),
                       coverage='all public collection keys observed in this traversal; not an institutional census')
    except Exception as exc:
        receipt.update(status='failed', error_type=type(exc).__name__)
        raise
    finally:
        receipt['finished_at'] = dt.datetime.now(dt.timezone.utc).isoformat()
        atomic_json(receipt_path, receipt)
        lock.rmdir()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    collect(parser.parse_args().output)
