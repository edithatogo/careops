"""Prepare/apply relevance decisions using the qualified existing paired store.

No collector, schedule, review state or confirmed relationship is changed.
SPDX-License-Identifier: Apache-2.0
"""
import argparse
import json
import os
import sys
from pathlib import Path
from scripts.deploy_report_definition import strict
from scripts.outcome_intake import QualifiedStore, ROOT, save
from scripts.record_relevance import append, project

FIELDS = ('RelevanceJournal', 'RelevanceProjection')


def initial():
    return {'journal': '[]', 'projection': json.dumps(project([]), separators=(',', ':'))}


def prepare(snapshot, decision):
    history = strict(snapshot['journal'].encode())
    if project(history) != strict(snapshot['projection'].encode()):
        raise ValueError('Stored relevance projection differs from complete journal')
    updated = append(history, **decision)
    after = {'journal': json.dumps(updated, ensure_ascii=False, separators=(',', ':'), allow_nan=False),
             'projection': json.dumps(project(updated), ensure_ascii=False, separators=(',', ':'), allow_nan=False)}
    if any(len(value.encode('utf-16-le')) // 2 > 60000 for value in after.values()):
        raise ValueError('Relevance field capacity exceeded; preserve history and stop')
    return {'operation': 'apply', 'etag': snapshot['etag'],
            'before': {k: snapshot[k] for k in after}, 'after': after}


def main():
    if sys.version_info[:3] != (3, 15, 1):
        raise RuntimeError('Qualified repository Python 3.15.1 required')
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('binding', 'target', 'input', 'output'):
        parser.add_argument('--' + name, required=True)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    target = strict(Path(args.target).read_bytes())
    if (target.get('journalField'), target.get('projectionField')) != FIELDS:
        raise ValueError('Dedicated relevance fields required')
    directory = Path(args.output).resolve()
    if not directory.is_relative_to(ROOT / 'private/ops'):
        raise ValueError('Private receipts required')
    os.umask(0o077)
    directory.mkdir(mode=0o700)
    store = QualifiedStore(args.binding, directory, args.target)
    snapshot = store.execute({'operation': 'read'})['snapshot']
    plan = prepare(snapshot, strict(Path(args.input).read_bytes()))
    save(directory / 'candidate.json', plan)
    result = store.execute(plan) if args.apply else {'outcome': 'prepared', 'writes': 0}
    save(directory / 'result.json', result)
    print(json.dumps({'outcome': result['outcome'], 'writes': result['writes']}))


if __name__ == '__main__':
    main()
