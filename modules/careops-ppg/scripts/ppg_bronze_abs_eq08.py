"""Full independent ABS EQ08 workbook intake. No spreadsheet execution.

SPDX-License-Identifier: Apache-2.0
Publisher source data retains ABS terms separately from project-owned code.
"""
import argparse
import codecs
from datetime import datetime, timezone
from html.parser import HTMLParser
import hashlib
import io
import json
import os
from pathlib import Path
import posixpath
import re
import shutil
import signal
import sqlite3
import sys
import tempfile
from urllib.parse import urljoin, urlparse
import uuid
from zipfile import ZipFile
import xml.etree.ElementTree as ET
from ppg_workbook_xml import CheckedXmlStream, workbook_xml
import zlib

import polars as pl
from ppg_bronze_jsa_ivi4 import NS, REL, cell_value, string_text, xml, serial_date, column
from ppg_bronze_utilisation import canonical, digest, file_sha, immutable, fetch
from ppg_bronze_phidu import Partitions, CONTEXT_SCHEMA, account
from ppg_bronze_abs import save_state

DATASET = 'abs_lfs_occupation_quarterly'
M = '{' + NS['m'] + '}'



def validate(c, url):
    if c['dataset_id'] != DATASET or c['flow_name'] != 'bronze_' + DATASET + '_intake' or c['data_sheet'] != 'Data 1' or c['sheets'] != ['Contents', 'Table 1', 'Data 1'] or len(c['source_headers']) != 6 or len(c['record_fields']) != 6:
        raise ValueError('Exact independent complete EQ08 contract required')
    if type(c.get('memory_db_limit_bytes')) is not int or c['memory_db_limit_bytes'] < 4096:
        raise ValueError('Positive whole-byte database limit required')
    if 'Creative Commons Attribution 4.0' not in c['licence']['title']:
        raise ValueError('ABS publisher terms required')
    p = urlparse(url); tail = url.removeprefix(c['download_base'])
    if not url.startswith(c['download_base']) or not re.fullmatch(r'(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)-[0-9]{4}/EQ08\.xlsx', tail) or p.query or p.fragment:
        raise ValueError('Exact publisher EQ08 release URL required')


class Links(HTMLParser):
    def __init__(self): super().__init__(); self.links = []
    def handle_starttag(self, tag, attrs):
        if tag == 'a': self.links.extend(v for k, v in attrs if k == 'href' and v)


def discover(c, body):
    parser = Links(); parser.feed(body.decode('utf-8')); found = set()
    for href in parser.links:
        url = urljoin(c['landing_url'], href)
        try: validate(c, url)
        except ValueError: continue
        found.add(url)
    if len(found) != 1: raise ValueError('One unambiguous publisher EQ08 link required')
    return found.pop()


def schema(c):
    return {**{name: pl.String for name in ['BronzeDatasetId', 'BatchId', 'SourceKey', 'ObservationKey',
        'MonthIsoText', *c['record_fields'], 'SourceRecordJson', 'SourceRowAttributesJson', 'SourceExtraCellsJson']},
        'SourceRow': pl.Int64}


def source_key(c, values, month):
    return digest(canonical([DATASET, c['source_headers'][:4], month, *values[1:4]]).encode())


