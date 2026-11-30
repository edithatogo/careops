"""Separate standard SharePoint metadata admissions for myh_partition originals.

SPDX-License-Identifier: Apache-2.0
The CLI validates all publisher-original/Parquet/List bytes; the cloud reads metadata.
"""
import json
from ppg_bronze_myhospitals_flow import build_for
from ppg_bronze_utilisation_flow import hex_guard
from ppg_bronze_aihw_partitioned import validate, canonical, digest


def build(c, binding):
    validate(c)
    template = {'dataset_id': 'aihw_myh0006', 'flow_name': 'bronze_aihw_myh0006_intake',
        'measure_code': 'MYH0006', 'endpoint': 'https://myhospitalsapi.aihw.gov.au/api/v1/measures/MYH0006/data-items',
        'admission_mode': 'original_metadata_then_worker_full_validation', 'acquisition_max_bytes': 134217728}
    flow = build_for('MYH0006', template, binding); flow['properties']['displayName'] = c['flow_name']
    definition = flow['properties']['definition']; actions = definition['actions']; folder = binding['libraryFolder']
    valid = actions['Validate_capture']['inputs']['content']['valid']
    valid = valid.replace(template['endpoint'], c['endpoint']).replace('/capture-', '/index-').replace("'.capture.json'", "'.index.json.source'")
    schema = {'IndexKind': 'aihw_publisher_original_index_v1', 'SourceContractSHA256': digest(canonical(c).encode())}
    extra = [hex_guard("triggerBody()?['BatchId']", 64), hex_guard("triggerBody()?['CaptureSHA256']", 64),
        "equals(triggerBody()?['SourceKey'],concat('index:',triggerBody()?['CaptureKey']))",
        "equals(triggerBody()?['CapturePath'],concat('" + folder + "/index-',triggerBody()?['CaptureKey'],'.index.json.source'))"]
    extra.extend([hex_guard("triggerBody()?['CaptureKey']", 64), hex_guard("triggerBody()?['SourceVersionSHA256']", 64),
        hex_guard("triggerBody()?['SourceScopeSHA256']", 64), "greater(triggerBody()?['PartitionCount'],0)",
        "greaterOrEquals(triggerBody()?['DatasetCount'],triggerBody()?['PartitionCount'])",
        "or(equals(triggerBody()?['OriginalResponseCount'],add(triggerBody()?['PartitionCount'],2)),equals(triggerBody()?['OriginalResponseCount'],add(triggerBody()?['PartitionCount'],3)))"])
    for key, value in schema.items():
        literal = str(value) if isinstance(value, int) else "'" + value.replace("'", "''") + "'"
        extra.append("equals(triggerBody()?['" + key + "']," + literal + ")")
    actions['Validate_capture']['inputs']['content']['valid'] = '@and(' + valid[1:] + ',' + ','.join(extra) + ')'
    fields = ['SourceKey', 'CaptureSHA256', 'CaptureFileId', 'CaptureByteCount', 'RecordCount', 'SourceLink', 'BatchId', 'CaptureKey', 'PartitionCount', 'DatasetCount', 'OriginalResponseCount', 'SourceVersionSHA256', 'SourceScopeSHA256', *schema]
    pre = actions['Guard_preimage']['inputs']['content']['valid']
    equal = ["equals(body('Read_capture_preimage')?['" + k + "'],triggerBody()?['" + k + "'])" for k in fields]
    actions['Guard_preimage']['inputs']['content']['valid'] = '@and(' + pre[1:] + ',' + ','.join(equal) + ')'
    actions['Verify_admission']['inputs']['content']['valid'] = (
        "@and(or(equals(body('Readback_capture')?['ProcessingState'],'CapturedAwaitingBronzeWorker'),"
        "equals(body('Readback_capture')?['ProcessingState'],'Complete')),"
        "equals(body('Readback_capture')?['SourceKey'],triggerBody()?['SourceKey']),"
        "equals(body('Readback_capture')?['BatchId'],triggerBody()?['BatchId']),"
        "equals(body('Readback_capture')?['CaptureSHA256'],triggerBody()?['CaptureSHA256']))")
    queue = json.loads(json.dumps(actions['Read_capture_preimage'])); queue['runAfter'] = {}
    queue['inputs']['parameters']['parameters/uri'] = "_api/web/lists(guid'" + binding['listId'] + "')/items?$filter=ProcessingState eq 'Acquired'&$orderby=ID&$top=100"
    recurrence = {'frequency': 'Hour', 'interval': 1}
    if binding.get('firstQueueCheckUtc'):
        recurrence['startTime'] = binding['firstQueueCheckUtc']
    definition['triggers'] = {'Queue_check': {'type': 'Recurrence', 'recurrence': recurrence, 'runtimeConfiguration': {'concurrency': {'runs': 1}}}}
    definition['actions'] = {'Read_acquired_queue': queue, 'For_each_capture': {'type': 'Foreach',
        'foreach': "@body('Read_acquired_queue')?['value']", 'runAfter': {'Read_acquired_queue': ['Succeeded']},
        'runtimeConfiguration': {'concurrency': {'repetitions': 1}},
        'actions': json.loads(json.dumps(actions).replace('triggerBody()', "items('For_each_capture')"))}}
    flow = json.loads(json.dumps(flow).replace('Read_original', 'Read_index_metadata').replace('Validate_original_metadata', 'Validate_index_metadata'))
    return flow


def run_cli(dataset):
    import argparse
    import os
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binding', type=Path, required=True); parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(); c = json.loads(Path('config/bronze/' + dataset + '.json').read_text())
    if c['dataset_id'] != dataset:
        raise ValueError('Literal flow contract identity drift')
    with os.fdopen(os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'w') as stream:
        json.dump(build(c, json.loads(args.binding.read_text())), stream, indent=2)
