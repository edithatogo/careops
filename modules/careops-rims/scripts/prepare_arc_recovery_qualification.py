"""Prepare isolated native ARC archive recovery tests; no service operations."""
import copy
import re


def fail_fast_definition(original):
    """Stop failed pagination and refuse a second acquisition pass after failure."""
    from scripts.prepare_arc_source_collection import build as collector
    definition = copy.deepcopy(original)
    actions = definition['actions']
    site = actions['Read_manifest']['inputs']['parameters']['dataset']
    reference = {'source': 'Embedded',
                 'id': '/providers/Microsoft.PowerApps/apis/shared_sharepointonline',
                 'connectionName': 'template_only',
                 'connectionReferenceLogicalName': 'template_only'}
    template = collector(site, '/Documents/template', reference)['properties']['definition']['actions']
    passes = actions['Two_complete_reads']['actions']
    until = passes['Read_pages']
    expected = template['Two_complete_reads']['actions']
    if 'Initialize_PageFailed' in actions:
        if (until['expression'] != expected['Read_pages']['expression']
                or any(until['actions'].get(k) != expected['Read_pages']['actions'][k]
                       for k in ('Latch_http_failure', 'Latch_page_failure'))):
            raise ValueError('Existing failure control drift; reconcile rather than overwrite')
        return definition
    if until['expression'] != "@greater(variables('Page'),variables('Pages'))":
        raise ValueError('Unexpected ARC pagination; review rather than overwrite')
    for key in ('Initialize_PageFailed', 'Guard_manifest_coverage'):
        actions[key] = copy.deepcopy(template[key])
    actions['Run_folder']['runAfter'] = copy.deepcopy(template['Run_folder']['runAfter'])
    for key in ('Guard_page_entry', 'Latch_set_failure', 'Guard_complete_set'):
        passes[key] = copy.deepcopy(expected[key])
    until['runAfter'] = copy.deepcopy(expected['Read_pages']['runAfter'])
    until['expression'] = expected['Read_pages']['expression']
    for key in ('Latch_http_failure', 'Latch_page_failure'):
        until['actions'][key] = copy.deepcopy(expected['Read_pages']['actions'][key])
    return definition


