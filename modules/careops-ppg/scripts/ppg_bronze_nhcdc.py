"""Independent NHCDC source worksheet/cell bronze capture.

SPDX-License-Identifier: Apache-2.0
XLSM payloads are retained as inert bytes, never executed or converted by Office.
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
from ppg_bronze_phidu import Partitions, CELL_SCHEMA, CONTEXT_SCHEMA, account, sheet_schemas

M = '{' + NS['m'] + '}'
TABLES = {'ihacpa_nhcdc_public_1_overview': '1 Overview',
 'ihacpa_nhcdc_public_2_nhcdc_out_of_scope_reporting': '2 NHCDC Out of Scope Reporting',
 'ihacpa_nhcdc_public_3_direct_indirect': '3 Direct Indirect',
 'ihacpa_nhcdc_public_4_acute_cost_wghts': '4 Acute Cost Wghts',
 'ihacpa_nhcdc_public_5_acute_overview': '5 Acute Overview',
 'ihacpa_nhcdc_public_6_acute_product': '6 Acute Product',
 'ihacpa_nhcdc_public_7_subacute_ansnap_ep': '7 Subacute ANSNAP Ep',
 'ihacpa_nhcdc_public_8_subacute_ansnap_ph': '8 Subacute ANSNAP Ph',
 'ihacpa_nhcdc_public_9_subacute_overview': '9 Subacute Overview',
 'ihacpa_nhcdc_public_10_subacute_product': '10 Subacute Product',
 'ihacpa_nhcdc_public_11_ed_aecc_table': '11 ED AECC Table',
 'ihacpa_nhcdc_public_12_ed_overview': '12 ED Overview',
 'ihacpa_nhcdc_public_13_ed_by_end_status': '13 ED by End Status',
 'ihacpa_nhcdc_public_14_nap_tier_2_table': '14 NAP Tier 2 Table',
 'ihacpa_nhcdc_public_15_nap_overview': '15 NAP Overview',
 'ihacpa_nhcdc_public_16_mh_admitted_table_episode': '16 MH Admitted Table - Episode',
 'ihacpa_nhcdc_public_17_mh_admitted_table_phase': '17 MH Admitted Table - Phase',
 'ihacpa_nhcdc_public_18_mh_community_table_episode': '18 MH Community Table - Episode',
 'ihacpa_nhcdc_public_19_mh_community_table_phase': '19 MH Community Table - Phase',
 'ihacpa_nhcdc_public_20_mh_overview': '20 MH Overview',
 'ihacpa_nhcdc_public_21_mh_cost_bucket': '21 MH Cost Bucket',
 'ihacpa_nhcdc_public_22_mh_line_item': '22 MH Line Item',
 'ihacpa_nhcdc_public_23_other_stream_product': '23 Other Stream Product',
 'ihacpa_nhcdc_public_24_contracted_care': '24 Contracted Care'}


def validate(contract):
    dataset = contract['dataset_id']
    if dataset not in TABLES or TABLES[dataset] != contract['data_sheet'] or contract['flow_name'] != 'bronze_' + dataset + '_intake':
        raise ValueError('Exact independent NHCDC table required')
    u = urlparse(contract['download_url'])
    if u.scheme != 'https' or u.netloc != 'www.ihacpa.gov.au' or not u.path.startswith('/sites/default/files/') or u.query or u.fragment or not u.path.lower().endswith('.xlsm'):
        raise ValueError('Exact publisher XLSM URL required')
    if contract['licence']['title'] != 'CC BY 4.0 publication terms with stated exclusions retained' or not contract['licence'].get('reference'):
        raise ValueError('NHCDC publisher licence/exclusions required')
    if len(contract['sheets']) != 25 or len(set(contract['sheets'])) != 25 or contract['data_sheet'] not in contract['sheets'] or contract['expected_macro_parts'] != ['xl/vbaProject.bin']:
        raise ValueError('Exact full source publication schema/macro policy required')
    return dataset, u.path.rsplit('/', 1)[-1]


def expected_manifest(contract, root, source_sha):
    dataset, filename = validate(contract)
    original = root / 'originals' / source_sha / filename
    contract_sha = digest(canonical(contract).encode()); batch = digest(canonical([contract, source_sha]).encode())
    return {'dataset_id': dataset, 'batch_id': batch, 'contract_sha256': contract_sha,
        'schema_version': contract['schema_version'], 'source_sha256': source_sha,
        'selected_sheet': contract['data_sheet'], 'publication_edition': contract['publication_edition'],
        'source_url': contract['download_url'], 'source_filename': filename,
        'original_path': str(original), 'status': 'prepared_local', 'native_verified': False,
        'licence': contract['licence'], 'attribution': contract['attribution'],
        'macros_executed': False, 'formulas_executed': False, 'external_links_followed': False}


def verify_cached(contract, target, expected):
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
            or set(metadata['cells_by_sheet']) != {contract['data_sheet']}
            or manifest.get('selected_sheet') != contract['data_sheet']
            or metadata.get('selected_sheet') != contract['data_sheet']
            or len(variants) != 1 or manifest['sheet_count'] != len(actual_sheets)
            or manifest.get('source_sheet_schema', 'base') != variants[0]['id']):
        raise ValueError('Cached worksheet/cell accounting drift')
    if manifest.get('macro_present') is not True or manifest.get('macro_parts') != metadata.get('macro_parts') or {p['name'] for p in metadata.get('macro_parts', [])} != set(contract['expected_macro_parts']):
        raise ValueError('Cached inert macro inventory drift')
    return {'manifest': str(target / 'manifest.json'), 'original': expected['original_path'],
        'batch_id': expected['batch_id'], 'row_count': manifest['row_count'], 'replayed': True, 'source_url': contract['download_url']}


def verify_batch(contract, manifest_path, output):
    root = Path(output).resolve(); path = Path(manifest_path).resolve()
    manifest = json.loads(path.read_text()); source_sha = manifest['source_sha256']
    if not isinstance(source_sha, str) or not re.fullmatch(r'[a-f0-9]{64}', source_sha):
        raise ValueError('Exact source SHA required')
    expected = expected_manifest(contract, root, source_sha)
    if path != root / 'batches' / expected['batch_id'] / 'manifest.json':
        raise ValueError('Exact independent batch manifest required')
    if file_sha(expected['original_path']) != source_sha:
        raise ValueError('Original source drift')
    return verify_cached(contract, path.parent, expected)


def prepare(contract, body, output):
    dataset, filename = validate(contract); root = Path(output).resolve(); root.mkdir(parents=True, exist_ok=True)
    source_sha = digest(body); original = root / 'originals' / source_sha / filename
    immutable(original, body)
    if len(body) > contract['acquisition_max_bytes']:
        raise ValueError('Workbook exceeds qualified source bound; original retained')
    contract_sha = digest(canonical(contract).encode()); batch = digest(canonical([contract, source_sha]).encode())
    target = root / 'batches' / batch; target.parent.mkdir(exist_ok=True)
    expected = expected_manifest(contract, root, source_sha)
    if target.exists():
        return verify_cached(contract, target, expected)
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
            macro_parts = sorted(name for name in names if 'vbaproject' in name.lower())
            if macro_parts != sorted(contract['expected_macro_parts']) or archive.testzip():
                raise ValueError('Macro package policy changed or corrupt archive; nothing executed')
            if any(name.startswith('/') or '..' in name.split('/') or '\\' in name for name in names):
                raise ValueError('Unsafe archive member path')
            workbook = checked_xml_bytes(archive.read('xl/workbook.xml'))
            if workbook.tag != M + 'workbook':
                raise ValueError('Unexpected workbook XML root')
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
            sheet_counts = {}; title_cells = {}
            for sheet in sheets:
                name, member = sheet['name'], sheet['part']
                if name != contract['data_sheet']:
                    raw = archive.read(member)
                    encoding = 'utf-16' if raw.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig'
                    support(name, member, 'other_worksheet_xml', member, raw.decode(encoding))
                    continue
                count = 0; stack = []; seen_rows = set(); row_cells = set()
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
                            if text and text.startswith('Appendix'):
                                title_cells[address] = text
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
            if title_cells != contract['required_title_cells']:
                raise ValueError('Selected source title/period/classification changed; original retained')
            records.flush(); context.flush()
            if not records.total:
                raise ValueError('Empty source cell corpus')
            metadata = {'sheets': sheets, 'selected_sheet': contract['data_sheet'], 'cells_by_sheet': sheet_counts, 'parts': inventory,
                'macro_parts': [p for p in inventory if p['name'] in macro_parts],
                'context_worksheet_policy': 'Other worksheets remain exact raw XML in context, never unioned into the selected table cell records.',
                'binary_parts_policy': 'Exact binary/non-XML parts remain in the checksum-verified original; inventory preserves identity.',
                'cell_policy': 'Every explicit source cell; absent cells are not invented. Types, raw values, formula/caches, attributes and formatting/merge context retained. No formula, macro, external link or projection is executed.',
                'row_context_policy': 'Row context XML excludes cells already represented in records; empty rows and non-cell metadata remain.',
                'source_key_policy': contract['source_key_policy']}
            (stage / 'workbook-context.json').write_text(canonical(metadata) + '\n')
        artifacts = {p['name']: p['sha256'] for p in [*records.parts, *context.parts]}
        artifacts['workbook-context.json'] = file_sha(stage / 'workbook-context.json')
        manifest = {**expected, 'row_count': records.total, 'context_records': context.total,
            'sheet_count': len(sheets), 'record_parts': records.parts, 'context_parts': context.parts,
            'source_sheet_schema': variants[0]['id'], 'macro_present': bool(macro_parts),
            'macro_parts': [p for p in inventory if p['name'] in macro_parts],
            'artifacts': artifacts, 'licence': contract['licence'], 'attribution': contract['attribution'],
            'macros_executed': False, 'formulas_executed': False, 'external_links_followed': False}
        (stage / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n'); os.rename(stage, target)
    finally:
        if stage.exists(): shutil.rmtree(stage)
    return {'manifest': str(target / 'manifest.json'), 'original': str(original),
        'batch_id': batch, 'row_count': records.total, 'replayed': False, 'source_url': contract['download_url']}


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
    import signal
    def terminate(signum, frame):
        raise SystemExit(128 + signum)
    signal.signal(signal.SIGTERM, terminate)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--capture', type=Path)
    parser.add_argument('--verify-manifest', type=Path)
    args = parser.parse_args()
    contract = json.loads(Path('config/bronze/' + dataset + '.json').read_text())
    if contract['dataset_id'] != dataset:
        parser.error('Exact literal NHCDC child required')
    if args.verify_manifest:
        if args.capture:
            parser.error('Select capture or read-only batch verification')
        result = verify_batch(contract, args.verify_manifest, args.output)
    else:
        result = acquire(contract, args.output, args.capture)
    print(json.dumps(result))
