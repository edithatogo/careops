"""Independent source-faithful shapefile/GeoParquet intake.

SPDX-License-Identifier: Apache-2.0
No geometry repair, reprojection, ring reorientation or analytical joins.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import signal
import struct
import tempfile
import uuid
from zipfile import ZipFile

import pyarrow as pa
import pyarrow.parquet as pq
from pyproj import CRS
import shapefile
from shapely.geometry import shape as geometry_shape
from shapely import from_wkb, to_wkb

from ppg_bronze_utilisation import canonical, digest, file_sha, immutable, fetch

DATASETS = {
    'geography_mmm2023', 'geography_dpa_gp', 'geography_dws_specialist',
    'geography_asgs_sa2_2021', 'geography_asgs_sa4_2021', 'geography_lga_2025',
}
META = {'BronzeDatasetId': pa.string(), 'BatchId': pa.string(),
        'SourceKey': pa.string(), 'SourceRecordIndex': pa.int64(),
        'SourceDeleted': pa.bool_(), 'SourceDbfBytes': pa.binary(),
        'SourceShapeBytes': pa.binary(), 'SourceShapeType': pa.int32(),
        'SourceRecordJson': pa.string(), 'geometry': pa.binary()}


def validate(c):
    dataset = c['dataset_id']
    if dataset not in DATASETS or c['flow_name'] != 'bronze_' + dataset + '_intake':
        raise ValueError('Exact independent geography contract required')
    if (len(c['layers']) != 1 or c['shape_types'] != [0, 5]
            or c['dbf_encoding'] not in {'utf-8', 'cp1252'}
            or not c['licence'].get('title') or not c.get('attribution')):
        raise ValueError('Unqualified source schema/CRS/terms')
    # Bind each literal CLI to its reviewed public source, not arbitrary URLs.
    registered = json.loads((Path(__file__).resolve().parents[1] /
                            'config/bronze/dataset-contracts.json').read_text())
    source = next(d for d in registered['datasets'] if d['dataset_id'] == dataset)
    if (c['download_url'] != source['source']['qualified_archive_url']
            or c['layers'] != source['source']['layers'] or c['licence'] != source['licence']):
        raise ValueError('Source URL/schema/licence differs from reviewed register')
    if c['key_policy'] == 'publisher_feature_identity':
        if c['key_fields'] != source['source_key_policy']['fields']:
            raise ValueError('Publisher identity fields changed')
    elif dataset != 'geography_dws_specialist' or c['key_fields'] != []:
        raise ValueError('Unqualified content identity policy')
    return dataset, c['download_url'].rsplit('/', 1)[-1]


def archive_members(body, c):
    """Read without extraction; retain an inventory including nested archives."""
    inventory = []; files = {}; total = 0
    def visit(payload, prefix='', depth=0):
        nonlocal total
        with ZipFile(io.BytesIO(payload)) as archive:
            names = archive.namelist()
            if len(names) != len(set(names)):
                raise ValueError('Duplicate archive paths')
            for member in archive.infolist():
                path = PurePosixPath(member.filename)
                if (path.is_absolute() or '..' in path.parts or '\\' in member.filename
                        or member.flag_bits & 1):
                    raise ValueError('Unsafe/encrypted archive member')
                if member.is_dir():
                    continue
                total += member.file_size
                if total > c['archive_max_decoded_bytes'] or len(inventory) >= c['archive_max_members']:
                    raise ValueError('Archive exceeds qualified bound')
                value = archive.read(member)  # CRC and complete decoded bytes.
                name = prefix + member.filename
                inventory.append({'name': name, 'bytes': len(value), 'sha256': digest(value)})
                if name.lower().endswith('.zip'):
                    if depth:
                        raise ValueError('Unexpected additional nested archive')
                    visit(value, name + '!/', depth + 1)
                else:
                    files[name] = value
    visit(body)
    return files, inventory


def dbf_rows(body, expected, encoding):
    if len(body) < 33:
        raise ValueError('Truncated DBF')
    count, header, length = struct.unpack_from('<IHH', body, 4)
    fields = []; cursor = 32
    while cursor < header and body[cursor] != 13:
        raw = body[cursor:cursor + 32]
        if len(raw) != 32:
            raise ValueError('Truncated DBF descriptor')
        fields.append({'name': raw[:11].split(b'\0')[0].decode('ascii'),
                       'type': chr(raw[11]), 'length': raw[16], 'decimals': raw[17]})
        cursor += 32
    if (fields != expected or cursor + 1 != header or body[cursor] != 13
            or sum(f['length'] for f in fields) + 1 != length
            or body[header + count * length:] not in (b'', b'\x1a')):
        raise ValueError('Unknown/truncated DBF schema or trailing records')
    rows = []
    for i in range(count):
        raw = body[header + i * length:header + (i + 1) * length]
        if len(raw) != length or raw[0:1] not in (b' ', b'*'):
            raise ValueError('Truncated/unknown DBF record flag')
        offset = 1; values = {}
        for f in fields:
            # Exact fixed-width strings, including padding and numeric lexemes.
            values[f['name']] = raw[offset:offset + f['length']].decode(encoding, errors='strict')
            offset += f['length']
        rows.append((raw, raw[0:1] == b'*', values))
    return rows


def shape_records(body, index):
    if (len(body) < 100 or struct.unpack_from('>i', body)[0] != 9994
            or struct.unpack_from('>i', body, 24)[0] * 2 != len(body)
            or struct.unpack_from('<ii', body, 28) != (1000, 5)):
        raise ValueError('Unknown/truncated polygon SHP header')
    if len(index) < 100 or index[:24] != body[:24] or index[28:100] != body[28:100]:
        raise ValueError('SHX header differs')
    if struct.unpack_from('>i', index, 24)[0] * 2 != len(index) or (len(index) - 100) % 8:
        raise ValueError('Truncated SHX')
    cursor = 100; records = []
    while cursor < len(body):
        number, words = struct.unpack_from('>ii', body, cursor)
        if words < 2 or number != len(records) + 1 or cursor + 8 + words * 2 > len(body):
            raise ValueError('SHP record numbering/length mismatch')
        j = 100 + len(records) * 8
        if index[j:j + 8] != struct.pack('>ii', cursor // 2, words):
            raise ValueError('SHP/SHX record alignment mismatch')
        records.append(body[cursor + 8:cursor + 8 + words * 2]); cursor += 8 + words * 2
    if len(index) != 100 + 8 * len(records):
        raise ValueError('SHP/SHX feature count mismatch')
    return records


def ring_fingerprints(rings):
    return Counter(digest(b''.join(struct.pack('<dd', *point) for point in ring)) for ring in rings)


def geometry_rings(geometry):
    polygons = [geometry] if geometry.geom_type == 'Polygon' else list(geometry.geoms)
    return [list(r.coords) for p in polygons for r in [p.exterior, *p.interiors]]


def convert_geometry(source):
    if source.shapeType == 0:
        return None
    if source.shapeType != 5:
        raise ValueError('Z/M or other unqualified geometry: never drop coordinates')
    rings = [source.points[start:(source.parts[i + 1] if i + 1 < len(source.parts) else len(source.points))]
             for i, start in enumerate(source.parts)]
    if not rings or any(len(r) < 4 or r[0] != r[-1] for r in rings):
        raise ValueError('Unclosed/empty source polygon; no implicit closure')
    interface = source.__geo_interface__
    if source._errors:
        raise ValueError('Ambiguous source ring grouping; no geometry repair')
    geometry = geometry_shape(interface)
    if ring_fingerprints(rings) != ring_fingerprints(geometry_rings(geometry)):
        raise ValueError('Source coordinate/ring mutation')
    wkb = to_wkb(geometry, byte_order=1, flavor='iso', output_dimension=2)
    if ring_fingerprints(rings) != ring_fingerprints(geometry_rings(from_wkb(wkb))):
        raise ValueError('WKB coordinate/ring mutation')
    return wkb


def content_sha(rows):
    h = hashlib.sha256()
    for row in rows:
        for key, value in row.items():
            h.update(canonical([key, value.hex() if isinstance(value, bytes) else value]).encode() + b'\n')
    return h.hexdigest()


def geo_metadata(c):
    # Geometry types remain unspecified while writing independent feature parts.
    return {'version': '1.1.0', 'primary_column': 'geometry', 'columns': {
        'geometry': {'encoding': 'WKB', 'geometry_types': [],
                     'crs': CRS.from_wkt(c['layers'][0]['crs_wkt']).to_json_dict(), 'edges': 'planar'}}}


def verify_manifest(c, manifest_path):
    path = Path(manifest_path); m = json.loads(path.read_text()); dataset, _ = validate(c)
    if (m['dataset_id'] != dataset or m['contract_sha256'] != digest(canonical(c).encode())
            or m['status'] != 'prepared_local' or m['native_verified'] is not False
            or file_sha(m['original_path']) != m['source_sha256']
            or m['batch_id'] != digest(canonical([m['contract_sha256'], m['source_sha256']]).encode())
            or m['geo'] != geo_metadata(c)):
        raise ValueError('Cached source/contract/manifest drift')
    expected = {p['name'] for p in m['record_parts']} | {'archive-context.json'}
    if set(m['artifacts']) != expected:
        raise ValueError('Cached artifact inventory drift')
    count = 0; keys = set()
    for name, sha in m['artifacts'].items():
        if Path(name).name != name or file_sha(path.parent / name) != sha:
            raise ValueError('Cached artifact drift')
    for part in m['record_parts']:
        table = pq.read_table(path.parent / part['name'])
        geo = json.loads(table.schema.metadata[b'geo'])
        if geo != m['geo'] or table.num_rows != part['rows']:
            raise ValueError('GeoParquet metadata/row drift')
        rows = table.to_pylist()
        if content_sha(rows) != part['content_sha256']:
            raise ValueError('GeoParquet full source content drift')
        for row in rows:
            if row['BronzeDatasetId'] != dataset or row['BatchId'] != m['batch_id'] or row['SourceKey'] in keys:
                raise ValueError('Dataset/identity drift')
            keys.add(row['SourceKey'])
        count += table.num_rows
    if count != m['row_count']:
        raise ValueError('Incomplete source feature accounting')
    return m


def prepare(c, body, output):
    dataset, filename = validate(c); root = Path(output).resolve(); root.mkdir(parents=True, exist_ok=True)
    source_sha = digest(body); original = root / 'originals' / source_sha / filename
    immutable(original, body)
    if len(body) > c['acquisition_max_bytes']:
        raise ValueError('Oversized source; original retained')
    contract_sha = digest(canonical(c).encode()); batch = digest(canonical([contract_sha, source_sha]).encode())
    target = root / 'batches' / batch; target.parent.mkdir(exist_ok=True)
    if target.exists():
        m = verify_manifest(c, target / 'manifest.json')
        if m['source_sha256'] != source_sha or m['batch_id'] != batch:
            raise ValueError('Cached batch identity drift')
        return {'manifest': str(target / 'manifest.json'), 'original': str(original),
                'batch_id': batch, 'row_count': m['row_count'], 'replayed': True}
    if shutil.disk_usage(root).free < c['minimum_free_bytes']:
        raise ValueError('Insufficient local output space; original retained')
    files, inventory = archive_members(body, c); layer = c['layers'][0]
    matches = [n for n in files if PurePosixPath(n).name == layer['name']]
    if len(matches) != 1 or len([n for n in files if n.lower().endswith('.shp')]) != 1:
        raise ValueError('Unexpected source layer set')
    stem = matches[0][:-4]
    def member(extension):
        names = [n for n in files if n.lower() == (stem + extension).lower()]
        if len(names) != 1:
            raise ValueError('Missing/ambiguous layer sidecar ' + extension)
        return files[names[0]]
    dbf = member('.dbf'); shp = member('.shp'); shx = member('.shx'); prj = member('.prj').decode('utf-8-sig').strip()
    if prj != layer['crs_wkt']:
        raise ValueError('Source CRS changed; original retained')
    if c['dbf_encoding'] == 'utf-8':
        if member('.cpg').decode('ascii').strip().upper() != 'UTF-8':
            raise ValueError('Source CPG changed')
    elif dbf[29] != 3:
        raise ValueError('Source DBF language driver changed')
    crs = CRS.from_wkt(prj); projjson = crs.to_json_dict()
    if not crs.equals(CRS.from_json_dict(projjson)):
        raise ValueError('CRS PROJJSON fidelity failure')
    records = dbf_rows(dbf, layer['fields'], c['dbf_encoding']); shapes = shape_records(shp, shx)
    if len(records) != len(shapes) or not records:
        raise ValueError('Incomplete DBF/SHP feature alignment')
    fields = [f['name'] for f in layer['fields']]
    if set(fields) & set(META) or len(fields) != len(set(fields)):
        raise ValueError('Source field collision')
    schema = pa.schema([(name, pa.string()) for name in fields] + list(META.items()))
    # Do not assert CCW orientation: original shapefile winding is preserved.
    geo = geo_metadata(c)
    schema = schema.with_metadata({b'geo': canonical(geo).encode(), b'bronze': canonical({
        'dataset_id': dataset, 'source_sha256': source_sha, 'licence': c['licence'],
        'attribution': c['attribution'], 'source_crs_wkt': prj}).encode()})
    stage = Path(tempfile.mkdtemp(prefix='.prepare-', dir=target.parent)); parts = []; pending = []; size = 0; keys = set()
    def flush():
        nonlocal pending, size
        if not pending:
            return
        name = 'records-' + str(len(parts)).zfill(4) + '.parquet'
        table = pa.Table.from_pylist(pending, schema=schema)
        pq.write_table(table, stage / name, compression='zstd', use_dictionary=False)
        if (stage / name).stat().st_size > 128 * 1024 * 1024:
            raise ValueError('GeoParquet part exceeds qualified native file transport bound')
        read = pq.read_table(stage / name)
        if read.schema != table.schema or not read.equals(table, check_metadata=True):
            raise ValueError('Full GeoParquet source/geometry roundtrip failure')
        parts.append({'name': name, 'rows': len(pending), 'sha256': file_sha(stage / name),
                      'bytes': (stage / name).stat().st_size, 'content_sha256': content_sha(pending)})
        pending = []; size = 0
    try:
        with shapefile.Reader(shp=io.BytesIO(shp), shx=io.BytesIO(shx)) as reader:
            if reader.numShapes != len(records):
                raise ValueError('Reader/source count mismatch')
            for i, ((raw, deleted, values), shape_bytes) in enumerate(zip(records, shapes, strict=True)):
                source = reader.shape(i)
                if source.shapeType not in c['shape_types']:
                    raise ValueError('Unqualified geometry dimension/type')
                wkb = convert_geometry(source)
                identity = ([values[k].strip(' ') for k in c['key_fields']]
                            if c['key_fields'] else [values, digest(shape_bytes)])
                if c['key_fields'] and any(not x for x in identity):
                    raise ValueError('Blank source identity')
                key = digest(canonical([dataset, identity]).encode())
                if key in keys:
                    raise ValueError('Duplicate source feature identity; original retained')
                keys.add(key)
                row = {**values, 'BronzeDatasetId': dataset, 'BatchId': batch, 'SourceKey': key,
                       'SourceRecordIndex': i, 'SourceDeleted': deleted, 'SourceDbfBytes': raw,
                       'SourceShapeBytes': shape_bytes, 'SourceShapeType': source.shapeType,
                       'SourceRecordJson': canonical(values), 'geometry': wkb}
                pending.append(row); size += len(shape_bytes) + len(wkb or b'') + len(raw)
                if size >= 16 * 1024 * 1024:
                    flush()
        flush()
        context = {'members': inventory, 'source_dbf_header_hex': dbf[:struct.unpack_from('<H', dbf, 8)[0]].hex(),
                   'source_crs_wkt': prj, 'projjson': projjson, 'dbf_encoding': c['dbf_encoding'],
                   'dbf_encoding_basis': c['dbf_encoding_basis'], 'source_value_policy': c['source_value_policy'],
                   'coordinate_order': 'Source SHP x,y; GeoParquet x,y override of CRS axis order. No transformation.',
                   'identity_policy': c['key_policy'], 'raw_context_policy': 'All sidecars and nested archives remain byte-exact in the original ZIP; all members checksum-inventoried.'}
        (stage / 'archive-context.json').write_text(canonical(context) + '\n')
        artifacts = {p['name']: p['sha256'] for p in parts}
        artifacts['archive-context.json'] = file_sha(stage / 'archive-context.json')
        manifest = {'dataset_id': dataset, 'batch_id': batch, 'contract_sha256': contract_sha,
                    'schema_version': c['schema_version'], 'source_url': c['download_url'],
                    'source_sha256': source_sha, 'original_path': str(original), 'status': 'prepared_local',
                    'native_verified': False, 'row_count': len(records), 'record_parts': parts,
                    'artifacts': artifacts, 'geo': geo, 'licence': c['licence'], 'attribution': c['attribution'],
                    'geometry_repaired': False, 'coordinates_transformed': False}
        (stage / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
        verify_manifest(c, stage / 'manifest.json')
        os.rename(stage, target)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return {'manifest': str(target / 'manifest.json'), 'original': str(original), 'batch_id': batch,
            'row_count': len(records), 'replayed': False}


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
            raise ValueError('Independent source state mismatch')
        def save():
            temporary = state_path.with_suffix('.tmp')
            with temporary.open('w') as stream:
                os.chmod(temporary, 0o600); stream.write(canonical(state) + '\n'); stream.flush(); os.fsync(stream.fileno())
            os.replace(temporary, state_path)
        state['refresh_pending'] = {'at': datetime.now(timezone.utc).isoformat()}; save()
        metadata = None
        if c.get('metadata_url'):
            metadata_body, metadata_http = fetch(c['metadata_url'], 4000000)
            metadata_sha = digest(metadata_body)
            immutable(root / 'metadata' / (metadata_sha + '.json'), metadata_body)
            metadata = {'sha256': metadata_sha, 'http': metadata_http}
            state['refresh_pending']['metadata'] = metadata; save()
            validate_metadata(c, metadata_body)
        prior = state.get('capture'); validators = {}
        if prior:
            original = Path(prior['prepared']['original'])
            if not original.is_relative_to(root) or file_sha(original) != prior['http']['sha256']:
                raise ValueError('Retained original drift')
            if prior['http'].get('etag'):
                validators['If-None-Match'] = prior['http']['etag']
            elif prior['http'].get('last_modified'):
                validators['If-Modified-Since'] = prior['http']['last_modified']
        body, http = fetch(c['download_url'], c['acquisition_max_bytes'], validators)
        if body is None:
            if not prior or not validators:
                raise ValueError('Unbound 304 response')
            body = Path(prior['prepared']['original']).read_bytes(); http = {**prior['http'], 'revalidation': http}
        state['refresh_pending']['candidate_http'] = http; save()
        attempt = (canonical(http) + '\n').encode()
        immutable(root / 'http-attempts' / (digest(attempt) + '.json'), attempt)
        result = prepare(c, body, root)
        receipt = {'http': http, 'prepared': result, 'metadata': metadata}; encoded = (canonical(receipt) + '\n').encode()
        immutable(root / 'captures' / (digest(encoded) + '.json'), encoded)
        state['capture'] = receipt; state.pop('refresh_pending'); save()
        return receipt
    finally:
        if lock.exists() and lock.read_text() == token:
            lock.unlink()


def validate_metadata(c, body):
    metadata = json.loads(body)
    package = metadata['result']
    source_url = c['download_url']
    package_id = source_url.split('/dataset/', 1)[1].split('/', 1)[0]
    resource_id = source_url.split('/resource/', 1)[1].split('/', 1)[0]
    if (metadata.get('success') is not True or package['id'] != package_id
            or package.get('license_title') != c['licence']['title']
            or package.get('license_url') != c['licence']['url']
            or package.get('license_id') != 'cc-by-2.5'):
        raise ValueError('CKAN source identity/licence drift; metadata retained')
    resources = [r for r in package['resources'] if r['id'] == resource_id]
    register = json.loads((Path(__file__).resolve().parents[1] / 'config/bronze/dataset-contracts.json').read_text())
    source = next(d['source'] for d in register['datasets'] if d['dataset_id'] == c['dataset_id'])
    descriptor = next(r for r in source['resources'] if r['id'] == resource_id)
    # DWS labels the ZIP transport "SHP" in CKAN. Preserve the exact reviewed
    # descriptor rather than assuming every archive has format="ZIP".
    if (len(resources) != 1 or resources[0]['url'] != source_url
            or resources[0]['format'] != descriptor['format']):
        raise ValueError('Selected CKAN archive changed/absent; no silent replacement')


def run_cli(dataset):
    def terminate(signum, _frame):
        raise SystemExit(128 + signum)
    signal.signal(signal.SIGTERM, terminate)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True); parser.add_argument('--capture')
    parser.add_argument('--verify-manifest')
    args = parser.parse_args()
    config = Path(__file__).resolve().parents[1] / ('config/bronze/' + dataset + '.json')
    c = json.loads(config.read_text())
    if args.verify_manifest:
        path = Path(args.verify_manifest).resolve(); batches = Path(args.output).resolve() / 'batches'
        if args.capture or path.name != 'manifest.json' or not path.is_relative_to(batches):
            raise ValueError('Exact local dataset batch manifest required')
        m = verify_manifest(c, path)
        if path.parent.name != m['batch_id']:
            raise ValueError('Local batch path drift')
        result = {'manifest': str(path), 'batch_id': m['batch_id'], 'row_count': m['row_count'], 'verified': True}
    else:
        result = acquire(c, args.output, args.capture)
    print(json.dumps(result, indent=2))
