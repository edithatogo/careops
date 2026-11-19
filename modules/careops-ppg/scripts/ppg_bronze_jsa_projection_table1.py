"""Independent published employment-projection source table 1.

SPDX-License-Identifier: Apache-2.0
"""
import json
from pathlib import Path
from ppg_bronze_jsa_ivi4 import prepare_wide, run_cli, projection_window


def prepare(contract, body, source_url, output):
    result = prepare_wide(contract, body, source_url, output,
        expected_dataset='jsa_employment_projections_table_1_industry_division', dimension_names=('Column1Text', 'Column2Text', 'Column3Text', 'Column4Text', 'Column5Text', 'Column6Text', 'Column7Text', 'Column8Text', 'Column9Text', 'Column10Text', 'Column11Text', 'Column12Text', 'Column13Text'),
        state_index=None, layout='projection_rows')
    manifest=json.loads(Path(result['manifest']).read_text());start,end=projection_window(contract,source_url)
    if manifest.get('reference_window')!={'start':start.isoformat(),'end':end.isoformat()} or manifest.get('release_month') is not None:
        raise ValueError('Projection manifest reference window drift')
    return result


if __name__=='__main__':run_cli('config/bronze/jsa_employment_projections_table_1_industry_division.json', prepare)
