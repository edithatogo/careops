"""Complete independent ABS SDMX source capture with bounded streaming memory.

SPDX-License-Identifier: Apache-2.0
Original HTTP gzip bodies remain unchanged; no API sample/delta or native delivery
is passed off as a completed bronze dataset.
"""
import argparse
from contextlib import ExitStack
import csv
from datetime import datetime, timezone
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import signal
import uuid
from urllib.request import Request, build_opener
import xml.etree.ElementTree as ET

from ppg_bronze_utilisation import NoRedirect, canonical, digest, file_sha, immutable

FLOWS = {'abs_erp_sa2': 'ERP_ASGS2021', 'abs_lfs_monthly': 'LF',
    'abs_census2021_age_sa2': 'C21_G04_SA2', 'abs_census2021_occupation_sa2': 'C21_G60_SA2'}
S = '{http://www.sdmx.org/resources/sdmxml/schemas/v2_1/structure}'


class RejectXmlDeclarations(ET.TreeBuilder):
    def doctype(self, name, public_id, system_id):
        raise ValueError('XML DTD declarations are unsupported')


def validate(c):
    dataset = c['dataset_id']
    if dataset not in FLOWS or c['dataflow'] != FLOWS[dataset] or c['agency'] != 'ABS' or c['version'] != '1.0.0' or c['flow_name'] != 'bronze_' + dataset + '_intake':
        raise ValueError('Exact selected ABS dataflow required')
    expected = 'https://data.api.abs.gov.au/rest/data/ABS,' + c['dataflow'] + ',1.0.0/all?format=csv'
    structure = 'https://data.api.abs.gov.au/rest/dataflow/ABS/' + c['dataflow'] + '/1.0.0?references=all'
    if c['data_url'] != expected or c['structure_url'] != structure:
        raise ValueError('Complete pinned all-series/period query required')
    if not c['record_api_full_list_required'] or 'Creative Commons Attribution 4.0' not in c['licence']['title']:
        raise ValueError('Full record List and ABS publisher terms required')
    if c['csv_columns'][0] != 'DATAFLOW' or len(c['csv_columns']) != len(set(c['csv_columns'])) or not {'DATAFLOW', 'OBS_VALUE', *c['dimension_names']} <= set(c['csv_columns']):
        raise ValueError('Full source CSV schema required')
    return dataset


def save_state(path, state):
    temporary = path.with_suffix('.tmp'); path.parent.mkdir(parents=True, exist_ok=True)
    with temporary.open('w') as stream:
        os.chmod(temporary, 0o600); stream.write(canonical(state) + '\n'); stream.flush(); os.fsync(stream.fileno())
    os.replace(temporary, path)


def download(c, root, kind):
    url = c['structure_url'] if kind == 'structure' else c['data_url']
    accept = 'application/vnd.sdmx.structure+xml;version=2.1' if kind == 'structure' else 'application/vnd.sdmx.data+csv;version=1.0'
    pending = root / 'downloads' / (str(uuid.uuid4()) + '.partial'); pending.parent.mkdir(exist_ok=True)
    http = {'url': url, 'method': 'GET', 'request_headers': {'Accept': accept, 'Accept-Encoding': 'gzip'},
        'requested_at': datetime.now(timezone.utc).isoformat(), 'transport_complete': False}
    hasher = hashlib.sha256(); count = 0
    try:
        with build_opener(NoRedirect).open(Request(url, headers={'User-Agent': 'PPG-Bronze-Intake/0.1', 'Accept': accept, 'Accept-Encoding': 'gzip'}), timeout=90) as response:
            if response.status != 200 or response.url != url:
                raise ValueError('Unexpected full-query response')
            content = response.headers.get('Content-Type', '')
            if ('xml' not in content.lower() if kind == 'structure' else 'csv' not in content.lower()):
                raise ValueError('Unexpected SDMX source media type')
            encoding = response.headers.get('Content-Encoding', 'identity').lower()
            if encoding not in {'identity', 'gzip'}:
                raise ValueError('Unqualified source content encoding')
            declared = response.headers.get('Content-Length')
            if declared is not None and (int(declared) < 1 or int(declared) > c['transport_max_bytes']):
                raise ValueError('Unqualified original response size')
            http.update(status=response.status, content_type=content, content_encoding=encoding,
                content_length=declared, transfer_encoding=response.headers.get('Transfer-Encoding'),
                etag=response.headers.get('ETag'), last_modified=response.headers.get('Last-Modified'))
            with pending.open('xb') as stream:
                os.chmod(pending, 0o600)
                while chunk := response.read(1024 * 1024):
                    count += len(chunk)
                    if count > c['transport_max_bytes'] or shutil.disk_usage(root).free < c['minimum_free_bytes'] + len(chunk):
                        raise ValueError('Original storage bound reached; partial retained')
                    stream.write(chunk); hasher.update(chunk)
                stream.flush(); os.fsync(stream.fileno())
            if not count or declared is not None and count != int(declared):
                raise ValueError('Incomplete source transport; partial retained')
        checksum = hasher.hexdigest()
        filename = c['dataflow'] + ('.structure.xml' if kind == 'structure' else '.data.csv') + ('.gz' if encoding == 'gzip' else '')
        original = root / 'originals' / checksum / filename; original.parent.mkdir(parents=True, exist_ok=True)
        if original.exists():
            if file_sha(original) != checksum: raise ValueError('Immutable full original drift')
            pending.unlink()  # This invocation's verified duplicate scratch only.
        else:
            pending.rename(original)
        http.update(transport_complete=True, received_at=datetime.now(timezone.utc).isoformat(), bytes=count, sha256=checksum)
        return {'path': str(original), 'http': http}
    except Exception as error:
        http.update(error=str(error), received_bytes=count, partial_path=str(pending))
        immutable(root / 'attempts' / (str(uuid.uuid4()) + '.json'), (canonical(http) + '\n').encode())
        raise


