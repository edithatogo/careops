# SPDX-License-Identifier: Apache-2.0
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile
import polars as pl
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from ppg_bronze_jsa_ivi2_sa4 import prepare
from ppg_bronze_jsa_ivi2_sa4_flow import build
from test_bronze_jsa_ivi4 import workbook, M

CONTRACT = json.loads((Path(__file__).resolve().parents[1] / 'config/bronze/jsa_ivi_anzsco2_sa4.json').read_text())
URL = 'https://www.jobsandskills.gov.au/sites/default/files/2026-10/' + CONTRACT['filename_prefix'] + 'september_2026.xlsx'


def regional_workbook():
    def text(ref, value):
        return f'<c r="{ref}" t="inlineStr"><is><t>{value}</t></is></c>'
    rows = ['<row r="1">' + ''.join(text(f'{chr(65+i)}1', value) for i, value in enumerate(CONTRACT['dimension_headers'])) + '<c r="H1"><v>46266</v></c></row>']
    for number, level, code in [(2, '1', '0'), (3, '2', '1'), (4, '3', '11')]:
        dims = [level, 'QLD', 'Fictional region', '3TEST', 'SA4', code, 'Published source title']
        rows.append(f'<row r="{number}">' + ''.join(text(f'{chr(65+i)}{number}', value) for i, value in enumerate(dims)) + f'<c r="H{number}"><v>0.123456789012345678901</v></c></row>')
    output = io.BytesIO()
    with ZipFile(io.BytesIO(workbook())) as original, ZipFile(output, 'w') as target:
        for name in original.namelist():
            data = original.read(name)
            if name == 'xl/workbook.xml': data = data.replace(b'4 digit 3 month average', b'Averaged')
            if name == 'xl/worksheets/sheet2.xml': data = f'<worksheet xmlns="{M}"><sheetData>{"".join(rows)}</sheetData></worksheet>'.encode()
            target.writestr(name, data)
    return output.getvalue()


class RegionalTests(unittest.TestCase):
    def test_all_publisher_levels_regions_and_numeric_lexemes_survive(self):
        with tempfile.TemporaryDirectory() as root:
            result = prepare(CONTRACT, regional_workbook(), URL, root)
            frame = pl.read_parquet(Path(result['manifest']).parent / 'records.parquet')
            self.assertEqual(frame.height, 3)
            self.assertEqual(set(frame['AnzscoCode']), {'0', '1', '11'})
            self.assertEqual(set(frame['PublisherLevel']), {'1', '2', '3'})
            self.assertEqual(set(frame['RegionCode']), {'3TEST'})
            self.assertEqual(set(frame['ValueText']), {'0.123456789012345678901'})
            self.assertEqual(frame['SourceKey'].n_unique(), 3)
            self.assertTrue(prepare(CONTRACT, regional_workbook(), URL, root)['replayed'])

    def test_other_dataset_is_rejected_before_output(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaisesRegex(ValueError, 'Exact independent'):
                prepare({**CONTRACT, 'dataset_id': 'jsa_ivi_anzsco4_state'}, regional_workbook(), URL, root)
            self.assertEqual(list(Path(root).iterdir()), [])

    def test_flow_keeps_its_own_queue_and_serial_guarded_admission(self):
        binding = {'listId': '00000000-0000-0000-0000-000000000002',
            'site': 'https://fictional.invalid', 'sitePath': '/sites/fictional',
            'libraryFolder': '/sites/fictional/ivi2-sa4',
            'sharepoint': {'id': '/providers/Microsoft.PowerApps/apis/shared_sharepointonline', 'source': 'Embedded', 'connectionName': 'fictional'}}
        flow = build(CONTRACT, binding); props = flow['properties']; text = json.dumps(props)
        self.assertEqual(props['displayName'], CONTRACT['flow_name'])
        self.assertEqual(props['state'], 'Stopped'); self.assertFalse(props['flowFailureAlertSubscribed'])
        self.assertIn(binding['listId'], text); self.assertIn(CONTRACT['filename_prefix'], text)
        self.assertNotIn('triggerBody()', text); self.assertNotIn('GetFileContent', text)
        self.assertEqual(props['definition']['actions']['For_each_capture']['runtimeConfiguration']['concurrency']['repetitions'], 1)


if __name__ == '__main__':
    unittest.main()
