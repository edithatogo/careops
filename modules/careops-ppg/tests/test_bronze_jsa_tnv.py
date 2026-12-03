# SPDX-License-Identifier: Apache-2.0
import io,json,sys,tempfile,unittest
from pathlib import Path
from zipfile import ZipFile
import polars as pl
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from ppg_bronze_jsa_tnv_data1 import prepare as regions
from ppg_bronze_jsa_tnv_data2 import prepare as occupations
ROOT=Path(__file__).resolve().parents[1]
C=[json.loads((ROOT/f'config/bronze/jsa_tnv_data_{n}.json').read_text()) for n in [1,2]]
URL='https://www.jobsandskills.gov.au/sites/default/files/2026-08/total_new_vacancies_may_2026.xlsx'
M='http://schemas.openxmlformats.org/spreadsheetml/2006/main'


def workbook(moved=False):
 def text(ref,v):return f'<c r="{ref}" t="inlineStr"><is><t>{v}</t></is></c>'
 output=io.BytesIO();sheets=C[0]['workbook_sheets']
 with ZipFile(output,'w') as z:
  z.writestr('xl/workbook.xml',f'<workbook xmlns="{M}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'+''.join(f'<sheet name="{s}" sheetId="{i}" r:id="r{i}"/>' for i,s in enumerate(sheets,1))+'</sheets></workbook>')
  z.writestr('xl/_rels/workbook.xml.rels','<Relationships>'+''.join(f'<Relationship Id="r{i}" Target="worksheets/sheet{i}.xml"/>' for i in range(1,7))+'</Relationships>')
  for i,sheet in enumerate(sheets,1):
   rows='<row r="2">'+text('H2','Fictional publisher navigation')+'</row><row r="5">'+text('A5','Fictional publication caveat')+'</row>'
   if sheet in ['Data_1','Data_2']:
    n=int(sheet[-1])-1;row=6 if moved else 7
    rows+=f'<row r="{row}">'+''.join(text(f'{chr(65+j)}{row}',v) for j,v in enumerate(C[n]['dimension_headers']))+'</row>'
    for r,amount in [(8,'0'),(9,None)]:
     values=['sa4','001','Fictional region','46143'] if n==0 else ['46143','0','total','Fictional total']
     rows+=f'<row r="{r}">'+''.join(text(f'{chr(65+j)}{r}',v) for j,v in enumerate(values))+(f'<c r="E{r}"><v>{amount}</v></c>' if amount is not None else '')+'</row>'
   z.writestr(f'xl/worksheets/sheet{i}.xml',f'<worksheet xmlns="{M}"><sheetData>{rows}</sheetData></worksheet>')
 return output.getvalue()


class TnvTests(unittest.TestCase):
 def test_offset_headers_null_measure_zero_codes_and_all_preamble_survive(self):
  body=workbook();keys=[]
  with tempfile.TemporaryDirectory() as root:
   for i,prepare in enumerate([regions,occupations]):
    result=prepare(C[i],body,URL,Path(root)/str(i));p=Path(result['manifest']).parent;frame=pl.read_parquet(p/'records.parquet');context=pl.read_parquet(p/'context.parquet')
    self.assertEqual(frame.height,2);self.assertEqual(set(frame['TnvText']),{'0',None});self.assertEqual(set(frame['DateSerialText']),{'46143'})
    self.assertEqual(set(frame['RegionCode' if i==0 else 'OccupationCode']),{'001' if i==0 else '0'})
    self.assertEqual(set(context['Sheet']),set(C[i]['workbook_sheets']));self.assertIn('Fictional publication caveat',context['ValueText'].to_list())
    missing=frame.filter(pl.col('TnvText').is_null())['SourceRecordJson'][0];self.assertFalse(json.loads(missing)[4]['present'])
    self.assertEqual(Path(result['original']).read_bytes(),body);keys.append(set(frame['SourceKey']));self.assertTrue(prepare(C[i],body,URL,Path(root)/str(i))['replayed'])
  self.assertFalse(keys[0]&keys[1])
 def test_moved_header_holds_completion_and_keeps_original(self):
  with tempfile.TemporaryDirectory() as root:
   with self.assertRaisesRegex(ValueError,'Exact source header row required'):regions(C[0],workbook(moved=True),URL,root)
   self.assertEqual(len(list(Path(root).glob('originals/*/*.xlsx'))),1);self.assertFalse((Path(root)/'batches').exists())
 def test_sibling_contract_is_rejected_before_writing(self):
  with tempfile.TemporaryDirectory() as root:
   with self.assertRaisesRegex(ValueError,'Exact independent'):regions(C[1],workbook(),URL,root)
   self.assertEqual(list(Path(root).iterdir()),[])


if __name__=='__main__':unittest.main()