def decoded(stack, original, root):
    path = Path(original['path']).resolve(); http = original['http']
    if not path.is_relative_to(root / 'originals') or file_sha(path) != http['sha256'] or path.stat().st_size != http['bytes'] or not http['transport_complete']:
        raise ValueError('Complete original identity drift')
    raw = stack.enter_context(path.open('rb'))
    if http['content_encoding'] == 'gzip': return stack.enter_context(gzip.GzipFile(fileobj=raw))
    if http['content_encoding'] != 'identity': raise ValueError('Original content encoding drift')
    return raw


def inspect_structure(c, original, root):
    with ExitStack() as stack:
        stream = decoded(stack, original, root); body = stream.read(64 * 1024 * 1024 + 1)
        if len(body) > 64 * 1024 * 1024: raise ValueError('Unqualified structure size')
        # Reading to EOF verifies gzip CRC/trailer, not merely XML's closing tag.
        if stream.read(1): raise ValueError('Structure exceeds source bound')
    tree = ET.fromstring(body, parser=ET.XMLParser(target=RejectXmlDeclarations()))
    flows = [e for e in tree.iter(S + 'Dataflow') if e.attrib.get('id') == c['dataflow']]
    structures = [e for e in tree.iter(S + 'DataStructure') if e.attrib.get('id') == c['dataflow']]
    for matches in [flows, structures]:
        if len(matches) != 1 or matches[0].attrib.get('agencyID') != 'ABS' or matches[0].attrib.get('version') != c['version']:
            raise ValueError('Pinned dataflow/structure version drift')
    refs = [e.attrib for e in flows[0].iter() if e.tag.rsplit('}', 1)[-1] == 'Ref' and e.attrib.get('class') == 'DataStructure']
    if refs != [{'id': c['dataflow'], 'version': c['version'], 'agencyID': 'ABS', 'package': 'datastructure', 'class': 'DataStructure'}]:
        raise ValueError('Dataflow structure reference drift')
    dimensions = structures[0].find('.//' + S + 'DimensionList')
    names = [e.attrib['id'] for e in sorted(dimensions, key=lambda e: int(e.attrib['position']))]
    if names != c['dimension_names']:
        raise ValueError('All publisher dimensions/positions changed')
    attributes = {e.attrib['id'] for e in structures[0].iter(S + 'Attribute')}
    if set(c['csv_columns']) - {'DATAFLOW', 'OBS_VALUE', *names} - attributes:
        raise ValueError('CSV attributes absent from publisher structure')
    return {'dimension_names': names, 'attribute_names': sorted(attributes), 'dataflow_dsd_reference_verified': True, 'decoded_sha256': digest(body),
        'decoded_bytes': len(body), 'gzip_eof_verified': original['http']['content_encoding'] == 'gzip'}


class DigestReader(io.RawIOBase):
    def __init__(self, stream, maximum):
        self.stream = stream; self.maximum = maximum; self.count = 0; self.hasher = hashlib.sha256()

    def readable(self): return True

    def readinto(self, buffer):
        body = self.stream.read(len(buffer)); self.count += len(body)
        if self.count > self.maximum: raise ValueError('Decoded CSV exceeds qualified bound')
        self.hasher.update(body); buffer[:len(body)] = body
        return len(body)


