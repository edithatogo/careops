"""Fixed Standard RSS, supplied-data fingerprint and immutable snapshot graph."""
from __future__ import annotations

import copy
import re
from urllib.parse import urlsplit

from scripts.ppg_sourcing_rss_flow import build as reader, URL
from scripts.ppg_integrated_acquisition import _runtime, _native_projection
from scripts.check_email_safety import email_actions
from scripts.ppg_url_acquisition_qualification import _literal

SP = '/providers/Microsoft.PowerApps/apis/shared_sharepointonline'
OD = '/providers/Microsoft.PowerApps/apis/shared_onedriveforbusiness'


def build(rss_reference, runtime, destination):
    runtime = _runtime(runtime)
    base_keys = {'site', 'folder', 'connectionReference', 'oneDriveReference',
                 'scriptPath', 'scriptMetadata'}
    if not isinstance(destination, dict) or set(destination) not in (
            base_keys, base_keys | {'libraryRoot', 'scriptFolder'}):
        raise ValueError('exact owned snapshot destination and script pins required')
    b = copy.deepcopy(destination)
    _literal(b['site']); _literal(b['folder'], 500); _literal(b['scriptPath'], 500)
    u = urlsplit(b['site'])
    if (u.scheme != 'https' or not u.hostname or not u.hostname.endswith('.sharepoint.com')
            or u.username or u.password or u.query or u.fragment or u.port not in (None, 443)
            or not u.path.startswith('/') or u.path.endswith('/') or '%' in u.path
            or any(part in ('', '.', '..') for part in u.path[1:].split('/'))):
        raise ValueError('exact SharePoint site required')
    def safe_path(value):
        return (isinstance(value, str) and value.startswith('/') and not value.endswith('/')
                and not any(c in value for c in "'\\%\r\n") and '//' not in value
                and not any(part in ('', '.', '..') for part in value[1:].split('/')))
    if not safe_path(b['folder']) or not safe_path(b['scriptPath']):
        raise ValueError('literal non-escaping destination and script paths required')
    if 'libraryRoot' in b:
        library, script_folder = b['libraryRoot'], b['scriptFolder']
        _literal(library, 500); _literal(script_folder, 500)
        if (not safe_path(library) or not library.startswith(u.path + '/')
                or not b['folder'].startswith(library + '/')
                or not safe_path(script_folder) or not b['scriptPath'].startswith(script_folder + '/')):
            raise ValueError('explicit SharePoint library and script folder bindings required')
    else:
        if not b['folder'].startswith(u.path + '/Documents/'):
            raise ValueError('literal owned personal-library paths required')
        root = b['folder'][len(u.path + '/Documents'):]
        if not b['scriptPath'].startswith(root + '/'):
            raise ValueError('script must remain in the owned snapshot folder')
    if not b['scriptPath'].endswith('.osts'):
        raise ValueError('exact Office Script path required')
    for name, api in [('connectionReference', SP), ('oneDriveReference', OD)]:
        ref = b[name]
        if (not isinstance(ref, dict) or set(ref) != {'id', 'connectionName', 'source'}
                or ref['id'] != api or ref['source'] != 'Embedded'
                or not isinstance(ref['connectionName'], str)
                or not re.fullmatch('[A-Za-z0-9_-]{1,160}', ref['connectionName'])):
            raise ValueError('exact existing Standard connection required')
    pin = b['scriptMetadata']
    if (not isinstance(pin, dict) or set(pin) != {'Id', 'ETag', 'Size', 'IsFolder'}
            or type(pin['Size']) is not int or not 0 < pin['Size'] <= 100000
            or pin['IsFolder'] is not False
            or any(not isinstance(pin[k], str) or not pin[k] or "'" in pin[k] for k in ('Id', 'ETag'))):
        raise ValueError('exact bounded native script metadata required')
    _literal(pin['Id']); _literal(pin['ETag'])
    f = reader(rss_reference); p = f['properties']; p['displayName'] = 'PPG | Manual NSQHS RSS snapshots'
    p['connectionReferences'].update(shared_sharepointonline=b['connectionReference'],
        shared_onedriveforbusiness=b['oneDriveReference'], shared_excelonlinebusiness=runtime['connectionReference'])
    trigger = p['definition']['triggers']['manual']
    trigger['inputs']['schema']['properties']['resumeSnapshotKey'] = {'type': 'string', 'maxLength': 64,
        'title': 'Resume existing snapshot key (optional)', 'x-ms-dynamically-added': True, 'x-ms-content-hint': 'TEXT'}
    trigger['runtimeConfiguration'] = {'concurrency': {'runs': 1}}
    def after(name): return {name: ['Succeeded']} if name else {}
    def compose(value, previous): return {'type': 'Compose', 'runAfter': after(previous), 'inputs': value}
    def op(slot, api, operation, parameters, previous=None):
        return {'type': 'OpenApiConnection', 'runAfter': after(previous), 'inputs': {
            'host': {'apiId': api, 'connectionName': slot, 'operationId': operation},
            'parameters': parameters, 'retryPolicy': {'type': 'none'}}}
    def http(method, uri, previous, body=None):
        params = {'dataset': b['site'], 'parameters/method': method, 'parameters/uri': uri,
                  'parameters/headers': {'Accept': 'application/json;odata=nometadata'}}
        if body is not None: params['parameters/body'] = body
        return op('shared_sharepointonline', SP, 'HttpRequest', params, previous)
    def content(path, previous):
        return op('shared_sharepointonline', SP, 'GetFileContentByPath',
                  {'dataset': b['site'], 'path': path, 'inferContentType': False}, previous)
    def check(expression, previous, code):
        return {'type': 'If', 'runAfter': after(previous), 'expression': '@' + expression,
            'actions': {}, 'else': {'actions': {'Hold_' + code: {'type': 'Terminate', 'runAfter': {},
            'inputs': {'runStatus': 'Failed', 'runError': {'code': code,
                'message': 'Preserve the snapshot and run. Reconcile before any fresh invocation.'}}}}}}
    def engine(name, previous):
        operation = op('shared_onedriveforbusiness', OD, 'GetFileMetadataByPath', {'path': b['scriptPath']}, previous)
        tests = ["equals(body('" + name + "')?['" + k + "']," +
                 ("'" + v + "'" if isinstance(v, str) else str(v).lower()) + ')' for k,v in pin.items()]
        return operation, 'and(' + ','.join(tests) + ')'
    a = {'Require_selected_feed': p['definition']['actions']['Require_selected_feed']}
    a['Resume_key'] = compose("@coalesce(triggerBody()?['resumeSnapshotKey'],'')", 'Require_selected_feed')
    a['Resume_characters'] = {'type': 'Query', 'runAfter': after('Resume_key'), 'inputs': {
        'from': "@range(0,length(outputs('Resume_key')))",
        'where': "@contains('0123456789abcdef',substring(outputs('Resume_key'),item(),1))"}}
    a['Require_safe_resume'] = check("or(empty(outputs('Resume_key')),and(equals(length(outputs('Resume_key')),64),equals(length(body('Resume_characters')),64)))", 'Resume_characters', 'UnsafeResumeKey')
    relative = b['folder'][len(u.path):]
    resume_path = "@concat('" + relative + "/rss-content-',outputs('Resume_key'),'.json')"
    resume_uri = "@concat('_api/web/GetFileByServerRelativePath(decodedurl=''" + b['folder'] + "/rss-content-',outputs('Resume_key'),'.json'')?$select=UniqueId,ETag,Length,UIVersionLabel')"
    retained = {'Read_retained_pin': http('GET', resume_uri, None)}
    retained['Require_retained_snapshot'] = check("equals(outputs('Read_retained_pin')?['statusCode'],200)", None, 'RetainedSnapshotUnavailable')
    retained['Require_retained_snapshot']['runAfter'] = {'Read_retained_pin': ['Succeeded', 'Failed', 'TimedOut']}
    retained['Read_retained_content'] = content(resume_path, 'Require_retained_snapshot')
    a['Read_source'] = {'type': 'If', 'runAfter': after('Require_safe_resume'),
        'expression': "@empty(outputs('Resume_key'))", 'actions': {
            'Read_selected_feed': p['definition']['actions']['Read_selected_feed']}, 'else': {'actions': retained}}
    a['Read_source']['actions']['Read_selected_feed']['runAfter'] = {}
    a['Read_engine_before'], expr = engine('Read_engine_before', 'Read_source')
    a['Require_engine_before'] = check(expr, 'Read_engine_before', 'EngineChangedBefore')
    a['Fingerprint_request'] = compose({'kind': 'ppg-rss-fingerprint-v1',
        'mode': "@if(empty(outputs('Resume_key')),'feed','snapshot')",
        'content': "@if(empty(outputs('Resume_key')),string(body('Read_selected_feed')),base64ToString(body('Read_retained_content')?['$content']))"}, 'Require_engine_before')
    params = {k: runtime[k] for k in ('source','drive','file','scriptSource','scriptDrive','scriptId')}
    params['ScriptParameters/requestJson'] = "@string(outputs('Fingerprint_request'))"
    a['Fingerprint_feed'] = op('shared_excelonlinebusiness', runtime['connectionReference']['id'], 'RunScriptProdV2', params, 'Fingerprint_request')
    a['Fingerprint'] = compose("@json(body('Fingerprint_feed')?['result'])", 'Fingerprint_feed')
    a['Fingerprint_characters'] = {'type': 'Query', 'runAfter': after('Fingerprint'), 'inputs': {
        'from': "@range(0,length(outputs('Fingerprint')?['snapshotKey']))",
        'where': "@contains('0123456789abcdef',substring(outputs('Fingerprint')?['snapshotKey'],item(),1))"}}
    a['Require_fingerprint'] = check("and(equals(outputs('Fingerprint')?['kind'],'ppg-rss-fingerprint-result-v1'),equals(outputs('Fingerprint')?['sourceURL'],'" + URL + "'),equals(length(body('Fingerprint_characters')),64),equals(length(outputs('Fingerprint')?['snapshotKey']),64),lessOrEquals(outputs('Fingerprint')?['payloadBytes'],1048576),equals(outputs('Fingerprint')?['publicationIdentityAssigned'],false),equals(outputs('Fingerprint')?['checkpointAdvanced'],false),equals(outputs('Fingerprint')?['clinicalApplicabilityAccepted'],false),or(empty(outputs('Resume_key')),equals(outputs('Resume_key'),outputs('Fingerprint')?['snapshotKey'])))", 'Fingerprint_characters', 'FingerprintOrResumeMismatch')
    a['Read_engine_after'], expr = engine('Read_engine_after', 'Require_fingerprint')
    a['Require_engine_after'] = check(expr, 'Read_engine_after', 'EngineChangedAfter')
    a['Snapshot_filename'] = compose("@concat('rss-content-',outputs('Fingerprint')?['snapshotKey'],'.json')", 'Require_engine_after')
    path = "@concat('" + relative + "/',outputs('Snapshot_filename'))"
    uri = "@concat('_api/web/GetFileByServerRelativePath(decodedurl=''" + b['folder'] + "/',outputs('Snapshot_filename'),''')?$select=UniqueId,ETag,Length,UIVersionLabel,ServerRelativeUrl')"
    a['Read_snapshot_before'] = http('GET', uri, 'Snapshot_filename')
    a['Require_snapshot_readable'] = check("or(equals(outputs('Read_snapshot_before')?['statusCode'],200),and(empty(outputs('Resume_key')),equals(outputs('Read_snapshot_before')?['statusCode'],404)))", None, 'SnapshotReadHeld')
    a['Require_snapshot_readable']['runAfter'] = {'Read_snapshot_before': ['Succeeded','Failed','TimedOut']}
    a['Read_existing_snapshot'] = {'type': 'If', 'runAfter': after('Require_snapshot_readable'),
        'expression': "@equals(outputs('Read_snapshot_before')?['statusCode'],200)",
        'actions': {'Read_existing_content': content(path, None)}, 'else': {'actions': {}}}
    exact = "and(equals(body('Read_existing_content')?['$content'],base64(outputs('Fingerprint')?['contentJSON'])),equals(body('Read_snapshot_before')?['UIVersionLabel'],'1.0'))"
    a['Require_existing_exact'] = check("or(equals(outputs('Read_snapshot_before')?['statusCode'],404)," + exact + ')', 'Read_existing_snapshot', 'SnapshotEdited')
    create_uri = "@concat('_api/web/GetFolderByServerRelativePath(decodedurl=''" + b['folder'] + "'')/Files/AddUsingPath(decodedurl=''',outputs('Snapshot_filename'),''',overwrite=false)')"
    a['Create_snapshot_if_missing'] = {'type': 'If', 'runAfter': after('Require_existing_exact'),
        'expression': "@equals(outputs('Read_snapshot_before')?['statusCode'],404)",
        'actions': {'Create_snapshot': http('POST', create_uri, None, "@outputs('Fingerprint')?['contentJSON']")}, 'else': {'actions': {}}}
    a['Read_saved_pin'] = http('GET', uri, 'Create_snapshot_if_missing')
    a['Read_saved_content'] = content(path, 'Read_saved_pin')
    a['Read_saved_after'] = http('GET', uri, 'Read_saved_content')
    stable = ["equals(string(body('Read_saved_pin')?['" + k + "']),string(body('Read_saved_after')?['" + k + "']))" for k in ('UniqueId','ETag','Length','UIVersionLabel','ServerRelativeUrl')]
    existing_stable = ["equals(string(body('Read_snapshot_before')?['" + k + "']),string(body('Read_saved_after')?['" + k + "']))" for k in ('UniqueId','ETag','Length','UIVersionLabel','ServerRelativeUrl')]
    stable.append("or(equals(outputs('Read_snapshot_before')?['statusCode'],404),and(" + ','.join(existing_stable) + '))')
    stable += ["equals(body('Read_saved_content')?['$content'],base64(outputs('Fingerprint')?['contentJSON']))",
               "equals(body('Read_saved_after')?['UIVersionLabel'],'1.0')", "equals(int(body('Read_saved_after')?['Length']),outputs('Fingerprint')?['payloadBytes'])"]
    a['Require_saved_exact'] = check('and(' + ','.join(stable) + ')', 'Read_saved_after', 'SavedSnapshotChanged')
    a['Read_engine_final'], expr = engine('Read_engine_final', 'Require_saved_exact')
    a['Require_engine_final'] = check(expr, 'Read_engine_final', 'EngineChangedFinal')
    a['Report_snapshot'] = compose({'kind': 'ppg-native-rss-snapshot-receipt-v1', 'sourceURL': URL,
        'snapshotKey': "@outputs('Fingerprint')?['snapshotKey']", 'snapshotPin': "@body('Read_saved_after')",
        'itemCount': "@outputs('Fingerprint')?['itemCount']", 'payloadBytes': "@outputs('Fingerprint')?['payloadBytes']",
        'creates': "@if(equals(outputs('Read_snapshot_before')?['statusCode'],404),1,0)",
        'resumedExistingSnapshot': "@not(empty(outputs('Resume_key')))", 'freshSourceRead': "@empty(outputs('Resume_key'))",
        'workflowId': "@workflow()?['name']", 'runId': "@workflow()?['run']?['name']",
        'scriptPackageSHA256': runtime['scriptPackageSHA256'], 'runtimeSourceSHA256': runtime['runtimeSourceSHA256'],
        'catalogueWrites': 0, 'checkpointAdvanced': False, 'sourceHistoryComplete': False,
        'publicationIdentityAssigned': False, 'clinicalApplicabilityAccepted': False,
        'scheduledOperationEnabled': False}, 'Require_engine_final')
    p['definition']['actions'] = a
    if email_actions(f): raise ValueError('unexpected delivery path')
    return f


def validate(flow, rss_reference, runtime, destination):
    try:
        return [] if (_native_projection(flow) == _native_projection(build(rss_reference,runtime,destination))
            and flow['properties'].get('state') == 'Stopped'
            and flow['properties'].get('flowFailureAlertSubscribed') is False) else ['exact-stopped-RSS-persistence-required']
    except (ValueError, KeyError, TypeError, AttributeError):
        return ['exact-stopped-RSS-persistence-required']
