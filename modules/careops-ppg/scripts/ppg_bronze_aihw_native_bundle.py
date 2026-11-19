"""Verify publisher originals and reconstruct a frozen native-delivery input plan.

SPDX-License-Identifier: Apache-2.0
Technical provenance indexes are distinct from the original API responses.
"""
import argparse
from datetime import datetime
import json
from pathlib import Path

from ppg_bronze_aihw_partitioned import validate, discover, prepare, canonical, digest, file_sha


def build(c, manifest_path, source_root, artifact_root, capture_file=None):
    dataset = validate(c); root = Path(source_root).resolve(); artifacts = Path(artifact_root).resolve()
    path = Path(manifest_path).resolve(); m = json.loads(path.read_text())
    if m['dataset_id'] != dataset or path != artifacts / 'batches' / m['batch_id'] / 'manifest.json':
        raise ValueError('Exact independent partitioned-measure batch required')
    context = json.loads((path.parent / 'source-context.json').read_text())
    snapshot = {'source_version': context['source_version'], 'datasets': context['selected_datasets'],
                'partitions': {p['reported_measure_code']: p['dataset_ids'] for p in context['partitions']}}
    captures = {p['reported_measure_code']: {'original': p['original_path'], 'http': p['source_http']}
                for p in context['partitions']}
    capture = None
    if capture_file:
        capture_path = Path(capture_file).resolve()
        if not capture_path.is_relative_to(root / 'captures'):
            raise ValueError('Exact retained source capture receipt required')
        capture = json.loads(capture_path.read_text())
        if capture['prepared']['batch_id'] != m['batch_id'] or capture['source_snapshot'] != snapshot:
            raise ValueError('Source capture scope/batch drift')
        captures = capture['partition_originals']
    result = prepare(c, snapshot, captures, root, artifacts, verify_only=True)
    if result['batch_id'] != m['batch_id'] or result['manifest'] != str(path):
        raise ValueError('Full source scope/batch drift')
    def checked(receipt, role, reported=None):
        original = Path(receipt['original']); h = receipt['http']
        if (not original.resolve().is_relative_to(root / 'originals') or h['status'] != 200
                or file_sha(original) != h['sha256'] or original.stat().st_size != h['bytes']):
            raise ValueError('Actual source original/HTTP proof required')
        at = datetime.fromisoformat(h['retrieved_at'])
        if at.tzinfo is None:
            raise ValueError('Source retrieval timezone required')
        value = {'role': role, 'original': str(original), 'http': h, 'retrieved_at': at.isoformat()}
        if reported:
            value['reported_measure_code'] = reported
        return value
    parts = [checked(receipt, 'reported_measure', code) for code, receipt in sorted(captures.items())]
    first = min(datetime.fromisoformat(p['retrieved_at']) for p in parts)
    last = max(datetime.fromisoformat(p['retrieved_at']) for p in parts)
    resumed_registry = None
    def registers_matching_snapshot():
        registers = []
        for receipt_path in (root / 'http-receipts').glob('*.json'):
            receipt = json.loads(receipt_path.read_text()); h = receipt['http']
            if h.get('url') != c['discovery_url']:
                continue
            value = checked(receipt, 'registry')
            if discover(c, Path(value['original']).read_bytes()) == snapshot:
                registers.append(value)
        return registers
    if capture:
        initial = checked(capture['initial_discovery'], 'registry')
        final = checked(capture['final_discovery'], 'registry')
        for value in [initial, final]:
            if value['http']['url'] != c['discovery_url'] or discover(c, Path(value['original']).read_bytes()) != snapshot:
                raise ValueError('Complete source capture registry drift')
        if datetime.fromisoformat(final['retrieved_at']) < last:
            raise ValueError('Source registry does not bracket all responses')
        if datetime.fromisoformat(initial['retrieved_at']) > first:
            before = [p for p in registers_matching_snapshot() if datetime.fromisoformat(p['retrieved_at']) <= first]
            if not before:
                raise ValueError('Bracketing complete publisher registry originals required')
            resumed_registry = {**initial, 'role': 'registry_resume'}
            initial = max(before, key=lambda p: datetime.fromisoformat(p['retrieved_at']))
    else:
        registers = registers_matching_snapshot()
        before = [p for p in registers if datetime.fromisoformat(p['retrieved_at']) <= first]
        after = [p for p in registers if datetime.fromisoformat(p['retrieved_at']) >= last]
        if not before or not after:
            raise ValueError('Bracketing complete publisher registry originals required')
        initial = max(before, key=lambda p: datetime.fromisoformat(p['retrieved_at']))
        final = min(after, key=lambda p: datetime.fromisoformat(p['retrieved_at']))
    initial = {**initial, 'role': 'registry_before'}; final = {**final, 'role': 'registry_after'}
    originals = [initial, *([resumed_registry] if resumed_registry else []), *parts, final]
    capture_key = digest(canonical([dataset, m['batch_id'],
        [{'role': p['role'], 'http': p['http']} for p in originals]]).encode())
    return {'kind': 'aihw_partition_delivery_plan_v1', 'dataset_id': dataset, 'batch_id': m['batch_id'],
        'capture_key': capture_key, 'receipt_kind': 'retained_capture' if capture else 'first_manifest_with_bracketing_http_proofs',
        'contract_sha256': digest(canonical(c).encode()), 'manifest': str(path),
        'snapshot': snapshot, 'snapshot_sha256': digest(canonical(snapshot).encode()),
        'originals': originals, 'row_count': m['row_count'],
        'partition_count': m['partition_count'], 'dataset_count': m['dataset_count'], 'source_version': m['source_version']}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for name in ['contract', 'manifest', 'source-root', 'artifact-root']:
        p.add_argument('--' + name, required=True)
    p.add_argument('--capture-receipt')
    a = p.parse_args()
    print(json.dumps(build(json.loads(Path(a.contract).read_text()), a.manifest, a.source_root, a.artifact_root, a.capture_receipt)))
