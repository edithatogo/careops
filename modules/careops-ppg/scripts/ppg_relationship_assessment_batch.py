"""Prepare explicit reviewed packets in resumable batches; never infer review or save."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import re
from pathlib import Path

from scripts.ppg_catalogue_relationships import digest
from scripts.ppg_completed_relationship_assessment import (
    catalogue_snapshot, relationship_snapshot, prepare_completion)


SHA256_RE = re.compile(r'^[0-9a-f]{64}$')
ROW_FIELDS = {
    'pending': {'documentUID', 'state', 'checkpointSHA256'},
    'prepared': {'documentUID', 'state', 'inputSHA256', 'transitionSHA256',
                 'transition', 'checkpointSHA256'},
    'blocked': {'documentUID', 'state', 'inputSHA256', 'reason',
                'checkpointSHA256'},
}


def _checkpoint_digest(value):
    return digest({key: item for key, item in value.items() if key != 'checkpointSHA256'})


def _seal_row(row):
    sealed = copy.deepcopy(row)
    sealed['checkpointSHA256'] = _checkpoint_digest(sealed)
    return sealed


def _seal_batch(batch):
    sealed = copy.deepcopy(batch)
    sealed['checkpointSHA256'] = digest({key: value for key, value in sealed.items()
                                         if key != 'checkpointSHA256'})
    return sealed


def _validate_checkpoint(previous, uids, catalogue_sha, relationship_sha):
    if not isinstance(previous, dict):
        raise ValueError('Batch checkpoint must be an object')
    if previous.get('schemaVersion') != 2:
        raise ValueError('Unsealed legacy checkpoint; start a new batch and reselect cases')
    checkpoint_sha = previous.get('checkpointSHA256')
    if not isinstance(checkpoint_sha, str) or not SHA256_RE.fullmatch(checkpoint_sha):
        raise ValueError('Batch checkpoint integrity seal required')
    expected_batch_sha = digest({key: value for key, value in previous.items()
                                 if key != 'checkpointSHA256'})
    if checkpoint_sha != expected_batch_sha:
        raise ValueError('Batch checkpoint integrity seal mismatch')
    if (previous.get('catalogueSHA256') != catalogue_sha
            or previous.get('relationshipsSHA256') != relationship_sha):
        raise ValueError('Changed comparison snapshot; reconcile before resume')
    prior = previous.get('rows')
    if (not isinstance(prior, list) or len(prior) != len(uids)
            or any(not isinstance(row, dict) for row in prior)):
        raise ValueError('Resume denominator differs')
    if (any(not isinstance(row.get('documentUID'), str) for row in prior)
            or {row.get('documentUID') for row in prior} != uids):
        raise ValueError('Resume denominator differs')
    states = {'pending': 0, 'prepared': 0, 'blocked': 0}
    for row in prior:
        state = row.get('state')
        if not isinstance(state, str):
            raise ValueError('Checkpoint row state/shape is invalid')
        allowed = ROW_FIELDS.get(state)
        if state == 'blocked' and set(row) == ROW_FIELDS['blocked'] | {'previousPreparedCheckpoint'}:
            allowed = set(row)
        if allowed is None or set(row) != allowed:
            raise ValueError('Checkpoint row state/shape is invalid')
        row_sha = row.get('checkpointSHA256')
        if (not isinstance(row_sha, str) or not SHA256_RE.fullmatch(row_sha)
                or row_sha != _checkpoint_digest(row)):
            raise ValueError('Checkpoint row integrity seal mismatch')
        if state in {'prepared', 'blocked'}:
            pin = row.get('inputSHA256')
            if not isinstance(pin, str) or not SHA256_RE.fullmatch(pin):
                raise ValueError('Checkpoint input pin is invalid')
        if state == 'prepared':
            transition = row.get('transition')
            transition_sha = row.get('transitionSHA256')
            if (not isinstance(transition, dict)
                    or not isinstance(transition_sha, str)
                    or not SHA256_RE.fullmatch(transition_sha)
                    or digest(transition) != transition_sha
                    or transition.get('documentUID') != row['documentUID']):
                raise ValueError('Prepared checkpoint transition integrity mismatch')
        elif state == 'blocked' and (not isinstance(row.get('reason'), str)
                                     or not row['reason'].strip()):
            raise ValueError('Blocked checkpoint reason required')
        if state == 'blocked' and 'previousPreparedCheckpoint' in row:
            prior_prepared = row['previousPreparedCheckpoint']
            if (not isinstance(prior_prepared, dict)
                    or set(prior_prepared) != ROW_FIELDS['prepared']
                    or prior_prepared.get('state') != 'prepared'
                    or prior_prepared.get('documentUID') != row['documentUID']
                    or prior_prepared.get('checkpointSHA256') != _checkpoint_digest(prior_prepared)
                    or not isinstance(prior_prepared.get('inputSHA256'), str)
                    or not SHA256_RE.fullmatch(prior_prepared['inputSHA256'])):
                raise ValueError('Preserved prepared checkpoint integrity mismatch')
            prior_transition = prior_prepared.get('transition')
            if (not isinstance(prior_transition, dict)
                    or not isinstance(prior_prepared.get('transitionSHA256'), str)
                    or not SHA256_RE.fullmatch(prior_prepared['transitionSHA256'])
                    or prior_prepared.get('transitionSHA256') != digest(prior_transition)
                    or prior_transition.get('documentUID') != row['documentUID']):
                raise ValueError('Preserved prepared transition integrity mismatch')
        states[state] += 1
    if previous.get('counts') != states:
        raise ValueError('Batch checkpoint counts do not match its rows')
    return prior


def prepare_batch(catalogue, relationships, cases, previous=None):
    """Account for every identity; prepared local packets are not native completions."""
    catalogue_sha = digest(catalogue_snapshot(catalogue))
    relationship_sha = digest(relationship_snapshot(relationships))
    uids = {r['DocumentUID'] for r in catalogue}
    if not isinstance(cases, list) or not 1 <= len(cases) <= 25:
        raise ValueError('Select one to 25 explicitly reviewed cases')
    selected = [c['base']['DocumentUID'] for c in cases]
    if len(set(selected)) != len(selected) or not set(selected) <= uids:
        raise ValueError('Unique existing catalogue subjects required')
    rows = {uid: dict(documentUID=uid, state='pending') for uid in sorted(uids)}
    if previous is not None:
        prior = _validate_checkpoint(previous, uids, catalogue_sha, relationship_sha)
        rows = {r['documentUID']: copy.deepcopy(r) for r in prior}
        selected_set = set(selected)
        # A prepared checkpoint is current only when its exact inputs are
        # reselected and compared below. Preserve but demote unselected packets
        # so they cannot be consumed as freshly prepared output after resume.
        for uid, row in rows.items():
            if row['state'] == 'prepared' and uid not in selected_set:
                rows[uid] = {
                    'documentUID': uid,
                    'state': 'blocked',
                    'inputSHA256': row['inputSHA256'],
                    'reason': 'Prepared checkpoint requires reselection against current inputs',
                    'previousPreparedCheckpoint': copy.deepcopy(row),
                }
    for case in cases:
        uid = case['base']['DocumentUID']
        endpoint_pins = [{k: endpoint.get(k) for k in (
            'documentUID', 'sourceDocumentId', 'sourceVersion', 'originalSHA256', 'textSHA256',
            'identityState', 'versionConflict', 'extractionError')}
            | {'verifiedOriginalSHA256': hashlib.sha256(endpoint['original_bytes']).hexdigest(),
               'verifiedTextSHA256': hashlib.sha256(endpoint['text_bytes']).hexdigest()}
            for endpoint in case.get('endpoint_sources', [])]
        pin = digest(dict(base=case['base'], packet=case['packet'],
                          originalSHA256=hashlib.sha256(case['original_bytes']).hexdigest(),
                          textSHA256=hashlib.sha256(case['text_bytes']).hexdigest(),
                          endpointSources=endpoint_pins))
        prior = rows[uid]
        if prior['state'] == 'prepared':
            if pin != prior['inputSHA256']:
                raise ValueError('Prepared source/preimage/review changed; preserve checkpoint')
            recalculated = prepare_completion(catalogue=catalogue, relationships=relationships, **case)
            if recalculated != prior['transition']:
                raise ValueError('Prepared transition differs from current validated inputs')
            continue
        try:
            transition = prepare_completion(catalogue=catalogue, relationships=relationships, **case)
            rows[uid] = dict(documentUID=uid, state='prepared', inputSHA256=pin,
                             transitionSHA256=digest(transition), transition=transition)
        except ValueError as error:
            rows[uid] = dict(documentUID=uid, state='blocked', inputSHA256=pin, reason=str(error))
            if 'previousPreparedCheckpoint' in prior:
                rows[uid]['previousPreparedCheckpoint'] = copy.deepcopy(prior['previousPreparedCheckpoint'])
    sealed_rows = [_seal_row(row) for row in rows.values()]
    result = dict(schemaVersion=2, catalogueSHA256=catalogue_sha, relationshipsSHA256=relationship_sha,
                  rows=sealed_rows, nativeWrites=0, nativeCompletionCount=0,
                  clinicalAcceptance=None, fullCoverageAchieved=False)
    result['counts'] = {state: sum(r['state'] == state for r in rows.values())
                        for state in ('pending', 'prepared', 'blocked')}
    return _seal_batch(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ('catalogue', 'relationships', 'cases', 'output'):
        parser.add_argument('--' + field, required=True, type=Path)
    parser.add_argument('--previous', type=Path)
    args = parser.parse_args()
    load = lambda p: json.loads(p.read_text())
    cases = []
    for case in load(args.cases):
        endpoint_sources = []
        for endpoint in case.get('endpointSources', []):
            endpoint_sources.append({**{k: v for k, v in endpoint.items() if k not in {'original', 'text'}},
                                     'original_bytes': Path(endpoint['original']).read_bytes(),
                                     'text_bytes': Path(endpoint['text']).read_bytes()})
        cases.append(dict(base=load(Path(case['base'])), packet=load(Path(case['packet'])),
                          original_bytes=Path(case['original']).read_bytes(),
                          text_bytes=Path(case['text']).read_bytes(),
                          endpoint_sources=endpoint_sources))
    result = prepare_batch(load(args.catalogue), load(args.relationships), cases,
                           load(args.previous) if args.previous else None)
    descriptor = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, 'w') as output:
        json.dump(result, output, indent=2, ensure_ascii=False)
        output.write('\n')


if __name__ == '__main__':
    main()
