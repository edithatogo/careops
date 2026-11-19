"""Stateless template for two independent Services Australia admission flows.

SPDX-License-Identifier: Apache-2.0
Only standard SharePoint metadata operations; source/body validation stays CLI.
"""
import json
from ppg_bronze_myhospitals_flow import build_for
from ppg_bronze_utilisation import PACKAGE, validate_contract


def hex_guard(expression, length):
    value = 'toLower(coalesce(' + expression + ",''))"
    residue = value
    for char in '0123456789abcdef':
        residue = "replace(" + residue + ",'" + char + "','')"
    return 'and(equals(length(' + value + '),' + str(length) + '),empty(' + residue + '))'


def build(contract, binding):
    validate_contract(contract)
    template = {'dataset_id': 'aihw_myh0006', 'flow_name': 'bronze_aihw_myh0006_intake',
        'measure_code': 'MYH0006', 'endpoint': 'https://myhospitalsapi.aihw.gov.au/api/v1/measures/MYH0006/data-items',
        'admission_mode': 'original_metadata_then_worker_full_validation', 'acquisition_max_bytes': 134217728}
    flow = build_for('MYH0006', template, binding)
    flow['properties']['displayName'] = contract['flow_name']
    definition = flow['properties']['definition']; actions = definition['actions']
    folder = binding['libraryFolder']; source = 'https://data.gov.au/data/dataset/' + PACKAGE + '/resource/'
    trigger = "triggerBody()"
    valid = actions['Validate_capture']['inputs']['content']['valid']
    source_guard = "and(startsWith(triggerBody()?['SourceLink'],concat('" + source + "',triggerBody()?['ResourceId'],'/download/')),endsWith(triggerBody()?['SourceLink'],'.csv'))"
    valid = valid.replace("equals(triggerBody()?['SourceLink'],'" + template['endpoint'] + "')", source_guard)
    valid = valid.replace('/capture-', '/original-').replace("'.capture.json'", "'.csv.source'")
    extra = [hex_guard("triggerBody()?['BatchId']", 64), hex_guard("triggerBody()?['CaptureSHA256']", 64),
        "equals(triggerBody()?['SourceKey'],concat('original:',triggerBody()?['BatchId']))",
        "equals(triggerBody()?['CapturePath'],concat('" + folder + "/original-',triggerBody()?['BatchId'],'.csv.source'))",
        "not(empty(triggerBody()?['ResourceJson']))", hex_guard("triggerBody()?['MetadataSHA256']", 64)]
    actions['Validate_capture']['inputs']['content']['valid'] = '@and(' + valid[1:] + ',' + ','.join(extra) + ')'
    metadata = actions['Validate_original_metadata']['inputs']['content']['valid']
    actions['Validate_original_metadata']['inputs']['content']['valid'] = metadata.replace('134217728', str(contract['acquisition_max_bytes']))
    # Pin every acquisition field again before the ETag-protected admission.
    pre = actions['Guard_preimage']['inputs']['content']['valid']
    equal = ["equals(body('Read_capture_preimage')?['" + key + "'],triggerBody()?['" + key + "'])"
        for key in ['SourceKey', 'CaptureSHA256', 'CaptureFileId', 'CaptureByteCount', 'RecordCount',
                    'SourceLink', 'BatchId', 'ResourceJson', 'ResourceId', 'MetadataSHA256']]
    actions['Guard_preimage']['inputs']['content']['valid'] = '@and(' + pre[1:] + ',' + ','.join(equal) + ')'
    # The independent worker may finish after admission but before this final
    # read. Both forward states are valid only for this same immutable capture.
    actions['Verify_admission']['inputs']['content']['valid'] = (
        "@and(or(equals(body('Readback_capture')?['ProcessingState'],'CapturedAwaitingBronzeWorker'),"
        "equals(body('Readback_capture')?['ProcessingState'],'Complete')),"
        "equals(body('Readback_capture')?['SourceKey'],triggerBody()?['SourceKey']),"
        "equals(body('Readback_capture')?['BatchId'],triggerBody()?['BatchId']),"
        "equals(body('Readback_capture')?['CaptureSHA256'],triggerBody()?['CaptureSHA256']))")
    queue = json.loads(json.dumps(actions['Read_capture_preimage'])); queue['runAfter'] = {}
    queue['inputs']['parameters']['parameters/uri'] = ("_api/web/lists(guid'" + binding['listId']
        + "')/items?$filter=ProcessingState eq 'Acquired'&$orderby=ID&$top=100")
    per_capture = json.loads(json.dumps(actions).replace(trigger, "items('For_each_capture')"))
    recurrence = {'frequency': 'Hour', 'interval': 1}
    if binding.get('firstQueueCheckUtc'):
        recurrence['startTime'] = binding['firstQueueCheckUtc']
    definition['triggers'] = {'Queue_check': {'type': 'Recurrence', 'recurrence': recurrence,
        'runtimeConfiguration': {'concurrency': {'runs': 1}}}}
    definition['actions'] = {'Read_acquired_queue': queue, 'For_each_capture': {
        'type': 'Foreach', 'foreach': "@body('Read_acquired_queue')?['value']",
        'runAfter': {'Read_acquired_queue': ['Succeeded']},
        'runtimeConfiguration': {'concurrency': {'repetitions': 1}}, 'actions': per_capture}}
    return flow


def run_cli(dataset):
    import argparse
    import os
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binding', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    contract = json.loads(Path('config/bronze/' + dataset + '.json').read_text())
    result = build(contract, json.loads(args.binding.read_text()))
    with os.fdopen(os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'w') as stream:
        json.dump(result, stream, indent=2)
