"""Lossless full ABS observation preparation with stable revision identity.

SPDX-License-Identifier: Apache-2.0
SQLite is bounded, process-local scratch in RAM; original source files are never
rewritten. Parquet/list payload preparation is distinct from native acceptance.
"""
from contextlib import ExitStack
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import resource
import re
import shutil
import sqlite3
import sys
import tempfile
import uuid
import xml.etree.ElementTree as ET
if __package__:
    from .ppg_workbook_xml import checked_xml_bytes
else:
    from ppg_workbook_xml import checked_xml_bytes
import zlib

import polars as pl
from ppg_bronze_abs import validate, validate_source, decoded, DigestReader, inspect_structure, save_state
from ppg_bronze_utilisation import canonical, digest, file_sha, immutable
from ppg_bronze_phidu import Partitions, account

SYSTEM_FIELDS = ('BronzeDatasetId', 'BatchId', 'SourceKey', 'ObservationKey', 'SourceRecordJson')
MEMORY_DB_BYTES = 3 * 1024 * 1024 * 1024


def semantic_structure(body):
    """Ignore the SDMX transport Header, not any structure/code/label content."""
    tree = checked_xml_bytes(body)
    structures = [e for e in tree if e.tag.rsplit('}', 1)[-1] == 'Structures']
    if len(structures) != 1: raise ValueError('One complete SDMX Structures tree required')
    def normalized(e):
        text = e.text if e.text and not e.text.isspace() else None
        tail = e.tail if e.tail and not e.tail.isspace() else None
        children = [normalized(child) for child in e]
        # Mixed XML text remains ordered. Code/artefact collections are sets;
        # dimension order is explicit in the retained position attributes.
        if not text and not any(child[3] for child in children):
            children.sort(key=canonical)
        return [e.tag, dict(sorted(e.attrib.items())), text, tail, children]
    value = normalized(structures[0])
    return digest(canonical(value).encode())


def row_key(c, row):
    return digest(canonical([c['dataset_id'], c['agency'], c['dataflow'], c['version'],
        [[name, row[name]] for name in c['dimension_names']]]).encode())


def record_schema(c):
    if set(SYSTEM_FIELDS) & set(c['csv_columns']): raise ValueError('Source/system field collision')
    return {name: pl.String for name in [*c['csv_columns'], *SYSTEM_FIELDS]}


def record(c, batch, key, payload):
    row = json.loads(payload)
    if set(row) != set(c['csv_columns']) or any(not isinstance(v, str) for v in row.values()) or row_key(c, row) != key:
        raise ValueError('Full source field/key drift')
    return {**row, 'BronzeDatasetId': c['dataset_id'], 'BatchId': batch, 'SourceKey': key,
        'ObservationKey': digest(canonical([batch, key]).encode()), 'SourceRecordJson': payload}


class StorageBoundedParts(Partitions):
    def __init__(self, stage, schema, minimum_free):
        super().__init__(stage, 'records', schema); self.minimum_free = minimum_free

    def flush(self):
        if self.rows and shutil.disk_usage(self.stage).free < self.minimum_free + self.bytes:
            raise ValueError('Parquet storage bound reached; full originals retained')
        super().flush()


