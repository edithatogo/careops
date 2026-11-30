"""Prepare immutable source-scoped project-link history without field-size loss.

SPDX-License-Identifier: Apache-2.0
"""
import copy
import hashlib
import json
from scripts.project_output_links import prepare, project_history, validate_history
from scripts.outcome_persistence import digest


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def prepare_archive(snapshot, source_rows):
    legacy = json.loads(snapshot['journal'])
    original = json.loads(snapshot['projection'])
    if project_history(legacy['history'], legacy['inventories'], complete=legacy['complete']) != original:
        raise ValueError('Stored journal/projection mismatch')
    if not source_rows or len({r['[ActivityKey]'] for r in source_rows}) != len(source_rows):
        raise ValueError('Complete unique source activities required')
    inventories = {k: [] for k in ('project', 'publication', 'award', 'dataset', 'software', 'person', 'ethics', 'dora', 'opportunity')}
    records = []
    for row in source_rows:
        fields = ('[ActivityKey]', '[ProjectID]', '[ResourceID]', '[SourceURL]')
        if any(not isinstance(row.get(k), str) or not row[k] or row[k] != row[k].strip() for k in fields):
            raise ValueError('Literal source identities and evidence URL required')
        project = 'dora-project:' + row['[ResourceID]'] + ':' + row['[ProjectID]']
        activity = row['[ActivityKey]']
        inventories['project'].append(project)
        inventories['dora'].append(activity)
        records.append(dict(project_id=project, output_kind='dora', output_id=activity,
                            evidence_id=activity, evidence_revision='retained-source-observation-20261027T163013Z',
                            evidence_sha256=hashlib.sha256(encode(row)).hexdigest(), status='candidate'))
    inventories = {k: sorted(set(v)) for k, v in inventories.items()}
    normalized = prepare(records, inventories, complete=True)
    history = []
    for record, normalized_record in zip(records, normalized['records']):
        entry = dict(lineage_id=normalized_record['link_id'], revision_id='dora-source-' + normalized_record['link_id'],
                     supersedes=None, reason='Explicit retained DoRA source reference; no internal identity or review adjudication',
                     record=record, inventories=inventories)
        entry['sha256'] = digest(entry)
        history.append(entry)
    validate_history(history)
    source_projection = project_history(history, inventories, complete=True)
    inventory_hash = digest(inventories)
    compact_history = [{**{k: v for k, v in e.items() if k != 'inventories'}, 'inventory_sha256': inventory_hash} for e in history]
    source = dict(history=compact_history, inventory_snapshots={inventory_hash: inventories}, complete=True)
    journal = dict(format='rims-project-link-scoped-history-v1', scopes={
        'legacy': dict(journal=legacy, projection=original),
        'dora-source': dict(journal=source, projection={k: v for k, v in source_projection.items() if k != 'history'})},
        legacy_field_preimages={k: snapshot[k] for k in ('journal', 'projection')},
        identity_adjudication=False)
    # Keep the existing reporting contract. Inventory namespaces remain separate
    # in the durable history; fictional keys are never unioned into a real set.
    projected_records = [dict(r, identity_scope=scope) for scope, rows in [('legacy', original['records']), ('dora-source', source_projection['records'])] for r in rows]
    bridge_kinds = sorted(set(original['bridges']) | set(source_projection['bridges']))
    projection = dict(records=projected_records,
                      bridges={k: copy.deepcopy(original['bridges'].get(k, [])) for k in bridge_kinds},
                      history=copy.deepcopy(original['history']) + compact_history,
                      history_sha256=digest(journal), inventory_sha256=digest({'legacy': legacy['inventories'], 'dora-source': inventories}),
                      native_acceptance=False, source_identity_adjudication=False)
    validate_archive(journal, projection)
    files = {'journal.json': encode(journal), 'projection.json': encode(projection)}
    descriptors = [dict(name=k, bytes=len(v), sha256=hashlib.sha256(v).hexdigest()) for k, v in files.items()]
    if any(d['bytes'] > 20000000 for d in descriptors):
        raise ValueError('Archive file too large; no truncated output')
    marker = dict(format='rims-project-link-archive-commit-v1', complete=True, files=descriptors,
                  legacy_records=len(original['records']), source_records=len(records), source_projects=len(inventories['project']),
                  reviewed_bridges=sum(map(len, original['bridges'].values())),
                  source_identity_adjudication=False, source_keys=sorted(inventories['dora']))
    files['complete.json'] = encode(marker)
    return dict(files=files, marker=marker, generation_sha256=hashlib.sha256(encode(marker)).hexdigest(), projection=projection)


def validate_archive(journal, projection):
    """Expand immutable inventory references and reuse the original policy oracle."""
    if journal['format'] != 'rims-project-link-scoped-history-v1' or journal['identity_adjudication'] is not False:
        raise ValueError('Explicit source-scoped history required')
    scopes = journal['scopes']
    if set(scopes) != {'legacy', 'dora-source'}:
        raise ValueError('Exact complete archive scopes required')
    legacy = scopes['legacy']
    old = legacy['journal']
    if project_history(old['history'], old['inventories'], complete=old['complete']) != legacy['projection']:
        raise ValueError('Legacy history changed')
    if any(json.loads(journal['legacy_field_preimages'][k]) != legacy[v] for k, v in [('journal','journal'),('projection','projection')]):
        raise ValueError('Original native field preimages changed')
    source = scopes['dora-source']['journal']
    snapshots = source['inventory_snapshots']
    for key, value in snapshots.items():
        if digest(value) != key:
            raise ValueError('Inventory snapshot hash differs')
    expanded = []
    for e in source['history']:
        key = e['inventory_sha256']
        expanded.append({**{k:v for k,v in e.items() if k != 'inventory_sha256'}, 'inventories': snapshots[key]})
    if len(snapshots) != 1:
        raise ValueError('This frozen source generation requires one complete inventory')
    expected = project_history(expanded, next(iter(snapshots.values())), complete=source['complete'])
    if any(r['status'] != 'candidate' or r['output_kind'] != 'dora' for r in expected['records']):
        raise ValueError('Source reference is not a reviewed canonical relationship')
    if {k:v for k,v in expected.items() if k != 'history'} != scopes['dora-source']['projection']:
        raise ValueError('Source policy projection differs')
    records = [dict(r, identity_scope=scope) for scope, rows in [('legacy', legacy['projection']['records']), ('dora-source', expected['records'])] for r in rows]
    if projection['records'] != records or projection['history'] != old['history'] + source['history']:
        raise ValueError('Combined reader lost a record or revision')
    kinds = set(legacy['projection']['bridges']) | set(expected['bridges'])
    if projection['bridges'] != {k: legacy['projection']['bridges'].get(k, []) for k in kinds}:
        raise ValueError('Confirmed bridge changed')
    if projection['history_sha256'] != digest(journal):
        raise ValueError('History binding differs')
    return True
