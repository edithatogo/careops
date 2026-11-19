"""Full independent MyHospitals measure intake through published source partitions.

SPDX-License-Identifier: Apache-2.0
Every reported measure from the complete dataset register; no period/unit filters.
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import signal
import tempfile
import uuid

import polars as pl

from ppg_bronze_myhospitals import FIELDS, canonical, digest, qualified_float, unit_identity
from ppg_bronze_utilisation import fetch, immutable, file_sha

CODES = {'MYH0007', 'MYH0009', 'MYH0011', 'MYH0012', 'MYH0013', 'MYH0014', 'MYH0015', 'MYH0016', 'MYH0017', 'MYH0018', 'MYH0019', 'MYH0020', 'MYH0021', 'MYH0022', 'MYH0023', 'MYH0024', 'MYH0030', 'MYH0032', 'MYH0033', 'MYH0034', 'MYH0035', 'MYH0036', 'MYH0039'}
BASE = 'https://myhospitalsapi.aihw.gov.au/api/v1/'


def validate(c):
    code = c['measure_code']; dataset = 'aihw_' + code.lower()
    if (code not in CODES or c['dataset_id'] != dataset or c['flow_name'] != 'bronze_' + dataset + '_intake'
            or c['endpoint'] != BASE + 'measures/' + code + '/data-items'
            or c['discovery_url'] != BASE + 'datasets' or c['acquisition_mode'] != 'all_reported_measure_partitions'
            or not c.get('attribution') or not c.get('licence_status')):
        raise ValueError('Exact independent source/flow/terms contract required')
    return dataset


def envelope(raw):
    p = json.loads(raw, parse_float=qualified_float)
    if set(p) != {'result', 'version_information'} or not isinstance(p['result'], list):
        raise ValueError('Unknown/incomplete source envelope')
    version = p['version_information']
    if (not isinstance(version, dict) or any(version.get(k) is None for k in
            ['api_version', 'data_version', 'date_uploaded', 'requested_time_stamp'])):
        raise ValueError('Complete source version required')
    return p['result'], {k: v for k, v in version.items() if k != 'requested_time_stamp'}


def discover(c, raw):
    rows, version = envelope(raw); selected = {}; all_ids = set(); owners = {}
    for row in rows:
        i = row['data_set_id']; reported = row['reported_measure_summary']
        code = reported['reported_measure_code']; measure = reported['measure_summary']['measure_code']
        if type(i) is not int or not 0 <= i <= 999999999999999 or i in all_ids or not re.fullmatch(r'MYH-RM[0-9]{4,6}', code):
            raise ValueError('Duplicate/invalid source dataset identity')
        all_ids.add(i); owners.setdefault(code, set()).add(measure)
        if measure == c['measure_code']:
            selected[i] = row
    if not selected:
        raise ValueError('Empty measure dataset register requires reconciliation')
    groups = {}
    for i, row in selected.items():
        code = row['reported_measure_summary']['reported_measure_code']
        if owners[code] != {c['measure_code']}:
            raise ValueError('Reported-measure code shared across measures; no source filtering')
        groups.setdefault(code, []).append(i)
    groups = {code: sorted(ids) for code, ids in sorted(groups.items())}
    snapshot = {'source_version': version, 'datasets': [selected[i] for i in sorted(selected)], 'partitions': groups}
    return snapshot


def read_part(c, raw, reported, selected_ids, version):
    rows, found_version = envelope(raw)
    if found_version != version:
        raise ValueError('Source version changed during capture; no mixed release')
    records = []; seen = set(); observed = set()
    for row in rows:
        if (set(row) != FIELDS or row['measure_code'] != c['measure_code']
                or row['reported_measure_code'] != reported or row['data_set_id'] not in selected_ids):
            raise ValueError('Partition schema, measure or dataset scope drift')
        if type(row['data_set_id']) is not int or not 0 <= row['data_set_id'] <= 999999999999999:
            raise ValueError('Source dataset ID exceeds qualified native precision')
        key = [row['data_set_id'], row['reported_measure_code'], unit_identity(row['reporting_unit_summary']),
               row['group_number'], unit_identity(row['proxy_reporting_unit_summary']), unit_identity(row['peer_group_summary'])]
        if not key[1] or key[2] is None:
            raise ValueError('Incomplete source observation identity')
        identity = digest(canonical([c['dataset_id'], key]).encode())
        if identity in seen:
            raise ValueError('Duplicate source observation identity')
        seen.add(identity); observed.add(row['data_set_id']); original = canonical(row)
        if len(original.encode('utf-16-le')) // 2 > 60000:
            raise ValueError('Full source record exceeds qualified List text size')
        records.append({'SourceKey': identity, 'DatasetId': c['dataset_id'], 'DataSetId': row['data_set_id'],
            'MeasureCode': row['measure_code'], 'ReportedMeasureCode': reported,
            'ReportingUnitCode': row['reporting_unit_summary']['reporting_unit_code'],
            'ValueJson': canonical(row['value']), 'LowerValueJson': canonical(row['lower_value']),
            'UpperValueJson': canonical(row['upper_value']), 'SuppressionsJson': canonical(row['suppressions']),
            'CaveatsJson': canonical(row['caveats']), 'SourceRecordJson': original})
    return records, sorted(observed)


def prepare(c, snapshot, captures, output, artifact_output=None, *, verify_only=False):
    dataset = validate(c); root = Path(output).resolve()
    artifacts_root = Path(artifact_output).resolve() if artifact_output else root
    if artifacts_root != root and artifacts_root.name != dataset:
        raise ValueError('Separate artifact root must identify this exact dataset')
    if verify_only:
        if not artifacts_root.is_dir():
            raise ValueError('Read-only verification requires an existing artifact root')
    else:
        artifacts_root.mkdir(parents=True, exist_ok=True)
    if set(captures) != set(snapshot['partitions']):
        raise ValueError('Incomplete partition inventory')
    records = []; partitions = []; seen = set()
    for reported, ids in snapshot['partitions'].items():
        capture = captures[reported]; original = Path(capture['original'])
        if (not original.resolve().is_relative_to(root / 'originals') or file_sha(original) != capture['http']['sha256']
                or capture['http']['status'] != 200
                or capture['http']['url'] != BASE + 'reported-measures/' + reported + '/data-items'
                or capture['http']['bytes'] != original.stat().st_size):
            raise ValueError('Original source partition missing/drifted')
        rows, observed = read_part(c, original.read_bytes(), reported, ids, snapshot['source_version'])
        for row in rows:
            if row['SourceKey'] in seen:
                raise ValueError('Cross-partition duplicate observation identity')
            seen.add(row['SourceKey'])
        records.extend(rows)
        partitions.append({'reported_measure_code': reported, 'dataset_ids': ids,
            'dataset_ids_with_items': observed, 'dataset_ids_without_items': sorted(set(ids) - set(observed)),
            'row_count': len(rows), 'source_url': capture['http']['url'], 'source_sha256': capture['http']['sha256'],
            'original_path': str(original), 'source_http': capture['http']})
    if not records:
        raise ValueError('Entire measure has no observations; explicit reconciliation required')
    records.sort(key=lambda row: row['SourceKey'])
    # Request times/raw JSON order do not invent a new logical observation batch.
    batch = digest(canonical([c, snapshot, records]).encode())
    for row in records:
        row['BatchId'] = batch; row['ObservationKey'] = digest((batch + row['SourceKey']).encode())
    target = artifacts_root / 'batches' / batch
    if verify_only and not target.is_dir():
        raise ValueError('Read-only verification cannot create a missing batch')
    if not verify_only:
        target.parent.mkdir(parents=True, exist_ok=True)
    expected = {'dataset_id': dataset, 'batch_id': batch, 'schema_version': c['schema_version'],
        'contract_sha256': digest(canonical(c).encode()), 'source_version': snapshot['source_version'],
        'source_url': c['endpoint'], 'source_mode': c['acquisition_mode'], 'row_count': len(records),
        'status': 'prepared_local', 'native_verified': False, 'checkpoint_advanced': False}
    if target.exists():
        manifest = json.loads((target / 'manifest.json').read_text())
        if any(manifest.get(k) != v for k, v in expected.items()):
            raise ValueError('Immutable batch identity/schema drift')
        if set(manifest['artifacts']) != {'records.parquet', 'sharepoint-rows.jsonl', 'source-context.json'}:
            raise ValueError('Incomplete immutable artifact inventory')
        for name, checksum in manifest['artifacts'].items():
            if file_sha(target / name) != checksum:
                raise ValueError('Immutable artifact drift')
        if pl.read_parquet(target / 'records.parquet').to_dicts() != records:
            raise ValueError('Cached full Parquet content drift')
        with (target / 'sharepoint-rows.jsonl').open() as stream:
            for row in records:
                if json.loads(next(stream)) != row:
                    raise ValueError('Cached full List payload drift')
            if next(stream, None) is not None:
                raise ValueError('Unexpected extra List rows')
        return {'manifest': str(target / 'manifest.json'), 'batch_id': batch, 'row_count': len(records), 'replayed': True}
    if shutil.disk_usage(artifacts_root).free < sum(Path(x['original']).stat().st_size for x in captures.values()) * 3 + c['minimum_free_bytes']:
        raise ValueError('Insufficient local preparation space; originals retained')
    stage = Path(tempfile.mkdtemp(prefix='.prepare-', dir=target.parent))
    try:
        frame = pl.DataFrame(records, infer_schema_length=None); frame.write_parquet(stage / 'records.parquet')
        if pl.read_parquet(stage / 'records.parquet').to_dicts() != records:
            raise ValueError('Full source/Parquet roundtrip failure')
        with (stage / 'sharepoint-rows.jsonl').open('x') as stream:
            for row in records:
                stream.write(canonical(row) + '\n')
        with (stage / 'sharepoint-rows.jsonl').open() as stream:
            for row in records:
                if json.loads(next(stream)) != row:
                    raise ValueError('Full List payload roundtrip failure')
            if next(stream, None) is not None:
                raise ValueError('Unexpected extra List payload rows')
        context = {'source_version': snapshot['source_version'], 'selected_datasets': snapshot['datasets'],
            'partitions': partitions, 'source_scope': 'Every reported measure in the complete publisher dataset register for this measure; no date/geography/unit filters.',
            'empty_dataset_policy': 'Dataset IDs without returned items remain explicitly accounted for; no observation or zero is invented.',
            'licence_status': c['licence_status'], 'attribution': c['attribution']}
        (stage / 'source-context.json').write_text(canonical(context) + '\n')
        manifest = {**expected, 'flow_name': c['flow_name'], 'partition_count': len(partitions),
            'dataset_count': len(snapshot['datasets']), 'source_partitions': partitions,
            'artifacts': {name: file_sha(stage / name) for name in ['records.parquet', 'sharepoint-rows.jsonl', 'source-context.json']},
            'licence_status': c['licence_status'], 'attribution': c['attribution'],
            'destinations': {'parquet_local': 'verified', 'sharepoint_library': 'not_uploaded', 'sharepoint_list': 'not_written'}}
        (stage / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n'); os.rename(stage, target)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return {'manifest': str(target / 'manifest.json'), 'batch_id': batch, 'row_count': len(records), 'replayed': False}


def acquire(c, output, artifact_output=None):
    dataset = validate(c); root = Path(output).resolve(); root.mkdir(parents=True, exist_ok=True)
    lock = root / 'acquisition.lock'; token = str(uuid.uuid4()) + ':' + str(os.getpid())
    with lock.open('x') as stream:
        os.chmod(lock, 0o600); stream.write(token)
    try:
        state_file = root / 'state/acquisition.json'; state_file.parent.mkdir(exist_ok=True)
        state = json.loads(state_file.read_text()) if state_file.exists() else {'dataset_id': dataset, 'sessions': {}}
        if state['dataset_id'] != dataset:
            raise ValueError('Independent source state mismatch')
        prior_artifacts = Path(state.get('artifact_root', str(root))).resolve()
        artifacts_root = Path(artifact_output).resolve() if artifact_output else prior_artifacts
        if artifacts_root != root and artifacts_root.name != dataset:
            raise ValueError('Separate artifact root must identify this exact dataset')
        if artifacts_root != prior_artifacts and (state.get('capture') or any((prior_artifacts / 'batches').glob('*/manifest.json'))):
            raise ValueError('Completed artifact root cannot be moved by acquisition')
        state['artifact_root'] = str(artifacts_root)
        def save():
            temporary = state_file.with_suffix('.tmp')
            with temporary.open('w') as stream:
                os.chmod(temporary, 0o600); stream.write(canonical(state) + '\n'); stream.flush(); os.fsync(stream.fileno())
            os.replace(temporary, state_file)
        def get(url, name, maximum):
            if shutil.disk_usage(root).free < c['minimum_free_bytes']:
                raise ValueError('Local source space hold')
            try:
                body, http = fetch(url, maximum)
            except Exception as error:
                failure = {'url': url, 'at': datetime.now(timezone.utc).isoformat(),
                           'error': type(error).__name__ + ': ' + str(error)}
                immutable(root / 'http-failures' / (uuid.uuid4().hex + '.json'), (canonical(failure) + '\n').encode())
                state['refresh_pending']['last_http_failure'] = failure; save()
                raise
            original = root / 'originals' / digest(body) / (name + '.json'); immutable(original, body)
            receipt = {'original': str(original), 'http': http}
            immutable(root / 'http-receipts' / (digest(canonical(receipt).encode()) + '.json'), (canonical(receipt) + '\n').encode())
            return body, receipt
        state['refresh_pending'] = {'at': datetime.now(timezone.utc).isoformat()}; save()
        body, initial = get(c['discovery_url'], 'datasets', c['metadata_max_bytes'])
        snapshot = discover(c, body)
        pending = [(key, value) for key, value in state['sessions'].items()
                   if value['snapshot'] == snapshot and not value.get('complete')]
        if len(pending) > 1:
            raise ValueError('Ambiguous incomplete source sessions')
        session_id = pending[0][0] if pending else uuid.uuid4().hex
        session = state['sessions'].setdefault(session_id, {'snapshot': snapshot, 'partitions': {}, 'complete': False})
        if session['snapshot'] != snapshot:
            raise ValueError('Retained source session drift')
        state['refresh_pending'].update(session_id=session_id, initial_discovery=initial); save()
        for reported, ids in snapshot['partitions'].items():
            if reported in session['partitions']:
                old = session['partitions'][reported]
                if file_sha(old['original']) != old['http']['sha256']:
                    raise ValueError('Retained partition drift; no silent refetch')
                read_part(c, Path(old['original']).read_bytes(), reported, ids, snapshot['source_version'])
                continue
            raw, receipt = get(BASE + 'reported-measures/' + reported + '/data-items', reported, c['acquisition_max_bytes'])
            rows, _ = read_part(c, raw, reported, ids, snapshot['source_version'])
            session['partitions'][reported] = receipt; save()
            print(json.dumps({'dataset': dataset, 'partitions': len(session['partitions']), 'expected': len(snapshot['partitions']), 'reported': reported, 'rows': len(rows)}), flush=True)
        body, final = get(c['discovery_url'], 'datasets', c['metadata_max_bytes'])
        if discover(c, body) != snapshot:
            raise ValueError('Publisher registry changed during capture; no completion')
        prepared = prepare(c, snapshot, session['partitions'], root, artifacts_root)
        complete = {'prepared': prepared, 'session_id': session_id, 'initial_discovery': initial, 'final_discovery': final,
                    'partition_originals': session['partitions'], 'source_snapshot': snapshot,
                    'local_source_root': str(root), 'local_artifact_root': str(artifacts_root)}
        immutable(root / 'captures' / (session_id + '.json'), (canonical(complete) + '\n').encode())
        session['complete'] = True
        state['capture'] = complete; state.pop('refresh_pending'); save()
        return complete
    finally:
        if lock.exists() and lock.read_text() == token:
            lock.unlink()


def run_cli(code):
    def terminate(signum, frame):
        raise SystemExit(128 + signum)
    signal.signal(signal.SIGTERM, terminate)
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--output', required=True)
    parser.add_argument('--artifact-output', help='New dataset-specific artifact location; completed roots remain pinned')
    args = parser.parse_args(); dataset = 'aihw_' + code.lower()
    c = json.loads((Path(__file__).resolve().parents[1] / ('config/bronze/' + dataset + '.json')).read_text())
    if c['dataset_id'] != dataset or c['measure_code'] != code:
        parser.error('Exact literal measure contract required')
    print(json.dumps({'completed': acquire(c, args.output, args.artifact_output)}, indent=2))
