"""Dedicated standard SharePoint admission for the complete facilities response.

SPDX-License-Identifier: Apache-2.0
Reuses the stateless admission template; never edits the MYH0010 definition.
"""
from urllib.parse import urlencode
from ppg_bronze_intake_flow import build as admission_template


def build(contract, binding):
    if contract['dataset_id'] != 'qld_hospital_facilities' or contract['flow_name'] != 'bronze_qld_hospital_facilities_intake':
        raise ValueError('Exact facilities flow required')
    resource = 'ee37a52f-0874-4023-91f5-6a640f4f3712'
    if contract['source']['resource_id'] != resource:
        raise ValueError('Qualified facilities resource required')
    endpoint = 'https://www.data.qld.gov.au/api/3/action/datastore_search?' + urlencode(
        {'resource_id': resource, 'limit': 2000, 'offset': 0, 'sort': '_id asc'})
    flow = admission_template({'dataset_id': 'aihw_myh0010',
        'flow_name': 'bronze_aihw_myh0010_intake', 'endpoint': endpoint,
        'measure_code': 'unused_template_value'}, binding)
    props = flow['properties']
    props['displayName'] = contract['flow_name']
    actions = props['definition']['actions']
    actions['Validate_source']['inputs']['schema'] = {
        'type': 'object', 'required': ['success', 'result'],
        'properties': {'success': {'enum': [True]}, 'result': {
            'type': 'object', 'required': ['resource_id', 'records', 'fields', 'total'],
            'properties': {'resource_id': {'enum': [resource]},
                'fields': {'type': 'array', 'minItems': 1},
                'total': {'type': 'integer', 'minimum': 1, 'maximum': 2000},
                'records': {'type': 'array', 'minItems': 1,
                    'items': {'type': 'object', 'required': ['_id', 'FacilityCode']}}}}}}
    guard = actions['Guard_preimage']['inputs']['content']['valid']
    guard = guard.replace("length(outputs('Parse_original')?['result'])",
                          "length(outputs('Parse_original')?['result']?['records'])")
    guard = guard.replace('@and(', "@and(equals(outputs('Parse_original')?['result']?['total'],length(outputs('Parse_original')?['result']?['records'])),", 1)
    actions['Guard_preimage']['inputs']['content']['valid'] = guard
    return flow


if __name__ == '__main__':
    import argparse
    import json
    import os
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binding', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    catalogue = json.loads(Path('config/bronze/dataset-contracts.json').read_text())
    contract = next(d for d in catalogue['datasets'] if d['dataset_id'] == 'qld_hospital_facilities')
    flow = build(contract, json.loads(args.binding.read_text()))
    with os.fdopen(os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'w') as stream:
        json.dump(flow, stream, indent=2)
