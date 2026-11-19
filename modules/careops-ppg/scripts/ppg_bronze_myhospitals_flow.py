"""Stateless admission template for independently commissioned measures.

SPDX-License-Identifier: Apache-2.0
No shared flow, queue, scheduler or watermark is created.
"""
from ppg_bronze_intake_flow import build as admission_template


def build_for(code, contract, binding):
    if code not in {'MYH0002', 'MYH0003', 'MYH0004', 'MYH0005', 'MYH0006', 'MYH0008'}:
        raise ValueError('Selected measure required')
    dataset = 'aihw_' + code.lower()
    if (contract['dataset_id'] != dataset
            or contract['flow_name'] != f'bronze_{dataset}_intake'
            or contract['measure_code'] != code
            or contract['endpoint'] != f'https://myhospitalsapi.aihw.gov.au/api/v1/measures/{code}/data-items'):
        raise ValueError('Exact measure source/flow required')
    flow = admission_template({**contract, 'dataset_id': 'aihw_myh0010',
                               'flow_name': 'bronze_aihw_myh0010_intake'}, binding)
    flow['properties']['displayName'] = contract['flow_name']
    if code == 'MYH0006':
        import copy
        if contract.get('admission_mode') != 'original_metadata_then_worker_full_validation' or contract.get('acquisition_max_bytes') != 128 * 1024 * 1024:
            raise ValueError('Qualified large-response contract required')
        actions = flow['properties']['definition']['actions']
        capture = actions['Validate_capture']['inputs']
        capture['content']['fileId'] = "@triggerBody()?['CaptureFileId']"
        capture['schema']['required'].append('fileId')
        capture['schema']['properties']['fileId'] = {'type': 'string', 'minLength': 36, 'maxLength': 36}
        identifier = "toLower(coalesce(triggerBody()?['CaptureFileId'],''))"
        residue = identifier
        for char in '0123456789abcdef-':
            residue = f"replace({residue},'{char}','')"
        original_valid = capture['content']['valid'][1:]
        capture['content']['valid'] = f"@and({original_valid},equals(length({identifier}),36),empty({residue}))"
        metadata = copy.deepcopy(actions['Read_capture_preimage'])
        metadata['runAfter'] = {'Validate_capture': ['Succeeded']}
        metadata['inputs']['parameters']['parameters/uri'] = "@concat('_api/web/GetFileById(guid''',triggerBody()?['CaptureFileId'],''')?$select=UniqueId,Length,ETag,ServerRelativeUrl')"
        actions['Read_original'] = metadata
        del actions['Parse_original']
        del actions['Validate_source']
        valid = "@and(equals(toLower(body('Read_original')?['UniqueId']),toLower(triggerBody()?['CaptureFileId'])),equals(body('Read_original')?['ServerRelativeUrl'],triggerBody()?['CapturePath']),equals(int(body('Read_original')?['Length']),int(triggerBody()?['CaptureByteCount'])),greater(int(body('Read_original')?['Length']),0),lessOrEquals(int(body('Read_original')?['Length']),134217728),not(empty(body('Read_original')?['ETag'])))"
        actions['Validate_original_metadata'] = {'type': 'ParseJson', 'runAfter': {'Read_original': ['Succeeded']}, 'inputs': {'content': {'valid': valid}, 'schema': {'type': 'object', 'required': ['valid'], 'properties': {'valid': {'enum': [True]}}}}}
        actions['Read_capture_preimage']['runAfter'] = {'Validate_original_metadata': ['Succeeded']}
        guard = actions['Guard_preimage']['inputs']['content']['valid']
        actions['Guard_preimage']['inputs']['content']['valid'] = guard.replace("equals(body('Read_capture_preimage')?['RecordCount'],length(outputs('Parse_original')?['result']))", "greater(body('Read_capture_preimage')?['RecordCount'],0)")
    return flow


def write_for(code):
    import argparse
    import json
    import os
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binding', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    contract = json.loads(Path(f'config/bronze/aihw_{code.lower()}.json').read_text())
    flow = build_for(code, contract, json.loads(args.binding.read_text()))
    with os.fdopen(os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'w') as stream:
        json.dump(flow, stream, indent=2)
