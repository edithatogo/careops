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
from ppg_bronze_jsa_ivi4 import prepare, select_release
from ppg_bronze_jsa_ivi4_flow import build

CONTRACT = json.loads((Path(__file__).resolve().parents[1] / 'config/bronze/jsa_ivi_anzsco4_state.json').read_text())
URL = 'https://www.jobsandskills.gov.au/sites/default/files/2026-10/' + CONTRACT['filename_prefix'] + 'september_2026.xlsx'
M = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'


def workbook(*, macro=False, wrong_header=False):
    def text(ref, value):
        return f'<c r="{ref}" t="inlineStr"><is><t>{value}</t></is></c>'
    rows = ['<row r="1">' + text('A1', 'WRONG' if wrong_header else 'ANZSCO_CODE') + text('B1', 'ANZSCO_TITLE') + text('C1', 'state') + '<c r="D1"><v>46266</v></c></row>']
    for number, code, title, value in [(2, '0', 'Published total', '<v>0</v>'),
            (3, '.', 'Published placeholder', '<f>NEVER_EXECUTE()</f><v>0.123456789012345678901</v>'),
            (4, '.', 'Another placeholder', None),
            (5, '.', 'Published placeholder', '<f>NEVER_EXECUTE()</f><v>0.123456789012345678901</v>')]:
        rows.append(f'<row r="{number}">' + text(f'A{number}', code) + text(f'B{number}', title) + text(f'C{number}', 'QLD') + (f'<c r="D{number}">{value}</c>' if value is not None else '') + '</row>')
    output = io.BytesIO()
    with ZipFile(output, 'w') as archive:
        archive.writestr('xl/workbook.xml', f'<workbook xmlns="{M}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Notes" sheetId="1" r:id="r1"/><sheet name="4 digit 3 month average" sheetId="2" r:id="r2"/></sheets></workbook>')
        archive.writestr('xl/_rels/workbook.xml.rels', '<Relationships><Relationship Id="r1" Target="worksheets/sheet1.xml"/><Relationship Id="r2" Target="worksheets/sheet2.xml"/></Relationships>')
        archive.writestr('xl/worksheets/sheet1.xml', f'<worksheet xmlns="{M}"><sheetData><row r="1">{text("A1", "Fictional publisher caveat")}</row></sheetData></worksheet>')
        archive.writestr('xl/worksheets/sheet2.xml', f'<worksheet xmlns="{M}"><sheetData>{"".join(rows)}</sheetData></worksheet>')
        if macro:
            archive.writestr('xl/vbaProject.bin', b'fictional-never-executed')
    return output.getvalue()


class IviTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)

    def test_precision_placeholders_duplicates_missing_and_formulas_are_preserved(self):
        body = workbook(); result = prepare(CONTRACT, body, URL, self.temp.name)
        manifest = json.loads(Path(result['manifest']).read_text())
        frame = pl.read_parquet(Path(result['manifest']).parent / 'records.parquet')
        self.assertEqual(frame.height, 4)
        self.assertEqual(frame['SourceKey'].n_unique(), 4)
        self.assertEqual(manifest['duplicate_occurrences'], 1)
        self.assertEqual(frame.filter(pl.col('AnzscoCode') == '0')['ValueText'].to_list(), ['0'])
        fractional = frame.filter(pl.col('AnzscoTitle') == 'Published placeholder')
        self.assertEqual(fractional['ValueText'].to_list(), ['0.123456789012345678901'] * 2)
        self.assertTrue(all('NEVER_EXECUTE' in v for v in fractional['FormulaXml']))
        missing = frame.filter(pl.col('AnzscoTitle') == 'Another placeholder')
        self.assertEqual(missing['CellPresent'].to_list(), [False]); self.assertEqual(missing['ValueText'].to_list(), [None])
        self.assertEqual(Path(result['original']).read_bytes(), body)
        self.assertFalse(manifest['native_verified']); self.assertFalse(manifest['macros_executed'])
        self.assertTrue(prepare(CONTRACT, body, URL, self.temp.name)['replayed'])

    def test_schema_or_macro_failure_keeps_original_without_preparing(self):
        for body in [workbook(wrong_header=True), workbook(macro=True)]:
            with self.assertRaises(ValueError):
                prepare(CONTRACT, body, URL, self.temp.name)
        root = Path(self.temp.name)
        self.assertEqual(len(list(root.glob('originals/*/*.xlsx'))), 2)
        self.assertFalse((root / 'batches').exists())

    def test_discovery_selects_latest_family_and_holds_ambiguous_revision(self):
        august = URL.replace('september', 'august')
        body = f'<a href="{august}">old</a><a href="{URL}">current</a><a href="https://example.invalid/unrelated.xlsx">other</a>'.encode()
        self.assertEqual(select_release(CONTRACT, body), URL)
        with self.assertRaisesRegex(ValueError, 'Ambiguous'):
            select_release(CONTRACT, body + f'<a href="{URL.replace(".xlsx", "_0.xlsx")}">another</a>'.encode())

    def test_dedicated_flow_admits_metadata_without_loading_or_executing_workbook(self):
        binding = {'listId': '00000000-0000-0000-0000-000000000000',
            'site': 'https://fictional.invalid', 'sitePath': '/sites/fictional',
            'libraryFolder': '/sites/fictional/ivi',
            'sharepoint': {'id': '/providers/Microsoft.PowerApps/apis/shared_sharepointonline',
                           'source': 'Embedded', 'connectionName': 'fictional'}}
        flow = build(CONTRACT, binding); props = flow['properties']; text = json.dumps(props)
        self.assertEqual(props['displayName'], CONTRACT['flow_name']); self.assertEqual(props['state'], 'Stopped')
        self.assertFalse(props['flowFailureAlertSubscribed']); self.assertNotIn('myhospitalsapi', text)
        self.assertNotIn('GetFileContent', text); self.assertNotIn('Parse_original', text)
        self.assertIn(CONTRACT['filename_prefix'], text)
        self.assertIn('.xlsx.source', text)
        self.assertIn("ProcessingState eq 'Acquired'", text)
        self.assertNotIn('triggerBody()', text)
        loop = props['definition']['actions']['For_each_capture']
        self.assertEqual(loop['runtimeConfiguration']['concurrency']['repetitions'], 1)
        self.assertIn("'Acquired'", loop['actions']['Validate_capture']['inputs']['content']['valid'])
        self.assertIn('IF-MATCH', loop['actions']['Admit_capture']['inputs']['parameters']['parameters/headers'])
        self.assertEqual(props['definition']['triggers']['Queue_check']['runtimeConfiguration']['concurrency']['runs'], 1)


if __name__ == '__main__':
    unittest.main()
