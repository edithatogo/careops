# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Build a private read-only index of recorded registry participation episodes."""
import argparse
import json
import os
import tempfile
from collections import defaultdict
from pathlib import Path

from registry_import import code
from standard_bootstrap import read_json, text


def indexed(rows, key):
    result = {}
    for row in rows:
        value = text(row[key])
        if value in result:
            raise ValueError(f'Duplicate {key}')
        result[value] = row
    return result


def read_list(snapshot, name, key):
    source = snapshot[name]
    text(source['meta']['Id'])
    rows = indexed(source['records'], key)
    if len(rows) != source['meta']['ItemCount']:
        raise ValueError(f'Incomplete {name} snapshot')
    native_ids = [row['Id'] for row in rows.values()]
    if any(type(value) is not int or value < 1 for value in native_ids) or len(set(native_ids)) != len(rows):
        raise ValueError(f'Invalid or duplicate native item in {name}')
    for row in rows.values():
        text(row['OData__UIVersionString'])
    return rows


def relationship_bindings(snapshot, episodes, mapping):
    """Each optional mapping names a reviewed episode edition in this exact List."""
    if mapping is None:
        return {}
    if (mapping.get('webId'), mapping.get('episodeListId')) != (
        snapshot['webId'], snapshot['episodes']['meta']['Id']
    ):
        raise ValueError('Mapping belongs to a different site or List')
    bindings = {}
    registry_for_code = {}
    for key, row in indexed(mapping['bindings'], 'ParticipationKey').items():
        episode = episodes.get(key)
        if episode is None or any(
            text(row[name]) != episode[name]
            for name in ('RegistryKey', 'ScopeKey', 'OData__UIVersionString')
        ):
            raise ValueError('Unknown or changed episode mapping')
        composite = '|'.join(code(row[n]) for n in ('RegistrySourceID', 'FacilityCode', 'ServiceCode'))
        if len(composite) > 255:
            raise ValueError('Relationship key exceeds the register field length')
        if registry_for_code.setdefault(row['RegistrySourceID'], row['RegistryKey']) != row['RegistryKey']:
            raise ValueError('Source code maps to different registry identities')
        bindings[key] = (composite, text(row['EvidenceReference']))
    return bindings


def reconcile(snapshot, mapping=None):
    text(snapshot['webId'])
    text(snapshot['at'])
    if snapshot['registries']['meta']['Id'] == snapshot['episodes']['meta']['Id']:
        raise ValueError('Registry and episode Lists must be distinct')
    registries = read_list(snapshot, 'registries', 'RegistryKey')
    episodes = read_list(snapshot, 'episodes', 'ParticipationKey')
    bindings = relationship_bindings(snapshot, episodes, mapping)
    roots = {}
    for key in episodes:
        trail = []
        visited = set()
        node = key
        while node not in roots:
            if node in visited:
                raise ValueError('Cyclic episode predecessor')
            visited.add(node)
            trail.append(node)
            episode = episodes[node]
            if episode['RegistryKey'] not in registries:
                raise ValueError('Episode references a missing registry')
            previous = episode['PredecessorParticipationKey']
            if previous is None:
                roots[node] = node
                break
            if previous not in episodes or episodes[previous]['RegistryKey'] != episode['RegistryKey']:
                raise ValueError('Missing predecessor or cross-registry link')
            node = previous
        for member in trail:
            roots[member] = roots[node]

    lineages = defaultdict(list)
    relationships = defaultdict(list)
    observed = []
    for key, episode in sorted(episodes.items()):
        record = {name: episode[name] for name in (
            'Id', 'OData__UIVersionString', 'RegistryKey', 'ParticipationKey', 'ScopeKey',
            'SiteServiceRef', 'ParticipationRole', 'CohortDefinitionRef', 'ParticipationState',
            'PeriodStart', 'PeriodEnd', 'PredecessorParticipationKey', 'AgreementEvidenceVersionKey'
        )}
        record['registryItemId'] = registries[episode['RegistryKey']]['Id']
        record['registryItemVersion'] = registries[episode['RegistryKey']]['OData__UIVersionString']
        record['lineageRoot'] = roots[key]
        record['relationshipKey'], record['mappingEvidence'] = bindings.get(key, (None, None))
        observed.append(record)
        lineages[roots[key]].append(key)
        if key in bindings:
            relationships[bindings[key][0]].append(key)
    return {
        'sourceSiteId': snapshot['webId'], 'sourceListId': snapshot['episodes']['meta']['Id'],
        'sourceRegistryListId': snapshot['registries']['meta']['Id'],
        'sourceReadAt': snapshot['at'], 'episodes': observed, 'lineages': dict(lineages),
        'mappedRelationships': dict(relationships),
        'recordedParticipatingEpisodeKeys': [x['ParticipationKey'] for x in observed
                                            if x['ParticipationState'] == 'Participating'],
        'unmappedEpisodeKeys': sorted(set(episodes) - set(bindings)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', type=Path, help='Private site, list and item readback')
    parser.add_argument('--mapping', type=Path, help='Private, evidence-backed relationship mappings')
    parser.add_argument('--output', type=Path, required=True, help='New private JSON file')
    args = parser.parse_args()
    result = reconcile(read_json(args.snapshot), read_json(args.mapping) if args.mapping else None)
    # Render first, then create exclusively. The result can contain private source keys.
    content = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + '\n'
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=args.output.parent) as out:
        out.write(content)
        out.flush()
        os.link(out.name, args.output)


if __name__ == '__main__':
    main()
