"""Compose an opt-in, stopped RSS claim-recovery candidate. No native I/O."""
from __future__ import annotations

import copy
from urllib.parse import urlsplit

from scripts.ppg_sourcing_rss_flow import URL
from scripts.ppg_sourcing_rss_persistence import build as build_snapshot


def build_recovery(rss_reference, runtime, destination):
    flow = build_snapshot(rss_reference, runtime, destination)
    return _attach_recovery(flow, destination)


def _attach_recovery(flow, destination):
    """Attach a create-only RSS payload claim; caller must qualify native behavior."""
    if 'libraryRoot' not in destination:
        raise ValueError('explicit SharePoint library binding required')
    out = copy.deepcopy(flow)
    props = out['properties']
    if props['state'] != 'Stopped' or props['flowFailureAlertSubscribed'] is not False:
        raise ValueError('stopped flow with alerts off required')
    a = props['definition']['actions']
    for name in ('Require_safe_resume', 'Read_source', 'Fingerprint_request', 'Require_engine_after',
                 'Snapshot_filename', 'Require_snapshot_readable'):
        if name not in a:
            raise ValueError('expected RSS snapshot graph required')
    if 'RSS_claim_record' in a:
        raise ValueError('recovery already attached')
    site, folder = destination['site'], destination['folder']
    relative = folder[len(urlsplit(site).path):]
    http_template = a['Read_snapshot_before']
    content_template = a['Read_saved_content']
    check_template = a['Require_existing_exact']
    def after(name): return {name: ['Succeeded']} if name else {}
    def compose(value, previous): return {'type': 'Compose', 'runAfter': after(previous), 'inputs': value}
    def http(method, uri, previous, body=None):
        op = copy.deepcopy(http_template)
        op['runAfter'] = after(previous)
        op['inputs']['parameters']['parameters/method'] = method
        op['inputs']['parameters']['parameters/uri'] = uri
        op['inputs']['parameters'].pop('parameters/body', None)
        if body is not None: op['inputs']['parameters']['parameters/body'] = body
        return op
    def read_content(path, previous):
        op = copy.deepcopy(content_template); op['runAfter'] = after(previous)
        op['inputs']['parameters']['path'] = path
        return op
    def check(expression, previous, code):
        op = copy.deepcopy(check_template); op['runAfter'] = after(previous); op['expression'] = '@' + expression
        hold = op['else']['actions'].pop('Hold_SnapshotEdited')
        hold['inputs']['runError']['code'] = code
        op['else']['actions']['Hold_' + code] = hold
        return op
    schema = props['definition']['triggers']['manual']['inputs']['schema']['properties']
    schema['resumeRunId'] = {'type': 'string', 'maxLength': 80, 'title': 'Original interrupted run (optional)',
                             'x-ms-dynamically-added': True, 'x-ms-content-hint': 'TEXT'}
    a['RSS_resume_origin'] = compose("@coalesce(triggerBody()?['resumeRunId'],'')", 'Require_safe_resume')
    a['RSS_origin_characters'] = {'type': 'Query', 'runAfter': after('RSS_resume_origin'), 'inputs': {
        'from': "@range(0,length(outputs('RSS_resume_origin')))",
        'where': "@contains('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-',substring(outputs('RSS_resume_origin'),item(),1))"}}
    a['RSS_require_safe_origin'] = check("and(lessOrEquals(length(outputs('RSS_resume_origin')),80),equals(length(body('RSS_origin_characters')),length(outputs('RSS_resume_origin'))),equals(empty(outputs('RSS_resume_origin')),empty(outputs('Resume_key'))))", 'RSS_origin_characters', 'UnsafeRSSOrigin')
    a['RSS_origin'] = compose("@if(empty(outputs('RSS_resume_origin')),workflow()?['run']?['name'],outputs('RSS_resume_origin'))", 'RSS_require_safe_origin')
    # The resume record path is derived only from the validated hexadecimal key.
    resume_path = "@concat('" + relative + "/rss-claim-',outputs('Resume_key'),'.json')"
    resume_uri = "@concat('_api/web/GetFileByServerRelativePath(decodedurl=''" + folder + "/rss-claim-',outputs('Resume_key'),'.json'')?$select=UniqueId,ETag,Length,UIVersionLabel,ServerRelativeUrl')"
    branch = {'RSS_read_resume_pin': http('GET', resume_uri, None)}
    branch['RSS_require_resume_pin'] = check("equals(outputs('RSS_read_resume_pin')?['statusCode'],200)", None, 'RSSClaimUnavailable')
    branch['RSS_require_resume_pin']['runAfter'] = {'RSS_read_resume_pin': ['Succeeded', 'Failed', 'TimedOut']}
    branch['RSS_read_resume_content'] = read_content(resume_path, 'RSS_require_resume_pin')
    branch['RSS_read_resume_after'] = http('GET', resume_uri, 'RSS_read_resume_content')
    pins = ('UniqueId','ETag','Length','UIVersionLabel','ServerRelativeUrl')
    guard = ["equals(body('RSS_read_resume_pin')?['"+k+"'],body('RSS_read_resume_after')?['"+k+"'])" for k in pins]
    guard += ["not(empty(body('RSS_read_resume_pin')?['UniqueId']))", "not(empty(body('RSS_read_resume_pin')?['ETag']))", "equals(body('RSS_read_resume_pin')?['UIVersionLabel'],'1.0')"]
    branch['RSS_require_resume_stable'] = check('and('+','.join(guard)+')', 'RSS_read_resume_after', 'RSSClaimChanged')
    branch['RSS_resume_record'] = compose("@json(base64ToString(body('RSS_read_resume_content')?['$content']))", 'RSS_require_resume_stable')
    branch['RSS_require_resume_binding'] = check("and(equals(outputs('RSS_resume_record')?['kind'],'ppg-rss-recovery-record-v1'),equals(outputs('RSS_resume_record')?['sourceURL'],'"+URL+"'),equals(outputs('RSS_resume_record')?['snapshotKey'],outputs('Resume_key')),equals(outputs('RSS_resume_record')?['originRunId'],outputs('RSS_origin')))", 'RSS_resume_record', 'RSSClaimBindingMismatch')
    a['Read_source']['else']['actions'] = branch
    a['Read_source']['runAfter'] = after('RSS_origin')
    a['Fingerprint_request']['inputs']['content'] = "@if(empty(outputs('Resume_key')),string(body('Read_selected_feed')),outputs('RSS_resume_record')?['contentJSON'])"
    a['RSS_claim_record'] = compose({'kind':'ppg-rss-recovery-record-v1','sourceURL':URL,
        'snapshotKey':"@outputs('Fingerprint')?['snapshotKey']",'payloadBytes':"@outputs('Fingerprint')?['payloadBytes']",
        'originRunId':"@outputs('RSS_origin')",'contentJSON':"@outputs('Fingerprint')?['contentJSON']"}, 'Require_engine_after')
    claim_name = "@concat('rss-claim-',outputs('Fingerprint')?['snapshotKey'],'.json')"
    a['RSS_claim_name'] = compose(claim_name, 'RSS_claim_record')
    uri = "@concat('_api/web/GetFileByServerRelativePath(decodedurl=''" + folder + "/',outputs('RSS_claim_name'),''')?$select=UniqueId,ETag,Length,UIVersionLabel,ServerRelativeUrl')"
    path = "@concat('"+relative+"/',outputs('RSS_claim_name'))"
    a['RSS_claim_before'] = http('GET', uri, 'RSS_claim_name')
    a['RSS_claim_readable'] = check("or(equals(outputs('RSS_claim_before')?['statusCode'],200),and(equals(outputs('RSS_claim_before')?['statusCode'],404),empty(outputs('Resume_key'))))", None, 'RSSClaimUnreadable')
    a['RSS_claim_readable']['runAfter'] = {'RSS_claim_before':['Succeeded','Failed','TimedOut']}
    create = "@concat('_api/web/GetFolderByServerRelativePath(decodedurl=''"+folder+"'')/Files/AddUsingPath(decodedurl=''',outputs('RSS_claim_name'),''',overwrite=false)')"
    a['RSS_create_claim_if_missing'] = {'type':'If','runAfter':after('RSS_claim_readable'),
        'expression':"@equals(outputs('RSS_claim_before')?['statusCode'],404)",
        'actions':{'RSS_create_claim':http('POST',create,None,"@string(outputs('RSS_claim_record'))")},'else':{'actions':{}}}
    a['RSS_claim_pin'] = http('GET',uri,None)
    a['RSS_claim_pin']['runAfter'] = {'RSS_create_claim_if_missing':['Succeeded','Failed','TimedOut']}
    a['RSS_claim_content'] = read_content(path,'RSS_claim_pin')
    a['RSS_claim_after'] = http('GET',uri,'RSS_claim_content')
    encoded = "base64(string(outputs('RSS_claim_record')))"
    length = "sub(div(mul(length("+encoded+"),3),4),if(endsWith("+encoded+",'=='),2,if(endsWith("+encoded+",'='),1,0)))"
    guards = ["equals(body('RSS_claim_content')?['$content'],"+encoded+")", "equals(int(body('RSS_claim_pin')?['Length']),"+length+")", "not(empty(body('RSS_claim_pin')?['UniqueId']))", "not(empty(body('RSS_claim_pin')?['ETag']))", "equals(body('RSS_claim_pin')?['UIVersionLabel'],'1.0')"]
    guards += ["equals(body('RSS_claim_pin')?['"+k+"'],body('RSS_claim_after')?['"+k+"'])" for k in pins]
    guards += ["or(equals(outputs('RSS_claim_before')?['statusCode'],404),equals(body('RSS_claim_before')?['"+k+"'],body('RSS_claim_after')?['"+k+"']))" for k in pins]
    guards += ["or(empty(outputs('RSS_resume_origin')),equals(body('RSS_read_resume_pin')?['"+k+"'],body('RSS_claim_after')?['"+k+"']))" for k in pins]
    guards.append("equals(body('RSS_claim_after')?['ServerRelativeUrl'],concat('"+folder+"/',outputs('RSS_claim_name')))")
    a['RSS_require_claim'] = check('and('+','.join(guards)+')','RSS_claim_after','RSSClaimConflictOrEdited')
    a['Snapshot_filename']['runAfter'] = after('RSS_require_claim')
    a['Require_snapshot_readable']['expression'] = "@or(equals(outputs('Read_snapshot_before')?['statusCode'],200),and(equals(outputs('Read_snapshot_before')?['statusCode'],404),or(empty(outputs('Resume_key')),not(empty(outputs('RSS_resume_origin'))))))"
    a['Report_snapshot']['inputs']['resumedExistingSnapshot'] = "@and(not(empty(outputs('RSS_resume_origin'))),equals(outputs('Read_snapshot_before')?['statusCode'],200))"
    a['Report_snapshot']['inputs']['resumedFromClaim'] = "@not(empty(outputs('RSS_resume_origin')))"
    return out


