"""Compose a fixed, bounded discovery cohort from qualified transport/hash graphs.

No authentication, deployment, source promotion or automatic trigger lives here.
"""
from __future__ import annotations

import copy
import base64
import hashlib
import re
from xml.etree import ElementTree as ET

from scripts.ppg_integrated_acquisition import build as build_integrated, _native_projection
from scripts.check_email_safety import email_actions
from scripts.ppg_url_acquisition_qualification import _profile
from scripts.ppg_source_discovery import parse_rss, parse_sitemap


def _rename(value, names):
    if isinstance(value, dict):
        return {names.get(k, k): _rename(v, names) for k, v in value.items()}
    if isinstance(value, list):
        return [_rename(v, names) for v in value]
    if isinstance(value, str):
        for old, new in names.items():
            value = value.replace("'" + old + "'", "'" + new + "'")
    return value


def _names(actions):
    result = []
    for name, action in actions.items():
        result.append(name)
        for key in ('actions',):
            result.extend(_names(action.get(key, {})))
        result.extend(_names(action.get('else', {}).get('actions', {})))
        for case in action.get('cases', {}).values():
            result.extend(_names(case.get('actions', {})))
    return result


def build(sources, runtime):
    """One explicitly selected serial fixed cohort; immutable staging on replay.

    The individual profile binds a fixed URL, expected length/hash and owned
    capture path. It is a snapshot, not a current-source monitor. Changed bytes
    require a new explicit cohort, preserving this one.
    """
    if not isinstance(sources, list) or not 1 <= len(sources) <= 16:
        raise ValueError('one to sixteen explicit fixed sources required')
    seen, stages, cases = set(), set(), {}
    base = None
    for number, source in enumerate(sources):
        if (not isinstance(source, dict) or set(source) not in ({'kind', 'profile'}, {'kind','profile','digestPolicy'})
                or source['kind'] not in ('rss', 'sitemap-index', 'sitemap-urlset', 'html')):
            raise ValueError('exact source kind/profile contract required')
        policy = source.get('digestPolicy', 'exact-baseline')
        if policy not in ('exact-baseline', 'observe-changes') or (policy == 'observe-changes' and source['kind'] == 'html'):
            raise ValueError('changed-digest observations require a verified XML shape')
        graph = build_integrated(source['profile'], runtime)
        profile = source['profile']
        key = profile['sourceKey']
        stage = (profile['stagingRoot'], profile['qualificationId'])
        if key in seen or stage in stages:
            raise ValueError('duplicate source key or capture path')
        seen.add(key); stages.add(stage)
        if base is None:
            base = copy.deepcopy(graph)
            references = graph['properties']['connectionReferences']
        elif graph['properties']['connectionReferences'] != references:
            raise ValueError('one unchanged connection/runtime cohort required')
        branch = graph['properties']['definition']['actions']['Select_fixed_source']['actions']
        if policy == 'observe-changes':
            stable = branch['Require_ready']['actions']['Require_expected_metadata']['actions']['Require_stable_metadata']['actions']
            gate = stable['Require_integrated_integrity']
            exact = "equals(outputs('Hash_result')?['actualSHA256'],outputs('Hash_profile')?['expectedSHA256'])"
            matched = "equals(outputs('Hash_result')?['integrityMatches'],true)"
            if gate['expression'].count(exact) != 1 or gate['expression'].count(matched) != 1:
                raise ValueError('upstream hash contract changed; review before reuse')
            stable['Observe_digest_characters'] = {'type': 'Query', 'runAfter': {'Hash_result': ['Succeeded']}, 'inputs': {
                'from': "@range(0,length(outputs('Hash_result')?['actualSHA256']))",
                'where': "@contains('0123456789abcdef',substring(outputs('Hash_result')?['actualSHA256'],item(),1))"}}
            stable['Metadata_after_hash']['runAfter'] = {'Observe_digest_characters': ['Succeeded']}
            gate['expression'] = gate['expression'].replace(exact,
                "and(equals(length(outputs('Hash_result')?['actualSHA256']),64),equals(length(body('Observe_digest_characters')),64))").replace(
                matched, "equals(outputs('Hash_result')?['integrityMatches']," + exact + ')')
        # Result stays a sibling after the entire guarded transport/hash branch.
        kind = source['kind']
        if kind != 'html':
            text = "base64ToString(body('Read_content')?['$content'])"
            branch['Require_safe_XML'] = {
                'type': 'If', 'runAfter': {'Require_ready': ['Succeeded']},
                'expression': "@and(not(contains(toUpper(" + text + "),'<!DOCTYPE')),not(contains(toUpper(" + text + "),'<!ENTITY')))",
                'actions': {}, 'else': {'actions': {'Hold_unsafe_XML': {
                    'type': 'Terminate', 'runAfter': {}, 'inputs': {'runStatus': 'Failed',
                    'runError': {'code': 'UnsafeXML', 'message': 'Preserve capture; XML declarations held.'}}}}}}
            branch['Discovery_XML'] = {'type': 'Compose', 'runAfter': {'Require_safe_XML': ['Succeeded']},
                                       'inputs': '@xml(' + text + ')'}
            if kind == 'rss':
                root = '/*[local-name()="rss" and @version="2.0"]/*[local-name()="channel"]'
                entry = root + '/*[local-name()="item"]'
                names = ('link', 'guid', 'pubDate', 'title')
            else:
                top, child = ('sitemapindex', 'sitemap') if kind == 'sitemap-index' else ('urlset', 'url')
                root = '/*[local-name()="' + top + '" and namespace-uri()="http://www.sitemaps.org/schemas/sitemap/0.9"]'
                entry = root + '/*[local-name()="' + child + '"]'
                names = ('loc', 'lastmod')
            result = {'kind': 'ppg-native-discovery-snapshot-v1', 'sourceKind': kind,
                      'sourceKey': key, 'sourceURL': profile['sourceURL'],
                      'rootCount': "@xpath(outputs('Discovery_XML'),'count(" + root + ")')",
                      'entryCount': "@xpath(outputs('Discovery_XML'),'count(" + entry + ")')",
                      'observations': {n: "@xpath(outputs('Discovery_XML'),'" + entry + '/*[local-name()="' + n + '"]/text()' + "')" for n in names},
                      'acquisition': "@outputs('Report_integrated_candidate')",
                      'catalogueWrites': 0, 'checkpointAdvanced': False,
                      'fullAcquisitionQualified': False, 'clinicalApplicabilityAccepted': False}
            if policy == 'observe-changes':
                result['digestPolicy'] = policy
                result['referenceComparison'] = "@if(outputs('Hash_result')?['integrityMatches'],'matches-reference','differs-from-reference')"
                result['editionChangeInferred'] = False
            branch['Require_XML_shape'] = {
                'type': 'If', 'runAfter': {'Discovery_XML': ['Succeeded']},
                'expression': "@equals(xpath(outputs('Discovery_XML'),'count(" + root + ")'),1)",
                'actions': {}, 'else': {'actions': {'Hold_XML_shape': {
                    'type': 'Terminate', 'runAfter': {}, 'inputs': {'runStatus': 'Failed',
                    'runError': {'code': 'UnexpectedXMLRoot', 'message': 'Preserve capture; source shape held.'}}}}}}
            branch['Discovery_result'] = {'type': 'Compose', 'runAfter': {'Require_XML_shape': ['Succeeded']}, 'inputs': result}
        previous = 'Discovery_result' if kind != 'html' else 'Require_ready'
        branch['Retain_discovery_result'] = {
            'type': 'AppendToArrayVariable', 'runAfter': {previous: ['Succeeded']},
            'inputs': {'name': 'discovery_results', 'value': {
                'sourceKey': key, 'kind': kind,
                'result': "@outputs('Discovery_result')" if kind != 'html' else "@outputs('Report_integrated_candidate')"}}}
        mapping = {name: f'S{number:02d}_' + name for name in _names(branch)}
        cases[f'Source_{number:02d}'] = {'case': key, 'actions': _rename(branch, mapping)}
    properties = base['properties']
    properties['displayName'] = 'PPG | Fixed discovery snapshot ' + sources[0]['profile']['qualificationId'][:8]
    actions = properties['definition']['actions']
    del actions['Select_fixed_source']
    last = next(reversed(actions))
    actions['Init_discovery_results'] = {'type': 'InitializeVariable', 'runAfter': {last: ['Succeeded']},
        'inputs': {'variables': [{'name': 'discovery_results', 'type': 'array', 'value': []}]}}
    actions['Require_selected_cohort'] = {
        'type': 'If', 'runAfter': {'Init_discovery_results': ['Succeeded']},
        'expression': "@equals(triggerBody()?['sourceKey'],'discovery-cohort')", 'actions': {},
        'else': {'actions': {'Hold_unknown_source': {'type': 'Terminate', 'runAfter': {},
            'inputs': {'runStatus': 'Failed', 'runError': {'code': 'SourceNotSelected', 'message': 'Select the fixed snapshot cohort.'}}}}}}
    previous = 'Require_selected_cohort'
    # Terminate is forbidden inside a native ForEach. Fixed serial scopes retain
    # the qualified hold actions and avoid a loop or cross-source race.
    for number, case in enumerate(cases.values()):
        if number:
            for name, value in [('acquisition_attempts', 0), ('acquisition_ready', False),
                                ('acquisition_error', False), ('acquisition_upload_attempted', False)]:
                label = f'Reset_{number:02d}_' + name
                actions[label] = {'type': 'SetVariable', 'runAfter': {previous: ['Succeeded']},
                    'inputs': {'name': name, 'value': value}}
                previous = label
        label = f'Cohort_source_{number:02d}'
        actions[label] = {'type': 'Scope', 'runAfter': {previous: ['Succeeded']}, 'actions': case['actions']}
        previous = label
    actions['Discovery_snapshot'] = {'type': 'Compose', 'runAfter': {previous: ['Succeeded']},
        'inputs': {'kind': 'ppg-native-discovery-cohort-v1', 'results': "@variables('discovery_results')",
                   'catalogueWrites': 0, 'checkpointAdvanced': False, 'fullTrackAccepted': False,
                   'scheduledOperationEnabled': False}}
    schema = properties['definition']['triggers']['manual']['inputs']['schema']
    schema['properties']['sourceKey']['enum'] = ['discovery-cohort']
    if len(_names(actions)) > 500:
        raise ValueError('snapshot exceeds native 500-action bound; select a smaller explicit cohort')
    return base


