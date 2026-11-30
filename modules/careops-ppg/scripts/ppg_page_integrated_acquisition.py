"""Add a guarded selected-page acquisition prerequisite to the source producer.

This offline builder composes standard OneDrive CopyFile, bounded readiness
polling, stable metadata/content reads, the existing supplied-byte hash script,
and an exact selected-link/request binding guard. It performs no native I/O.
"""
from __future__ import annotations

import copy
import json
import re
from urllib.parse import unquote, urlsplit
from uuid import UUID

from scripts.ppg_cloud_observation import build as build_cloud_observation
from scripts.ppg_integrated_acquisition import _native_projection, _runtime
from scripts.ppg_page_link_guard import (
    PAGE_KEYS,
    ONEDRIVE_API,
    page_copy_action,
    page_link_guard_expression,
)

OD_SLOT = 'shared_onedriveforbusiness'
EXCEL_SLOT = 'shared_excelonlinebusiness'
SP_SLOT = 'shared_sharepointonline'
SP_API = '/providers/Microsoft.PowerApps/apis/shared_sharepointonline'
PAGE_POLL_COUNT = 12


def _after(name: str | None, *states: str) -> dict:
    return {name: list(states or ('Succeeded',))} if name else {}


def _lit(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def _hold(name: str) -> dict:
    return {'type': 'Terminate', 'runAfter': {}, 'inputs': {
        'runStatus': 'Failed',
        'runError': {'code': name,
                     'message': 'Preserve the staged page and reconcile its exact binding before another invocation.'},
    }}


def _set(name: str, value, after: str | None = None) -> dict:
    return {'type': 'SetVariable', 'runAfter': _after(after),
            'inputs': {'name': name, 'value': value}}


def _if(expression: str, yes: dict, no: dict, after: str | None = None,
        after_states: tuple[str, ...] = ('Succeeded',)) -> dict:
    return {'type': 'If', 'runAfter': _after(after, *after_states),
            'expression': expression, 'actions': yes,
            'else': {'actions': no}}


def _onedrive(operation: str, params: dict, path: str | None = None,
              after: str | None = None, after_states: tuple[str, ...] = ('Succeeded',)) -> dict:
    if params != {'connectionName': OD_SLOT}:
        raise ValueError('Existing OneDrive connection reference slot required')
    return {'type': 'OpenApiConnection', 'runAfter': _after(after, *after_states),
        'inputs': {'host': {'apiId': ONEDRIVE_API,
                            'connectionName': params['connectionName'],
                            'connectionReferenceName': params['connectionName'],
                            'operationId': operation},
                  'parameters': {'path': path, 'inferContentType': False}
                      if operation == 'GetFileContentByPath' else {'path': path},
                  'retryPolicy': {'type': 'none'}}}


def _action_names(actions: dict) -> set[str]:
    found = set()
    def visit(nodes):
        for name, action in nodes.items():
            found.add(name)
            if 'actions' in action:
                visit(action['actions'])
            for branch in ('else', 'default'):
                if branch in action:
                    visit(action[branch].get('actions', {}))
            for case in action.get('cases', {}).values():
                visit(case.get('actions', {}))
    visit(actions)
    return found


def _page_profile(page: object, source_profile: dict) -> dict:
    if not isinstance(page, dict) or set(page) != PAGE_KEYS:
        raise ValueError('Exact selected-page profile required')
    page_link_guard_expression(page)
    if (type(page['expectedPageBytes']) is not int
            or not 1 <= page['expectedPageBytes'] <= 3 * 1024 * 1024
            or not isinstance(page['expectedPageSHA256'], str)
            or not re.fullmatch(r'[0-9a-f]{64}', page['expectedPageSHA256'])):
        raise ValueError('Pinned bounded page representation required')
    if (type(page['selectedDocumentBytes']) is not int
            or page['selectedDocumentBytes'] != source_profile['expectedBytes']
            or page['selectedDocumentSHA256'] != source_profile['expectedSHA256']):
        raise ValueError('Page-selected PDF pin differs from the existing acquisition profile')
    return copy.deepcopy(page)


def _source_file_version_binding(persistence: dict) -> tuple[str, str, dict]:
    """Validate the exact staged-file identity and derive its SharePoint web."""
    source_file = persistence.get('sourceFile')
    if not isinstance(source_file, dict):
        raise ValueError('Exact existing source-file pin required')
    try:
        unique_id = str(UUID(source_file['uniqueId']))
        url = urlsplit(source_file['url'])
        version = source_file['nativeVersion'].split('.')
        major, minor = (int(part) for part in version)
        byte_length = source_file['bytes']
        etag = source_file['etag']
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise ValueError('Malformed source-file version pin') from exc
    if (url.scheme != 'https' or not url.hostname
            or not url.hostname.endswith('.sharepoint.com')
            or url.username or url.password or url.port not in (None, 443)
            or url.query or url.fragment):
        raise ValueError('Qualified SharePoint file URL required')
    segments = url.path.split('/')
    if (len(segments) < 4 or segments[1] not in ('personal', 'sites', 'teams')
            or not segments[2]):
        raise ValueError('Source file must be under its exact SharePoint web')
    server_relative_url = unquote(url.path)
    if (type(byte_length) is not int or byte_length <= 0
            or not isinstance(etag, str) or not etag or etag == '*'
            or len(version) != 2 or major < 0 or minor < 0):
        raise ValueError('Complete ETag, size and version pin required')
    web = f'https://{url.netloc}/{segments[1]}/{segments[2]}'
    uri = "_api/web/GetFileById('" + unique_id + "')?$select=" + ','.join((
        'UniqueId', 'ETag', 'Length', 'UIVersionLabel', 'MajorVersion',
        'MinorVersion', 'ServerRelativeUrl'))
    expected = {
        'UniqueId': unique_id,
        'ETag': etag,
        'Length': str(byte_length),
        'UIVersionLabel': source_file['nativeVersion'],
        'MajorVersion': str(major),
        'MinorVersion': str(minor),
        'ServerRelativeUrl': server_relative_url,
    }
    return web, uri, expected


def build(source_profile: dict, runtime: dict, persistence: dict, page: dict) -> dict:
    """Return the exact integrated candidate; preserve the existing cloud graph."""
    page_binding = _page_profile(page, source_profile)
    r = _runtime(runtime)
    flow = build_cloud_observation(source_profile, r, persistence)
    props = flow['properties']
    refs = props['connectionReferences']
    od_ref = refs.get(OD_SLOT)
    if (not isinstance(od_ref, dict) or od_ref.get('id') != ONEDRIVE_API
            or od_ref.get('source') != 'Embedded'
            or not isinstance(od_ref.get('connectionName'), str)
            or not re.fullmatch(r'[A-Za-z0-9_-]{1,160}', od_ref['connectionName'])):
        raise ValueError('Existing embedded OneDrive connection required')
    excel_ref = refs.get(EXCEL_SLOT)
    if (not isinstance(excel_ref, dict)
            or excel_ref.get('id') != '/providers/Microsoft.PowerApps/apis/shared_excelonlinebusiness'
            or excel_ref.get('source') != 'Embedded'):
        raise ValueError('Existing embedded hash-script connection required')
    p = persistence
    sp_ref = refs.get(SP_SLOT)
    if (not isinstance(sp_ref, dict) or sp_ref.get('id') != SP_API
            or sp_ref.get('source') != 'Embedded'
            or not isinstance(sp_ref.get('connectionName'), str)
            or not re.fullmatch(r'[A-Za-z0-9_-]{1,160}', sp_ref['connectionName'])):
        raise ValueError('Existing embedded SharePoint connection reference required')
    source_web, source_uri, source_pin = _source_file_version_binding(p)
    page_path = source_profile['stagingRoot'] + '/' + source_profile['qualificationId'] + '.page.html'
    actions = props['definition']['actions']
    names = _action_names(actions)
    new_names = {
        'Init_page_attempts', 'Init_page_ready', 'Init_page_error',
        'Init_page_upload_attempted', 'Init_page_observation_json',
        'Page_read_source_file_version', 'Page_require_source_file_version',
    }
    page_action_names = {
        'Page_probe_stage', 'Page_resolve_stage', 'Page_existing_stage',
        'Page_allow_create', 'Page_mark_upload_attempt', 'Page_copy_source',
        'Page_poll_for_completion', 'Page_wait', 'Page_poll_metadata',
        'Page_count_poll', 'Page_observe_poll', 'Page_check_size',
        'Page_mark_ready', 'Page_mark_wrong_size', 'Page_mark_read_error',
        'Page_mark_missing_error',
        'Page_require_ready', 'Page_metadata_before', 'Page_require_expected_metadata',
        'Page_read_content', 'Page_metadata_after', 'Page_require_stable_metadata',
        'Page_read_hash_script_before', 'Page_require_hash_script_before',
        'Page_hash_profile', 'Page_hash_request', 'Page_run_hash',
        'Page_hash_result', 'Page_html', 'Page_read_hash_script_after',
        'Page_require_hash_script_after', 'Page_metadata_after_hash',
        'Page_require_after_hash_stable', 'Page_require_link_binding',
        'Page_validated', 'Page_store_observation', 'Page_hold_probe',
        'Page_hold_binding', 'Page_hold_incomplete', 'Hold_page_metadata',
        'Hold_page_changed', 'Hold_hash_script_before', 'Hold_hash_script_after',
    }
    if names & (new_names | page_action_names):
        raise ValueError('Page-acquisition action name collision')
    select = actions.get('Select_fixed_source')
    if not isinstance(select, dict):
        raise ValueError('Existing fixed-source selection action required')
    prior = next((name for name in ('Init_acquisition_upload_attempted',)
                  if name in actions), None)
    if prior is None or select.get('runAfter') != _after(prior):
        raise ValueError('Unexpected existing producer initialization chain')

    # Bind all subsequent acquisition and association behavior to the exact
    # source-file version already named in the retained observation contract.
    actions['Page_read_source_file_version'] = {
        'type': 'OpenApiConnection', 'runAfter': _after(prior),
        'inputs': {'host': {'apiId': SP_API, 'connectionName': SP_SLOT,
                            'connectionReferenceName': SP_SLOT,
                            'operationId': 'HttpRequest'},
                  'parameters': {'dataset': source_web,
                                 'parameters/method': 'GET',
                                 'parameters/uri': source_uri,
                                 'parameters/headers': {
                                     'Accept': 'application/json;odata=nometadata'}},
                  'retryPolicy': {'type': 'none'}}}
    version_checks = [
        "equals(string(body('Page_read_source_file_version')?['" + key + "'])," +
        "'" + value.replace("'", "''") + "')"
        for key, value in source_pin.items()
    ]
    actions['Page_require_source_file_version'] = {
        'type': 'If',
        'runAfter': {'Page_read_source_file_version':
                     ['Succeeded', 'Failed', 'TimedOut']},
        'expression': "@and(equals(actions('Page_read_source_file_version')?['status'],'Succeeded')," +
                      ','.join(version_checks) + ')',
        'actions': {},
        'else': {'actions': {'Hold_source_file_version_changed': _hold(
            'SourceFilePinChanged')}}}

    # Request-trigger variables are initialized at the flow root before source selection.
    actions['Init_page_attempts'] = {'type': 'InitializeVariable',
        'runAfter': _after('Page_require_source_file_version'), 'inputs': {'variables': [
            {'name': 'page_acquisition_attempts', 'type': 'integer', 'value': 0}]}}
    actions['Init_page_ready'] = {'type': 'InitializeVariable',
        'runAfter': _after('Init_page_attempts'), 'inputs': {'variables': [
            {'name': 'page_acquisition_ready', 'type': 'boolean', 'value': False}]}}
    actions['Init_page_error'] = {'type': 'InitializeVariable',
        'runAfter': _after('Init_page_ready'), 'inputs': {'variables': [
            {'name': 'page_acquisition_error', 'type': 'boolean', 'value': False}]}}
    actions['Init_page_upload_attempted'] = {'type': 'InitializeVariable',
        'runAfter': _after('Init_page_error'), 'inputs': {'variables': [
            {'name': 'page_acquisition_upload_attempted', 'type': 'boolean', 'value': False}]}}
    actions['Init_page_observation_json'] = {'type': 'InitializeVariable',
        'runAfter': _after('Init_page_upload_attempted'), 'inputs': {'variables': [
            {'name': 'page_observation_json', 'type': 'string', 'value': ''}]}}
    select['runAfter'] = _after('Init_page_observation_json')

    branch = select['actions']
    profile_action = branch.get('Profile')
    if not isinstance(profile_action, dict) or profile_action.get('runAfter') != {}:
        raise ValueError('Expected existing producer profile action required')
    profile_action['runAfter'] = _after('Page_require_ready')
    page_actions = {
        'Page_probe_stage': _onedrive('GetFileMetadataByPath',
             {'connectionName': OD_SLOT}, page_path),
        'Page_resolve_stage': _if(
            "@equals(actions('Page_probe_stage')?['status'],'Succeeded')",
            {'Page_existing_stage': _set('page_acquisition_ready', True)},
            {'Page_allow_create': _if(
                "@equals(outputs('Page_probe_stage')?['statusCode'],404)",
                {'Page_mark_upload_attempt': _set('page_acquisition_upload_attempted', True),
                 'Page_copy_source': page_copy_action(page_binding, page_path,
                     OD_SLOT, {'Page_mark_upload_attempt': ['Succeeded']}),
                 'Page_poll_for_completion': {
                     'type': 'Until', 'runAfter': _after('Page_copy_source'),
                     'expression': "@or(variables('page_acquisition_ready'),variables('page_acquisition_error'),greaterOrEquals(variables('page_acquisition_attempts')," + str(PAGE_POLL_COUNT) + '))',
                     'limit': {'count': PAGE_POLL_COUNT, 'timeout': 'PT2M'},
                     'actions': {
                         'Page_wait': {'type': 'Wait', 'runAfter': {},
                             'inputs': {'interval': {'count': 5, 'unit': 'Second'}}},
                         'Page_poll_metadata': _onedrive('GetFileMetadataByPath',
                             {'connectionName': OD_SLOT}, page_path,
                             'Page_wait'),
                         'Page_count_poll': {'type': 'IncrementVariable',
                             'runAfter': _after('Page_poll_metadata', 'Succeeded', 'Failed', 'TimedOut'),
                             'inputs': {'name': 'page_acquisition_attempts', 'value': 1}},
                         'Page_observe_poll': _if(
                             "@equals(actions('Page_poll_metadata')?['status'],'Succeeded')",
                             {'Page_check_size': _if(
                                 "@and(equals(body('Page_poll_metadata')?['Size']," + str(page_binding['expectedPageBytes']) + "),equals(body('Page_poll_metadata')?['IsFolder'],false),not(empty(body('Page_poll_metadata')?['Id'])),not(empty(body('Page_poll_metadata')?['ETag'])))",
                                 {'Page_mark_ready': _set('page_acquisition_ready', True)},
                                 {'Page_mark_wrong_size': _set('page_acquisition_error', True)})},
                             {'Page_mark_missing_error': _if(
                                 "@not(equals(outputs('Page_poll_metadata')?['statusCode'],404))",
                                 {'Page_mark_read_error': _set('page_acquisition_error', True)},
                                 {})},
                             after='Page_count_poll'),
                     },
                 }},
                {'Page_hold_probe': _hold('PageStageProbeFailed')}),
            }, after='Page_probe_stage',
            after_states=('Succeeded', 'Failed', 'TimedOut')),
        'Page_require_ready': _if(
            "@and(variables('page_acquisition_ready'),not(variables('page_acquisition_error')))",
            {
                'Page_metadata_before': _onedrive('GetFileMetadataByPath',
                    {'connectionName': OD_SLOT}, page_path),
                'Page_require_expected_metadata': _if(
                    "@and(equals(body('Page_metadata_before')?['Size']," + str(page_binding['expectedPageBytes']) + "),equals(body('Page_metadata_before')?['IsFolder'],false),not(empty(body('Page_metadata_before')?['Id'])),not(empty(body('Page_metadata_before')?['ETag'])))",
                    {
                        'Page_read_content': _onedrive('GetFileContentByPath',
                            {'connectionName': OD_SLOT}, page_path),
                        'Page_metadata_after': _onedrive('GetFileMetadataByPath',
                            {'connectionName': OD_SLOT}, page_path,
                            'Page_read_content'),
                        'Page_require_stable_metadata': _if(
                            "@and(" + ','.join(
                                ["equals(body('Page_metadata_after')?['" + k + "'],body('Page_metadata_before')?['" + k + "'])"
                                 for k in ('Id', 'ETag', 'Size', 'IsFolder')]
                                + ["equals(body('Page_metadata_after')?['Size']," + str(page_binding['expectedPageBytes']) + ')',
                                   "equals(body('Page_metadata_after')?['IsFolder'],false)"]
                            ) + ')',
                            {
                                'Page_read_hash_script_before': _onedrive(
                                    'GetFileMetadataByPath', {'connectionName': OD_SLOT},
                                    p['scriptPath']),
                                'Page_require_hash_script_before': _if(
                                    "@and(" + ','.join(
                                        "equals(body('Page_read_hash_script_before')?['" + k + "']," +
                                        (_lit(v) if isinstance(v, str) else json.dumps(v)) + ')'
                                        for k, v in p['scriptMetadata'].items()) + ')',
                                    {
                                        'Page_hash_profile': {'type': 'Compose', 'runAfter': {},
                                            'inputs': {'kind': 'ppg-supplied-byte-hash-v1',
                                                'qualificationId': source_profile['qualificationId'],
                                                'sourceKey': source_profile['sourceKey'] + '-page',
                                                'expectedBytes': page_binding['expectedPageBytes'],
                                                'expectedSHA256': page_binding['expectedPageSHA256']}},
                                        'Page_hash_request': {'type': 'Compose',
                                            'runAfter': _after('Page_hash_profile'),
                                            'inputs': "@setProperty(outputs('Page_hash_profile'),'contentBase64',body('Page_read_content')?['$content'])"},
                                        'Page_run_hash': {'type': 'OpenApiConnection',
                                            'runAfter': _after('Page_hash_request'),
                                            'inputs': {'host': {'apiId': '/providers/Microsoft.PowerApps/apis/shared_excelonlinebusiness',
                                                'connectionName': EXCEL_SLOT,
                                                'connectionReferenceName': EXCEL_SLOT,
                                                'operationId': 'RunScriptProdV2'},
                                                'parameters': {
                                                    **{k: r[k] for k in ('source', 'drive', 'file', 'scriptSource', 'scriptDrive', 'scriptId')},
                                                    'ScriptParameters/requestJson': "@string(outputs('Page_hash_request'))"},
                                                'retryPolicy': {'type': 'none'}}},
                                        'Page_hash_result': {'type': 'Compose',
                                            'runAfter': _after('Page_run_hash'),
                                            'inputs': "@json(body('Page_run_hash')?['result'])"},
                                        'Page_html': {'type': 'Compose',
                                            'runAfter': _after('Page_hash_result'),
                                            'inputs': "@base64ToString(body('Page_read_content')?['$content'])"},
                                        'Page_read_hash_script_after': _onedrive(
                                            'GetFileMetadataByPath', {'connectionName': OD_SLOT},
                                            p['scriptPath'], 'Page_html'),
                                        'Page_require_hash_script_after': _if(
                                            "@and(" + ','.join(
                                                "equals(body('Page_read_hash_script_after')?['" + k + "']," +
                                                (_lit(v) if isinstance(v, str) else json.dumps(v)) + ')'
                                                for k, v in p['scriptMetadata'].items()) + ')',
                                            {
                                                'Page_metadata_after_hash': _onedrive(
                                                    'GetFileMetadataByPath',
                                                    {'connectionName': OD_SLOT},
                                                    page_path),
                                                'Page_require_after_hash_stable': _if(
                                                    "@and(" + ','.join(
                                                        ["equals(body('Page_metadata_after_hash')?['" + k + "'],body('Page_metadata_before')?['" + k + "'])"
                                                         for k in ('Id', 'ETag', 'Size', 'IsFolder')]
                                                        + ["equals(body('Page_metadata_after_hash')?['Size']," + str(page_binding['expectedPageBytes']) + ')',
                                                           "equals(body('Page_metadata_after_hash')?['IsFolder'],false)"]
                                                    ) + ')',
                                                    {
                                                        'Page_require_link_binding': _if(
                                                            '@and(' + page_link_guard_expression(
                                                                page_binding, html_action='Page_html',
                                                                hash_action='Page_hash_result')[5:-1] +
                                                            ',equals(' + _lit(page_binding['linkedDocumentURL']) + ',' +
                                                            _lit(source_profile['sourceURL']) + '))',
                                                    {
                                                        'Page_validated': {'type': 'Compose', 'runAfter': {},
                                                            'inputs': {
                                                                'kind': 'ppg-selected-page-observation-v1',
                                                                'pageURL': page_binding['pageURL'],
                                                                'linkedDocumentURL': page_binding['linkedDocumentURL'],
                                                                'requestedDocumentURL': source_profile['sourceURL'],
                                                                'requestedURLMatchesLinkedDocument': True,
                                                                'pageBytes': "@body('Page_metadata_after')?['Size']",
                                                                'pageSHA256': "@outputs('Page_hash_result')?['actualSHA256']",
                                                                'pageHashResult': "@outputs('Page_hash_result')",
                                                                'uploadAttempted': "@variables('page_acquisition_upload_attempted')",
                                                                'pollAttempts': "@variables('page_acquisition_attempts')",
                                                                'metadataBefore': "@body('Page_metadata_before')",
                                                                'metadataAfterRead': "@body('Page_metadata_after')",
                                                                'metadataAfterHash': "@body('Page_metadata_after_hash')",
                                                                'finalSourceURL': None,
                                                                'redirectsVerified': False,
                                                                'sourceProvenanceAuthenticated': False,
                                                                'nativeAcquisitionQualified': False,
                                                            }},
                                                        'Page_store_observation': {'type': 'SetVariable',
                                                            'runAfter': _after('Page_validated'),
                                                            'inputs': {'name': 'page_observation_json',
                                                                'value': "@string(outputs('Page_validated'))"}},
                                                    },
                                                    {'Page_hold_binding': _hold('PageLinkOrRequestedURLMismatch')},
                                                    ),
                                            },
                                            {'Hold_page_changed_after_hash': _hold('PageChangedDuringHash')},
                                            after='Page_metadata_after_hash'),
                                            },
                                            {'Hold_hash_script_after': _hold('HashScriptChangedAfterPageHash')},
                                            after='Page_read_hash_script_after'),
                                    },
                                    {'Hold_hash_script_before': _hold('HashScriptChangedBeforePageHash')},
                                    after='Page_read_hash_script_before'),
                            },
                            {'Hold_page_changed': _hold('PageChangedDuringRead')},
                            after='Page_metadata_after'),
                    },
                    {'Hold_page_metadata': _hold('PageMetadataNotExpected')},
                    after='Page_metadata_before'),
            },
            {'Page_hold_incomplete': _hold('PageTransferNotVerified')},
            after='Page_resolve_stage',
            after_states=('Succeeded', 'Failed', 'TimedOut')),
    }
    branch.update(page_actions)

    # Persist the same page observation in both the run report and durable receipt.
    cloud = branch['Require_ready']['actions']['Require_expected_metadata']['actions']['Require_stable_metadata']['actions']
    integrated = cloud['Require_integrated_integrity']['actions']['Report_integrated_candidate']
    if not isinstance(integrated.get('inputs'), dict):
        raise ValueError('Existing integrated report compose required')
    integrated['inputs']['pageObservation'] = "@json(variables('page_observation_json'))"
    # Find the persistence receipt inside the known guarded cloud observation branch.
    stable = branch['Require_ready']['actions']['Require_expected_metadata']['actions']['Require_stable_metadata']['actions']
    if 'Expected_observation' not in _action_names(stable):
        raise ValueError('Existing persistent observation action not found')
    def locate(nodes, key):
        if key in nodes:
            return nodes[key]
        for action in nodes.values():
            for child in (action.get('actions', {}), action.get('else', {}).get('actions', {})):
                result = locate(child, key)
                if result is not None:
                    return result
        return None
    expected = locate(stable, 'Expected_observation')
    if expected is None or not isinstance(expected.get('inputs'), dict):
        raise ValueError('Existing durable observation compose required')
    expected['inputs']['pageObservation'] = "@json(variables('page_observation_json'))"
    # Ensure exact-request/HREF disagreement stops before the existing PDF route.
    binding_condition = locate(branch, 'Page_require_link_binding')
    if binding_condition is None:
        raise ValueError('Page binding hold missing')
    from scripts.ppg_processing_claim import append_processing_claim
    flow = append_processing_claim(flow, persistence)
    scope_errors = _run_after_scope_errors(flow['properties']['definition'].get('actions', {}))
    if scope_errors:
        raise ValueError('Cross-scope runAfter dependencies: ' + ', '.join(scope_errors))
    return flow


def _run_after_scope_errors(actions: dict, path: str = 'actions') -> list[str]:
    """Return WDL runAfter edges that point outside their sibling action map."""
    errors = []
    if not isinstance(actions, dict):
        return errors
    names = set(actions)
    for name, action in actions.items():
        run_after = action.get('runAfter', {}) if isinstance(action, dict) else {}
        if isinstance(run_after, dict):
            for dependency in run_after:
                if dependency not in names:
                    errors.append(f'{path}.{name}.runAfter->{dependency}')
        if not isinstance(action, dict):
            continue
        for key, child in action.items():
            if key == 'actions' and isinstance(child, dict):
                errors.extend(_run_after_scope_errors(child, f'{path}.{name}.actions'))
            elif key == 'else' and isinstance(child, dict):
                errors.extend(_run_after_scope_errors(
                    child.get('actions', {}), f'{path}.{name}.else.actions'))
            elif key in ('cases', 'default'):
                branches = child.values() if key == 'cases' and isinstance(child, dict) else (child,)
                for index, branch in enumerate(branches):
                    if isinstance(branch, dict):
                        errors.extend(_run_after_scope_errors(
                            branch.get('actions', {}), f'{path}.{name}.{key}[{index}].actions'))
    return errors


def _page_native_projection(flow: dict) -> dict:
    """Normalize only PA's readback omission for newly added page action aliases."""
    projection = _native_projection(flow)

    def visit(actions):
        for name, action in actions.items():
            if (name.startswith('Page_') and action.get('type') == 'OpenApiConnection'
                    and isinstance(action.get('inputs'), dict)):
                host = action['inputs'].get('host', {})
                # Only an alias identical to the canonical connection is redundant.
                # Preserve conflicting aliases and unexpected authentication so the
                # exact-graph validator rejects them. The parent projection handles
                # only the qualified authentication parameter annotation.
                if (isinstance(host.get('connectionName'), str)
                        and host['connectionName']
                        and host.get('connectionReferenceName') == host['connectionName']):
                    host.pop('connectionReferenceName')
            if 'actions' in action:
                visit(action['actions'])
            for branch in ('else', 'default'):
                if branch in action:
                    visit(action[branch].get('actions', {}))
            for case in action.get('cases', {}).values():
                visit(case.get('actions', {}))

    visit(projection['definition']['actions'])
    return projection


def validate(flow: dict, source_profile: dict, runtime: dict,
             persistence: dict, page: dict) -> list[str]:
    """Require the exact augmented graph and the same stopped/alert state."""
    try:
        candidate = build(source_profile, runtime, persistence, page)
        if _page_native_projection(flow) != _page_native_projection(candidate):
            return ['page-integrated-definition-or-bindings-differ']
        if (flow['properties'].get('state') != 'Stopped'
                or flow['properties'].get('flowFailureAlertSubscribed') is not False):
            return ['stopped-with-owner-alerts-off-required']
    except (KeyError, TypeError, ValueError, AttributeError):
        return ['invalid-page-integrated-definition-or-binding']
    return []