def verify_batch(c, target, expected, desired_rows=None):
    m = json.loads((target / 'manifest.json').read_text())
    if any(m.get(k) != v for k, v in expected.items()): raise ValueError('Immutable ABS batch identity drift')
    parts = m['record_parts']; names = [p['name'] for p in parts]
    if not parts or names != ['records-' + str(i).zfill(6) + '.parquet' for i in range(len(parts))] or set(m['artifacts']) != {*names, 'schema-context.json'}:
        raise ValueError('Complete ABS partition inventory required')
    for name, checksum in m['artifacts'].items():
        if name not in {*names, 'schema-context.json'} or file_sha(target / name) != checksum:
            raise ValueError('Immutable ABS artifact drift')
    primary = m['primary_capture']
    for kind in ['structure', 'data']:
        original = primary[kind]; validate_source(c, original, kind)
        p = Path(original['path']).resolve()
        if not p.is_relative_to(target.parent.parent / 'originals') or file_sha(p) != original['http']['sha256'] or p.stat().st_size != original['http']['bytes']:
            raise ValueError('Retained primary original drift')
    schema = record_schema(c); total = 0; last = None; content = hashlib.sha256()
    for part in parts:
        path = target / part['name']
        if dict(pl.scan_parquet(path).collect_schema()) != schema: raise ValueError('Full ABS partition schema drift')
        n, checksum = account(path)
        if n != part['rows'] or checksum != part['content_sha256'] or part['sha256'] != m['artifacts'][part['name']] or path.stat().st_size != part['bytes']:
            raise ValueError('Full ABS partition accounting drift')
        for frame in pl.scan_parquet(path).collect_batches(chunk_size=10000):
            for row in frame.iter_rows(named=True):
                key = row['SourceKey']; payload = row['SourceRecordJson']
                if last is not None and key <= last or record(c, m['batch_id'], key, payload) != row:
                    raise ValueError('Full ABS row content/identity/order drift')
                if desired_rows is not None:
                    wanted = next(desired_rows, None)
                    if wanted is None or wanted[0].hex() != key or zlib.decompress(wanted[1]).decode() != payload:
                        raise ValueError('Current full source/Parquet drift')
                content.update(bytes.fromhex(key)); content.update(payload.encode() + b'\n'); last = key
        total += n
    if total != m['row_count'] or content.hexdigest() != m['source_content_sha256'] or desired_rows is not None and next(desired_rows, None) is not None:
        raise ValueError('Full source observation inventory drift')
    return m


