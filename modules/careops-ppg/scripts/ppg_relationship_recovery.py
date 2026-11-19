"""Lossless business-state recovery for relationship and assessment histories.

Original SharePoint identities, actors and times remain source provenance. New
native audit stamps belong to the isolated restore and are never backdated.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
if __package__:
    from .ppg_workbook_xml import checked_xml_bytes
else:
    from ppg_workbook_xml import checked_xml_bytes

SLOTS = ('assessments', 'relationships')


def complete(page):
    if not isinstance(page, dict) or not isinstance(page.get('value'), list) or any(
            page.get(k) for k in ('odata.nextLink', '@odata.nextLink', '__next', 'nextLink')):
        raise ValueError('Incomplete native page')
    return page['value']


def prepare(source_bytes):
    source = json.loads(source_bytes)
    if (source.get('schemaVersion') != 1
            or source.get('kind') != 'relationship_maintenance_recovery_export'
            or set(source.get('registers', {})) != set(SLOTS)):
        raise ValueError('Complete relationship maintenance export required')
    result = []
    for slot in SLOTS:
        register = source['registers'][slot]
        if register['sourceList'].get('EnableVersioning') is not True:
            raise ValueError('Versioning required')
        definitions = register['definition']['fields']
        names = ['Title'] + [f['name'] for f in definitions]
        fields = {f['InternalName']: f for f in complete(register['fields'])}
        for field in definitions:
            actual = fields.get(field['name'], {})
            if actual.get('TypeAsString') != field['type']:
                raise ValueError('Field contract differs')
        for field in fields.values():
            xml = checked_xml_bytes(field['SchemaXml']) if field.get('SchemaXml') else None
            if (xml is not None and xml.get('SourceID', '').strip('{}').lower()
                    == register['sourceList']['Id'].strip('{}').lower()
                    and field['InternalName'] not in names):
                raise ValueError('Additional list-owned field needs recovery mapping')
        keys = [f['name'] for f in definitions if f.get('unique')]
        if len(keys) != 1:
            raise ValueError('One stable key required')
        key = keys[0]

        def values(row):
            normal = {k.replace('_x005f_', '_'): v for k, v in row.items()}
            if len(normal) != len(row):
                raise ValueError('Ambiguous version fields')
            if any(n not in normal for n in names):
                raise ValueError('Missing business field')
            for field in definitions:
                value = normal[field['name']]
                kind = field['type']
                if value is None and not field['required']:
                    continue
                if kind == 'Boolean':
                    valid = type(value) is bool
                elif kind == 'Number':
                    valid = type(value) in (int, float)
                else:
                    valid = isinstance(value, str) and (bool(value.strip()) or not field['required'])
                if not valid:
                    raise ValueError('Invalid recovery value')
            return {n: copy.deepcopy(normal[n]) for n in names}

        items = complete(register['items'])
        histories = register['histories']
        if (len({r['Id'] for r in items}) != len(items)
                or len(histories) != len(items)
                or {h['id'] for h in histories} != {r['Id'] for r in items}):
            raise ValueError('Incomplete record/history inventory')
        history_map = {h['id']: h['versions'] for h in histories}
        records, seen = [], set()
        for item in items:
            current = values(item)
            if current[key] in seen:
                raise ValueError('Duplicate stable key')
            seen.add(current[key])
            states = []
            for version in complete(history_map[item['Id']]):
                label = version.get('VersionLabel', '')
                if not re.fullmatch(r'[1-9][0-9]*\.0', label):
                    raise ValueError('Unsupported version label')
                state = values(version)
                if state[key] != current[key]:
                    raise ValueError('Stable identity changed in history')
                states.append({'sourceVersionLabel': label, 'record': state,
                    'sourceAudit': {k: copy.deepcopy(v) for k, v in version.items()
                                    if k not in names and not k.startswith('odata.')}})
            states.sort(key=lambda r: int(r['sourceVersionLabel'].split('.')[0]))
            if [s['sourceVersionLabel'] for s in states] != [f'{n}.0' for n in range(1, len(states)+1)] or not states:
                raise ValueError('Original or contiguous history missing')
            if (states[-1]['record'] != current
                    or item['OData__UIVersionString'] != states[-1]['sourceVersionLabel']):
                raise ValueError('Latest history differs from current state')
            records.append({'keyField': key, 'keyValue': current[key], 'versions': states,
                'sourcePlatform': {k: item.get(k) for k in
                    ('Id', 'GUID', 'Created', 'Modified', 'AuthorId', 'EditorId', 'OData__UIVersionString')}})
        result.append({'slot': slot, 'sourceList': register['sourceList'],
                       'definition': register['definition'], 'records': records,
                       'views': register['views']})
    # Both association inventories must be complete, even though not new identities.
    catalogue = complete(source['catalogue'])
    evidence = complete(source['evidence'])
    return {'schemaVersion': 1, 'kind': 'isolated_relationship_history_recovery',
        'sourceSHA256': hashlib.sha256(source_bytes).hexdigest(), 'registers': result,
        'recordCount': sum(len(r['records']) for r in result),
        'versionCount': sum(len(r['versions']) for reg in result for r in reg['records']),
        'catalogueAssociations': catalogue, 'evidenceAssociations': evidence,
        'nativeWrites': 0, 'originalPlatformStampsRecreated': False,
        'productionBindingsChanged': False}


def verify(plan, restored):
    """Compare every reconstructed version, not just the latest records/counts."""
    if set(restored) != set(SLOTS):
        raise ValueError('Both restored registers required')
    count = versions = 0
    for register in plan['registers']:
        observed = restored[register['slot']]
        if len(observed) != len(register['records']):
            raise ValueError('Restored record count differs')
        by_key = {r['keyValue']: r for r in observed}
        if len(by_key) != len(observed):
            raise ValueError('Duplicate restored key')
        for record in register['records']:
            actual = by_key.get(record['keyValue'])
            if not actual or actual.get('sourcePlatform') != record['sourcePlatform']:
                raise ValueError('Original platform provenance differs')
            expected = [{'sourceVersionLabel': s['sourceVersionLabel'], 'record': s['record']}
                        for s in record['versions']]
            if actual.get('versions') != expected:
                raise ValueError('Restored business history differs')
            count += 1
            versions += len(expected)
    return {'recordsVerified': count, 'versionsVerified': versions,
            'allBusinessHistoryExact': True, 'originalPlatformStampsRecreated': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = prepare(args.input.read_bytes())
    with args.output.open('x') as stream:
        json.dump(result, stream, indent=2)
    print(json.dumps({k: result[k] for k in ('recordCount', 'versionCount', 'nativeWrites')}))
