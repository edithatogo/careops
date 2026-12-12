# SPDX-License-Identifier: Apache-2.0
import io,json,sys,tempfile,unittest
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_STORED
import polars as pl
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from ppg_bronze_jsa_osl_anzsco2022 import prepare as anzsco
from ppg_bronze_jsa_osl_osca2024 import prepare as osca
from test_bronze_jsa_osl_unit import workbook as unit_workbook
ROOT=Path(__file__).resolve().parents[1]
C=[json.loads((ROOT/f'config/bronze/jsa_osl_6digit_{s}.json').read_text()) for s in ['anzsco2022','osca2024']]
URL='https://www.jobsandskills.gov.au/sites/default/files/2026-10/2026_occupation_shortage_list_-_6_digit_anzsco_and_osca.xlsx'
M='http://schemas.openxmlformats.org/spreadsheetml/2006/main'

def workbook():
 def text(ref,value):return f'<c r="{ref}" t="inlineStr"><is><t>{value}</t></is></c>'
 def sheet(i):
  classification=['ANZSCO 2022','OSCA 2024'][i];rows=f'<row r="5">{text("A5",f"2026 Occupational Shortage List ({classification})")}</row><row r="7">{text("C7","2026 National Rating")}</row>'
  rows+='<row r="8">'+''.join(text(f'{chr(65+j)}8',v) for j,v in enumerate(C[i]['dimension_headers']))+'</row>'
  for number,code in [(9,'001111'),(10,'111111')]:
   values=[code,'Fictional occupation','NS',['Clear','Mixed'][i],'1','1'];rows+=f'<row r="{number}">'+''.join(text(f'{chr(65+j)}{number}',v) for j,v in enumerate(values))+'</row>'
  return f'<worksheet xmlns="{M}"><sheetData>{rows}</sheetData></worksheet>'.encode()
 def _fixed_zipinfo(name):
     zi = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
     zi.compress_type = ZIP_STORED
     return zi

 output=io.BytesIO()
 with ZipFile(io.BytesIO(unit_workbook())) as source,ZipFile(output,'w') as target:
  for name in source.namelist():
   data=source.read(name)
   if name=='xl/workbook.xml':data=data.replace(b'2026 Unit group Shortage List',b'2026 OSL (ANZSCO 2022)').replace(b'</sheets>',b'<sheet name="2026 OSL (OSCA 2024)" sheetId="3" r:id="r3"/></sheets>')
   if name=='xl/_rels/workbook.xml.rels':data=data.replace(b'</Relationships>',b'<Relationship Id="r3" Target="worksheets/sheet3.xml"/></Relationships>')
   if name=='xl/worksheets/sheet2.xml':data=sheet(0)
   target.writestr(_fixed_zipinfo(name),data)
  target.writestr(_fixed_zipinfo('xl/worksheets/sheet3.xml'),sheet(1))
 return output.getvalue()

class SixTests(unittest.TestCase):
 def test_source_classifications_values_and_full_list_payloads_are_independent(self):
  keys=[]
  with tempfile.TemporaryDirectory() as root:
   for i,prepare in enumerate([anzsco,osca]):
    r=prepare(C[i],workbook(),URL,Path(root)/str(i));p=Path(r['manifest']).parent;frame=pl.read_parquet(p/'records.parquet');rows=json.loads(Path(r['list_payload']).read_text())
    self.assertEqual(frame.height,2);self.assertEqual(set(frame['OccupationCode']),{'001111','111111'});self.assertEqual({x['Classification'] for x in rows},{['ANZSCO 2022','OSCA 2024'][i]});self.assertEqual({x['ConfidenceLabelJson'] for x in rows},{['"Clear"','"Mixed"'][i]});self.assertEqual({x['SourceKey'] for x in rows},set(frame['SourceKey']));self.assertEqual(set(pl.read_parquet(p/'context.parquet')['Sheet']),{'Contents','2026 OSL (ANZSCO 2022)','2026 OSL (OSCA 2024)'})
    keys.append({x['ObservationKey'] for x in rows});self.assertTrue(prepare(C[i],workbook(),URL,Path(root)/str(i))['replayed'])
  self.assertFalse(keys[0]&keys[1])
 def test_sibling_contracts_are_rejected_before_writing(self):
  with tempfile.TemporaryDirectory() as root:
   for i,prepare in enumerate([anzsco,osca]):
    with self.assertRaisesRegex(ValueError,'Exact independent'):prepare(C[1-i],workbook(),URL,root)
   self.assertEqual(list(Path(root).iterdir()),[])
if __name__=='__main__':unittest.main()