def prepare(c, output, receipt_file=None):
    dataset = validate(c); root = Path(output).resolve(); root.mkdir(parents=True, exist_ok=True)
    lock = root / 'acquisition.lock'; token = str(uuid.uuid4()) + ':' + str(os.getpid())
    with lock.open('x') as stream: os.chmod(lock, 0o600); stream.write(token)
    state_file = root / 'state' / 'preparation.json'; db = None; stage = None; state = None
    try:
        state = json.loads(state_file.read_text()) if state_file.exists() else {'dataset_id': dataset}
        if state['dataset_id'] != dataset: raise ValueError('Independent preparation state drift')
        receipt = Path(receipt_file).resolve() if receipt_file else Path(json.loads((root / 'state' / 'acquisition.json').read_text())['last_captured']).resolve()
        encoded = receipt.read_bytes()
        if not receipt.is_relative_to(root / 'captures') or receipt.stem != digest(encoded): raise ValueError('Immutable source capture scope drift')
        capture = json.loads(encoded)
        if capture['dataset_id'] != dataset or capture['contract_sha256'] != digest(canonical(c).encode()) or not capture['full_selected_query'] or capture['status'] != 'captured_source_only':
            raise ValueError('Exact complete source capture required')
        state['preparation_pending'] = {'at': datetime.now(timezone.utc).isoformat(), 'capture': str(receipt)}; save_state(state_file, state)
        for kind in ['structure', 'data']: validate_source(c, capture[kind], kind)
        structure_info = inspect_structure(c, capture['structure'], root)
        with ExitStack() as stack:
            structure_body = decoded(stack, capture['structure'], root).read(64 * 1024 * 1024 + 1)
        if digest(structure_body) != structure_info['decoded_sha256']: raise ValueError('Structure changed during read')
        metadata_sha = semantic_structure(structure_body)
        db = sqlite3.connect(':memory:'); db.execute('PRAGMA page_size=4096'); db.execute('PRAGMA max_page_count=' + str(MEMORY_DB_BYTES // 4096)); db.execute('PRAGMA temp_store=MEMORY')
        db.execute('CREATE TABLE observations (source_key BLOB PRIMARY KEY, payload BLOB NOT NULL) WITHOUT ROWID')
        count = 0; maximum_payload = 0; expected_flow = 'ABS:' + c['dataflow'] + '(' + c['version'] + ')'
        with ExitStack() as stack:
            hashed = DigestReader(decoded(stack, capture['data'], root), c['decoded_max_bytes'])
            text = stack.enter_context(io.TextIOWrapper(io.BufferedReader(hashed), encoding='utf-8-sig', newline=''))
            csv.field_size_limit(2 * 1024 * 1024); rows = csv.reader(text, strict=True); header = next(rows)
            if header != c['csv_columns']: raise ValueError('Full source CSV schema drift')
            with db:
                for values in rows:
                    if len(values) != len(header): raise ValueError('Incomplete source CSV row')
                    row = dict(zip(header, values))
                    if row['DATAFLOW'] != expected_flow or any(row[k] == '' for k in c['dimension_names']): raise ValueError('Source observation scope drift')
                    key = row_key(c, row); payload = canonical(row).encode(); maximum_payload = max(maximum_payload, len(payload))
                    try: db.execute('INSERT INTO observations VALUES (?,?)', (bytes.fromhex(key), zlib.compress(payload, 1)))
                    except sqlite3.IntegrityError as error: raise ValueError('Duplicate publisher dimension/period key; full original retained') from error
                    count += 1
                    if count % 250000 == 0: print(canonical({'dataset_id': dataset, 'phase': 'source-key-check', 'rows': count}), file=sys.stderr, flush=True)
            if count != capture['data_accounting']['row_count'] or hashed.count != capture['data_accounting']['decoded_bytes'] or hashed.hasher.hexdigest() != capture['data_accounting']['decoded_sha256']:
                raise ValueError('Complete source capture accounting drift')
        if file_sha(capture['data']['path']) != capture['data']['http']['sha256']: raise ValueError('Original changed during preparation')
        content = hashlib.sha256()
        for key, compressed in db.execute('SELECT source_key,payload FROM observations ORDER BY source_key'):
            content.update(key); content.update(zlib.decompress(compressed) + b'\n')
        content_sha = content.hexdigest(); batch = digest(canonical([c, 'abs-observations-v1', metadata_sha, content_sha]).encode())
        expected = {'dataset_id': dataset, 'batch_id': batch, 'schema_version': c['schema_version'],
            'contract_sha256': digest(canonical(c).encode()), 'source_content_sha256': content_sha,
            'structure_semantic_sha256': metadata_sha, 'row_count': count,
            'status': 'prepared_local', 'native_verified': False, 'sharepoint_list_verified': False,
            'source_key_uniqueness_verified': True, 'full_selected_query': True,
            'licence': c['licence'], 'attribution': c['attribution']}
        batch_root = root / 'batches'; batch_root.mkdir(exist_ok=True); target = batch_root / batch
        def desired(): return iter(db.execute('SELECT source_key,payload FROM observations ORDER BY source_key'))
        if target.exists():
            manifest = verify_batch(c, target, expected, desired()); replayed = True
        else:
            stage = Path(tempfile.mkdtemp(prefix='.prepare-', dir=batch_root))
            writer = StorageBoundedParts(stage, record_schema(c), c['minimum_free_bytes'])
            for key, compressed in desired(): writer.append(record(c, batch, key.hex(), zlib.decompress(compressed).decode()))
            writer.flush()
            if writer.total != count: raise ValueError('Full observation Parquet count drift')
            context = {'source_columns': c['csv_columns'], 'dimension_names': c['dimension_names'],
                'source_data_url': c['data_url'], 'source_structure_url': c['structure_url'],
                'structure_semantic_sha256': metadata_sha,
                'structure_identity_policy': 'SDMX Structures tree, exact nonblank text/attributes and all code/label content; ignore transport Header, XML framing whitespace and unordered artefact/code collection order. Dimension positions retained. Full original metadata remains in every source capture.',
                'source_key_policy': 'SHA-256 of dataset/agency/dataflow/version and all ordered dimension/code pairs, including source period. Never infer a new classification or delete observations from missing/incomplete responses.',
                'source_value_policy': 'Every CSV source column remains a string, including empty, zero, suppression, codes and numeric lexemes. No float conversion, trimming or recomputation.',
                'list_payload_policy': 'All source columns plus BronzeDatasetId, SourceKey, ObservationKey, BatchId and exact SourceRecordJson. Full dedicated List required; native encoding/scale/readback remain unqualified.'}
            (stage / 'schema-context.json').write_text(canonical(context) + '\n')
            artifacts = {p['name']: p['sha256'] for p in writer.parts}; artifacts['schema-context.json'] = file_sha(stage / 'schema-context.json')
            manifest = {**expected, 'record_parts': writer.parts, 'artifacts': artifacts,
                'primary_capture': {kind: capture[kind] for kind in ['structure', 'data']},
                'maximum_source_record_json_bytes': maximum_payload,
                'list_payload_prepared_local': True, 'memory_db_limit_bytes': MEMORY_DB_BYTES}
            (stage / 'manifest.json').write_text(canonical(manifest) + '\n')
            for file in stage.iterdir(): file.chmod(0o600)
            verify_batch(c, stage, expected, desired())
            stage.rename(target); stage = None; replayed = False
        proof = {'dataset_id': dataset, 'batch_id': batch, 'capture': str(receipt), 'capture_sha256': digest(encoded),
            'row_count': count, 'source_content_sha256': content_sha, 'structure_semantic_sha256': metadata_sha,
            'source_key_uniqueness_verified': True, 'full_parquet_source_equality_verified': True,
            'replayed': replayed, 'native_verified': False, 'at': datetime.now(timezone.utc).isoformat()}
        data = (canonical(proof) + '\n').encode(); proof_path = root / 'preparation-captures' / (digest(data) + '.json'); immutable(proof_path, data)
        state['last_prepared'] = {'batch_id': batch, 'manifest': str(target / 'manifest.json'), 'proof': str(proof_path), 'native_verified': False}
        state.pop('preparation_pending'); save_state(state_file, state)
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == 'darwin' else 1024)
        return {'dataset_id': dataset, 'batch_id': batch, 'manifest': str(target / 'manifest.json'), 'proof': str(proof_path),
            'row_count': count, 'replayed': replayed, 'part_count': len(manifest['record_parts']),
            'parquet_bytes': sum(p['bytes'] for p in manifest['record_parts']), 'process_peak_rss_bytes': peak,
            'native_verified': False}
    except Exception as error:
        if state is not None and state.get('dataset_id') == dataset and 'preparation_pending' in state:
            state['preparation_pending']['error'] = str(error); save_state(state_file, state)
        raise
    finally:
        if db is not None: db.close()
        if stage is not None and stage.exists(): shutil.rmtree(stage)
        if lock.read_text() != token: raise ValueError('Acquisition lock owner changed')
        lock.unlink()


def list_payload_rows(c, manifest, part):
    """Stream exact full source rows; no multi-gigabyte pending JSON substitute."""
    m = json.loads(Path(manifest).read_text()); target = Path(manifest).parent
    validate(c)
    if m['dataset_id'] != c['dataset_id'] or m['contract_sha256'] != digest(canonical(c).encode()) or m['status'] != 'prepared_local' or not m['source_key_uniqueness_verified'] or not re.fullmatch('[a-f0-9]{64}', m['batch_id']) or not re.fullmatch(r'records-[0-9]{6}\.parquet', part) or part not in [p['name'] for p in m['record_parts']] or file_sha(target / part) != m['artifacts'][part]:
        raise ValueError('Exact complete source part required')
    for frame in pl.scan_parquet(target / part).collect_batches(chunk_size=10000):
        for row in frame.iter_rows(named=True):
            if record(c, m['batch_id'], row['SourceKey'], row['SourceRecordJson']) != row:
                raise ValueError('Full List payload source drift')
            yield row
