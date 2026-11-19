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
from ppg_bronze_jsa_ivi_regions_averaged import prepare as averaged
from ppg_bronze_jsa_ivi_regions_indexed import prepare as indexed
from ppg_bronze_jsa_ivi_regions_averaged_flow import build as average_flow
from ppg_bronze_jsa_ivi_regions_indexed_flow import build as index_flow
from test_bronze_jsa_ivi4 import workbook, M
ROOT = Path(__file__).resolve().parents[1]
CONTRACTS = [json.loads((ROOT / 'config/bronze' / (identity + '.json')).read_text()) for identity in ['jsa_ivi_anzsco2_regions', 'jsa_ivi_anzsco2_regions_indexed']]
URL = 'https://www.jobsandskills.gov.au/sites/default/files/2026-10/' + CONTRACTS[0]['filename_prefix'] + 'september_2026.xlsx'


def regional_workbook():
    def text(ref, value): return f'<c r="{ref}" t="inlineStr"><is><t>{value}</t></is></c>'
    def sheet(value):
        header = ''.join(text(f'{chr(65+i)}1', v) for i, v in enumerate(CONTRACTS[0]['dimension_headers']))
        rows = f'<row r="1">{header}<c r="F1"><v>46266</v></c></row>'
        for row, code in [(2, '0'), (3, '1'), (4, '11')]:
            dims = ['1', 'QLD', 'Fictional region', code, 'Publisher title']
            cells = ''.join(text(f'{chr(65+i)}{row}', v) for i, v in enumerate(dims))
            rows += f'<row r="{row}">{cells}<c r="F{row}"><v>{value}</v></c></row>'
        return f'<worksheet xmlns="{M}"><sheetData>{rows}</sheetData></worksheet>'.encode()
    output = io.BytesIO()
    with ZipFile(io.BytesIO(workbook())) as original, ZipFile(output, 'w') as target:
        for name in original.namelist():
            data = original.read(name)
            if name == 'xl/workbook.xml': data = data.replace(b'4 digit 3 month average', b'Averaged').replace(b'</sheets>', b'<sheet name="Indexed" sheetId="3" r:id="r3"/></sheets>')
            if name == 'xl/_rels/workbook.xml.rels': data = data.replace(b'</Relationships>', b'<Relationship Id="r3" Target="worksheets/sheet3.xml"/></Relationships>')
            if name == 'xl/worksheets/sheet2.xml': data = sheet('12.3456789012345678901')
            target.writestr(name, data)
        target.writestr('xl/worksheets/sheet3.xml', sheet('100.1234567890123456789'))
    return output.getvalue()


class RegionTests(unittest.TestCase):
    def test_series_have_distinct_values_keys_batches_and_complete_context(self):
        body = regional_workbook(); results = []
        with tempfile.TemporaryDirectory() as root:
            for i, prepare in enumerate([averaged, indexed]):
                result = prepare(CONTRACTS[i], body, URL, Path(root) / str(i)); results.append(result)
                path = Path(result['manifest']).parent
                data = pl.read_parquet(path / 'records.parquet'); context = pl.read_parquet(path / 'context.parquet')
                self.assertEqual(data.height, 3); self.assertEqual(set(data['AnzscoCode']), {'0', '1', '11'})
                self.assertEqual(set(data['ValueText']), [{'12.3456789012345678901'}, {'100.1234567890123456789'}][i])
                self.assertEqual(set(context['Sheet']), {'Notes', 'Averaged', 'Indexed'})
                other = context.filter(pl.col('Sheet') == ['Indexed', 'Averaged'][i])
                self.assertIn(['100.1234567890123456789', '12.3456789012345678901'][i], other['ValueText'].to_list())
                self.assertEqual(Path(result['original']).read_bytes(), body)
                self.assertTrue(prepare(CONTRACTS[i], body, URL, Path(root) / str(i))['replayed'])
            self.assertNotEqual(results[0]['batch_id'], results[1]['batch_id'])
            a, b = [pl.read_parquet(Path(r['manifest']).parent / 'records.parquet')['SourceKey'] for r in results]
            self.assertFalse(set(a) & set(b))

    def test_duplicate_sheet_name_is_held_with_original_retained(self):
        original = regional_workbook(); output = io.BytesIO()
        with ZipFile(io.BytesIO(original)) as source, ZipFile(output, 'w') as target:
            for name in source.namelist():
                data = source.read(name)
                if name == 'xl/workbook.xml': data = data.replace(b'</sheets>', b'<sheet name="Averaged" sheetId="4" r:id="r2"/></sheets>')
                target.writestr(name, data)
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaisesRegex(ValueError, 'Workbook sheets changed'): averaged(CONTRACTS[0], output.getvalue(), URL, root)
            self.assertEqual(len(list(Path(root).glob('originals/*/*.xlsx'))), 1)
            self.assertFalse((Path(root) / 'batches').exists())

    def test_series_reject_each_others_contract_before_writing(self):
        with tempfile.TemporaryDirectory() as root:
            for prepare, contract in [(averaged, CONTRACTS[1]), (indexed, CONTRACTS[0])]:
                with self.assertRaisesRegex(ValueError, 'Exact independent'): prepare(contract, regional_workbook(), URL, root)
            self.assertEqual(list(Path(root).iterdir()), [])

    def test_separate_flow_identities_and_scoped_serial_queues(self):
        for i, build in enumerate([average_flow, index_flow]):
            binding = {'listId': f'00000000-0000-0000-0000-{i+1:012d}', 'site': 'https://fictional.invalid', 'sitePath': '/sites/fictional', 'libraryFolder': f'/sites/fictional/regions-{i}', 'sharepoint': {'id': '/providers/Microsoft.PowerApps/apis/shared_sharepointonline', 'source': 'Embedded', 'connectionName': 'fictional'}}
            props = build(CONTRACTS[i], binding)['properties']; text = json.dumps(props)
            self.assertEqual(props['displayName'], CONTRACTS[i]['flow_name']); self.assertFalse(props['flowFailureAlertSubscribed']); self.assertEqual(props['state'], 'Stopped')
            self.assertIn(binding['listId'], text); self.assertIn(binding['libraryFolder'], text)
            self.assertEqual(props['definition']['actions']['For_each_capture']['runtimeConfiguration']['concurrency']['repetitions'], 1)
            self.assertNotIn('GetFileContent', text)


if __name__ == '__main__': unittest.main()
