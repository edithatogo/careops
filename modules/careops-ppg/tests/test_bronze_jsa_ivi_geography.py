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
from ppg_bronze_jsa_ivi_remoteness import prepare as remote
from ppg_bronze_jsa_ivi_northern_australia import prepare as northern
from ppg_bronze_jsa_ivi_concordance import prepare as concordance
from ppg_bronze_jsa_ivi_remoteness_flow import build as remote_flow
from ppg_bronze_jsa_ivi_northern_australia_flow import build as northern_flow
from ppg_bronze_jsa_ivi_concordance_flow import build as concordance_flow
from test_bronze_jsa_ivi4 import workbook, M
ROOT = Path(__file__).resolve().parents[1]
IDENTITIES = ['jsa_ivi_anzsco4_remoteness_' + s for s in ['remoteness', 'northern_australia', 'concordance']]
CONTRACTS = [json.loads((ROOT / 'config/bronze' / (i+'.json')).read_text()) for i in IDENTITIES]
URL = 'https://www.jobsandskills.gov.au/sites/default/files/2026-10/' + CONTRACTS[0]['filename_prefix'] + 'september_2026.xlsx'


def geographic_workbook(extra=False):
    def text(ref, v): return f'<c r="{ref}" t="inlineStr"><is><t>{v}</t></is></c>'
    def sheet(index):
        header = ''.join(text(f'{chr(65+i)}1', v) for i, v in enumerate(CONTRACTS[index]['dimension_headers']))
        if index < 2: header += '<c r="E1"><v>46266</v></c>'
        elif extra: header += text('E1', 'Unexpected published column')
        rows = f'<row r="1">{header}</row>'
        values = ([['0','0','Total','Regional'],['0','0','Total','Major City']] if index == 0 else
                  [['0','0','Total','Northern Australia'],['1','1','Managers','Northern Australia']] if index == 1 else
                  [['001','Fictional region A','Regional','Yes'],['002','Fictional region B','Major City','No']])
        for number, dims in enumerate(values, 2):
            cells = ''.join(text(f'{chr(65+i)}{number}', v) for i, v in enumerate(dims))
            if index < 2: cells += f'<c r="E{number}"><v>{index+1}.1234567890123456789</v></c>'
            rows += f'<row r="{number}">{cells}</row>'
        return f'<worksheet xmlns="{M}"><sheetData>{rows}</sheetData></worksheet>'.encode()
    output = io.BytesIO()
    with ZipFile(io.BytesIO(workbook())) as source, ZipFile(output, 'w') as target:
        for name in source.namelist():
            data = source.read(name)
            if name == 'xl/workbook.xml':
                data = data.replace(b'4 digit 3 month average', b'JSA Remoteness').replace(b'</sheets>', b'<sheet name="JSA Northern Australia" sheetId="3" r:id="r3"/><sheet name="Concordance" sheetId="4" r:id="r4"/></sheets>')
            if name == 'xl/_rels/workbook.xml.rels':
                data = data.replace(b'</Relationships>', b'<Relationship Id="r3" Target="worksheets/sheet3.xml"/><Relationship Id="r4" Target="worksheets/sheet4.xml"/></Relationships>')
            if name == 'xl/worksheets/sheet2.xml': data = sheet(0)
            target.writestr(name, data)
        target.writestr('xl/worksheets/sheet3.xml', sheet(1)); target.writestr('xl/worksheets/sheet4.xml', sheet(2))
    return output.getvalue()


class GeographicTests(unittest.TestCase):
    def test_three_different_source_grains_preserve_values_context_and_identity(self):
        body = geographic_workbook(); keys = []; batches = []
        with tempfile.TemporaryDirectory() as root:
            for i, prepare in enumerate([remote, northern, concordance]):
                result = prepare(CONTRACTS[i], body, URL, Path(root)/str(i)); path = Path(result['manifest']).parent
                frame = pl.read_parquet(path/'records.parquet'); context = pl.read_parquet(path/'context.parquet'); manifest = json.loads(Path(result['manifest']).read_text())
                self.assertEqual(frame.height, 2); self.assertEqual(set(context['Sheet']), set(CONTRACTS[i]['workbook_sheets']))
                self.assertEqual(Path(result['original']).read_bytes(), body)
                self.assertEqual(manifest['period_columns'], 0 if i == 2 else 1)
                if i < 2: self.assertEqual(set(frame['ValueText']), {f'{i+1}.1234567890123456789'})
                else:
                    self.assertEqual(set(frame['Sa4Code']), {'001','002'})
                    self.assertEqual(set(frame['NorthernAustraliaProxy']), {'Yes','No'})
                    self.assertNotIn('Period', frame.columns)
                    self.assertEqual(json.loads(frame['SourceRecordJson'][0])[0]['header'], 'SA4 Code')
                keys.append(set(frame['SourceKey'])); batches.append(result['batch_id'])
                self.assertTrue(prepare(CONTRACTS[i], body, URL, Path(root)/str(i))['replayed'])
        self.assertEqual(len(set(batches)), 3); self.assertFalse(keys[0]&keys[1] or keys[0]&keys[2] or keys[1]&keys[2])

    def test_sibling_contracts_are_rejected_before_writing(self):
        with tempfile.TemporaryDirectory() as root:
            for i, prepare in enumerate([remote,northern,concordance]):
                with self.assertRaisesRegex(ValueError,'Exact independent'): prepare(CONTRACTS[(i+1)%3], geographic_workbook(), URL, root)
            self.assertEqual(list(Path(root).iterdir()), [])

    def test_extra_concordance_column_is_held_with_original_retained(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaisesRegex(ValueError,'Unexpected flat-table column'): concordance(CONTRACTS[2], geographic_workbook(extra=True), URL, root)
            self.assertEqual(len(list(Path(root).glob('originals/*/*.xlsx'))),1)
            self.assertFalse((Path(root)/'batches').exists())

    def test_each_child_has_own_scoped_flow_identity_and_serial_queue(self):
        for i, build in enumerate([remote_flow,northern_flow,concordance_flow]):
            b={'listId':f'00000000-0000-0000-0000-{i+1:012d}','site':'https://fictional.invalid','sitePath':'/sites/fictional','libraryFolder':f'/sites/fictional/geo-{i}','sharepoint':{'id':'/providers/Microsoft.PowerApps/apis/shared_sharepointonline','source':'Embedded','connectionName':'fictional'}}
            props=build(CONTRACTS[i],b)['properties'];text=json.dumps(props)
            self.assertEqual(props['displayName'],CONTRACTS[i]['flow_name']);self.assertEqual(props['state'],'Stopped');self.assertFalse(props['flowFailureAlertSubscribed'])
            self.assertIn(b['listId'],text);self.assertIn(b['libraryFolder'],text)
            self.assertEqual(props['definition']['actions']['For_each_capture']['runtimeConfiguration']['concurrency']['repetitions'],1)
            self.assertNotIn('GetFileContent',text)


if __name__ == '__main__': unittest.main()
