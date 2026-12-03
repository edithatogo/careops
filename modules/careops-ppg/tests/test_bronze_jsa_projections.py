# SPDX-License-Identifier: Apache-2.0
import io,json,sys,tempfile,unittest,importlib
from pathlib import Path
from zipfile import ZipFile
from xml.sax.saxutils import escape
import polars as pl
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
ROOT=Path(__file__).resolve().parents[1]
CAT=json.loads((ROOT/'config/bronze/dataset-contracts.json').read_text())
P=next(d for d in CAT['datasets'] if d['dataset_id']=='jsa_employment_projections')
C=[json.loads((ROOT/('config/bronze/'+d['dataset_id']+'.json')).read_text()) for d in P['table_datasets']]
URL=P['source']['download_url'];M='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
FORMATS={'year':2025,'month':'May','start_year':2025,'mid_year':2030,'end_year':2035,'start_serial':'45778','mid_serial':'47604','end_serial':'49430'}

def workbook(wrong=False,unknown_footer=False):
 def text(ref,v):return f'<c r="{ref}" t="inlineStr"><is><t>{escape(v)}</t></is></c>'
 output=io.BytesIO();sheets=P['source']['sheets']
 with ZipFile(output,'w') as z:
  z.writestr('xl/workbook.xml',f'<workbook xmlns="{M}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'+''.join(f'<sheet name="{escape(s)}" sheetId="{i}" r:id="r{i}"/>' for i,s in enumerate(sheets,1))+'</sheets></workbook>')
  z.writestr('xl/_rels/workbook.xml.rels','<Relationships>'+''.join(f'<Relationship Id="r{i}" Target="worksheets/sheet{i}.xml"/>' for i in range(1,9))+'</Relationships>')
  for i,s in enumerate(sheets,1):
   rows={2:[text('P2','Fictional publisher navigation')]}
   if i>2:
    c=C[i-3]
    for ref,v in c['required_title_cells'].items():
     r=int(''.join(ch for ch in ref if ch.isdigit()));rows.setdefault(r,[]).append(text(ref,('WRONG' if wrong and ref=='A6' else v.format(**FORMATS))))
    rows[9]=[text(f'{chr(65+j)}9',v.format(**FORMATS)) for j,v in enumerate(c['dimension_headers']) if v is not None]
    for r,label in [(10,'Fictional category'),(11,'Total')]:
     values=[]
     for col in range(1,len(c['dimension_headers'])+1):
      ref=f'{chr(64+col)}{r}'
      if col==c['label_column']:values.append(text(ref,label))
      elif col>=c['measure_start_column']:values.append(f'<c r="{ref}"><v>0.123456789012345678901</v></c>')
     rows[r]=values
    rows[13]=[text('A13','Unknown new publisher note' if unknown_footer else '1. Skill levels fictional publisher caveat')]
   z.writestr(f'xl/worksheets/sheet{i}.xml',f'<worksheet xmlns="{M}"><sheetData>'+''.join(f'<row r="{r}">{"".join(v)}</row>' for r,v in sorted(rows.items()))+'</sheetData></worksheet>')
 return output.getvalue()

class ProjectionTests(unittest.TestCase):
 def test_all_six_grains_totals_exact_numbers_headers_and_footnotes_survive(self):
  body=workbook();keys=[]
  with tempfile.TemporaryDirectory() as root:
   for i,c in enumerate(C,1):
    prepare=importlib.import_module(f'ppg_bronze_jsa_projection_table{i}').prepare;r=prepare(c,body,URL,Path(root)/str(i));p=Path(r['manifest']).parent;frame=pl.read_parquet(p/'records.parquet');context=pl.read_parquet(p/'context.parquet');m=json.loads(Path(r['manifest']).read_text())
    self.assertEqual(frame.height,2);self.assertEqual(set(frame[f'Column{c["label_column"]}Text']),{'Fictional category','Total'});self.assertEqual(set(frame[f'Column{c["measure_start_column"]}Text']),{'0.123456789012345678901'});self.assertEqual(set(context['Sheet']),set(P['source']['sheets']));self.assertIn('1. Skill levels fictional publisher caveat',context['ValueText'].to_list());self.assertEqual(m['reference_window'],{'start':'2025-05-01','end':'2035-05-01'});self.assertIsNone(m['release_month']);self.assertEqual(Path(r['original']).read_bytes(),body);keys.append(set(frame['SourceKey']));self.assertTrue(prepare(c,body,URL,Path(root)/str(i))['replayed'])
   self.assertEqual(len(set.union(*keys)),12)
 def test_changed_source_title_is_held_with_original_retained(self):
  prepare=importlib.import_module('ppg_bronze_jsa_projection_table1').prepare
  with tempfile.TemporaryDirectory() as root:
   with self.assertRaisesRegex(ValueError,'Publisher year/classification title changed'):prepare(C[0],workbook(wrong=True),URL,root)
   self.assertEqual(len(list(Path(root).glob('originals/*/*.xlsx'))),1);self.assertFalse((Path(root)/'batches').exists())
 def test_cached_reference_window_cannot_be_relabelled(self):
  prepare=importlib.import_module('ppg_bronze_jsa_projection_table1').prepare;body=workbook()
  with tempfile.TemporaryDirectory() as root:
   result=prepare(C[0],body,URL,root);path=Path(result['manifest']);m=json.loads(path.read_text());m['reference_window']['end']='2034-05-01';path.write_text(json.dumps(m))
   with self.assertRaisesRegex(ValueError,'Projection manifest reference window drift'):prepare(C[0],body,URL,root)
 def test_unknown_footer_cannot_become_a_null_valued_state_record(self):
  prepare=importlib.import_module('ppg_bronze_jsa_projection_table4').prepare
  with tempfile.TemporaryDirectory() as root:
   with self.assertRaisesRegex(ValueError,'Unqualified empty projection row or footer'):prepare(C[3],workbook(unknown_footer=True),URL,root)
   self.assertEqual(len(list(Path(root).glob('originals/*/*.xlsx'))),1);self.assertFalse((Path(root)/'batches').exists())
 def test_sibling_contract_is_rejected_before_output(self):
  prepare=importlib.import_module('ppg_bronze_jsa_projection_table1').prepare
  with tempfile.TemporaryDirectory() as root:
   with self.assertRaisesRegex(ValueError,'Exact independent'):prepare(C[1],workbook(),URL,root)
   self.assertEqual(list(Path(root).iterdir()),[])
if __name__=='__main__':unittest.main()
