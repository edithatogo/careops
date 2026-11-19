"""Offline atomic processing-claim prerequisite for the bounded receipt producer.

The existing capture/approval claim remains read-only. This separate immutable
processing claim is created by the producer and owned by its origin run.
"""
from __future__ import annotations

import copy
from urllib.parse import urlsplit
from scripts.ppg_cloud_observation import _binding, API, SLOT, PINS


def append_processing_claim(flow, persistence):
    binding = _binding(persistence)
    out = copy.deepcopy(flow)
    scopes = []

    def visit(value):
        if isinstance(value, dict):
            if isinstance(value.get('Read_observation_before'), dict) and isinstance(value.get('Observation_origin_run'), dict):
                scopes.append(value)
            for child in value.values():
                visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)
    visit(out)
    if len(scopes) != 1:
        raise ValueError('One existing guarded observation scope required')
    actions = scopes[0]
    if actions['Read_observation_before'].get('runAfter') != {'Require_capture_claim': ['Succeeded']}:
        raise ValueError('Existing capture-claim prerequisite must be preserved')
    names = ['Processing_claim_record', 'Read_processing_claim_before',
             'Require_processing_claim_readable', 'Create_processing_claim_if_missing',
             'Read_processing_claim_pin', 'Read_processing_claim_content',
             'Read_processing_claim_after_content', 'Require_processing_claim',
             'Report_processing_claim']
    if set(names) & set(actions):
        raise ValueError('Processing-claim stage already present')
    site, folder = binding['site'], binding['folder']
    name = 'source-processing-' + binding['replayKey'] + '.json'
    path = folder + '/' + name
    literal = lambda s: "'" + s.replace("'", "''") + "'"
    read_uri = "_api/web/GetFileByServerRelativePath(decodedurl='" + path + "')?$select=" + ','.join(PINS)

    def after(previous):
        return {previous: ['Succeeded']} if previous else {}

    def http(method, uri, previous, body=None):
        params = {'dataset': site, 'parameters/method': method, 'parameters/uri': uri,
                  'parameters/headers': {'Accept': 'application/json;odata=nometadata'}}
        if body is not None:
            params['parameters/body'] = body
        return {'type': 'OpenApiConnection', 'runAfter': after(previous), 'inputs': {
            'host': {'apiId': API, 'connectionName': SLOT, 'operationId': 'HttpRequest'},
            'parameters': params, 'retryPolicy': {'type': 'none'}}}

    def require(expression, previous, code):
        return {'type': 'If', 'runAfter': after(previous), 'expression': expression,
            'actions': {}, 'else': {'actions': {'Hold_' + code: {'type': 'Terminate',
                'runAfter': {}, 'inputs': {'runStatus': 'Failed', 'runError': {
                    'code': code, 'message': 'Preserve processing-claim evidence; reconcile or resume its original owner before another invocation.'}}}}}}

    actions['Processing_claim_record'] = {'type': 'Compose',
        'runAfter': after('Require_capture_claim'), 'inputs': {
            'kind': 'ppg-source-processing-claim-v1', 'processingKey': binding['replayKey'],
            'binding': copy.deepcopy(binding['binding']),
            'originRunId': "@outputs('Observation_origin_run')",
            'captureClaimRemainsReadOnly': True, 'checkpointAdvanced': False,
            'fullAcquisitionQualified': False}}
    actions['Read_processing_claim_before'] = http('GET', read_uri, 'Processing_claim_record')
    actions['Require_processing_claim_readable'] = require(
        "@or(equals(outputs('Read_processing_claim_before')?['statusCode'],200),and(equals(outputs('Read_processing_claim_before')?['statusCode'],404),empty(outputs('Observation_resume_input'))))",
        'Read_processing_claim_before', 'ProcessingClaimUnreadable')
    actions['Require_processing_claim_readable']['runAfter'] = {
        'Read_processing_claim_before': ['Succeeded', 'Failed', 'TimedOut']}
    create_uri = "_api/web/GetFolderByServerRelativePath(decodedurl='" + folder + "')/Files/AddUsingPath(decodedurl='" + name + "',overwrite=false)"
    actions['Create_processing_claim_if_missing'] = {'type': 'If',
        'runAfter': after('Require_processing_claim_readable'),
        'expression': "@equals(outputs('Read_processing_claim_before')?['statusCode'],404)",
        'actions': {'Create_processing_claim': http('POST', create_uri, None,
            "@string(outputs('Processing_claim_record'))")}, 'else': {'actions': {}}}
    actions['Read_processing_claim_pin'] = http('GET', read_uri, None)
    actions['Read_processing_claim_pin']['runAfter'] = {
        'Create_processing_claim_if_missing': ['Succeeded', 'Failed', 'TimedOut']}
    actions['Read_processing_claim_content'] = {'type': 'OpenApiConnection',
        'runAfter': after('Read_processing_claim_pin'), 'inputs': {
            'host': {'apiId': API, 'connectionName': SLOT, 'operationId': 'GetFileContentByPath'},
            'parameters': {'dataset': site, 'path': path[len(urlsplit(site).path):],
                           'inferContentType': False}, 'retryPolicy': {'type': 'none'}}}
    actions['Read_processing_claim_after_content'] = http('GET', read_uri, 'Read_processing_claim_content')
    encoded = "base64(string(outputs('Processing_claim_record')))"
    byte_length = 'sub(div(mul(length(' + encoded + '),3),4),if(endsWith(' + encoded + ",'=='),2,if(endsWith(" + encoded + ",'='),1,0)))"
    conditions = ["equals(body('Read_processing_claim_content')?['$content']," + encoded + ')',
        "equals(int(body('Read_processing_claim_pin')?['Length'])," + byte_length + ')',
        "not(empty(body('Read_processing_claim_pin')?['UniqueId']))",
        "not(empty(body('Read_processing_claim_pin')?['ETag']))",
        "equals(body('Read_processing_claim_pin')?['UIVersionLabel'],'1.0')",
        "equals(body('Read_processing_claim_after_content')?['ServerRelativeUrl']," + literal(path) + ')']
    conditions += ["equals(body('Read_processing_claim_pin')?[" + literal(k) + "],body('Read_processing_claim_after_content')?[" + literal(k) + '])' for k in PINS]
    conditions += ["or(equals(outputs('Read_processing_claim_before')?['statusCode'],404),equals(body('Read_processing_claim_before')?[" + literal(k) + "],body('Read_processing_claim_after_content')?[" + literal(k) + ']))' for k in PINS]
    actions['Require_processing_claim'] = require('@and(' + ','.join(conditions) + ')',
        'Read_processing_claim_after_content', 'ProcessingClaimConflictOrEdited')
    actions['Report_processing_claim'] = {'type': 'Compose',
        'runAfter': after('Require_processing_claim'), 'inputs': {
            'kind': 'ppg-source-processing-claim-result-v1', 'claimVerified': True,
            'claimPin': "@body('Read_processing_claim_after_content')",
            'originRunId': "@outputs('Observation_origin_run')",
            'created': "@and(equals(outputs('Read_processing_claim_before')?['statusCode'],404),equals(actions('Create_processing_claim')?['status'],'Succeeded'))",
            'captureClaimChanged': False, 'checkpointAdvanced': False}}
    expected_readable = "@or(equals(outputs('Read_observation_before')?['statusCode'],200),and(equals(outputs('Read_observation_before')?['statusCode'],404),empty(outputs('Observation_resume_input'))))"
    if actions['Require_observation_readable']['expression'] != expected_readable:
        raise ValueError('Existing missing-observation guard differs')
    actions['Require_observation_readable']['expression'] = "@or(equals(outputs('Read_observation_before')?['statusCode'],200),and(equals(outputs('Read_observation_before')?['statusCode'],404),equals(outputs('Report_processing_claim')?['claimVerified'],true),equals(outputs('Report_processing_claim')?['originRunId'],outputs('Observation_origin_run'))))"
    actions['Read_observation_before']['runAfter'] = after('Report_processing_claim')
    return out
