"""Dedicated standard SharePoint metadata admission for the Projections Table6 workbook.

SPDX-License-Identifier: Apache-2.0
Full workbook validation and Parquet delivery remain in its separate CLI worker.
"""
import json
from pathlib import Path
from ppg_bronze_myhospitals_flow import build_for


def build(contract, binding):
    if contract['dataset_id'] != 'jsa_employment_projections_table_6_occupation_unit_group' or contract['flow_name'] != 'bronze_jsa_employment_projections_table_6_occupation_unit_group_intake':
        raise ValueError('Exact Projections Table6 source/flow required')
    # Reuse only the stateless metadata-admission template, never its native flow.
    template = {'dataset_id': 'aihw_myh0006', 'flow_name': 'bronze_aihw_myh0006_intake',
        'measure_code': 'MYH0006', 'endpoint': 'https://myhospitalsapi.aihw.gov.au/api/v1/measures/MYH0006/data-items',
        'admission_mode': 'original_metadata_then_worker_full_validation', 'acquisition_max_bytes': 134217728}
    flow = build_for('MYH0006', template, binding)
    flow['properties']['displayName'] = contract['flow_name']
    actions = flow['properties']['definition']['actions']
    valid = actions['Validate_capture']['inputs']['content']['valid']
    source_guard = "and(startsWith(triggerBody()?['SourceLink'],'https://www.jobsandskills.gov.au/sites/default/files/'),contains(triggerBody()?['SourceLink'],'/" + contract['filename_prefix'] + "'),endsWith(triggerBody()?['SourceLink'],'.xlsx'))"
    valid = valid.replace("equals(triggerBody()?['SourceLink'],'" + template['endpoint'] + "')", source_guard)
    valid = valid.replace('/capture-', '/original-').replace("'.capture.json'", "'.xlsx.source'")
    actions['Validate_capture']['inputs']['content']['valid'] = valid
    metadata = actions['Validate_original_metadata']['inputs']['content']['valid']
    actions['Validate_original_metadata']['inputs']['content']['valid'] = metadata.replace('134217728', str(contract['acquisition_max_bytes']))
    # Poll this product's own indexed queue. A transient connector new-item
    # cursor failure must not strand an immutable original or require a duplicate.
    definition = flow['properties']['definition']
    queue = json.loads(json.dumps(actions['Read_capture_preimage']))
    queue['runAfter'] = {}
    queue['inputs']['parameters']['parameters/uri'] = (
        "_api/web/lists(guid'" + binding['listId']
        + "')/items?$filter=ProcessingState eq 'Acquired'&$orderby=ID&$top=100")
    per_capture = json.loads(json.dumps(actions).replace(
        "triggerBody()", "items('For_each_capture')"))
    definition['triggers'] = {'Queue_check': {
        'type': 'Recurrence', 'recurrence': {'frequency': 'Minute', 'interval': 5},
        'runtimeConfiguration': {'concurrency': {'runs': 1}}}}
    definition['actions'] = {'Read_acquired_queue': queue, 'For_each_capture': {
        'type': 'Foreach', 'foreach': "@body('Read_acquired_queue')?['value']",
        'runAfter': {'Read_acquired_queue': ['Succeeded']},
        'runtimeConfiguration': {'concurrency': {'repetitions': 1}},
        'actions': per_capture}}
    return flow


if __name__ == '__main__':
    import argparse
    import os
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binding', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    contract = json.loads(Path('config/bronze/jsa_employment_projections_table_6_occupation_unit_group.json').read_text())
    result = build(contract, json.loads(args.binding.read_text()))
    with os.fdopen(os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'w') as stream:
        json.dump(result, stream, indent=2)
