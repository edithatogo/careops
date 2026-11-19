"""Offline checks and non-destructive record migration planning for meeting Lists.

No network, authentication, provisioning, writes, permissions or licence changes.
Field names in the schema are logical aliases; private native bindings are separate.
"""
import argparse
import hashlib
import json
import math
import re
from datetime import date, datetime
from pathlib import Path

PROFILE = Path(__file__).resolve().parents[1] / 'powerplatform/sharepoint'
STANDARD = {'SharePoint', 'Planner', 'Microsoft Teams', 'Office 365 Outlook', 'Office 365 Users'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def record_key(source, entity, identity):
    require(all(isinstance(x, str) and x.strip() for x in (source, entity, identity)),
            'Source, entity and original identity must be nonempty strings')
    payload = json.dumps([source, entity, identity], ensure_ascii=False, separators=(',', ':'))
    return hashlib.sha256(payload.encode()).hexdigest()


def validate_profile(root=PROFILE):
    profile = json.loads((root / 'profile.json').read_text())
    schema = json.loads((root / 'schema.json').read_text())
    require(profile['default'] is True and profile['profile'] == schema['profile'] == 'sharepoint-meetings',
            'Expected the selected SharePoint meeting profile')
    require(profile['aiBuilderEnabled'] is False and profile['deliveryEnabled'] is False,
            'AI and delivery must be disabled in the standard profile')
    require(profile['connectionReferences'] == [{
        'connectorId': '/providers/Microsoft.PowerApps/apis/shared_sharepointonline', 'required': True}],
        'Default record and document operations must use the standard SharePoint connection')
    require(profile['docGen']['operationId'] == 'SubmitDocGenForm', 'Wrong document generation action')
    entities = {entity['entity']: entity for entity in schema['entities']}
    require(len(entities) == len(schema['entities']) and len(entities) == 22, 'Missing or duplicate entity mapping')
    for entity in entities.values():
        columns = {col['name']: col for col in entity['columns']}
        require(len(columns) == len(entity['columns']), 'Duplicate logical column')
        for column in columns.values():
            require(column['type'] in {'Text', 'Note', 'Choice', 'DateTime', 'Number', 'Boolean'},
                    'Unsupported native column type')
            require(column['type'] != 'Text' or column.get('maxLength', 255) <= 255,
                    'Long text must use a Note column')
            require('references' not in column or column['references'] in entities,
                    'Unmapped related entity')
        for constraint in entity['businessKeys']:
            require(set(constraint['columns']) <= columns.keys(), 'Unknown business-key field')
    names = set()
    for flow in profile['flows']:
        require(flow['name'] not in names, 'Duplicate flow')
        names.add(flow['name'])
        path = Path(flow['file'])
        require(len(path.parts) == 1 and path.suffix == '.json', 'Flow paths must stay in the profile')
        contract = json.loads((root / path).read_text())['flow']
        require(contract['name'] == flow['name'], 'Flow identity mismatch')
        connectors = {call['connector'] for call in contract['connectorCalls']}
        require(connectors == set(flow['connectors']) and connectors <= STANDARD,
                'Premium or undeclared connector in selected meeting flow')
        require(contract['retryPolicy'] == {'type': 'none'}, 'No mutation retries in selected contracts')
        require('dataverse.' not in json.dumps(contract).lower(), 'Dataverse runtime operation in selected profile')
    require(len(names) == 7, 'Expected six meeting integrations and reviewed minutes')
    return profile, schema


def _field_value(column, value):
    kind = column['type']
    if value is None:
        require(not column.get('required'), 'Required field is null: ' + column['name'])
        return value
    if 'references' in column:
        require(isinstance(value, dict) and set(value) == {'source', 'entity', 'id'},
                'References must retain source, entity and original ID')
        require(value['entity'] == column['references'], 'Wrong related entity')
        return record_key(value['source'], value['entity'], value['id'])
    if kind in {'Text', 'Note', 'Choice'}:
        require(isinstance(value, str) and (not column.get('required') or value.strip()), 'Invalid text')
        require(len(value) <= column.get('maxLength', 255 if kind != 'Note' else 63999), 'Text too long')
        if kind == 'Choice':
            require(value in column['choices'], 'Unknown choice code')
    elif kind == 'Boolean':
        require(type(value) is bool, 'Expected Boolean')
    elif kind == 'Number':
        require(type(value) in (int, float) and math.isfinite(value), 'Expected finite number')
        require(column.get('decimals') != 0 or value == int(value), 'Expected whole number')
    elif kind == 'DateTime':
        require(isinstance(value, str), 'Expected ISO date/time')
        if column.get('format') == 'DateOnly':
            date.fromisoformat(value)
        else:
            require(datetime.fromisoformat(value).utcoffset() is not None, 'Timezone is required')
    else:
        raise ValueError('Unsupported SharePoint field type')
    return value


def plan_records(schema, records, existing):
    """Return create/reuse/reconcile proposals only; never replace destination edits.

    `existing` must be a complete, exact scoped snapshot. The caller must qualify
    native bindings, item permissions and snapshot completeness separately.
    Compound business keys and permissions still need native migration parity.
    """
    entities = {x['entity']: x for x in schema['entities']}
    targets = {}
    for row in existing:
        key = (row['entity'], row['RecordKey'])
        require(row['entity'] in entities and key not in targets, 'Unknown or duplicate destination identity')
        require(type(row['ID']) is int and row['ID'] > 0 and isinstance(row['ETag'], str)
                and re.fullmatch(r'(?:W/)?"[^"\r\n]+"', row['ETag']), 'Destination ID/ETag required')
        targets[key] = row
    planned, keys = [], set(targets)
    incoming = set()
    for row in records:
        require(row['entity'] in entities, 'Unknown entity')
        key = record_key(row['source'], row['entity'], row['id'])
        identity = (row['entity'], key)
        require(identity not in incoming, 'Duplicate source record')
        incoming.add(identity)
        keys.add(identity)
        columns = {x['name']: x for x in entities[row['entity']]['columns']}
        require(not set(row['fields']) - set(columns), 'Unknown field; no silent data loss')
        required = {name for name, col in columns.items() if col.get('required')}
        require(required <= row['fields'].keys(), 'Missing required source field')
        fields = {name: _field_value(columns[name], value) for name, value in row['fields'].items()}
        destination = targets.get(identity)
        status = 'create' if destination is None else (
            'reuse' if destination['fields'] == fields else 'needs-reconciliation')
        planned.append({'entity': row['entity'], 'RecordKey': key, 'SourceSystem': row['source'],
                        'SourceRecordId': row['id'], 'fields': fields, 'operation': status,
                        'destination': None if destination is None else {
                            'ID': destination['ID'], 'ETag': destination['ETag']}})
    for row in records:
        columns = {x['name']: x for x in entities[row['entity']]['columns']}
        for name, value in row['fields'].items():
            if value is not None and 'references' in columns[name]:
                require((value['entity'], record_key(value['source'], value['entity'], value['id'])) in keys,
                        'Unresolved reference; do not invent a destination')
    business_keys = {}
    for candidate in list(targets.values()) + planned:
        entity = entities[candidate['entity']]
        for constraint in entity['businessKeys']:
            values = [candidate['fields'].get(name) for name in constraint['columns']]
            if any(value is None for value in values):
                continue
            identity = (candidate['entity'], constraint['name'], json.dumps(values, sort_keys=True))
            prior = business_keys.setdefault(identity, candidate['RecordKey'])
            require(prior == candidate['RecordKey'], 'Duplicate compound business key needs reconciliation')
    return {'schemaVersion': 1, 'nativeWrites': False, 'snapshotCompletenessVerified': False,
            'records': planned}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile', type=Path, default=PROFILE)
    parser.add_argument('--records', type=Path)
    parser.add_argument('--existing', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    profile, schema = validate_profile(args.profile)
    if args.records:
        require(args.existing is not None and args.output is not None,
                'A destination snapshot and a new private output path are required')
        result = plan_records(schema, json.loads(args.records.read_text()), json.loads(args.existing.read_text()))
        with args.output.open('x') as output:
            json.dump(result, output, indent=2)
            output.write('\n')
    else:
        require(args.existing is None and args.output is None, 'Incomplete planning arguments')
        print(f"SharePoint meeting profile: {len(schema['entities'])} mappings, {len(profile['flows'])} contracts; no native calls")


if __name__ == '__main__':
    main()
