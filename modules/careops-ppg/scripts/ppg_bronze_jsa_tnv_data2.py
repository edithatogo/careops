"""Independent TNV Data_2 publisher table.

SPDX-License-Identifier: Apache-2.0
"""
from ppg_bronze_jsa_ivi4 import prepare_wide, run_cli


def prepare(contract, body, source_url, output):
    return prepare_wide(contract, body, source_url, output,
        expected_dataset='jsa_tnv_data_2',
        dimension_names=('DateSerialText', 'OccupationCode', 'OccupationLevel', 'OccupationTitle', 'TnvText'), state_index=None, layout='rows')


if __name__ == '__main__':
    run_cli('config/bronze/jsa_tnv_data_2.json', prepare)
