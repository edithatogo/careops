"""Independent regional IVI averaged source representation.

SPDX-License-Identifier: Apache-2.0
"""
from ppg_bronze_jsa_ivi4 import prepare_wide, run_cli


def prepare(contract, body, source_url, output):
    return prepare_wide(contract, body, source_url, output,
        expected_dataset='jsa_ivi_anzsco2_regions',
        dimension_names=('PublisherLevel', 'State', 'RegionName',
                         'AnzscoCode', 'AnzscoTitle'), state_index=1)


if __name__ == '__main__':
    run_cli('config/bronze/jsa_ivi_anzsco2_regions.json', prepare)
