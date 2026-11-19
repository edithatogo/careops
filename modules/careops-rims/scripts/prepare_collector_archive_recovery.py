"""Prepare isolated recovery graphs from accepted collectors; no native operations.

Only archived input is used. Original definitions and schedules remain untouched.
"""
import copy
import re


NAME = 'RIMS | Collector archive recovery batch 20261105'
SUPPORTED = {'nhmrc', 'qgip', 'dora-activity', 'opencitations-metadata', 'opencitations-links'}


def nodes(actions):
    for name, node in actions.items():
        yield name, node
        for child in (node.get('actions'), node.get('else', {}).get('actions')):
            if isinstance(child, dict):
                yield from nodes(child)


def text(value, replacements):
    if isinstance(value, str):
        for before, after in replacements:
            value = value.replace(before, after)
        return value
    if isinstance(value, dict):
        return {key: text(child, replacements) for key, child in value.items()}
    if isinstance(value, list):
        return [text(child, replacements) for child in value]
    return value


def build(current, source, source_folder=None, *, fault=False):
    if source not in SUPPORTED or type(fault) is not bool:
        raise ValueError('Exact supported source and Boolean fault selection required')
    properties = current['properties']
    definition = copy.deepcopy(properties['definition'])
    actions = definition['actions']
    refs = copy.deepcopy(properties['connectionReferences'])
    for ref in refs.values():
        if ref.get('source') != 'Embedded' or not ref.get('connectionName'):
            raise ValueError('Qualified existing Embedded connection required')
        ref.pop('connectionReferenceLogicalName', None)
    for _, node in nodes(actions):
        if node.get('type') == 'OpenApiConnection':
            node['inputs'].pop('authentication', None)
    definition['triggers'] = {'manual': {
        'type': 'Request', 'kind': 'Button',
        'inputs': {'schema': {'type': 'object', 'properties': {}}},
        'runtimeConfiguration': {'concurrency': {'runs': 1}}}}

    def sp_read(path, after=None):
        return {'type': 'OpenApiConnection',
                'runAfter': {after: ['Succeeded']} if after else {},
                'inputs': {'host': {'apiId': '/providers/Microsoft.PowerApps/apis/shared_sharepointonline',
                                   'connectionName': 'shared_sharepointonline',
                                   'operationId': 'GetFileContentByPath'},
                           'parameters': {'dataset': site, 'path': path, 'inferContentType': False},
                           'retryPolicy': {'type': 'none'}}}

    if source.startswith('opencitations-'):
        cached = actions['Use_cached_snapshot']['actions']
        site = cached['Read_cached_manifest']['inputs']['parameters']['dataset']
        marker = cached['Read_cached_manifest']['inputs']['parameters']['path']
        # There is deliberately no acquisition fallback, even if the marker is absent.
        actions['Use_cached_snapshot']['else'] = {'actions': {
            'Refuse_uncached_acquisition': {'type': 'Terminate', 'runAfter': {},
                'inputs': {'runStatus': 'Failed', 'runError': {
                    'code': 'ACCEPTED_ARCHIVE_REQUIRED', 'message': 'No provider acquisition in recovery qualification'}}}}}
        if fault:
            cached['Read_cached_manifest']['inputs']['parameters']['path'] = marker + '.deliberately-absent-recovery-test'
        cached['Read_marker_after_replay'] = sp_read(marker, 'Replay_complete')
        cached['Guard_marker_preserved'] = {'type': 'Compose',
            'runAfter': {'Read_marker_after_replay': ['Succeeded']},
            'inputs': "@if(equals(body('Read_cached_manifest')?['$content'],body('Read_marker_after_replay')?['$content']),true,json('ACCEPTED_MARKER_CHANGED'))"}
        cached['Qualification_receipt'] = {'type': 'Compose',
            'runAfter': {'Guard_marker_preserved': ['Succeeded']},
            'inputs': {'source': source, 'case': 'missing_marker' if fault else 'complete_cached_replay',
                       'provider_requests': 0, 'archive_writes': 0, 'original_marker_preserved': True,
                       'replay': "@outputs('Replay_complete')"}}
    else:
        if (not isinstance(source_folder, str) or not source_folder.startswith('/Documents/')
                or any(c in source_folder for c in "'\r\n\\")
                or any(part in ('.', '..') for part in source_folder.split('/'))
                or not re.fullmatch(r'.+-[A-Za-z0-9]+', source_folder)):
            raise ValueError('Exact retained source folder required')
        source_run = source_folder.rsplit('-', 1)[1]
        site = actions['Create_exclusive_folder']['inputs']['parameters']['dataset']
        parent = source_folder.rsplit('/', 1)[0]
        actions['Run_folder']['inputs'] = "@concat('" + parent + '/collector-recovery-' + source + "-',workflow()?['run']?['name'])"
        first = {'nhmrc': 'Get_source_page', 'qgip': 'HTTP_Index_before',
                 'dora-activity': 'Get_Package_Before'}[source]
        inherited = actions[first]['runAfter']
        actions['Read_source_manifest_before'] = sp_read(source_folder + '/manifest.json')
        actions['Read_source_manifest_before']['runAfter'] = copy.deepcopy(inherited)
        actions['Read_source_manifest_before']['runtimeConfiguration'] = {'secureData': {'properties': ['inputs', 'outputs']}}
        fmt = {'nhmrc': 'rims-funding-native-workbook-commit-v1',
               'qgip': 'rims-qgip-complete-source-commit-v1',
               'dora-activity': 'rims-dora-activity-raw-commit-v1'}[source]
        decoded = "json(base64ToString(body('Read_source_manifest_before')?['$content']))"
        actions['Guard_source_manifest_identity'] = {'type': 'Compose',
            'runAfter': {'Read_source_manifest_before': ['Succeeded']},
            'inputs': "@if(and(equals(" + decoded + "?['format'],'" + fmt + "'),equals(" + decoded + "?['run'],'" + source_run + "'),equals(" + decoded + "?['complete'],true)),true,json('SOURCE_MANIFEST_MISMATCH'))"}
        actions[first]['runAfter'] = {'Guard_source_manifest_identity': ['Succeeded']}
        http_names = []

        def transform(scope):
            for name, node in list(scope.items()):
                for child in (node.get('actions'), node.get('else', {}).get('actions')):
                    if isinstance(child, dict):
                        transform(child)
                if node.get('type') != 'Http':
                    continue
                http_names.append(name)
                mode = 'wrapped'
                if source == 'nhmrc':
                    filename = {'Get_source_page': 'source-page.html',
                                'Get_source_page_after': 'source-page-after.html',
                                'Get_workbook': "@items('For_each_workbook')?['name']"}[name]
                    folder = "'" + source_folder + "'"
                    mode = 'binary' if name == 'Get_workbook' else 'html'
                elif source == 'dora-activity':
                    filename = {'Get_Package_Before': 'package-before.json',
                                'Get_Package_After': 'package-after.json',
                                'Fetch_Page': "@concat('pass-',string(items('Two_Complete_Reads')),'-offset-',string(variables('Offset')),'.json')"}[name]
                    folder = "'" + source_folder + "'"
                    mode = 'envelope'
                else:
                    suffix = name.removeprefix('HTTP_')
                    saved = scope['Save_' + suffix]['inputs']['parameters']
                    filename = saved['name']
                    folder = saved['folderPath'].removeprefix('@')
                    folder = folder.replace("outputs('Run_folder')", "'" + source_folder + "'")
                    folder = folder.replace("outputs('Agency_folder')", "concat('" + source_folder + "','/',items('For_each_agency')?['Resource'])")
                name_expr = filename[1:] if filename.startswith('@') else "'" + filename + "'"
                path = "@concat(" + folder + ",'/'," + name_expr + ')'
                if fault and name == first:
                    path = source_folder + '/deliberately-absent-recovery-input-20261105'
                read_name = 'Read_archive_' + name
                scope[read_name] = sp_read(path)
                scope[read_name]['runAfter'] = copy.deepcopy(node['runAfter'])
                content = "body('" + read_name + "')"
                if mode in ('wrapped', 'envelope'):
                    expression = '@json(base64ToString(' + content + "?['$content']))"
                    if mode == 'wrapped':
                        expression += "?['response']"
                    value = expression
                else:
                    value = {'statusCode': 200,
                             'body': '@' + content if mode == 'binary' else '@base64ToString(' + content + "?['$content'])"}
                replacement = {'type': 'Compose', 'runAfter': {read_name: ['Succeeded']}, 'inputs': value}
                if 'runtimeConfiguration' in node:
                    replacement['runtimeConfiguration'] = copy.deepcopy(node['runtimeConfiguration'])
                    if node['runtimeConfiguration'].get('secureData'):
                        # Compose secures derived outputs through secure inputs;
                        # an explicit secure-output property is rejected natively.
                        replacement['runtimeConfiguration']['secureData'] = {'properties': ['inputs']}
                        scope[read_name]['runtimeConfiguration'] = {'secureData': {'properties': ['inputs', 'outputs']}}
                scope[name] = replacement
        transform(actions)
        definition['actions'] = text(actions, [("body('" + n + "')", "outputs('" + n + "')?['body']") for n in http_names])
        actions = definition['actions']
        # Never publish a production completion marker into the accepted source root.
        if source == 'nhmrc':
            for name in ('Save_completion', 'Read_completion', 'Verify_completion'):
                del actions[name]
        for name, node in nodes(actions):
            if name in ('Manifest', 'Raw_manifest') and isinstance(node.get('inputs'), dict):
                node['inputs'].update(format='rims-collector-recovery-qualification-v1',
                                      fresh_provider_acquisition=False, source_run=source_run,
                                      schedule='manual_qualification_only')
        terminal = 'Require_Stable_Resource' if source == 'dora-activity' else 'Verify_manifest'
        actions['Read_source_manifest_after'] = sp_read(source_folder + '/manifest.json', terminal)
        actions['Read_source_manifest_after']['runtimeConfiguration'] = {'secureData': {'properties': ['inputs', 'outputs']}}
        actions['Guard_source_manifest_preserved'] = {'type': 'Compose',
            'runAfter': {'Read_source_manifest_after': ['Succeeded']},
            'inputs': "@if(equals(body('Read_source_manifest_before')?['$content'],body('Read_source_manifest_after')?['$content']),true,json('SOURCE_MANIFEST_CHANGED'))"}
        actions['Qualification_receipt'] = {'type': 'Compose',
            'runAfter': {'Guard_source_manifest_preserved': ['Succeeded']},
            'inputs': {'source': source, 'source_run': source_run,
                       'case': 'missing_archive_input' if fault else 'complete_archive_replay',
                       'provider_requests': 0, 'original_source_manifest_preserved': True,
                       'fresh_provider_acquisition': False,
                       'manifest': "@outputs('Raw_manifest')" if source == 'dora-activity' else "@outputs('Manifest')"}}

    for _, node in nodes(actions):
        if node.get('type') == 'Http':
            raise ValueError('Provider request remained in qualification')
        if node.get('type') == 'OpenApiConnection':
            if node['inputs']['host']['apiId'] != '/providers/Microsoft.PowerApps/apis/shared_sharepointonline':
                raise ValueError('Only the existing SharePoint archive connection is permitted')
            if node['inputs']['host']['operationId'] not in {'GetFileContentByPath', 'HttpRequest', 'CreateFile'}:
                raise ValueError('Unexpected archive operation')
    return {'name': NAME, 'state': 'Stopped', 'definition': definition, 'connectionRefs': refs}
