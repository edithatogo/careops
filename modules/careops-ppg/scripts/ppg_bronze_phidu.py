"""Lossless PHIDU worksheet-cell bronze capture. No spreadsheet execution.

SPDX-License-Identifier: Apache-2.0
Publisher data retains CC BY-NC-SA 3.0 AU, separately from this code.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import posixpath
import re
import shutil
import tempfile
import uuid
from urllib.parse import urlparse
from zipfile import ZipFile
import xml.etree.ElementTree as ET
from ppg_workbook_xml import CheckedXmlStream, checked_xml_bytes

import polars as pl
from ppg_bronze_jsa_ivi4 import NS, REL, cell_value, string_text, xml
from ppg_bronze_utilisation import canonical, digest, file_sha, immutable, fetch

DATASETS = {'phidu_pha_qld', 'phidu_lga_qld', 'phidu_phn_pha'}
BASE = {'DatasetId': pl.String, 'BatchId': pl.String, 'SourceSHA256': pl.String}
CELL_SCHEMA = {**BASE, 'SourceKey': pl.String, 'SourceSheet': pl.String, 'SourcePart': pl.String,
    'CellAddress': pl.String, 'SourceRow': pl.Int64, 'SourceColumn': pl.Int64,
    'CellType': pl.String, 'ValuePresent': pl.Boolean, 'RawValue': pl.String, 'ValueText': pl.String,
    'FormulaXml': pl.String, 'CellXml': pl.String, 'CellAttributesJson': pl.String, 'RowAttributesJson': pl.String}
CONTEXT_SCHEMA = {**BASE, 'SourceSheet': pl.String, 'SourcePart': pl.String,
    'Kind': pl.String, 'ContextKey': pl.String, 'ChunkIndex': pl.Int64, 'ContextXml': pl.String}
M = '{' + NS['m'] + '}'


def account(path):
    h = hashlib.sha256(); count = 0
    for frame in pl.scan_parquet(path).collect_batches(chunk_size=10000):
        for row in frame.iter_rows():
            h.update(canonical(row).encode() + b'\n')
        count += frame.height
    return count, h.hexdigest()


class Partitions:
    """Bounded physical Parquet parts, with exact source-to-frame roundtrip."""
    def __init__(self, stage, kind, schema):
        self.stage, self.kind, self.schema = stage, kind, schema
        self.rows = []; self.bytes = 0; self.parts = []; self.total = 0

    def append(self, row):
        self.rows.append(row); self.bytes += sum(len(v) for v in row.values() if isinstance(v, str))
        if len(self.rows) >= 50000 or self.bytes >= 16000000:
            self.flush()

    def flush(self):
        if not self.rows:
            return
        frame = pl.DataFrame(self.rows, schema=self.schema)
        if frame.to_dicts() != self.rows:
            raise ValueError('Source cell/context construction drift')
        name = self.kind + '-' + str(len(self.parts)).zfill(6) + '.parquet'; path = self.stage / name
        frame.write_parquet(path)
        if not frame.equals(pl.read_parquet(path)):
            raise ValueError('Full Parquet cell/context roundtrip drift')
        count, content = account(path)
        self.parts.append({'name': name, 'rows': count, 'sha256': file_sha(path),
            'content_sha256': content, 'bytes': path.stat().st_size})
        self.total += count; self.rows.clear(); self.bytes = 0


def validate(contract):
    dataset = contract['dataset_id']
    if dataset not in DATASETS or contract['flow_name'] != 'bronze_' + dataset + '_intake':
        raise ValueError('Exact independent PHIDU product required')
    if contract['licence']['title'] != 'CC BY-NC-SA 3.0 AU' or not contract['licence'].get('restriction'):
        raise ValueError('PHIDU NC-SA licence limits required')
    url = urlparse(contract['download_url'])
    if url.scheme != 'https' or url.netloc != 'phidu.torrens.edu.au' or not url.path.startswith('/current/data/sha-aust/') or url.query or url.fragment:
        raise ValueError('Exact publisher workbook URL required')
    return dataset, url.path.rsplit('/', 1)[-1]


def sheet_schemas(contract):
    variants = contract.get('sheet_schemas', [{'id': 'base', 'sheets': contract['sheets']}])
    if len({v['id'] for v in variants}) != len(variants) or any(not v['sheets'] or len(set(v['sheets'])) != len(v['sheets']) for v in variants):
        raise ValueError('Ambiguous source sheet schema')
    return variants


def prepare(contract, body, output):
    dataset, filename = validate(contract); root = Path(output).resolve(); root.mkdir(parents=True, exist_ok=True)
    source_sha = digest(body); original = root / 'originals' / source_sha / filename
    immutable(original, body)
    if len(body) > contract['acquisition_max_bytes']:
        raise ValueError('Workbook exceeds qualified source bound; original retained')
    contract_sha = digest(canonical(contract).encode()); batch = digest(canonical([contract, source_sha]).encode())
    target = root / 'batches' / batch; target.parent.mkdir(exist_ok=True)
    expected = {'dataset_id': dataset, 'batch_id': batch, 'contract_sha256': contract_sha,
        'schema_version': contract['schema_version'], 'source_sha256': source_sha,
        'source_url': contract['download_url'], 'source_filename': filename,
        'original_path': str(original), 'status': 'prepared_local', 'native_verified': False,
        'licence': contract['licence'], 'attribution': contract['attribution'],
        'macros_executed': False, 'formulas_executed': False, 'external_links_followed': False}
    if target.exists():
        manifest = json.loads((target / 'manifest.json').read_text())
        if any(manifest.get(k) != v for k, v in expected.items()):
            raise ValueError('Cached source/contract identity drift')
        part_names = [part['name'] for kind in ('record_parts', 'context_parts') for part in manifest[kind]]
        known = set(part_names)
        if len(known) != len(part_names) or not manifest['record_parts']:
            raise ValueError('Duplicate/missing physical partition identity')
        if set(manifest['artifacts']) != known | {'workbook-context.json'}:
            raise ValueError('Cached partition inventory drift')
        for name, sha in manifest['artifacts'].items():
            if not re.fullmatch(r'(?:records|context)-[0-9]{6}\.parquet|workbook-context\.json', name) or file_sha(target / name) != sha:
                raise ValueError('Immutable artifact drift')
        for kind, field in [('record_parts', 'row_count'), ('context_parts', 'context_records')]:
            count = 0
            for part in manifest[kind]:
                schema = CELL_SCHEMA if kind == 'record_parts' else CONTEXT_SCHEMA
                if dict(pl.scan_parquet(target / part['name']).collect_schema()) != schema:
                    raise ValueError('Cached partition schema drift')
                n, content = account(target / part['name'])
                if n != part['rows'] or content != part['content_sha256'] or part['sha256'] != manifest['artifacts'][part['name']]:
                    raise ValueError('Cached partition accounting drift')
                count += n
            if count != manifest[field]:
                raise ValueError('Cached total accounting drift')
        metadata = json.loads((target / 'workbook-context.json').read_text())
        actual_sheets = [s['name'] for s in metadata['sheets']]
        variants = [v for v in sheet_schemas(contract) if v['sheets'] == actual_sheets]
        if (sum(metadata['cells_by_sheet'].values()) != manifest['row_count']
                or set(metadata['cells_by_sheet']) != set(actual_sheets)
                or len(variants) != 1 or manifest['sheet_count'] != len(actual_sheets)
                or manifest.get('source_sheet_schema', 'base') != variants[0]['id']):
            raise ValueError('Cached worksheet/cell accounting drift')
        return {'manifest': str(target / 'manifest.json'), 'original': str(original),
            'batch_id': batch, 'row_count': manifest['row_count'], 'replayed': True, 'source_url': contract['download_url']}
    stage = Path(tempfile.mkdtemp(prefix='.prepare-', dir=target.parent))
    try:
        records = Partitions(stage, 'records', CELL_SCHEMA); context = Partitions(stage, 'context', CONTEXT_SCHEMA)
        base = {'DatasetId': dataset, 'BatchId': batch, 'SourceSHA256': source_sha}

        def support(sheet, part, kind, key, text):
            # Raw XML metadata is chunked as text, never truncated or executed.
            for i, offset in enumerate(range(0, max(len(text), 1), 1000000)):
                context.append({**base, 'SourceSheet': sheet, 'SourcePart': part, 'Kind': kind,
                    'ContextKey': key, 'ChunkIndex': i, 'ContextXml': text[offset:offset + 1000000]})

        with ZipFile(original) as archive:
            names = archive.namelist()
            if len(names) != len(set(names)) or len(names) > 10000 or sum(i.file_size for i in archive.infolist()) > 512 * 1024 * 1024:
                raise ValueError('Unqualified workbook archive size/member structure')
            if any('vbaproject' in name.lower() for name in names) or archive.testzip():
                raise ValueError('Macro payload or corrupt archive; nothing executed')
            if any(name.startswith('/') or '..' in name.split('/') or '\\' in name for name in names):
                raise ValueError('Unsafe archive member path')
            workbook = checked_xml_bytes(archive.read('xl/workbook.xml'))
            relationships = checked_xml_bytes(archive.read('xl/_rels/workbook.xml.rels'))
            rels = {}
            for relationship in relationships:
                identifier = relationship.attrib['Id']
                if identifier in rels:
                    raise ValueError('Duplicate workbook relationship')
                rels[identifier] = relationship.attrib
            sheets = []; seen_parts = set()
            for sheet in workbook.findall('m:sheets/m:sheet', NS):
                rel = rels[sheet.attrib[REL]]
                if rel.get('TargetMode') == 'External' or not rel['Type'].endswith('/worksheet'):
                    raise ValueError('Unqualified worksheet relationship')
                member = posixpath.normpath(posixpath.join('xl', rel['Target'])) if not rel['Target'].startswith('/') else rel['Target'].lstrip('/')
                if not member.startswith('xl/worksheets/') or member not in names or member in seen_parts:
                    raise ValueError('Worksheet part missing, duplicate or outside package')
                seen_parts.add(member); sheets.append({'name': sheet.attrib['name'], 'part': member, 'attributes': sheet.attrib})
            variants = [v for v in sheet_schemas(contract) if v['sheets'] == [s['name'] for s in sheets]]
            if len(variants) != 1 or len({s['name'] for s in sheets}) != len(sheets):
                raise ValueError('Workbook sheet schema changed; full original retained')
            if {n for n in names if re.fullmatch(r'xl/worksheets/[^/]+\.xml', n)} != seen_parts:
                raise ValueError('Unaccounted worksheet part')
            strings = []
            if 'xl/sharedStrings.xml' in names:
                strings = [string_text(e) for e in checked_xml_bytes(archive.read('xl/sharedStrings.xml')).findall('m:si', NS)]
            inventory = []
            for info in archive.infolist():
                h = hashlib.sha256()
                with archive.open(info) as stream:
                    for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                        h.update(chunk)
                inventory.append({'name': info.filename, 'bytes': info.file_size, 'sha256': h.hexdigest()})
                if info.filename not in seen_parts and info.filename.lower().endswith(('.xml', '.rels')):
                    raw = archive.read(info)
                    encoding = 'utf-16' if raw.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig'
                    support(None, info.filename, 'package_xml', info.filename, raw.decode(encoding))
            sheet_counts = {}
            for sheet in sheets:
                name, member = sheet['name'], sheet['part']; count = 0; stack = []; seen_rows = set(); row_cells = set()
                with archive.open(member) as stream:
                    for event, element in ET.iterparse(CheckedXmlStream(stream), events=('start', 'end')):
                        if event == 'start':
                            stack.append(element)
                            if len(stack) == 1:
                                if element.tag != M + 'worksheet':
                                    raise ValueError('Unexpected worksheet XML root')
                                support(name, member, 'worksheet_attributes', 'root', canonical(element.attrib))
                            elif element.tag == M + 'sheetData':
                                support(name, member, 'sheet_data_attributes', 'sheetData', canonical(element.attrib))
                            elif element.tag == M + 'row':
                                number = element.attrib.get('r', '')
                                if not re.fullmatch(r'[1-9][0-9]*', number) or int(number) > 1048576 or number in seen_rows:
                                    raise ValueError('Invalid/duplicate worksheet row')
                                seen_rows.add(number); row_cells = set()
                            continue
                        parent = stack[-2] if len(stack) > 1 else None
                        if element.tag == M + 'c' and parent is not None and parent.tag == M + 'row':
                            address = element.attrib.get('r', ''); match = re.fullmatch(r'([A-Z]+)([1-9][0-9]*)', address)
                            if not match or match[2] != parent.attrib['r'] or address in row_cells:
                                raise ValueError('Invalid/duplicate worksheet cell address')
                            column = 0
                            for char in match[1]: column = column * 26 + ord(char) - 64
                            if column > 16384 or element.attrib.get('t', 'n') not in {'n', 's', 'b', 'str', 'inlineStr', 'e', 'd'}:
                                raise ValueError('Unqualified cell column/type')
                            row_cells.add(address); raw, text = cell_value(element, strings)
                            records.append({**base, 'SourceKey': digest(canonical([dataset, source_sha, name, address]).encode()),
                                'SourceSheet': name, 'SourcePart': member, 'CellAddress': address,
                                'SourceRow': int(match[2]), 'SourceColumn': column, 'CellType': element.attrib.get('t', 'n'),
                                'ValuePresent': element.find('m:v', NS) is not None, 'RawValue': raw, 'ValueText': text,
                                'FormulaXml': xml(element.find('m:f', NS)), 'CellXml': xml(element),
                                'CellAttributesJson': canonical(element.attrib), 'RowAttributesJson': canonical(parent.attrib)})
                            count += 1; parent.remove(element); element.clear()
                        elif element.tag == M + 'row':
                            support(name, member, 'row_context', element.attrib['r'], xml(element))
                            parent.remove(element); element.clear()
                        elif parent is not None and parent.tag == M + 'worksheet':
                            if element.tag != M + 'sheetData':
                                support(name, member, 'worksheet_context', element.tag, xml(element))
                            parent.remove(element); element.clear()
                        stack.pop()
                sheet_counts[name] = count
            records.flush(); context.flush()
            if not records.total:
                raise ValueError('Empty source cell corpus')
            metadata = {'sheets': sheets, 'cells_by_sheet': sheet_counts, 'parts': inventory,
                'binary_parts_policy': 'Exact binary/non-XML parts remain in the checksum-verified original; inventory preserves identity.',
                'cell_policy': 'Every explicit source cell; absent cells are not invented. Types, raw values, formula/caches, attributes and formatting/merge context retained. No formula, macro, external link or projection is executed.',
                'row_context_policy': 'Row context XML excludes cells already represented in records; empty rows and non-cell metadata remain.',
                'source_key_policy': contract['source_key_policy']}
            (stage / 'workbook-context.json').write_text(canonical(metadata) + '\n')
        artifacts = {p['name']: p['sha256'] for p in [*records.parts, *context.parts]}
        artifacts['workbook-context.json'] = file_sha(stage / 'workbook-context.json')
        manifest = {**expected, 'row_count': records.total, 'context_records': context.total,
            'sheet_count': len(sheets), 'record_parts': records.parts, 'context_parts': context.parts,
            'source_sheet_schema': variants[0]['id'],
            'artifacts': artifacts, 'licence': contract['licence'], 'attribution': contract['attribution'],
            'macros_executed': False, 'formulas_executed': False, 'external_links_followed': False}
        (stage / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n'); os.rename(stage, target)
    finally:
        if stage.exists(): shutil.rmtree(stage)
    return {'manifest': str(target / 'manifest.json'), 'original': str(original),
        'batch_id': batch, 'row_count': records.total, 'replayed': False, 'source_url': contract['download_url']}


def acquire(contract, output, capture=None, frozen_contracts=None):
    dataset, _ = validate(contract); root = Path(output).resolve(); root.mkdir(parents=True, exist_ok=True)
    lock = root / 'acquisition.lock'; token = str(uuid.uuid4()) + ':' + str(os.getpid())
    with lock.open('x') as stream: os.chmod(lock, 0o600); stream.write(token)
    try:
        if capture:
            return prepare(contract, Path(capture).read_bytes(), root)
        state_path = root / 'state' / 'acquisition.json'; state_path.parent.mkdir(exist_ok=True)
        state = json.loads(state_path.read_text()) if state_path.exists() else {'dataset_id': dataset, 'source_url': contract['download_url']}
        if state['dataset_id'] != dataset or state['source_url'] != contract['download_url']:
            raise ValueError('Independent source state drift')

        def save_state():
            temporary = state_path.with_suffix('.tmp')
            with temporary.open('w') as stream:
                os.chmod(temporary, 0o600); stream.write(json.dumps(state, indent=2) + '\n'); stream.flush(); os.fsync(stream.fileno())
            os.replace(temporary, state_path)

        state['refresh_pending'] = {'attempted_at': datetime.now(timezone.utc).isoformat()}; save_state()
        prior = state.get('capture'); validators = {}
        if prior:
            path = Path(prior['prepared']['original'])
            if not path.is_relative_to(root) or file_sha(path) != prior['http']['sha256']:
                raise ValueError('Retained original drift; conditional reuse held')
            if prior['http'].get('etag'): validators['If-None-Match'] = prior['http']['etag']
            elif prior['http'].get('last_modified'): validators['If-Modified-Since'] = prior['http']['last_modified']
        body, http = fetch(contract['download_url'], contract['acquisition_max_bytes'], validators)
        if body is None:
            if not prior or not validators:
                raise ValueError('Unbound not-modified response')
            body = Path(prior['prepared']['original']).read_bytes()
            http = {**prior['http'], 'revalidation': http}
        state['refresh_pending']['candidate_http'] = http
        save_state()
        attempt = (canonical({'http': http}) + '\n').encode()
        immutable(root / 'http-attempts' / (digest(attempt) + '.json'), attempt)
        preparation_contract = contract
        for checksum, frozen in (frozen_contracts or {}).items():
            if digest(canonical(frozen).encode()) != checksum or frozen['dataset_id'] != dataset or frozen['download_url'] != contract['download_url'] or frozen['licence'] != contract['licence']:
                raise ValueError('Frozen source contract scope drift')
            for manifest_path in (root / 'batches').glob('*/manifest.json'):
                existing = json.loads(manifest_path.read_text())
                if existing['source_sha256'] == digest(body) and existing['contract_sha256'] == checksum:
                    preparation_contract = frozen
        result = prepare(preparation_contract, body, root)
        receipt = {'http': http, 'prepared': result}; encoded = (canonical(receipt) + '\n').encode()
        immutable(root / 'captures' / (digest(encoded) + '.json'), encoded)
        state['capture'] = receipt; state.pop('refresh_pending'); save_state()
        return result
    finally:
        if lock.read_text() == token: lock.unlink()
        else: raise ValueError('Acquisition lock owner changed; preserve lock')


def run_cli(dataset):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--capture', type=Path)
    parser.add_argument('--contract', type=Path)
    parser.add_argument('--contract-history', type=Path)
    args = parser.parse_args(); contract = json.loads((args.contract or Path('config/bronze/' + dataset + '.json')).read_text())
    if contract['dataset_id'] != dataset:
        parser.error('Historical contract must belong to this literal dataset')
    history = {checksum: json.loads(Path(filename).read_text()) for checksum, filename in json.loads(args.contract_history.read_text()).items()} if args.contract_history else None
    print(json.dumps(acquire(contract, args.output, args.capture, history)))
