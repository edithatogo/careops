"""Bind an isolated retained-byte recovery graph to pinned SharePoint files.

This is not a public-source downloader. Missing files terminate rather than write
OneDrive staging. The existing hash helper and source/persistence guards remain.
"""
from __future__ import annotations

import copy
from urllib.parse import urlsplit, unquote
from uuid import UUID

SP_API = '/providers/Microsoft.PowerApps/apis/shared_sharepointonline'
SP_SLOT = 'shared_sharepointonline'
OD_API = '/providers/Microsoft.PowerApps/apis/shared_onedriveforbusiness'


def _pin(row, site):
    pin = row['pin']
    if str(UUID(pin['UniqueId'])) != pin['UniqueId']:
        raise ValueError('Canonical native file identity required')
    root = urlsplit(site).path.rstrip('/')
    native_url = urlsplit(row['nativeURL'])
    web = urlsplit(site)
    if (native_url.scheme != web.scheme or native_url.netloc != web.netloc
            or native_url.query or native_url.fragment
            or unquote(native_url.path) != pin['ServerRelativeUrl']):
        raise ValueError('Native file URL must match its exact site and pinned path')
    path = pin['ServerRelativeUrl']
    if (not path.startswith(root + '/') or '/..' in path or '?' in path or '#' in path
            or row['destination'] != path or type(row['bytes']) is not int
            or row['bytes'] <= 0 or str(row['bytes']) != str(pin['Length'])
            or not pin['ETag'] or pin['ETag'] == '*'
            or len(pin['UIVersionLabel'].split('.')) != 2):
        raise ValueError('Exact native path, bytes, ETag and version required')
    major, minor = (int(x) for x in pin['UIVersionLabel'].split('.'))
    if major < 0 or minor < 0:
        raise ValueError('Nonnegative native version required')
    return {**pin, 'MajorVersion': str(major), 'MinorVersion': str(minor)}, path[len(root):]


def _literal(value):
    return "'" + str(value).replace("'", "''") + "'"


def _read_pin(pin, site, after):
    return {'type': 'OpenApiConnection', 'runAfter': after, 'inputs': {
        'host': {'apiId': SP_API, 'connectionName': SP_SLOT, 'operationId': 'HttpRequest'},
        'parameters': {'dataset': site, 'parameters/method': 'GET',
            'parameters/uri': "_api/web/GetFileById('" + pin['UniqueId'] + "')?$select="
                + ','.join(pin),
            'parameters/headers': {'Accept': 'application/json;odata=nometadata'}},
        'retryPolicy': {'type': 'none'}}}


def _guard(pin, action):
    return '@and(' + ','.join([
        "equals(actions('" + action + "')?['status'],'Succeeded')",
        *("equals(string(body('" + action + "')?[" + _literal(k) + ']),'
          + _literal(v) + ')' for k, v in pin.items())]) + ')'


