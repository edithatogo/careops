# SPDX-License-Identifier: Apache-2.0
import io,json,sys,tempfile,unittest
from pathlib import Path
from zipfile import ZipFile
import polars as pl
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from ppg_bronze_jsa_osl_unit import prepare
from ppg_bronze_jsa_ivi4 import select_release
from ppg_bronze_jsa_osl_unit_flow import build
C=json.loads((Path(__file__).resolve().parents[1]/'config/bronze/jsa_osl_unit_group.json').read_text())
M='http://schemas.openxmlformats.org/spreadsheetml/2006/main'

def url(year=2026,revision=''):return f'https://www.jobsandskills.gov.au/sites/default/files/{year}-10/{year}'+C['annual_filename_suffix']+revision+'.xlsx'
def workbook(year=2026,classification='2022'):
 def text(ref,value):return f'<c r="{ref}" t="inlineStr"><is><t>{value}</t></is></c>'
 output=io.BytesIO()
 with ZipFile(output,'w') as z:
  z.writestr('xl/workbook.xml',f'<workbook xmlns="{M}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Contents" sheetId="1" r:id="r1"/><sheet name="{year} Unit group Shortage List" sheetId="2" r:id="r2"/></sheets></workbook>')
  z.writestr('xl/_rels/workbook.xml.rels','<Relationships><Relationship Id="r1" Target="worksheets/sheet1.xml"/><Relationship Id="r2" Target="worksheets/sheet2.xml"/></Relationships>')
  z.writestr('xl/worksheets/sheet1.xml',f'<worksheet xmlns="{M}"><sheetData><row r="1">{text("A1","Fictional publisher terms")}</row></sheetData></worksheet>')
  rows=f'<row r="5">{text("A5",f"{year} Unit group Shortage List (ANZSCO {classification})")}</row><row r="7">{text("C7",f"{year} National Rating")}</row>'
  rows+='<row r="8">'+''.join(text(f'{chr(65+i)}8',v) for i,v in enumerate(C['dimension_headers']))+'</row>'
  for row,code,driver in [(9,'0011',None),(10,'1111','Published driver')]:
   values=[code,'Fictional occupation','NS',driver,'1','1'];rows+=f'<row r="{row}">'+''.join(text(f'{chr(65+i)}{row}',v) for i,v in enumerate(values) if v is not None)+'</row>'
  z.writestr('xl/worksheets/sheet2.xml',f'<worksheet xmlns="{M}"><sheetData>{rows}</sheetData></worksheet>')
 return output.getvalue()

class OslTests(unittest.TestCase):
 def test_annual_years_exact_values_and_full_list_payload(self):
  for year in [2026,2027]:
   with tempfile.TemporaryDirectory() as root:
    body=workbook(year);result=prepare(C,body,url(year),root);m=json.loads(Path(result['manifest']).read_text());frame=pl.read_parquet(Path(result['manifest']).parent/'records.parquet');rows=json.loads(Path(result['list_payload']).read_text())
    self.assertEqual(m['release_year'],year);self.assertIsNone(m['release_month']);self.assertEqual(frame.height,2);self.assertEqual(set(frame['GroupCode']),{'0011','1111'});self.assertEqual({r['RatingYear'] for r in rows},{year});self.assertEqual({r['ShortageDriverJson'] for r in rows},{'null','"Published driver"'});self.assertEqual({r['SourceKey'] for r in rows},set(frame['SourceKey']));self.assertEqual(len({r['ObservationKey'] for r in rows}),2)
    self.assertTrue(prepare(C,body,url(year),root)['replayed'])
 def test_cached_manifest_cannot_relabel_rating_year(self):
  with tempfile.TemporaryDirectory() as root:
   body=workbook();result=prepare(C,body,url(),root);path=Path(result['manifest']);manifest=json.loads(path.read_text());manifest['release_year']=2027;path.write_text(json.dumps(manifest))
   with self.assertRaisesRegex(ValueError,'Annual manifest year drift'):prepare(C,body,url(),root)
 def test_wrong_edition_or_year_holds_completion_retaining_original(self):
  for body,source in [(workbook(classification='2026'),url()),(workbook(),url(2027))]:
   with tempfile.TemporaryDirectory() as root:
    with self.assertRaises(ValueError):prepare(C,body,source,root)
    self.assertEqual(len(list(Path(root).glob('originals/*/*.xlsx'))),1);self.assertFalse((Path(root)/'batches').exists())
 def test_discovery_latest_year_and_ambiguous_revision(self):
  self.assertEqual(select_release(C,f'<a href="{url()}">old</a><a href="{url(2027)}">new</a>'.encode()),url(2027))
  with self.assertRaisesRegex(ValueError,'Ambiguous'):select_release(C,f'<a href="{url()}">one</a><a href="{url(revision="_0")}">two</a>'.encode())
 def test_flow_has_scoped_annual_source_and_no_human_delivery(self):
  b={'listId':'00000000-0000-0000-0000-000000000001','site':'https://fictional.invalid','sitePath':'/sites/fake','libraryFolder':'/sites/fake/osl','sharepoint':{'id':'/providers/Microsoft.PowerApps/apis/shared_sharepointonline','source':'Embedded','connectionName':'fictional'}}
  props=build(C,b)['properties'];text=json.dumps(props);self.assertEqual(props['displayName'],C['flow_name']);self.assertEqual(props['state'],'Stopped');self.assertFalse(props['flowFailureAlertSubscribed']);self.assertIn(C['annual_filename_suffix'],text);self.assertNotIn('GetFileContent',text)
if __name__=='__main__':unittest.main()