def build(current, source_folder, manifest, *, fault=False):
    """Reuse collector guards, with archived input and exclusive test output."""
    properties = current['properties']
    definition = fail_fast_definition(properties['definition'])
    actions = definition['actions']
    run = manifest.get('run', '')
    if (properties.get('state') != 'Started'
            or not re.fullmatch(r'[0-9A-Za-z]+', run)
            or not source_folder.endswith('/arc-source-' + run)
            or not source_folder.startswith('/Documents/')
            or any(c in source_folder for c in "'\r\n")
            or manifest.get('format') != 'rims-arc-source-commit-v1'
            or manifest.get('source_id') != 'arc-awards-api'
            or manifest.get('complete_reads') != 2
            or type(manifest.get('source_total')) is not int
            or manifest['source_total'] <= 500
            or type(manifest.get('page_count')) is not int
            or manifest['page_count'] != (manifest['source_total'] + 499) // 500
            or manifest.get('page_size') != 500
            or manifest.get('canonical_opportunity_admission') is not False):
        raise ValueError('Started ARC source and complete nonempty retained generation required')
    expected = {f'pass-{read}-page-{page}.json'
                for read in (1, 2) for page in range(1, manifest['page_count'] + 1)}
    files = manifest.get('files', [])
    if (len(files) != len(expected)
            or {item.get('name') for item in files} != expected
            or any(item.get('verification') != 'exact_base64_stored_content_readback'
                   for item in files)):
        raise ValueError('Exact two-pass source inventory required')
    loop = actions['Two_complete_reads']['actions']['Read_pages']['actions']
    if (loop['HTTP_Page']['type'] != 'Http'
            or loop['HTTP_Page']['inputs']['uri'] != manifest['source_api']
            or actions['Commit_manifest']['inputs']['parameters']['name'] != 'manifest.json'
            or '/arc-source-' not in actions['Run_folder']['inputs']):
        raise ValueError('Expected current ARC collector graph required')

    # The original connector definitions are already qualified. Remove only
    # engine-injected authentication before creating the separate test flow.
    def authoring(value):
        if isinstance(value, dict):
            if value.get('type') == 'OpenApiConnection':
                value['inputs'].pop('authentication', None)
            for child in value.values():
                authoring(child)
        elif isinstance(value, list):
            for child in value:
                authoring(child)
    authoring(definition)
    definition['triggers'] = {'manual': {
        'type': 'Request', 'kind': 'Button',
        'inputs': {'schema': {'type': 'object', 'properties': {}}},
        'runtimeConfiguration': {'concurrency': {'runs': 1}}}}
    actions['Run_folder']['inputs'] = actions['Run_folder']['inputs'].replace(
        '/arc-source-', '/arc-recovery-qualification-')

    read = copy.deepcopy(loop['Read_Page'])
    read['runAfter'] = {}
    read['inputs']['parameters']['path'] = (
        "@concat('" + source_folder + "/',"
        + ("if(and(equals(items('Two_complete_reads'),1),equals(variables('Page'),2)),"
           "'deliberately-absent-page-for-recovery-20261105.json'," if fault else '')
        + "concat('pass-',string(items('Two_complete_reads')),'-page-',string(variables('Page')),'.json')"
        + (')' if fault else '') + ')')
    loop['Read_replay_page'] = read
    loop['HTTP_Page'] = {
        'type': 'Compose',
        'runAfter': {'Read_replay_page': ['Succeeded', 'Failed', 'TimedOut']},
        'inputs': "@if(equals(outputs('Read_replay_page')?['statusCode'],200),"
                  "json(base64ToString(coalesce(body('Read_replay_page')?['$content'],'e30=')))?['response'],"
                  "outputs('Read_replay_page'))"}
    # Compose returns the retained HTTP envelope; body(Http) was the original
    # provider body, whereas outputs(Http) was its status/body envelope.
    def rewrite(value):
        if isinstance(value, str):
            return value.replace("body('HTTP_Page')", "outputs('HTTP_Page')?['body']")
        if isinstance(value, dict):
            return {key: rewrite(child) for key, child in value.items()}
        if isinstance(value, list):
            return [rewrite(child) for child in value]
        return value
    actions['Two_complete_reads'] = rewrite(actions['Two_complete_reads'])

    def read_manifest(previous):
        node = copy.deepcopy(read)
        node['runAfter'] = {previous: ['Succeeded']}
        node['inputs']['parameters']['path'] = source_folder + '/manifest.json'
        return node
    actions['Read_source_manifest_before'] = read_manifest('Guard_exclusive_folder')
    actions['Pinned_source_manifest'] = {
        'type': 'Compose', 'runAfter': {'Read_source_manifest_before': ['Succeeded']},
        'inputs': copy.deepcopy(manifest)}
    actions['Guard_source_manifest_identity'] = copy.deepcopy(actions['Guard_manifest_coverage'])
    actions['Guard_source_manifest_identity']['runAfter'] = {'Pinned_source_manifest': ['Succeeded']}
    actions['Guard_source_manifest_identity']['inputs'] = (
        "@if(equals(json(base64ToString(body('Read_source_manifest_before')?['$content'])),"
        "outputs('Pinned_source_manifest')),true,json('ARC_SOURCE_MANIFEST_DRIFT'))")
    actions['Two_complete_reads']['runAfter'] = {'Guard_source_manifest_identity': ['Succeeded']}
    actions['Read_source_manifest_after'] = read_manifest('Guard_manifest_coverage')
    actions['Guard_source_manifest_preserved'] = copy.deepcopy(actions['Guard_manifest_coverage'])
    actions['Guard_source_manifest_preserved']['runAfter'] = {'Read_source_manifest_after': ['Succeeded']}
    actions['Guard_source_manifest_preserved']['inputs'] = (
        "@if(equals(body('Read_source_manifest_before')?['$content'],"
        "body('Read_source_manifest_after')?['$content']),true,"
        "json('ARC_SOURCE_MANIFEST_CHANGED'))")
    actions['Manifest']['runAfter'] = {'Guard_source_manifest_preserved': ['Succeeded']}
    actions['Manifest']['inputs'].update(
        format='rims-arc-recovery-qualification-v1', schedule='manual_qualification_only',
        source_run=run, fresh_provider_acquisition=False,
        qualification_case='missing_page' if fault else 'complete_archive_replay')
    actions['Commit_manifest']['inputs']['parameters']['name'] = 'qualification-manifest.json'
    actions['Read_manifest']['inputs']['parameters']['path'] = (
        "@concat(outputs('Run_folder'),'/qualification-manifest.json')")
    references = copy.deepcopy(properties['connectionReferences'])
    # This qualifier is standalone, so retain the physical connection identity
    # without claiming membership of the original collector's solution.
    for reference in references.values():
        reference.pop('connectionReferenceLogicalName', None)
    return {'definition': definition,
            'connectionRefs': references,
            'name': 'RIMS | ARC bounded archive recovery qualification 20261105',
            'state': 'Stopped'}
