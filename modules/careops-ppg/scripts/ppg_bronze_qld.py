"""Independent, bronze-only state hospital resource capture/preparation.

SPDX-License-Identifier: Apache-2.0
Local preparation is not native delivery or ongoing-flow acceptance.
"""
import argparse
from decimal import Decimal
import hashlib
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request
from uuid import uuid4
import polars as pl
from ppg_bronze_utilisation import open_no_redirect


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)


def qualified_float(text):
    value = float(text)
    if Decimal(str(value)) != Decimal(text):
        raise ValueError('Numeric value exceeds qualified JSON precision; original retained')
    return value


def digest(value):
    return hashlib.sha256(value).hexdigest()


def acquire(contract, output, captured=None):
    ident = contract['dataset_id']
    if ident not in {'qld_hospital_facilities', 'qld_hospital_metrics', 'qld_hospital_busyness'}:
        raise ValueError('Exact hospital performance resource contract required')
    resource = contract['source']['resource_id']
    root = Path(output) / ident
    capture = root / 'captures' / uuid4().hex
    capture.mkdir(parents=True)
    records, fields, total, pages = [], None, None, []
    page_size = 10000 if ident == "qld_hospital_busyness" else 2000
    for offset in range(0, 2_000_000, page_size):
        url = 'https://www.data.qld.gov.au/api/3/action/datastore_search?' + urlencode(
            {'resource_id': resource, 'limit': page_size, 'offset': offset, 'sort': '_id asc'})
        if captured is not None:
            if offset != 0:
                raise ValueError('Offline facilities capture must contain every record in one response')
            raw = Path(captured).read_bytes()
        else:
            with open_no_redirect(Request(url, headers={'Accept': 'application/json', 'User-Agent': 'PPG-Bronze-Intake/0.1'}), timeout=60) as response:
                if response.status != 200 or response.url != url:
                    raise ValueError('Unexpected response or redirect')
                raw = response.read(20_000_001)
        if len(raw) > 20_000_000:
            raise ValueError('Page exceeds qualification bound')
        file = capture / f'{offset:08d}.json'
        file.write_bytes(raw)
        payload = json.loads(raw, parse_float=qualified_float)
        if payload.get('success') is not True:
            raise ValueError('CKAN acquisition failed')
        result = payload['result']
        if fields is None:
            fields, total = result['fields'], result['total']
        if fields != result['fields'] or total != result['total'] or result.get('resource_id') != resource:
            raise ValueError('Resource schema/count changed during capture')
        page = result['records']
        if not isinstance(page, list) or not page:
            raise ValueError('Incomplete or empty resource requires reconciliation')
        pages.append({'url': url, 'path': str(file.resolve()), 'sha256': digest(raw), 'rows': len(page)})
        records.extend(page)
        if len(records) == total:
            break
        if len(records) > total or len(page) != page_size:
            raise ValueError('Incomplete pagination')
    if len(records) != total or len({r['_id'] for r in records}) != total:
        raise ValueError('Incomplete or duplicate source records')
    names = {f['id'] for f in fields}
    if not {'_id', 'FacilityCode'} <= names:
        raise ValueError('Required source dimensions missing')
    if any(type(r['_id']) is not int or not 0 <= r['_id'] <= 999_999_999_999_999 for r in records):
        raise ValueError('Source ID outside qualified native Number precision')
    if any(len(canonical(r).encode('utf-16-le')) // 2 > 60000 for r in records):
        raise ValueError('Source record exceeds qualified List field size')
    if any(set(r) != names for r in records):
        raise ValueError('Source record schema drift')
    # This is a capture, not a transactionally frozen source snapshot. Deployment
    # must additionally qualify revisions/snapshot stability for this live feed.
    batch = digest(canonical([ident, resource, fields, records, {'delivery_schema_version': 2}]).encode())
    destination = root / 'batches' / batch
    destination.mkdir(parents=True, exist_ok=True)
    rows = [{'DatasetId': ident, 'SourceKey': digest(canonical([resource, r['_id']]).encode()),
             'SourceRecordJson': canonical(r), 'SourceId': r['_id'],
             'FacilityCodeJson': canonical(r.get('FacilityCode')), 'BatchId': batch} for r in records]
    for row in rows:
        row['ObservationKey'] = digest((batch + row['SourceKey']).encode())
    parquet = destination / 'records.parquet'
    frame = pl.DataFrame(rows)
    if parquet.exists():
        if pl.read_parquet(parquet).to_dicts() != rows:
            raise ValueError('Immutable batch drift')
    else:
        frame.write_parquet(parquet)
    if pl.read_parquet(parquet).to_dicts() != rows:
        raise ValueError('Parquet roundtrip mismatch')
    payload = destination / 'sharepoint-rows.jsonl'
    data = ''.join(canonical(row) + '\n' for row in rows)
    if payload.exists() and payload.read_text() != data:
        raise ValueError('Immutable List payload drift')
    if not payload.exists():
        payload.write_text(data)
    manifest = {'dataset_id': ident, 'flow_name': contract['flow_name'], 'batch_id': batch,
                'row_count': total, 'source_fields': fields, 'original_pages': pages,
                'parquet_sha256': digest(parquet.read_bytes()),
                'list_payload_sha256': digest(payload.read_bytes()),
                'delivery_schema_version': 2, 'status': 'prepared_local',
                'native_verified': False, 'snapshot_stability_qualified': False}
    # Every acquisition retains a separate manifest; replay never overwrites it.
    (capture / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return {'dataset_id': ident, 'rows': total, 'pages': len(pages), 'batch_id': batch,
            'manifest': str(capture / 'manifest.json'), 'native_verified': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--capture', type=Path)
    args = parser.parse_args()
    catalogue = json.loads(Path('config/bronze/dataset-contracts.json').read_text())
    contract = next(d for d in catalogue['datasets'] if d['dataset_id'] == args.dataset)
    print(json.dumps(acquire(contract, args.output, args.capture)))