def prepare(c, body, url, output, *, verify_only=False):
    validate(c, url); root = Path(output).resolve()
    if not verify_only: root.mkdir(parents=True, exist_ok=True)
    raw_sha = digest(body); original = root / 'originals' / raw_sha / 'EQ08.xlsx'
    if verify_only:
        if not original.is_file() or file_sha(original) != raw_sha:
            raise ValueError('Read-only EQ08 original required')
    else: immutable(original, body)
    if len(body) > c['acquisition_max_bytes']: raise ValueError('Unqualified source size; original retained')
    batch = digest(canonical([c, url, raw_sha]).encode()); target = root / 'batches' / batch
    if not verify_only: target.parent.mkdir(exist_ok=True)
    elif not target.is_dir(): raise ValueError('Read-only EQ08 verification cannot create a batch')
    expected = {'dataset_id': DATASET, 'batch_id': batch, 'contract_sha256': digest(canonical(c).encode()),
        'schema_version': c['schema_version'], 'source_sha256': raw_sha, 'source_url': url,
        'source_filename': 'EQ08.xlsx', 'original_path': str(original), 'selected_sheet': 'Data 1',
        'status': 'prepared_local', 'native_verified': False, 'source_key_uniqueness_verified': True,
        'licence': c['licence'], 'attribution': c['attribution'], 'macros_executed': False,
        'formulas_executed': False, 'external_links_followed': False, 'sheet_count': 3}
    if target.exists():
        m = json.loads((target / 'manifest.json').read_text())
        if any(m.get(k) != v for k, v in expected.items()): raise ValueError('Immutable EQ08 source/contract drift')
        names = [p['name'] for kind in ['record_parts', 'context_parts'] for p in m[kind]]
        if set(m['artifacts']) != {*names, 'workbook-context.json'} or len(names) != len(set(names)):
            raise ValueError('Complete EQ08 partition inventory required')
        for name, sha in m['artifacts'].items():
            if not re.fullmatch(r'(?:records|context)-[0-9]{6}\.parquet|workbook-context\.json', name) or file_sha(target / name) != sha:
                raise ValueError('Immutable EQ08 artifact drift')
        for kind, count_key, required_schema in [('record_parts', 'row_count', schema(c)), ('context_parts', 'context_records', CONTEXT_SCHEMA)]:
            count = 0
            for i, part in enumerate(m[kind]):
                prefix = 'records' if kind == 'record_parts' else 'context'
                if part['name'] != prefix + '-' + str(i).zfill(6) + '.parquet' or dict(pl.scan_parquet(target / part['name']).collect_schema()) != required_schema:
                    raise ValueError('EQ08 partition schema/sequence drift')
                n, content = account(target / part['name'])
                if n != part['rows'] or content != part['content_sha256'] or part['sha256'] != m['artifacts'][part['name']] or part['bytes'] != (target / part['name']).stat().st_size:
                    raise ValueError('EQ08 full partition accounting drift')
                count += n
            if count != m[count_key]: raise ValueError('EQ08 total source accounting drift')
        metadata = json.loads((target / 'workbook-context.json').read_text())
        if (m['date1904'] != metadata['date1904'] or metadata['source_row_count'] != m['row_count']
                or [s['name'] for s in metadata['sheets']] != c['sheets']
                or metadata['source_headers'] != c['source_headers'] or metadata['selected_sheet'] != c['data_sheet']):
            raise ValueError('EQ08 workbook metadata drift')
        return {'manifest': str(target / 'manifest.json'), 'original': str(original), 'batch_id': batch,
            'row_count': m['row_count'], 'source_url': url, 'replayed': True}
    stage = Path(tempfile.mkdtemp(prefix='.prepare-', dir=target.parent)); db = None
    try:
        records = Partitions(stage, 'records', schema(c)); context = Partitions(stage, 'context', CONTEXT_SCHEMA)
        base = {'DatasetId': DATASET, 'BatchId': batch, 'SourceSHA256': raw_sha}
        def support(sheet, part, kind, key, text, chunk=0):
            if shutil.disk_usage(stage).free < c['minimum_free_bytes'] + 16000000:
                raise ValueError('Source context storage bound; original retained')
            for i, offset in enumerate(range(0, max(len(text), 1), 1000000)):
                context.append({**base, 'SourceSheet': sheet, 'SourcePart': part, 'Kind': kind,
                    'ContextKey': key, 'ChunkIndex': chunk + i, 'ContextXml': text[offset:offset + 1000000]})
        db = sqlite3.connect(':memory:'); db.execute('PRAGMA page_size=4096'); db.execute('PRAGMA max_page_count=' + str(c['memory_db_limit_bytes'] // 4096)); db.execute('PRAGMA temp_store=MEMORY')
        db.execute('CREATE TABLE records (source_key BLOB PRIMARY KEY, payload BLOB NOT NULL) WITHOUT ROWID')
        with ZipFile(original) as archive:
            names = archive.namelist()
            if len(names) != len(set(names)) or len(names) > 10000 or sum(i.file_size for i in archive.infolist()) > c['archive_max_decoded_bytes'] or any(n.startswith('/') or '..' in n.split('/') or '\\' in n or 'vbaproject' in n.lower() for n in names):
                raise ValueError('Unqualified/corrupt/macro workbook structure; original retained')
            workbook = workbook_xml(archive, 'xl/workbook.xml')
            if workbook.tag != M + 'workbook': raise ValueError('Unexpected workbook root')
            props = workbook.find('m:workbookPr', NS); date1904 = props is not None and props.attrib.get('date1904', '0').lower() in {'1', 'true'}
            rels = {}
            for rel in workbook_xml(archive, 'xl/_rels/workbook.xml.rels'):
                if rel.attrib['Id'] in rels: raise ValueError('Duplicate worksheet relationship')
                rels[rel.attrib['Id']] = rel.attrib
            sheets = []; seen = set()
            for sheet in workbook.findall('m:sheets/m:sheet', NS):
                rel = rels[sheet.attrib[REL]]; t = rel['Target']; member = posixpath.normpath(t.lstrip('/') if t.startswith('/') else 'xl/' + t)
                if rel.get('TargetMode') == 'External' or not rel['Type'].endswith('/worksheet') or not member.startswith('xl/worksheets/') or member not in names or member in seen:
                    raise ValueError('Unsafe/duplicate worksheet binding')
                seen.add(member); sheets.append({'name': sheet.attrib['name'], 'part': member, 'attributes': sheet.attrib})
            if [s['name'] for s in sheets] != c['sheets'] or {n for n in names if re.fullmatch(r'xl/worksheets/[^/]+\.xml', n)} != seen:
                raise ValueError('Full EQ08 worksheet schema changed')
            selected = next(s['part'] for s in sheets if s['name'] == 'Data 1')
            strings = [string_text(e) for e in workbook_xml(archive, 'xl/sharedStrings.xml').findall('m:si', NS)] if 'xl/sharedStrings.xml' in names else []
            inventory = []
            for info in archive.infolist():
                h = hashlib.sha256(); keep_xml = info.filename != selected and info.filename.lower().endswith(('.xml', '.rels')); decoder = None; chunk_index = 0
                with archive.open(info) as stream:
                    for chunk in iter(lambda: stream.read(1000000), b''):
                        h.update(chunk)
                        if keep_xml:
                            if decoder is None: decoder = codecs.getincrementaldecoder('utf-16' if chunk.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig')()
                            support(None, info.filename, 'package_xml', info.filename, decoder.decode(chunk), chunk_index); chunk_index += 1
                    if keep_xml and decoder is not None:
                        tail = decoder.decode(b'', final=True)
                        if tail: support(None, info.filename, 'package_xml', info.filename, tail, chunk_index)
                inventory.append({'name': info.filename, 'bytes': info.file_size, 'sha256': h.hexdigest()})
            count = 0; dates = {}; period_codes = set(); stack = []; seen_rows = set(); title = None; headers = None
            with archive.open(selected) as stream, db:
                for event, element in ET.iterparse(CheckedXmlStream(stream), events=('start', 'end')):
                    if event == 'start':
                        stack.append(element)
                        if len(stack) == 1:
                            if element.tag != M + 'worksheet': raise ValueError('Unexpected Data 1 root')
                            support('Data 1', selected, 'worksheet_attributes', 'root', canonical(element.attrib))
                        elif element.tag == M + 'sheetData': support('Data 1', selected, 'sheet_data_attributes', 'sheetData', canonical(element.attrib))
                        continue
                    parent = stack[-2] if len(stack) > 1 else None
                    if element.tag == M + 'row' and parent is not None and parent.tag == M + 'sheetData':
                        number = element.attrib.get('r', '')
                        if not re.fullmatch('[1-9][0-9]*', number) or number in seen_rows or int(number) > 1048576: raise ValueError('Invalid/duplicate source row')
                        seen_rows.add(number); cells = {}
                        for cell in element.findall('m:c', NS):
                            address = cell.attrib.get('r', ''); match = re.fullmatch(r'([A-Z]+)([1-9][0-9]*)', address)
                            if not match or match[2] != number or match[1] in cells or column(address) > 16384 or cell.attrib.get('t', 'n') not in {'n', 's', 'b', 'str', 'inlineStr', 'e', 'd'}:
                                raise ValueError('Invalid/duplicate source cell')
                            cells[match[1]] = cell
                        if int(number) < c['data_start_row']:
                            support('Data 1', selected, 'header_row', number, xml(element))
                            if int(number) == 2: title = cell_value(cells.get('A'), strings)[1]
                            if int(number) == c['header_row']:
                                headers = [cell_value(cells.get(chr(65+i)), strings)[1] for i in range(6)]
                                if any(cell_value(cell, strings)[1] not in {None, ''} for col, cell in cells.items() if col not in {'A','B','C','D','E','F'}):
                                    raise ValueError('New publisher column outside full source header contract')
                                if headers != c['source_headers'] or title != c['required_table_title']:
                                    raise ValueError('Publisher source title/classification/headers changed')
                        else:
                            values = [cell_value(cells.get(chr(65+i)), strings)[1] for i in range(6)]
                            extras = [xml(cell) for col, cell in cells.items() if col not in {'A','B','C','D','E','F'}]
                            if any(cell_value(cell, strings)[1] not in {None, ''} for col, cell in cells.items() if col not in {'A','B','C','D','E','F'}):
                                raise ValueError('New nonempty source column outside full row contract')
                            if not any(value not in {None, ''} for value in values):
                                support('Data 1', selected, 'empty_row', number, xml(element))
                            else:
                                if any(value in {None, ''} for value in values[:4]): raise ValueError('Missing publisher dimensions or unknown footer')
                                if values[0] not in dates: dates[values[0]] = serial_date(values[0], date1904).isoformat()
                                month = dates[values[0]]; period_codes.add(month); key = source_key(c, values, month); payload = []
                                for i in range(6):
                                    col = chr(65+i); cell = cells.get(col); raw, text = cell_value(cell, strings)
                                    payload.append({'column': col, 'header': c['source_headers'][i], 'present': cell is not None,
                                        'type': cell.attrib.get('t', 'n') if cell is not None else None,
                                        'value_present': cell is not None and cell.find('m:v', NS) is not None,
                                        'raw': raw, 'text': text, 'cell_xml': xml(cell),
                                        'formula_xml': xml(cell.find('m:f', NS)) if cell is not None else None})
                                row = {'BronzeDatasetId': DATASET, 'BatchId': batch, 'SourceKey': key,
                                    'ObservationKey': digest(canonical([batch, key]).encode()), 'MonthIsoText': month,
                                    **dict(zip(c['record_fields'], values)), 'SourceRecordJson': canonical(payload),
                                    'SourceRowAttributesJson': canonical(element.attrib), 'SourceExtraCellsJson': canonical(extras), 'SourceRow': int(number)}
                                try: db.execute('INSERT INTO records VALUES (?,?)', (bytes.fromhex(key), zlib.compress(canonical(row).encode(), 1)))
                                except sqlite3.IntegrityError as error: raise ValueError('Duplicate publisher dimension key; original retained') from error
                                count += 1
                                if count % 100000 == 0: print(canonical({'phase': 'source-rows', 'rows': count}), file=sys.stderr, flush=True)
                        parent.remove(element); element.clear()
                    elif parent is not None and parent.tag == M + 'worksheet':
                        if element.tag != M + 'sheetData': support('Data 1', selected, 'worksheet_context', element.tag, xml(element))
                        parent.remove(element); element.clear()
                    stack.pop()
            if title != c['required_table_title'] or headers != c['source_headers'] or not count:
                raise ValueError('Publisher source title/classification/headers changed')
            for key, compressed in db.execute('SELECT source_key,payload FROM records ORDER BY source_key'):
                if shutil.disk_usage(stage).free < c['minimum_free_bytes'] + 16000000: raise ValueError('Parquet storage bound; original retained')
                records.append(json.loads(zlib.decompress(compressed)))
            records.flush(); context.flush()
            if records.total != count: raise ValueError('Full source row/Parquet drift')
            metadata = {'sheets': sheets, 'parts': inventory, 'selected_sheet': 'Data 1', 'source_headers': headers,
                'date1904': date1904, 'source_periods': sorted(period_codes), 'source_row_count': count,
                'binary_parts_policy': 'All binary and package parts remain in the unchanged checksum-verified original; XML other than Data 1 is retained as chunked context.',
                'data_row_policy': 'All six Data 1 columns and cell/formula/cache/row metadata retained. Table 1 is presentation context, not a second combined observation grain.',
                'classification_policy': 'Data 1 ASGS 2011 and presentation ASGS 2016 statements remain as published; no reclassification or correction.'}
            (stage / 'workbook-context.json').write_text(canonical(metadata) + '\n')
        artifacts = {p['name']: p['sha256'] for p in [*records.parts, *context.parts]}; artifacts['workbook-context.json'] = file_sha(stage / 'workbook-context.json')
        manifest = {**expected, 'row_count': count, 'context_records': context.total, 'record_parts': records.parts,
            'context_parts': context.parts, 'artifacts': artifacts, 'date1904': date1904, 'sheet_count': 3}
        (stage / 'manifest.json').write_text(canonical(manifest) + '\n')
        for p in stage.iterdir(): p.chmod(0o600)
        stage.rename(target)
    finally:
        if db is not None: db.close()
        if stage.exists(): shutil.rmtree(stage)
    return {'manifest': str(target / 'manifest.json'), 'original': str(original), 'batch_id': batch,
        'row_count': count, 'source_url': url, 'replayed': False}


def acquire(c, output, capture=None, source_url=None):
    root = Path(output).resolve(); root.mkdir(parents=True, exist_ok=True); lock = root / 'acquisition.lock'; token = str(uuid.uuid4()) + ':' + str(os.getpid())
    with lock.open('x') as stream: os.chmod(lock, 0o600); stream.write(token)
    try:
        if capture:
            if not source_url: raise ValueError('Exact source URL required for offline workbook')
            return prepare(c, Path(capture).read_bytes(), source_url, root)
        state_path = root / 'state' / 'acquisition.json'
        state = json.loads(state_path.read_text()) if state_path.exists() else {'dataset_id': DATASET, 'landing_url': c['landing_url']}
        if state['dataset_id'] != DATASET or state['landing_url'] != c['landing_url']: raise ValueError('Independent EQ08 state drift')
        state['refresh_pending'] = {'at': datetime.now(timezone.utc).isoformat()}; save_state(state_path, state)
        landing, landing_http = fetch(c['landing_url'], 10000000); url = discover(c, landing); prior = state.get('capture'); validators = {}
        discovery = (canonical({'http': landing_http, 'selected_url': url}) + '\n').encode(); immutable(root / 'discovery' / (digest(discovery) + '.json'), discovery)
        immutable(root / 'discovery' / (digest(landing) + '.html'), landing)
        if prior and prior['source_url'] == url:
            p = Path(prior['prepared']['original']).resolve()
            if not p.is_relative_to(root / 'originals') or file_sha(p) != prior['http']['sha256']: raise ValueError('Retained original drift')
            if prior['http'].get('etag'): validators['If-None-Match'] = prior['http']['etag']
            elif prior['http'].get('last_modified'): validators['If-Modified-Since'] = prior['http']['last_modified']
        body, http = fetch(url, c['acquisition_max_bytes'], validators)
        if body is None:
            if not prior or prior['source_url'] != url or not validators: raise ValueError('Unbound not-modified response')
            body = Path(prior['prepared']['original']).read_bytes(); http = {**prior['http'], 'revalidation': http}
        state['refresh_pending']['candidate_http'] = http; save_state(state_path, state)
        attempt = (canonical({'http': http, 'discovery_sha256': digest(landing)}) + '\n').encode(); immutable(root / 'http-attempts' / (digest(attempt) + '.json'), attempt)
        result = prepare(c, body, url, root); receipt = {'source_url': url, 'http': http, 'prepared': result}
        encoded = (canonical(receipt) + '\n').encode(); immutable(root / 'captures' / (digest(encoded) + '.json'), encoded)
        state['capture'] = receipt; state.pop('refresh_pending'); save_state(state_path, state)
        return result
    finally:
        if lock.read_text() != token: raise ValueError('Acquisition lock owner changed')
        lock.unlink()


def verify_batch(c, manifest, output):
    root = Path(output).resolve(); path = Path(manifest).resolve(); m = json.loads(path.read_text())
    if path != root / 'batches' / m['batch_id'] / 'manifest.json':
        raise ValueError('Exact EQ08 manifest path required')
    original = root / 'originals' / m['source_sha256'] / 'EQ08.xlsx'
    if Path(m['original_path']).resolve() != original:
        raise ValueError('Exact retained EQ08 original path required')
    result = prepare(c, original.read_bytes(), m['source_url'], root, verify_only=True)
    if result['manifest'] != str(path): raise ValueError('EQ08 batch identity drift')
    return result


def run_cli():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--output', type=Path, required=True); parser.add_argument('--capture', type=Path); parser.add_argument('--source-url'); parser.add_argument('--verify-manifest', type=Path)
    args = parser.parse_args(); c = json.loads(Path('config/bronze/' + DATASET + '.json').read_text())
    def terminated(signum, frame): raise SystemExit(128 + signum)
    previous = signal.signal(signal.SIGTERM, terminated)
    try:
        if args.verify_manifest:
            if args.capture or args.source_url: raise ValueError('Read-only verification cannot acquire or recover')
            print(json.dumps(verify_batch(c, args.verify_manifest, args.output)))
        else: print(json.dumps(acquire(c, args.output, args.capture, args.source_url)))
    finally: signal.signal(signal.SIGTERM, previous)