def inspect_csv(c, original, root):
    csv.field_size_limit(2 * 1024 * 1024)
    count = 0; region_types = set(); periods = set()
    expected = 'ABS:' + c['dataflow'] + '(' + c['version'] + ')'
    with ExitStack() as stack:
        stream = decoded(stack, original, root); hashed = DigestReader(stream, c['decoded_max_bytes'])
        text = stack.enter_context(io.TextIOWrapper(io.BufferedReader(hashed), encoding='utf-8-sig', newline=''))
        rows = csv.reader(text, strict=True); header = next(rows)
        if header != c['csv_columns']: raise ValueError('Full source CSV schema changed')
        positions = {name: header.index(name) for name in c['dimension_names']}
        for row in rows:
            if len(row) != len(header) or row[0] != expected or any(row[i] == '' for i in positions.values()):
                raise ValueError('Malformed or out-of-scope source observation')
            count += 1; periods.add(row[positions['TIME_PERIOD']])
            if 'REGION_TYPE' in positions: region_types.add(row[positions['REGION_TYPE']])
        if not count: raise ValueError('Empty complete dataflow response')
        result = {'row_count': count, 'csv_columns': header, 'decoded_sha256': hashed.hasher.hexdigest(),
            'decoded_bytes': hashed.count, 'period_codes': sorted(periods), 'region_type_codes': sorted(region_types),
            'csv_eof_verified': True, 'gzip_eof_verified': original['http']['content_encoding'] == 'gzip',
            'source_key_uniqueness_verified': False}
    return result


def validate_source(c, original, kind):
    http = original['http']; expected = c['structure_url'] if kind == 'structure' else c['data_url']
    if http.get('url') != expected or http.get('method') != 'GET' or http.get('status') != 200 or not http.get('transport_complete'):
        raise ValueError('Exact complete source request proof required')


def acquire(c, output, receipt_file=None):
    dataset = validate(c); root = Path(output).resolve(); root.mkdir(parents=True, exist_ok=True)
    lock = root / 'acquisition.lock'; token = str(uuid.uuid4()) + ':' + str(os.getpid())
    with lock.open('x') as stream: os.chmod(lock, 0o600); stream.write(token)
    state_path = root / 'state' / 'acquisition.json'
    try:
        state = json.loads(state_path.read_text()) if state_path.exists() else {'dataset_id': dataset, 'data_url': c['data_url']}
        if state['dataset_id'] != dataset or state['data_url'] != c['data_url']: raise ValueError('Independent source state drift')
        if receipt_file:
            candidate = json.loads(Path(receipt_file).read_text())
            if candidate['dataset_id'] != dataset or candidate['contract_sha256'] != digest(canonical(c).encode()): raise ValueError('Capture contract scope drift')
        else:
            state['refresh_pending'] = {'at': datetime.now(timezone.utc).isoformat()}; save_state(state_path, state)
            structure = download(c, root, 'structure'); state['refresh_pending']['structure'] = structure; save_state(state_path, state)
            data = download(c, root, 'data'); state['refresh_pending']['data'] = data; save_state(state_path, state)
            candidate = {'dataset_id': dataset, 'contract_sha256': digest(canonical(c).encode()), 'structure': structure, 'data': data}
            transport = (canonical(candidate) + '\n').encode()
            immutable(root / 'transport-captures' / (digest(transport) + '.json'), transport)
        validate_source(c, candidate['structure'], 'structure'); validate_source(c, candidate['data'], 'data')
        structure_info = inspect_structure(c, candidate['structure'], root)
        data_info = inspect_csv(c, candidate['data'], root)
        capture = {**candidate, 'structure_accounting': structure_info, 'data_accounting': data_info,
            'status': 'captured_source_only', 'full_selected_query': True, 'parquet_prepared': False,
            'sharepoint_list_verified': False, 'native_verified': False, 'licence': c['licence'], 'attribution': c['attribution']}
        encoded = (canonical(capture) + '\n').encode(); target = root / 'captures' / (digest(encoded) + '.json'); immutable(target, encoded)
        if not receipt_file:
            state['last_captured'] = str(target); state.pop('refresh_pending'); save_state(state_path, state)
        return {'capture': str(target), 'dataset_id': dataset, 'row_count': data_info['row_count'],
            'transport_bytes': candidate['data']['http']['bytes'], 'decoded_bytes': data_info['decoded_bytes'],
            'status': 'captured_source_only', 'native_verified': False}
    finally:
        if lock.read_text() != token: raise ValueError('Acquisition lock owner changed')
        lock.unlink()


def run_cli(dataset):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--receipt', type=Path)
    parser.add_argument('--prepare', action='store_true', help='Prepare all records from a complete captured source')
    args = parser.parse_args(); c = json.loads(Path('config/bronze/' + dataset + '.json').read_text())
    if c['dataset_id'] != dataset: parser.error('Exact literal ABS dataflow required')
    def terminated(signum, frame):
        # A normal CLI/worker timeout must unwind the active owner's finally.
        # This never releases an existing lock belonging to another process.
        raise SystemExit(128 + signum)
    previous = signal.signal(signal.SIGTERM, terminated)
    try:
        if args.prepare:
            from ppg_bronze_abs_prepare import prepare
            print(json.dumps(prepare(c, args.output, args.receipt)))
        else:
            print(json.dumps(acquire(c, args.output, args.receipt)))
    finally:
        signal.signal(signal.SIGTERM, previous)