def bind_retained_stage(flow, binding, old_paths, old_source_file):
    """Return a copy; require exact two-file scope and existing Standard slot."""
    site = binding['site']
    parsed = urlsplit(site)
    if (binding.get('provider') != 'SharePoint' or parsed.scheme != 'https'
            or not parsed.hostname or not parsed.hostname.endswith('.sharepoint.com')
            or parsed.username or parsed.password or parsed.query or parsed.fragment
            or parsed.port not in (None, 443)
            or not parsed.path.startswith(('/teams/', '/sites/'))):
        raise ValueError('Existing exact SharePoint web required')
    if set(old_paths) != {'page', 'document'} or len(set(old_paths.values())) != 2:
        raise ValueError('Two distinct old stage paths required')
    pins, paths = {}, {}
    for label in old_paths:
        pins[label], paths[label] = _pin(binding[label], site)
    if pins['page']['UniqueId'] == pins['document']['UniqueId']:
        raise ValueError('Distinct page and document files required')
    out = copy.deepcopy(flow)
    refs = out['properties']['connectionReferences']
    if refs[SP_SLOT]['id'] != SP_API or not refs[SP_SLOT]['connectionName']:
        raise ValueError('Existing SharePoint Standard connection required')
    changes = {'metadataReads': 0, 'contentReads': 0, 'downloadHolds': 0,
               'sourceFileBindings': 0}
    new_source_file = {
        'uniqueId': pins['document']['UniqueId'],
        'nativeVersion': pins['document']['UIVersionLabel'],
        'etag': pins['document']['ETag'], 'url': binding['document']['nativeURL'],
        'bytes': binding['document']['bytes']}

    def visit(node):
        if isinstance(node, list):
            for value in node:
                visit(value)
        elif isinstance(node, dict):
            for label, old_path in old_paths.items():
                if node.get('stagingPath') == old_path:
                    node['stagingPath'] = paths[label]
            source_file = node.get('sourceFile')
            if isinstance(source_file, dict) and source_file == old_source_file:
                node['sourceFile'] = copy.deepcopy(new_source_file)
                changes['sourceFileBindings'] += 1
            inputs = node.get('inputs')
            if isinstance(inputs, dict) and inputs.get('host', {}).get('apiId') == OD_API:
                operation = inputs['host'].get('operationId')
                params = inputs.get('parameters', {})
                old_path = params.get('path', params.get('destination'))
                label = next((k for k, v in old_paths.items() if v == old_path), None)
                if label:
                    if operation in ('GetFileMetadataByPath', 'GetFileContentByPath'):
                        inputs['host'] = {'apiId': SP_API, 'connectionName': SP_SLOT,
                                          'operationId': operation}
                        inputs['parameters'] = {'dataset': site, 'path': paths[label]}
                        if operation == 'GetFileContentByPath':
                            inputs['parameters']['inferContentType'] = False
                            changes['contentReads'] += 1
                        else:
                            changes['metadataReads'] += 1
                    elif operation == 'CopyFile':
                        run_after = node.get('runAfter', {})
                        node.clear()
                        node.update(type='Terminate', runAfter=run_after, inputs={
                            'runStatus': 'Failed', 'runError': {
                                'code': 'Hold_RetainedSharePointStageMissing',
                                'message': 'Retained recovery files required; fresh native downloading is unqualified.'}})
                        changes['downloadHolds'] += 1
                    else:
                        raise ValueError('Unexpected operation on a bound stage path')
            for value in list(node.values()):
                visit(value)

    visit(out)
    if changes['contentReads'] != 2 or changes['downloadHolds'] != 2 or changes['metadataReads'] < 8:
        raise ValueError('Expected complete two-file stage read/download branches')
    if changes['sourceFileBindings'] != 3:
        raise ValueError('Expected context/report/observation source-file pins')
    actions = out['properties']['definition']['actions']
    profile = actions['Select_fixed_source']['actions']['Profile']['inputs']
    if 'stagingRoot' in profile:
        if profile['stagingRoot'] != old_paths['document'].rsplit('/', 1)[0]:
            raise ValueError('Existing profile stage root differs from bound paths')
        profile['stagingRoot'] = binding['stagingFolder']
    old = actions['Page_read_source_file_version']
    actions['Page_read_source_file_version'] = _read_pin(pins['document'], site, old['runAfter'])
    actions['Page_require_source_file_version']['expression'] = _guard(
        pins['document'], 'Page_read_source_file_version')
    if 'SP_read_page_stage_pin' in actions or 'SP_require_page_stage_pin' in actions:
        raise ValueError('Reserved SharePoint guard names already exist')
    before = actions['Init_page_attempts']['runAfter']
    actions['SP_read_page_stage_pin'] = _read_pin(pins['page'], site, before)
    actions['SP_require_page_stage_pin'] = {'type': 'If',
        'runAfter': {'SP_read_page_stage_pin': ['Succeeded', 'Failed', 'TimedOut']},
        'expression': _guard(pins['page'], 'SP_read_page_stage_pin'), 'actions': {},
        'else': {'actions': {'SP_hold_page_stage_pin': {'type': 'Terminate',
            'runAfter': {}, 'inputs': {'runStatus': 'Failed', 'runError': {
                'code': 'Hold_SharePointPageStageChanged',
                'message': 'Reconcile the exact retained page version before continuing.'}}}}}}
    actions['Init_page_attempts']['runAfter'] = {'SP_require_page_stage_pin': ['Succeeded']}
    changes['provider'] = 'SharePoint'
    changes['freshNativeAcquisitionQualified'] = False
    return out, changes


def bind_hash_workbook(flow, workbook, expected_existing, expected_site):
    """Rebind seven hash calls only; preserve script locations and all other actions."""
    target = urlsplit(expected_site)
    if (target.scheme != 'https' or not target.hostname
            or not target.hostname.endswith('.sharepoint.com')
            or target.username or target.password or target.query or target.fragment
            or target.port not in (None, 443)):
        raise ValueError('Qualified SharePoint workbook site required')
    if (workbook.get('source') != expected_site
            or workbook.get('nativeEmptyWorkbookPackageQualified') is not True
            or workbook.get('quietEffectsReadAfterCreate') is not True
            or workbook.get('inheritedAccess') is not True
            or not workbook.get('driveId') or not workbook.get('fileId')):
        raise ValueError('Qualified isolated SharePoint runtime workbook required')
    _pin({'pin': workbook['pin'], 'nativeURL': workbook.get('fileURL', workbook['nativeURL']),
          'bytes': workbook['bytes'], 'destination': workbook['pin']['ServerRelativeUrl']}, expected_site)
    if set(expected_existing) != {'source', 'drive', 'file'}:
        raise ValueError('Exact existing workbook tuple required')
    out, count = copy.deepcopy(flow), 0

    def visit(node):
        nonlocal count
        if isinstance(node, dict):
            inputs = node.get('inputs')
            host = inputs.get('host', {}) if isinstance(inputs, dict) else {}
            if (host.get('apiId') == '/providers/Microsoft.PowerApps/apis/shared_excelonlinebusiness'
                    and host.get('operationId') == 'RunScriptProdV2'):
                params = inputs['parameters']
                if {k: params.get(k) for k in expected_existing} != expected_existing:
                    raise ValueError('Hash calls must share the exact expected old workbook')
                params.update(source=expected_site, drive=workbook['driveId'], file=workbook['fileId'])
                count += 1
            for value in node.values():
                visit(value)
        elif isinstance(node, list):
            for value in node:
                visit(value)
    visit(out)
    if count != 7:
        raise ValueError('Exactly seven existing hash calls required')
    return out, {'hashCallsRebound': count, 'scriptLocationsPreserved': True,
                 'workbookProvider': 'SharePoint', 'runtimeQualified': False}
