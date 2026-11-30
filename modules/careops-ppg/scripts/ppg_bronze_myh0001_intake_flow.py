"""Dedicated standard SharePoint admission for the full MYH0001 response.

SPDX-License-Identifier: Apache-2.0
Reuses the stateless template without editing the saved MYH0010 flow.
"""
from ppg_bronze_intake_flow import build as admission_template


def build(contract, binding):
    if (contract['dataset_id'] != 'aihw_myh0001'
            or contract['flow_name'] != 'bronze_aihw_myh0001_intake'
            or contract['measure_code'] != 'MYH0001'
            or contract['endpoint'] != 'https://myhospitalsapi.aihw.gov.au/api/v1/measures/MYH0001/data-items'):
        raise ValueError('Exact MYH0001 source/flow required')
    flow = admission_template({**contract, 'dataset_id': 'aihw_myh0010',
                               'flow_name': 'bronze_aihw_myh0010_intake'}, binding)
    flow['properties']['displayName'] = contract['flow_name']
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
    contract = json.loads(Path('config/bronze/aihw_myh0001.json').read_text())
    flow = build(contract, json.loads(args.binding.read_text()))
    with os.fdopen(os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'w') as stream:
        json.dump(flow, stream, indent=2)
