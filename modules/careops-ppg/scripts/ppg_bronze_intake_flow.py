"""Separate standard-connector flow validating MYH0010 originals in SharePoint.

SPDX-License-Identifier: Apache-2.0
CLI acquisition retains original bytes; this flow admits a capture for conversion.
"""
import re
from ppg_source_update_flows import reference, SP


def build(contract, binding):
    dataset = contract['dataset_id']
    if dataset != 'aihw_myh0010' or contract['flow_name'] != f'bronze_{dataset}_intake':
        raise ValueError('Exact MYH0010 flow identity required')
    if not re.fullmatch(r'[a-f0-9-]{36}', binding['listId']):
        raise ValueError('Dedicated intake List required')
    folder = binding['libraryFolder']
    if not folder.startswith('/') or "'" in folder or '..' in folder:
        raise ValueError('Dedicated original-file library folder required')
    site = binding['site']
    base = "_api/web/lists(guid'" + binding['listId'] + "')/items"

    def call(op, parameters, after=None):
        return {'type': 'OpenApiConnection', 'runAfter': after or {},
                'inputs': {'host': {'apiId': SP, 'connectionName': 'shared_sharepointonline',
                                    'operationId': op}, 'parameters': parameters,
                           'retryPolicy': {'type': 'none'}}}

    def http(method, uri, after, body=None, headers=None):
        p = {'dataset': site, 'parameters/method': method, 'parameters/uri': uri,
             'parameters/headers': {'Accept': 'application/json;odata=nometadata', **(headers or {})}}
        if body is not None:
            p['parameters/body'] = body
        return call('HttpRequest', p, after)

    actions = {}
    valid = "@and(equals(triggerBody()?['ProcessingState'],'Acquired'),startsWith(triggerBody()?['CapturePath'],'" + folder + "/capture-'),endsWith(triggerBody()?['CapturePath'],'.capture.json'),equals(triggerBody()?['SourceLink'],'" + contract['endpoint'] + "'))"
    actions['Validate_capture'] = {'type': 'ParseJson', 'runAfter': {}, 'inputs': {
        'content': {'valid': valid}, 'schema': {'type': 'object', 'required': ['valid'],
                                              'properties': {'valid': {'enum': [True]}}}}}
    actions['Read_original'] = call('GetFileContentByPath', {
        'dataset': site,
        'path': "@replace(triggerBody()?['CapturePath'],'" + binding['sitePath'] + "','')",
        'inferContentType': False}, {'Validate_capture': ['Succeeded']})
    actions['Parse_original'] = {'type': 'Compose', 'runAfter': {'Read_original': ['Succeeded']},
                                'inputs': "@json(base64ToString(body('Read_original')?['$content']))"}
    actions['Validate_source'] = {'type': 'ParseJson', 'runAfter': {'Parse_original': ['Succeeded']},
        'inputs': {'content': "@outputs('Parse_original')", 'schema': {
            'type': 'object', 'required': ['result', 'version_information'],
            'properties': {'result': {'type': 'array', 'minItems': 1, 'items': {'type': 'object',
                'required': ['measure_code'], 'properties': {'measure_code': {'enum': [contract['measure_code']]}}}},
                'version_information': {'type': 'object', 'required': ['api_version', 'data_version', 'date_uploaded', 'requested_time_stamp']}}}}}
    uri = "@concat('" + base.replace("'", "''") + "(',string(triggerBody()?['ID']),')')"
    actions['Read_capture_preimage'] = http('GET', uri, {'Validate_source': ['Succeeded']})
    etag = "coalesce(body('Read_capture_preimage')?['@odata.etag'],body('Read_capture_preimage')?['odata.etag'],outputs('Read_capture_preimage')?['headers']?['ETag'])"
    actions['Guard_preimage'] = {'type': 'ParseJson', 'runAfter': {'Read_capture_preimage': ['Succeeded']},
        'inputs': {'content': {'valid': "@and(equals(body('Read_capture_preimage')?['ProcessingState'],'Acquired'),equals(body('Read_capture_preimage')?['CapturePath'],triggerBody()?['CapturePath']),equals(body('Read_capture_preimage')?['RecordCount'],length(outputs('Parse_original')?['result'])),not(empty(" + etag + ")))"},
                   'schema': {'type': 'object', 'required': ['valid'], 'properties': {'valid': {'enum': [True]}}}}}
    actions['Admit_capture'] = http('POST', uri, {'Guard_preimage': ['Succeeded']},
        '{"ProcessingState":"CapturedAwaitingBronzeWorker"}',
        {'Content-Type': 'application/json;odata=nometadata', 'X-HTTP-Method': 'MERGE', 'IF-MATCH': '@' + etag})
    actions['Readback_capture'] = http('GET', uri, {'Admit_capture': ['Succeeded']})
    actions['Verify_admission'] = {'type': 'ParseJson', 'runAfter': {'Readback_capture': ['Succeeded']},
        'inputs': {'content': {'valid': "@equals(body('Readback_capture')?['ProcessingState'],'CapturedAwaitingBronzeWorker')"},
                   'schema': {'type': 'object', 'required': ['valid'], 'properties': {'valid': {'enum': [True]}}}}}
    trigger = call('GetOnNewItems', {'dataset': site, 'table': binding['listId']})
    trigger.pop('runAfter')
    trigger['recurrence'] = {'frequency': 'Minute', 'interval': 1}
    trigger['splitOn'] = "@triggerOutputs()?['body/value']"
    trigger['conditions'] = [{'expression': "@equals(triggerBody()?['ProcessingState'],'Acquired')"}]
    trigger['runtimeConfiguration'] = {'concurrency': {'runs': 1}}
    return {'properties': {'displayName': contract['flow_name'], 'state': 'Stopped',
        'flowFailureAlertSubscribed': False,
        'connectionReferences': {'shared_sharepointonline': reference(binding['sharepoint'], SP)},
        'definition': {'$schema': 'https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#',
            'contentVersion': '2.0.0.0',
            'parameters': {'$authentication': {'type': 'SecureObject', 'defaultValue': {}},
                           '$connections': {'type': 'Object', 'defaultValue': {}}},
            'triggers': {'Original_capture_created': trigger}, 'actions': actions, 'outputs': {}}}}


if __name__ == '__main__':
    import argparse
    import json
    import os
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--contract', type=Path, required=True)
    parser.add_argument('--binding', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    definition = build(json.loads(args.contract.read_text()), json.loads(args.binding.read_text()))
    descriptor = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, 'w') as stream:
        json.dump(definition, stream, indent=2)
        stream.write('\n')
