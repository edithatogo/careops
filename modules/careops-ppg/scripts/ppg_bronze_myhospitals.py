"""Bronze-only MyHospitals capture and local dual-destination preparation.

SPDX-License-Identifier: Apache-2.0
No native writes, scheduler installation or completed dual-store checkpoint.
"""
import argparse
from decimal import Decimal
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
from urllib.request import Request
from uuid import uuid4

import polars as pl
from ppg_bronze_utilisation import open_no_redirect

FIELDS = {'caveats', 'data_set_id', 'group_number', 'lower_value', 'measure_code',
          'peer_group_summary', 'proxy_reporting_unit_summary', 'reported_measure_code',
          'reporting_unit_summary', 'suppressions', 'upper_value', 'value'}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def qualified_float(text):
    value = float(text)
    if not Decimal(text).is_finite() or Decimal(text) != Decimal(str(value)):
        raise ValueError('Source number cannot be represented losslessly')
    return value


def unit_identity(value):
    if value is None:
        return None
    return [value['reporting_unit_type']['reporting_unit_type_code'], value['reporting_unit_code']]


def prepare(contract, raw, root):
    """Preserve each response; publish immutable local artifacts only after readback."""
    dataset = contract['dataset_id']
    if not re.fullmatch(r'[a-z][a-z0-9_]{1,79}', dataset):
        raise ValueError('Invalid dataset identity')
    if contract['flow_name'] != f'bronze_{dataset}_intake':
        raise ValueError('Dataset requires its own flow identity')
    expected = f"https://myhospitalsapi.aihw.gov.au/api/v1/measures/{contract['measure_code']}/data-items"
    if contract['endpoint'] != expected or not re.fullmatch(r'MYH[0-9]{4}', contract['measure_code']):
        raise ValueError('Unsupported source contract')
    root = Path(root) / dataset
    captures = root / 'captures'
    captures.mkdir(parents=True, exist_ok=True)
    observed = datetime.now(timezone.utc).isoformat()
    capture = captures / (uuid4().hex + '.json')
    with capture.open('xb') as stream:
        stream.write(raw)
    # Invalid payloads remain captured but cannot become prepared batches.
    payload = json.loads(raw, parse_float=qualified_float)
    if set(payload) != {'result', 'version_information'}:
        raise ValueError('Unexpected response envelope')
    rows, version = payload['result'], payload['version_information']
    if not isinstance(rows, list) or not rows:
        raise ValueError('Empty or invalid source requires explicit reconciliation')
    if not isinstance(version, dict) or any(version.get(k) is None for k in
            ('api_version', 'data_version', 'date_uploaded', 'requested_time_stamp')):
        raise ValueError('Missing source version')
    source_version = {k: v for k, v in version.items() if k != 'requested_time_stamp'}
    records = []
    seen = set()
    for row in rows:
        if set(row) != FIELDS or row['measure_code'] != contract['measure_code']:
            raise ValueError('Schema drift or wrong measure')
        if type(row['data_set_id']) is not int or not 0 <= row['data_set_id'] <= 999999999999999:
            raise ValueError('Publisher dataset ID exceeds qualified native precision')
        key = [row['data_set_id'], row['reported_measure_code'],
               unit_identity(row['reporting_unit_summary']), row['group_number'],
               unit_identity(row['proxy_reporting_unit_summary']), unit_identity(row['peer_group_summary'])]
        if key[0] is None or not key[1] or key[2] is None:
            raise ValueError('Missing source key')
        identity = digest(canonical([dataset, key]).encode())
        if identity in seen:
            raise ValueError('Duplicate source identity')
        seen.add(identity)
        original = canonical(row)
        if len(original.encode('utf-16-le')) // 2 > 60000:
            raise ValueError('Source row exceeds qualified List payload size')
        records.append({'SourceKey': identity, 'DatasetId': dataset,
                        'DataSetId': row['data_set_id'], 'MeasureCode': row['measure_code'],
                        'ReportedMeasureCode': row['reported_measure_code'],
                        'ReportingUnitCode': row['reporting_unit_summary']['reporting_unit_code'],
                        # JSON scalar strings preserve null, integer and decimal distinctions.
                        'ValueJson': canonical(row['value']),
                        'LowerValueJson': canonical(row['lower_value']),
                        'UpperValueJson': canonical(row['upper_value']),
                        'SuppressionsJson': canonical(row['suppressions']),
                        'CaveatsJson': canonical(row['caveats']), 'SourceRecordJson': original})
    records.sort(key=lambda r: r['SourceKey'])
    batch = digest(canonical([contract, source_version, records]).encode())
    for record in records:
        record['BatchId'] = batch
        record['ObservationKey'] = digest((batch + record['SourceKey']).encode())
    target = root / 'batches' / batch
    target.parent.mkdir(exist_ok=True)
    if target.exists():
        manifest = json.loads((target / 'manifest.json').read_text())
        for name, sha in manifest['artifacts'].items():
            if digest((target / name).read_bytes()) != sha:
                raise ValueError('Existing immutable artifact checksum mismatch')
        if manifest['batch_id'] != batch or manifest['dataset_id'] != dataset:
            raise ValueError('Existing batch identity mismatch')
        return {'batch_id': batch, 'row_count': len(records), 'replayed': True,
                'manifest': str(target / 'manifest.json'), 'new_capture': str(capture)}
    stage = Path(tempfile.mkdtemp(prefix='.prepare-', dir=target.parent))
    try:
        frame = pl.DataFrame(records, infer_schema_length=None)
        frame.write_parquet(stage / 'records.parquet')
        if pl.read_parquet(stage / 'records.parquet').to_dicts() != records:
            raise ValueError('Parquet roundtrip mismatch')
        with (stage / 'sharepoint-rows.jsonl').open('x', encoding='utf-8') as stream:
            for record in records:
                stream.write(canonical(record) + '\n')
        artifacts = {name: digest((stage / name).read_bytes()) for name in
                     ('records.parquet', 'sharepoint-rows.jsonl')}
        manifest = {'dataset_id': dataset, 'flow_name': contract['flow_name'],
                    'batch_id': batch, 'schema_version': contract['schema_version'],
                    'source_url': contract['endpoint'], 'source_version': source_version,
                    'observed_at': observed, 'capture_path': str(capture.resolve()),
                    'capture_sha256': digest(raw), 'row_count': len(records),
                    'artifacts': artifacts, 'status': 'prepared_local',
                    'destinations': {'parquet_local': 'verified',
                                     'sharepoint_library': 'not_uploaded',
                                     'sharepoint_list': 'not_written'},
                    'native_verified': False, 'checkpoint_advanced': False}
        (stage / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
        os.rename(stage, target)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return {'batch_id': batch, 'row_count': len(records), 'replayed': False,
            'manifest': str(target / 'manifest.json'), 'new_capture': str(capture)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--contract', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--capture', type=Path, help='Existing complete API response; otherwise GET source')
    args = parser.parse_args()
    contract = json.loads(args.contract.read_text())
    if args.capture:
        raw = args.capture.read_bytes()
    else:
        expected = f"https://myhospitalsapi.aihw.gov.au/api/v1/measures/{contract['measure_code']}/data-items"
        if contract['endpoint'] != expected or not re.fullmatch(r'MYH[0-9]{4}', contract['measure_code']):
            raise ValueError('Unsupported source endpoint')
        with open_no_redirect(Request(expected, headers={'Accept': 'application/json', 'User-Agent': 'PPG-Bronze-Intake/0.1 (public dataset acquisition)'}), timeout=60) as response:
            if response.url != expected or response.status != 200 or 'application/json' not in response.headers.get('Content-Type', ''):
                raise ValueError('Unexpected API response')
            maximum = contract.get('acquisition_max_bytes', 100_000_000)
            if type(maximum) is not int or not 1 <= maximum <= 128 * 1024 * 1024:
                raise ValueError('Unqualified acquisition bound')
            raw = response.read(maximum + 1)
            if len(raw) > maximum:
                raise ValueError('Response exceeds bounded acquisition size')
    print(json.dumps(prepare(contract, raw, args.output)))


if __name__ == '__main__':
    main()