def validate(flow, sources, runtime):
    try:
        expected = build(sources, runtime)
    except (ValueError, TypeError, KeyError) as exc:
        return [str(exc)]
    try:
        if (_native_projection(flow) != _native_projection(expected)
                or flow['properties'].get('state') != 'Stopped'
                or flow['properties'].get('flowFailureAlertSubscribed') is not False):
            return ['exact-stopped-snapshot-graph-required']
    except (KeyError, TypeError, AttributeError):
        return ['exact-stopped-snapshot-graph-required']
    if email_actions(flow):
        return ['no-delivery-path-required']
    labels = _names(flow['properties']['definition']['actions'])
    if len(labels) != len(set(labels)) or any(not re.fullmatch('[A-Za-z0-9_]+', n) for n in labels):
        return ['unique-safe-action-labels-required']
    return []


def verify_observation(source, runtime, report, independent_bytes):
    """Verify supplied XML/hash/projection agreement; authentication is external.

    A different reference digest is an observed byte change, not a broken hash
    or a publication/edition decision. Existing strict acquisition gates stay
    unchanged and cannot consume this as an accepted original.
    """
    p = _profile(source['profile']); kind = source['kind']
    if kind not in ('rss', 'sitemap-index', 'sitemap-urlset') or not isinstance(independent_bytes, bytes):
        raise ValueError('XML source and independently read bytes required')
    if len(independent_bytes) != p['expectedBytes']:
        raise ValueError('bounded snapshot length differs')
    sha = hashlib.sha256(independent_bytes).hexdigest(); equal = sha == p['expectedSHA256']
    policy = source.get('digestPolicy', 'exact-baseline')
    keys = {'kind','sourceKind','sourceKey','sourceURL','rootCount','entryCount','observations','acquisition',
            'catalogueWrites','checkpointAdvanced','fullAcquisitionQualified','clinicalApplicabilityAccepted'}
    if policy == 'observe-changes': keys |= {'digestPolicy','referenceComparison','editionChangeInferred'}
    if (not isinstance(report, dict) or set(report) != keys
            or report.get('kind') != 'ppg-native-discovery-snapshot-v1'
            or any(report.get(k) != v for k,v in [('sourceKind',kind),('sourceKey',p['sourceKey']),('sourceURL',p['sourceURL'])])
            or type(report.get('catalogueWrites')) is not int or report['catalogueWrites'] != 0
            or any(report.get(k) is not False for k in ('checkpointAdvanced','fullAcquisitionQualified','clinicalApplicabilityAccepted'))):
        raise ValueError('exact non-authorising discovery report required')
    if policy == 'observe-changes':
        if (report['digestPolicy'] != policy or report['editionChangeInferred'] is not False
                or report['referenceComparison'] != ('matches-reference' if equal else 'differs-from-reference')):
            raise ValueError('reference comparison differs')
    elif not equal:
        raise ValueError('strict reference digest differs')
    acquired = report['acquisition']; transport = acquired['transport']; hashed = acquired['hashResult']
    expected = {'kind':'ppg-supplied-byte-hash-result-v1','qualificationId':p['qualificationId'],
                'sourceKey':p['sourceKey'],'actualBytes':len(independent_bytes),'actualSHA256':sha,
                'expectedSHA256':p['expectedSHA256'],'integrityMatches':equal,
                'sourceProvenanceAuthenticated':False,'nativeAcquisitionQualified':False}
    if (hashed != expected or type(hashed['actualBytes']) is not int
            or type(hashed['integrityMatches']) is not bool
            or hashed.get('sourceProvenanceAuthenticated') is not False
            or hashed.get('nativeAcquisitionQualified') is not False):
        raise ValueError('native hash result differs from independent bytes/reference')
    if (acquired.get('kind') != 'ppg-integrated-transport-hash-observation-v1'
            or acquired.get('scriptPackageSHA256') != runtime['scriptPackageSHA256']
            or acquired.get('runtimeSourceSHA256') != runtime['runtimeSourceSHA256']
            or any(acquired.get(k) is not False for k in ('associationPersisted','checkpointAdvanced','fullAcquisitionQualified','clinicalApplicabilityAccepted'))
            or transport.get('sourceKey') != p['sourceKey'] or transport.get('qualificationId') != p['qualificationId']
            or transport.get('frameworkEditionId') != p['frameworkEditionId']
            or transport.get('metadataSnapshotStable') is not True
            or transport.get('requestedSourceURL') != p['sourceURL'] or transport.get('stagingPath') != p['stagingPath']
            or transport.get('expectedRawSHA256') != p['expectedSHA256']
            or transport.get('finalSourceURL','missing') is not None
            or transport.get('actualRawSHA256','missing') is not None
            or any(transport.get(k) is not False for k in ('redirectsVerified','byteIntegrityVerified','representationVerified',
                        'checkpointAdvanced','nativeAcquisitionQualified','clinicalApplicabilityAccepted','notificationsEnabled'))):
        raise ValueError('source/runtime binding or qualification flags differ')
    try:
        decoded = base64.b64decode(transport['content']['$content'], validate=True)
    except (ValueError, TypeError, KeyError) as exc:
        raise ValueError('native source content missing or malformed') from exc
    if decoded != independent_bytes:
        raise ValueError('native content differs from independent bytes')
    pins = [transport['metadataBefore'],transport['metadataAfter'],acquired['metadataAfterHash']]
    for meta in pins:
        if (not meta.get('Id') or not meta.get('ETag') or meta.get('IsFolder') is not False
                or type(meta.get('Size')) is not int or meta['Size'] != len(independent_bytes)
                or meta.get('Path') != p['stagingPath']
                or any(meta.get(k) != pins[0].get(k) for k in ('Id','ETag','Size','IsFolder','Path'))):
            raise ValueError('native source metadata changed or spliced')
    if kind == 'rss':
        parsed = parse_rss(independent_bytes,p['sourceURL'],p['allowedOrigins'])
        entries = ET.fromstring(independent_bytes).findall('channel/item')
        fields = ('link','guid','pubDate','title'); prefix = ''
        count = parsed['itemCount']
    else:
        parsed = parse_sitemap(independent_bytes,p['sourceURL'],p['allowedOrigins'])
        if parsed['kind'] != kind+'-v1': raise ValueError('XML source kind differs')
        prefix = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
        entries = list(ET.fromstring(independent_bytes)); fields = ('loc','lastmod'); count = parsed['entryCount']
    projection = {k:[node.text for entry in entries for node in entry.findall(prefix+k) if node.text is not None] for k in fields}
    if (report['observations'] != projection or type(report['rootCount']) not in (int,float)
            or report['rootCount'] != 1 or type(report['entryCount']) not in (int,float)
            or report['entryCount'] != count):
        raise ValueError('native XML projection/count differs')
    return {'rawBytesAndHashAgree':True,'XMLProjectionExact':True,'entries':count,
            'actualSHA256':sha,'referenceMatches':equal,'editionChangeInferred':False,
            'nativeProvenanceAuthenticated':False,'checkpointAdvanced':False}
