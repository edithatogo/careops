"""ABS full-source List projection retains publisher lexemes.

SPDX-License-Identifier: Apache-2.0
"""
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from ppg_bronze_abs_list_row import fields, project
from ppg_bronze_abs_prepare import record,row_key
from ppg_bronze_utilisation import canonical


class ListRows(unittest.TestCase):
    def test_all_four_contracts_preserve_empty_zero_codes_and_suppression(self):
        for dataset in ['abs_erp_sa2','abs_lfs_monthly','abs_census2021_age_sa2','abs_census2021_occupation_sa2']:
            with self.subTest(dataset=dataset):
                c=json.loads(Path('config/bronze/'+dataset+'.json').read_text())
                values={k:'001' for k in c['csv_columns']}
                values['OBS_VALUE']='0'
                if 'OBS_STATUS' in values:values['OBS_STATUS']='..'
                empty=next(k for k in c['csv_columns'] if k not in c['dimension_names'] and k not in {'OBS_VALUE','OBS_STATUS'}) if any(k not in c['dimension_names'] and k not in {'OBS_VALUE','OBS_STATUS'} for k in c['csv_columns']) else c['dimension_names'][0]
                values[empty]=''
                row=record(c,'a'*64,row_key(c,values),canonical(values));out=project(c,row)
                self.assertEqual(json.loads(out['SourceRecordJson']),values)
                self.assertEqual(out['OBS_VALUE'],'0')
                if 'OBS_STATUS' in values:self.assertEqual(out['OBS_STATUS'],'..')
                self.assertIsNone(out[empty])
                self.assertNotIn('Notes',out);self.assertEqual(fields(c)['Notes'],'Note')
                for bad in [{**row,'SourceKey':'b'*64},{**row,'OBS_VALUE':'1'},{**row,'BronzeDatasetId':'sibling'}]:
                    with self.assertRaises(ValueError):project(c,bad)


if __name__=='__main__':unittest.main()
