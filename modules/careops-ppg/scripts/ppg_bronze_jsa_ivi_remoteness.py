"""Independent JSA IVI JSA Remoteness publisher table.

SPDX-License-Identifier: Apache-2.0
"""
from ppg_bronze_jsa_ivi4 import prepare_wide, run_cli


def prepare(contract, body, source_url, output):
    return prepare_wide(contract, body, source_url, output,
        expected_dataset='jsa_ivi_anzsco4_remoteness_remoteness',
        dimension_names=('PublisherLevel', 'AnzscoCode', 'AnzscoTitle', 'JsaRemoteness'), state_index=None, layout='wide_months')


if __name__ == '__main__':
    run_cli('config/bronze/jsa_ivi_anzsco4_remoteness_remoteness.json', prepare)
