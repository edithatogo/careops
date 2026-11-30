"""Bind an EC-01/EC-07 acquisition plan to its complete frozen predecessor.

Offline preparation only: no network, authentication, native writes or retrieval.
Project-owned code is licensed under Apache-2.0.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from scripts.ppg_external_acquisition import validate_acquisition_matrix


def _canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'))


def _index(rows, field):
    result = {}
    for row in rows:
        key = row.get(field)
        if not isinstance(key, str) or not key or key in result:
            raise ValueError('Missing or duplicate predecessor/candidate key: ' + field)
        result[key] = row
    return result


def qualify_scope(matrix, predecessor, records):
    """Require every source row, not just selected targets and human holds.

    The caller must supply the independently pinned predecessor. Changed source
    membership or decisions need a new authorised baseline, never self-approval
    by passing the changed candidate as its own predecessor.
    """
    before = _index(predecessor['sourceRows'], 'sourceEntryId')
    after = _index(matrix['sourceRows'], 'sourceEntryId')
    if not before or set(before) != set(after):
        raise ValueError('Changed source inventory membership')
    for key in before:
        if _canonical(before[key]) != _canonical(after[key]):
            raise ValueError('Frozen source row or human decision changed')
    targets = _index(matrix['targets'], 'targetKey')
    old_targets = _index(predecessor['targets'], 'targetKey')
    if not targets or set(targets) != set(old_targets):
        raise ValueError('Changed acquisition cohort')
    # A stable key must not hide substitution of a publication or representation.
    for key, target in targets.items():
        for field in ('publicationKey', 'requestedSourceURL', 'expectedRepresentation'):
            if target.get(field) != old_targets[key].get(field):
                raise ValueError('Changed selected publication or representation')
        if _canonical(target) != _canonical(old_targets[key]):
            raise ValueError('Frozen acquisition target or decision changed')
    held = set()
    for key, row in before.items():
        if type(row.get('noRetrieval')) is not bool:
            raise ValueError('Explicit boolean no-retrieval state required')
        proposed = row.get('proposedTargetKeys', [])
        if not isinstance(proposed, list) or any(k not in targets for k in proposed):
            raise ValueError('Unknown source-to-target binding')
        if row['noRetrieval'] and proposed:
            raise ValueError('No-retrieval source promoted')
        if row['acquisitionState'] == 'held-no-retrieval-human-instruction':
            held.add(key)
    storage = matrix.get('storageQualification', {})
    for field in ('exactLibraryVerified', 'versioningEnabled', 'addListItems', 'viewListItems'):
        if storage.get(field) is not True:
            raise ValueError('Explicit qualified storage booleans required')
    result = validate_acquisition_matrix(
        matrix, records, expected_targets=set(old_targets), no_retrieval_ids=held)
    return {**result, 'frozenSourceRowsVerified': len(before),
            'allNoRetrievalFlagsPreserved': sum(r['noRetrieval'] for r in before.values()),
            'completeSourceInventoryBound': True, 'newScopeAccepted': False,
            'nativeWrites': 0, 'originalRequests': 0, 'wholeTrackAccepted': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--matrix', type=Path, required=True)
    parser.add_argument('--predecessor', type=Path, required=True)
    parser.add_argument('--predecessor-sha256', required=True)
    parser.add_argument('--records', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    raw = args.predecessor.read_bytes()
    if hashlib.sha256(raw).hexdigest() != args.predecessor_sha256:
        raise ValueError('Frozen predecessor hash differs')
    records_raw = args.records.read_bytes()
    matrix_raw = args.matrix.read_bytes()
    rows = json.loads(records_raw)
    records = [json.loads(r['RecordJSON']) if 'RecordJSON' in r else r for r in rows]
    result = qualify_scope(json.loads(matrix_raw), json.loads(raw), records)
    result['predecessorSHA256'] = args.predecessor_sha256
    result['matrixSHA256'] = hashlib.sha256(matrix_raw).hexdigest()
    result['catalogueExportSHA256'] = hashlib.sha256(records_raw).hexdigest()
    with args.output.open('x', encoding='utf-8') as handle:
        json.dump(result, handle, indent=2)
        handle.write('\n')


if __name__ == '__main__':
    main()
