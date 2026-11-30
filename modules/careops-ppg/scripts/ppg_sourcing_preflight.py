"""Offline standard-only sourcing definition gate; no login or native operations."""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

from scripts.check_email_safety import email_actions

ROOT = Path(__file__).resolve().parents[1]
# Deliberately narrow initial surface. Extensions require source/operation review.
OPERATIONS = {
    'shared_rss': {'ListFeedItems'},
    'shared_onedriveforbusiness': {
        'CopyFile', 'GetFileMetadataByPath', 'GetFileContent', 'GetFileContentByPath',
    },
    'shared_sharepointonline': {
        'GetItems', 'GetItem', 'PostItem', 'PatchItem', 'CreateFile',
        'GetFileContent', 'GetFileContentByPath', 'GetFileMetadata',
        'GetFileMetadataByPath',
    },
}
BUILTINS = {
    'Compose', 'ParseJson', 'Select', 'Query', 'If', 'Switch', 'Scope', 'Foreach',
    'Until', 'Wait', 'Terminate', 'InitializeVariable', 'SetVariable',
    'AppendToArrayVariable', 'IncrementVariable',
}


def reference_api(ref):
    if not isinstance(ref, dict):
        return ''
    api = ref.get('api')
    return ref.get('id', api.get('name', '') if isinstance(api, dict) else '')


def validate(flow):
    """Refuse unknown/indirect actions. Passing is not runtime/licensing proof."""
    errors = []
    if not isinstance(flow, dict):
        return ['flow-object-required']
    properties = flow.get('properties', {})
    if not isinstance(properties, dict):
        return ['properties-object-required']
    definition = properties.get('definition', {})
    if not isinstance(definition, dict) or not definition.get('actions'):
        return ['complete-definition-required']
    triggers = definition.get('triggers', {})
    if not isinstance(triggers, dict) or len(triggers) != 1:
        errors.append('one-manual-trigger-required')
    else:
        trigger = next(iter(triggers.values()))
        if not isinstance(trigger, dict) or trigger.get('type') != 'Request' or trigger.get('kind') != 'Button':
            errors.append('manual-button-only')
    refs = properties.get('connectionReferences', {})
    if not isinstance(refs, dict):
        return errors + ['connection-references-object-required']
    for name, ref in refs.items():
        api = reference_api(ref)
        if not isinstance(api, str) or api.split('/')[-1] not in OPERATIONS:
            errors.append(f'unknown-reference:{name}')

    def visit_actions(actions, path):
        if not isinstance(actions, dict):
            errors.append(f'invalid-actions:{path}')
            return
        for name, action in actions.items():
            location = f'{path}/{name}'
            if not isinstance(action, dict):
                errors.append(f'invalid-action:{location}')
                continue
            kind = action.get('type')
            if kind == 'OpenApiConnection':
                inputs = action.get('inputs', {})
                host = inputs.get('host', {}) if isinstance(inputs, dict) else {}
                if not isinstance(host, dict):
                    errors.append(f'invalid-host:{location}')
                    continue
                api = str(host.get('apiId', '')).split('/')[-1]
                operation = host.get('operationId')
                connection_name = host.get('connectionName')
                ref = refs.get(connection_name, {}) if isinstance(connection_name, str) else {}
                ref_api = reference_api(ref)
                if api not in OPERATIONS or not isinstance(operation, str) or operation not in OPERATIONS.get(api, set()):
                    errors.append(f'unsupported-operation:{location}')
                if not isinstance(ref_api, str) or ref_api.split('/')[-1] != api:
                    errors.append(f'connection-mismatch:{location}')
                if api == 'shared_onedriveforbusiness' and operation == 'CopyFile':
                    parameters = inputs.get('parameters', {})
                    if not isinstance(parameters, dict) or parameters.get('overwrite') is not False:
                        errors.append(f'upload-overwrite-must-be-false:{location}')
            elif not isinstance(kind, str) or kind not in BUILTINS:
                errors.append(f'unsupported-action:{location}:{kind}')
            for child in ('actions',):
                if child in action:
                    visit_actions(action[child], location)
            for branch in ('else', 'default'):
                if branch in action:
                    value = action[branch]
                    visit_actions(value.get('actions', {}) if isinstance(value, dict) else None, location + '/' + branch)
            cases = action.get('cases', {})
            if not isinstance(cases, dict):
                errors.append(f'invalid-cases:{location}')
            else:
                for case, value in cases.items():
                    visit_actions(value.get('actions', {}) if isinstance(value, dict) else None, location + '/' + case)

    visit_actions(definition['actions'], 'actions')
    errors.extend('email:' + finding['reason'] for finding in email_actions(flow))
    return sorted(set(errors))


def bootstrap():
    pin = (ROOT / '.python-version').read_text().strip()
    actual = '.'.join(map(str, sys.version_info[:3]))
    if actual != pin or not pin.startswith('3.15.') or sys.version_info.releaselevel != 'final' or Path(sys.prefix).resolve() != (ROOT / '.venv').resolve():
        raise SystemExit('Use the existing verified repo-local Python 3.15 interpreter; do not replace a running environment.')
    missing = [name for name in ('git', 'node', 'm365') if shutil.which(name) is None]
    if missing:
        raise SystemExit('Missing tools: ' + ', '.join(missing))
    result = subprocess.run([sys.executable, '-m', 'unittest', 'tests.test_sourcing_preflight'], cwd=ROOT)
    print(json.dumps({'python': actual, 'harnessPassed': result.returncode == 0,
                      'nativeAccessChecked': False, 'loginPerformed': False,
                      'packagesInstalled': 0, 'nativeWrites': 0}))
    return result.returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('bootstrap')
    check = commands.add_parser('check-flow')
    check.add_argument('--flow', required=True, type=Path)
    args = parser.parse_args()
    if args.command == 'bootstrap':
        return bootstrap()
    errors = validate(json.loads(args.flow.read_text()))
    print(json.dumps({'errors': errors, 'staticStandardOnlyGatePassed': not errors,
                      'nativeQualified': False, 'scope': 'Supplied action/connection surface only; runtime, permissions, parser and source bindings require separate proof'}))
    return bool(errors)


if __name__ == '__main__':
    raise SystemExit(main())
