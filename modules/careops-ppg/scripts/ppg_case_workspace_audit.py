# Copyright 2026 PPG Workbench contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline exact-contract audit; no authentication, network, or repair operations."""
import argparse
import json
import re
from pathlib import Path
import xml.etree.ElementTree as ET
if __package__:
    from .ppg_workbook_xml import checked_xml_bytes
else:
    from ppg_workbook_xml import checked_xml_bytes



def formula_key(value):
    """Only SharePoint's optional brackets around simple names, outside strings."""
    return ''.join(part if i % 2 else re.sub(r'\[([A-Za-z][A-Za-z0-9_]*)\]', r'\1', part)
                   for i, part in enumerate(re.split(r'("(?:[^"]|"")*")', value)))


def field_properties(field):
    root = checked_xml_bytes(field['SchemaXml'])
    result = {key: field[key] for key in ('TypeAsString', 'Required', 'Indexed', 'EnforceUniqueValues')}
    result.update(Choices=[n.text or '' for n in root.findall('./CHOICES/CHOICE')],
                  DefaultValue=root.findtext('Default', default=''),
                  ValidationFormula=root.findtext('Validation', default=''),
                  ValidationMessage=root.find('Validation').get('Message', '') if root.find('Validation') is not None else '')
    return result


def compile_contract(config):
    fields = {}
    for f in config['fields']:
        name = f['name']
        if name in fields:
            raise ValueError('Duplicate contract field: ' + name)
        expected = {'TypeAsString': f['type'], 'Required': f['required']}
        for source, target in [('indexed', 'Indexed'), ('unique', 'EnforceUniqueValues')]:
            if source in f:
                expected[target] = f[source]
        if name in config.get('choices', {}):
            expected['Choices'] = config['choices'][name]
        if name in config.get('defaults', {}):
            expected['DefaultValue'] = str(config['defaults'][name])
        fields[name] = expected
    # These identity/hash rules are declared in the existing native provisioners.
    if 'EventUID' in fields:
        fields['EventUID'].update(Indexed=True, EnforceUniqueValues=True)
    if 'CaseUID' in fields:
        fields['CaseUID'].update(Indexed=True)
    if 'DocumentSHA256' in fields:
        fields['DocumentSHA256']['ValidationFormula'] = '=LEN([DocumentSHA256])=64'
    contract = {'fields': fields, 'list': {'Title': config['listTitle'], 'EnableVersioning': True}}
    if 'validationFormula' in config:
        contract['list']['ValidationFormula'] = config['validationFormula']
    if 'validationMessage' in config:
        contract['list']['ValidationMessage'] = config['validationMessage']
    return contract


def audit(snapshot, contract):
    """Refuse incomplete data before comparing declared schema and view properties."""
    if not isinstance(snapshot.get('fields'), list) or not snapshot['fields']:
        raise ValueError('Complete field inventory required')
    if snapshot.get('incomplete') or snapshot.get('nextLink'):
        raise ValueError('Incomplete native export')
    if 'items' not in snapshot or len(snapshot['items']) != snapshot['meta']['ItemCount']:
        raise ValueError('Native item accounting mismatch')
    index = {}
    for f in snapshot['fields']:
        if f['InternalName'] in index:
            raise ValueError('Duplicate native field')
        index[f['InternalName']] = field_properties(f)
    drift = []
    def compare(scope, actual, expected):
        for key, value in expected.items():
            equivalent = (key == 'ValidationFormula' and isinstance(actual.get(key), str)
                          and formula_key(actual[key]) == formula_key(value))
            if key == 'ViewQuery' and isinstance(actual.get(key), str):
                equivalent = ET.canonicalize('<Query>' + actual[key] + '</Query>') == ET.canonicalize('<Query>' + value + '</Query>')
            if key == 'ViewFields' and isinstance(actual.get(key), dict):
                equivalent = actual[key].get('Items') == value
            if key not in actual or (actual[key] != value and not equivalent):
                drift.append({'scope': scope, 'property': key, 'expected': value, 'actual': actual.get(key)})
    compare('list', snapshot['meta'], contract.get('list', {}))
    for name, expected in contract['fields'].items():
        if name not in index:
            drift.append({'scope': name, 'property': 'exists', 'expected': True, 'actual': False})
        else:
            compare(name, index[name], expected)
    for title, expected in contract.get('views', {}).items():
        matches = [v for v in snapshot['views'] if v['Title'] == title]
        if len(matches) != 1:
            drift.append({'scope': 'view:' + title, 'property': 'count', 'expected': 1, 'actual': len(matches)})
        else:
            compare('view:' + title, matches[0], expected)
    return {'passed': not drift, 'fieldsChecked': len(contract['fields']), 'viewsChecked': len(contract.get('views', {})), 'drift': drift}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--snapshot', required=True, type=Path)
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument('--config', type=Path)
    p.add_argument('--output', required=True, type=Path)
    source.add_argument('--contract', type=Path, help='Explicit selected contract, instead of compilation')
    p.add_argument('--profile', choices=['cases', 'readiness', 'assurance', 'consultation'])
    args = p.parse_args()
    contract = (json.loads(args.contract.read_text()) if args.contract else
                compile_contract(json.loads(args.config.read_text())))
    if 'contracts' in contract:
        if not args.profile:
            p.error('--profile is required for a multi-profile contract')
        contract = contract['contracts'][args.profile]
    result = audit(json.loads(args.snapshot.read_text()), contract)
    with args.output.open('x') as f:
        json.dump(result, f, indent=2)
    print(json.dumps({'passed': result['passed'], 'fieldsChecked': result['fieldsChecked'], 'driftCount': len(result['drift'])}))
    return 0 if result['passed'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
