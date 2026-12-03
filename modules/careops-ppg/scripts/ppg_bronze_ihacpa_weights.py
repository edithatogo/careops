"""Independent, lossless IHACPA published price-weight table capture.

SPDX-License-Identifier: Apache-2.0
No formula execution, code normalisation, funding calculation or HHS join.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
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

SUFFIXES = ('admitted_acute', 'admitted_subacute', 'admitted_mental_health',
    'community_mental_health', 'non_admitted', 'emergency_aecc', 'emergency_udg',
    'hospital_acquired_complications', 'avoidable_hospital_readmissions')
DATASETS = {'ihacpa_nwau_weights_' + suffix for suffix in SUFFIXES}
CONTEXT_SCHEMA = {k: pl.String for k in ('SourceSheet', 'CellAddress', 'RawValue',
    'ValueText', 'CellXml', 'RowAttributesJson')}


def validate(c):
    dataset = c['dataset_id']
    if dataset not in DATASETS or c['flow_name'] != 'bronze_' + dataset + '_intake':
        raise ValueError('Exact independent IHACPA child required')
    u = urlparse(c['download_url'])
    if u.scheme != 'https' or u.netloc != 'www.ihacpa.gov.au' or not u.path.startswith('/sites/default/files/') or u.query or u.fragment or not u.path.lower().endswith('.xlsx'):
        raise ValueError('Exact IHACPA workbook URL required')
    if c['licence']['title'] != 'CC BY 4.0' or not c['licence'].get('scope'):
        raise ValueError('Publisher licence and exclusions required')
    columns = c['record_columns']
    if list(columns)[0] != 'B' or len(set(columns.values())) != len(columns) or any(not re.fullmatch('[B-Z]', k) for k in columns):
        raise ValueError('Distinct full source column mapping required')
    if c['data_sheet'] not in c['workbook_sheets'] or len(set(c['workbook_sheets'])) != 9:
        raise ValueError('Full nine-sheet publication context required')
    return dataset, u.path.rsplit('/', 1)[-1]


def prepare(c, body, output):
    dataset, filename = validate(c)
    root = Path(output).resolve(); root.mkdir(parents=True, exist_ok=True)
    source_sha = digest(body); original = root / 'originals' / source_sha / filename
    immutable(original, body)  # Preserve the whole source even when validation holds.
    if len(body) > c['acquisition_max_bytes']:
        raise ValueError('Unqualified source size; original retained')
    batch = digest(canonical([c, source_sha]).encode())
    target = root / 'batches' / batch; target.parent.mkdir(exist_ok=True)
    with ZipFile(original) as archive:
        members = archive.namelist()
        if len(members) != len(set(members)) or len(members) > 10000 or sum(i.file_size for i in archive.infolist()) > 256 * 1024 * 1024:
            raise ValueError('Unqualified workbook archive')
        if any(n.startswith('/') or '..' in n.split('/') or 'vbaproject' in n.lower() for n in members) or archive.testzip():
            raise ValueError('Unsafe/corrupt/macro workbook; original retained')
        workbook = checked_xml_bytes(archive.read('xl/workbook.xml'))
        if workbook.tag != '{' + NS['m'] + '}workbook':
            raise ValueError('Unexpected workbook root')
        relations_list = list(checked_xml_bytes(archive.read('xl/_rels/workbook.xml.rels')))
        relations = {r.attrib['Id']: r for r in relations_list}
        if len(relations) != len(relations_list):
            raise ValueError('Duplicate workbook relationship')
        strings = [string_text(e) for e in checked_xml_bytes(archive.read('xl/sharedStrings.xml')).findall('m:si', NS)] if 'xl/sharedStrings.xml' in members else []
        sheets = workbook.findall('m:sheets/m:sheet', NS)
        names = [s.attrib['name'] for s in sheets]
        if len(set(names)) != len(names) or names != c['workbook_sheets']:
            raise ValueError('Full publication worksheet schema changed')
        context = []; observations = []; occurrence = Counter(); selected = None; parts = set()
        for sheet in sheets:
            name = sheet.attrib['name']; relation = relations[sheet.attrib[REL]]
            if relation.attrib.get('TargetMode') == 'External':
                raise ValueError('External worksheet held')
            part = relation.attrib['Target']
            part = posixpath.normpath(part.lstrip('/') if part.startswith('/') else 'xl/' + part)
            if not part.startswith('xl/worksheets/') or part not in members or part in parts:
                raise ValueError('Unsafe/duplicate worksheet binding')
            parts.add(part); tree = checked_xml_bytes(archive.read(part))
            if tree.tag != '{' + NS['m'] + '}worksheet':
                raise ValueError('Unexpected worksheet root')
            cells_by_address = {}; row_numbers = set()
            for row in tree.findall('m:sheetData/m:row', NS):
                row_number = int(row.attrib['r'])
                if row_number < 1 or row_number in row_numbers:
                    raise ValueError('Duplicate/invalid source row')
                row_numbers.add(row_number); cells = {}
                for cell in row.findall('m:c', NS):
                    address = cell.attrib['r']; match = re.fullmatch(r'([A-Z]+)([1-9][0-9]*)', address)
                    if not match or int(match[2]) != row_number or address in cells_by_address:
                        raise ValueError('Duplicate/invalid source cell')
                    cells_by_address[address] = cell; cells[match[1]] = cell
                    raw, text = cell_value(cell, strings)
                    context.append({'SourceSheet': name, 'CellAddress': address,
                        'RawValue': raw, 'ValueText': text, 'CellXml': xml(cell),
                        'RowAttributesJson': canonical(row.attrib)})
                if name != c['data_sheet'] or row_number < c['data_start_row']:
                    continue
                values = {col: cell_value(cell, strings)[1] for col, cell in cells.items()}
                nonempty = {col: value for col, value in values.items() if value is not None and value.strip()}
                if not nonempty:
                    continue
                if set(nonempty) == {'B'} and nonempty['B'] in c['qualified_footer_texts']:
                    continue
                if set(nonempty) - c['record_columns'].keys():
                    raise ValueError('Nonempty source data outside mapped columns')
                code = values.get('B')
                if not code or not re.fullmatch(c['code_pattern'], code) or not any(v for col, v in nonempty.items() if col != 'B'):
                    raise ValueError('Unknown data row/footer held')
                payload = []
                for col, field in c['record_columns'].items():
                    cell = cells.get(col); raw, text = cell_value(cell, strings)
                    payload.append({'column': col, 'field': field, 'present': cell is not None,
                        'type': cell.attrib.get('t', 'n') if cell is not None else None,
                        'style': cell.attrib.get('s') if cell is not None else None,
                        'raw': raw, 'text': text,
                        'formula_xml': xml(cell.find('m:f', NS)) if cell is not None else None})
                fingerprint = digest(canonical(payload).encode()); ordinal = occurrence[fingerprint]; occurrence[fingerprint] += 1
                key = digest(canonical([dataset, source_sha, name, fingerprint, ordinal]).encode())
                observations.append({'DatasetId': dataset, 'BatchId': batch, 'SourceKey': key,
                    'ObservationKey': digest(canonical([batch, key]).encode()),
                    'SourceSheet': name, 'FinancialYear': c['financial_year'],
                    'ClassificationText': c['classification'], 'SourceRow': row_number,
                    'DuplicateOccurrence': ordinal,
                    **{p['field']: p['text'] for p in payload}, 'SourceRecordJson': canonical(payload)})
            if name == c['data_sheet']:
                selected = cells_by_address
        if not observations or selected is None:
            raise ValueError('Full source table required')
        for address, expected in c['required_header_cells'].items():
            if cell_value(selected.get(address), strings)[1] != expected:
                raise ValueError('Publication title/classification/header changed')
        # Unknown header cells cannot be silently discarded by an old mapping.
        actual_headers = {a: cell_value(v, strings)[1] for a, v in selected.items()
            if int(re.search(r'[0-9]+$', a)[0]) < c['data_start_row'] and cell_value(v, strings)[1] is not None}
        if actual_headers != c['required_header_cells']:
            raise ValueError('Full publication header inventory changed')
        metadata = {'dataset_id': dataset, 'source_sha256': source_sha,
            'source_url': c['download_url'], 'source_filename': filename,
            'licence': c['licence'], 'attribution': c['attribution'],
            'package_parts': [{'name': i.filename, 'bytes': i.file_size,
                'sha256': digest(archive.read(i.filename))} for i in archive.infolist()],
            'package_xml': {n: archive.read(n).decode('utf-8-sig') for n in members if n.lower().endswith(('.xml', '.rels'))},
            'formulas_executed': False, 'macros_executed': False, 'external_links_followed': False}
    observations.sort(key=lambda r: r['SourceKey'])
    schema = {k: pl.Int64 if k in {'SourceRow', 'DuplicateOccurrence'} else pl.String for k in observations[0]}
    frame = pl.DataFrame(observations, schema=schema)
    support = pl.DataFrame(context, schema=CONTEXT_SCHEMA)
    # Exclude local-only dataset/duplicate metadata; mirror all source values.
    list_rows = [{k: v for k, v in row.items() if k not in {'DatasetId', 'DuplicateOccurrence'}} for row in observations]
    if any(len(r['SourceRecordJson']) > 60000 or any(v is not None and len(v) > 60000 for k, v in r.items() if isinstance(v, str)) for r in list_rows):
        raise ValueError('Source row exceeds qualified List field bound')
    expected = {'dataset_id': dataset, 'batch_id': batch, 'schema_version': c['schema_version'],
        'contract_sha256': digest(canonical(c).encode()), 'source_sha256': source_sha,
        'source_url': c['download_url'], 'source_filename': filename,
        'original_path': str(original), 'source_sheet': c['data_sheet'],
        'financial_year': c['financial_year'], 'classification': c['classification'],
        'row_count': frame.height, 'context_cells': support.height,
        'licence': c['licence'], 'licence_reference': c['licence_reference'], 'attribution': c['attribution'],
        'status': 'prepared_local', 'native_verified': False,
        'formulas_executed': False, 'macros_executed': False, 'external_links_followed': False}
    if target.exists():
        m = json.loads((target / 'manifest.json').read_text())
        if any(m.get(k) != v for k, v in expected.items()) or set(m['artifacts']) != {'records.parquet', 'context.parquet', 'workbook-context.json', 'pending-list.json'}:
            raise ValueError('Immutable manifest/source scope drift')
        for name, sha in m['artifacts'].items():
            if file_sha(target / name) != sha:
                raise ValueError('Immutable source artifact drift')
        if not frame.equals(pl.read_parquet(target / 'records.parquet')) or not support.equals(pl.read_parquet(target / 'context.parquet')) or json.loads((target / 'pending-list.json').read_text()) != list_rows or json.loads((target / 'workbook-context.json').read_text()) != metadata:
            raise ValueError('Full cached source/output drift')
        replayed = True
    else:
        stage = Path(tempfile.mkdtemp(prefix='.prepare-', dir=target.parent))
        try:
            for name, value in [('records.parquet', frame), ('context.parquet', support)]:
                value.write_parquet(stage / name)
                if not value.equals(pl.read_parquet(stage / name)):
                    raise ValueError('Full source Parquet roundtrip drift')
            (stage / 'pending-list.json').write_text(canonical(list_rows) + '\n')
            (stage / 'workbook-context.json').write_text(canonical(metadata) + '\n')
            artifacts = {n: file_sha(stage / n) for n in ('records.parquet', 'context.parquet', 'pending-list.json', 'workbook-context.json')}
            (stage / 'manifest.json').write_text(canonical({**expected, 'artifacts': artifacts}) + '\n')
            for p in stage.iterdir(): p.chmod(0o600)
            stage.rename(target); replayed = False
        finally:
            if stage.exists(): shutil.rmtree(stage)
    return {'manifest': str(target / 'manifest.json'), 'original': str(original),
        'list_payload': str(target / 'pending-list.json'), 'batch_id': batch,
        'row_count': frame.height, 'source_url': c['download_url'], 'replayed': replayed}


def acquire(c, output, capture=None):
    dataset, _ = validate(c); root = Path(output).resolve(); root.mkdir(parents=True, exist_ok=True)
    lock = root / 'acquisition.lock'; token = str(uuid.uuid4()) + ':' + str(os.getpid())
    with lock.open('x') as stream:
        os.chmod(lock, 0o600); stream.write(token)
    try:
        if capture:
            return prepare(c, Path(capture).read_bytes(), root)
        state_path = root / 'state' / 'acquisition.json'; state_path.parent.mkdir(exist_ok=True)
        state = json.loads(state_path.read_text()) if state_path.exists() else {'dataset_id': dataset, 'source_url': c['download_url']}
        if state['dataset_id'] != dataset or state['source_url'] != c['download_url']:
            raise ValueError('Independent source state drift')
        def save():
            temporary = state_path.with_suffix('.tmp')
            with temporary.open('w') as stream:
                os.chmod(temporary, 0o600); stream.write(canonical(state) + '\n'); stream.flush(); os.fsync(stream.fileno())
            os.replace(temporary, state_path)
        state['refresh_pending'] = {'at': datetime.now(timezone.utc).isoformat()}; save()
        prior = state.get('capture'); validators = {}
        if prior:
            original = Path(prior['prepared']['original'])
            if not original.is_relative_to(root) or file_sha(original) != prior['http']['sha256']:
                raise ValueError('Retained source original drift')
            if prior['http'].get('etag'): validators['If-None-Match'] = prior['http']['etag']
            elif prior['http'].get('last_modified'): validators['If-Modified-Since'] = prior['http']['last_modified']
        body, http = fetch(c['download_url'], c['acquisition_max_bytes'], validators)
        if body is None:
            if not prior or not validators: raise ValueError('Unbound 304 response')
            body = Path(prior['prepared']['original']).read_bytes(); http = {**prior['http'], 'revalidation': http}
        state['refresh_pending']['candidate_http'] = http; save()
        attempt = (canonical({'http': http}) + '\n').encode()
        immutable(root / 'http-attempts' / (digest(attempt) + '.json'), attempt)
        result = prepare(c, body, root)
        receipt = {'http': http, 'prepared': result}; encoded = (canonical(receipt) + '\n').encode()
        immutable(root / 'captures' / (digest(encoded) + '.json'), encoded)
        state['capture'] = receipt; state.pop('refresh_pending'); save()
        return result
    finally:
        if lock.read_text() != token: raise ValueError('Acquisition lock owner changed')
        lock.unlink()


def run_cli(dataset):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--capture', type=Path)
    args = parser.parse_args()
    c = json.loads(Path('config/bronze/' + dataset + '.json').read_text())
    if c['dataset_id'] != dataset: parser.error('Exact literal dataset required')
    print(json.dumps(acquire(c, args.output, args.capture)))