def bind_rss_workbook(flow, workbook, expected_existing, expected_site):
    """Rebind only the RSS projection workbook to a qualified SharePoint file."""
    from scripts.ppg_sharepoint_retained_stage import _pin
    from urllib.parse import urlsplit

    site = urlsplit(expected_site)
    if (site.scheme != 'https' or not site.hostname or not site.hostname.endswith('.sharepoint.com')
            or site.username or site.password or site.query or site.fragment or site.port not in (None, 443)):
        raise ValueError('Qualified SharePoint workbook site required')
    if (not isinstance(workbook, dict) or workbook.get('source') != expected_site
            or workbook.get('nativeEmptyWorkbookPackageQualified') is not True
            or workbook.get('quietEffectsReadAfterCreate') is not True
            or workbook.get('inheritedAccess') is not True
            or not workbook.get('driveId') or not workbook.get('fileId')):
        raise ValueError('Qualified isolated SharePoint workbook required')
    _pin({'pin': workbook['pin'], 'nativeURL': workbook.get('fileURL') or workbook.get('nativeURL', ''),
          'bytes': workbook['bytes'], 'destination': workbook['pin']['ServerRelativeUrl']}, expected_site)
    if not isinstance(expected_existing, dict) or set(expected_existing) != {'source', 'drive', 'file'}:
        raise ValueError('Exact existing workbook tuple required')
    out = copy.deepcopy(flow)
    actions = out['properties']['definition']['actions']
    if actions['Read_snapshot_before']['inputs']['parameters']['dataset'] != expected_site:
        raise ValueError('RSS destination and workbook site must match')
    operation = actions['Fingerprint_feed']
    host = operation['inputs']['host']
    if (host.get('apiId') != '/providers/Microsoft.PowerApps/apis/shared_excelonlinebusiness'
            or host.get('operationId') != 'RunScriptProdV2'):
        raise ValueError('Exact RSS fingerprint action required')
    params = operation['inputs']['parameters']
    if {k: params.get(k) for k in expected_existing} != expected_existing:
        raise ValueError('Exact RSS existing workbook tuple required')
    def count(value):
        if isinstance(value, dict):
            host = value.get('host')
            here = int(isinstance(host, dict) and host.get('apiId') == '/providers/Microsoft.PowerApps/apis/shared_excelonlinebusiness' and host.get('operationId') == 'RunScriptProdV2')
            return here + sum(count(v) for v in value.values())
        return sum(count(v) for v in value) if isinstance(value, list) else 0
    if count(out['properties']['definition']['actions']) != 1:
        raise ValueError('Exactly one RSS projection workbook action required')
    params.update(source=expected_site, drive=workbook['driveId'], file=workbook['fileId'])
    return out, {'workbookCallsRebound': 1, 'scriptLocationsPreserved': True,
                 'runtimeQualified': False}
