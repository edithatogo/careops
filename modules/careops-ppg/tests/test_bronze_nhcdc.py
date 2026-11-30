"""NHCDC XLSM source fidelity and per-table recovery without native writes.

SPDX-License-Identifier: Apache-2.0
"""
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile
import xml.etree.ElementTree as ET

import polars as pl
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import ppg_bronze_nhcdc as intake


def contract(dataset=None):
    dataset=dataset or next(iter(intake.TABLES))
    c=json.loads(Path('config/bronze/'+dataset+'.json').read_text())
    c['required_title_cells']={'A1':'Appendix context for '+c['data_sheet']}
    return c


def workbook(c,*,extra_macro=False,missing_macro=False,title_drift=False,extra_sheet=False):
    ns=intake.NS['m'];rel='http://schemas.openxmlformats.org/package/2006/relationships';out=io.BytesIO()
    def cell(row,address,text,kind='inlineStr',formula=None):
        e=ET.SubElement(row,'{'+ns+'}c',r=address,t=kind,s='0')
        if formula is not None:ET.SubElement(e,'{'+ns+'}f').text=formula
        if kind=='inlineStr':ET.SubElement(ET.SubElement(e,'{'+ns+'}is'),'{'+ns+'}t').text=text
        elif text is not None:ET.SubElement(e,'{'+ns+'}v').text=text
    with ZipFile(out,'w') as z:
        wb=ET.Element('{'+ns+'}workbook');sheets=ET.SubElement(wb,'{'+ns+'}sheets');relations=ET.Element('{'+rel+'}Relationships')
        for i,name in enumerate(c['sheets']+(['Unexpected'] if extra_sheet else []),1):
            ET.SubElement(sheets,'{'+ns+'}sheet',{'name':name,'sheetId':str(i),intake.REL:'r'+str(i)})
            ET.SubElement(relations,'{'+rel+'}Relationship',Id='r'+str(i),Target='worksheets/sheet'+str(i)+'.xml',Type='http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet')
            tree=ET.Element('{'+ns+'}worksheet');data=ET.SubElement(tree,'{'+ns+'}sheetData');r=ET.SubElement(data,'{'+ns+'}row',r='1')
            title='Appendix context for '+name
            if title_drift and name==c['data_sheet']:title='Appendix changed period/classification'
            cell(r,'A1',title)
            r=ET.SubElement(data,'{'+ns+'}row',r='2',hidden='1');cell(r,'B2','0','s');cell(r,'C2','1.2300000000000001','n','1+1');cell(r,'D2',None,'n');cell(r,'E2','');cell(r,'G2','Nil')
            merges=ET.SubElement(tree,'{'+ns+'}mergeCells');ET.SubElement(merges,'{'+ns+'}mergeCell',ref='B2:B3')
            z.writestr('xl/worksheets/sheet'+str(i)+'.xml',ET.tostring(tree))
        z.writestr('xl/workbook.xml',ET.tostring(wb));z.writestr('xl/_rels/workbook.xml.rels',ET.tostring(relations))
        z.writestr('xl/sharedStrings.xml','<sst xmlns="'+ns+'"><si><t>0001</t></si></sst>')
        z.writestr('xl/styles.xml','<styleSheet xmlns="'+ns+'"><cellXfs><xf numFmtId="0"/></cellXfs></styleSheet>')
        if not missing_macro:z.writestr('xl/vbaProject.bin',b'Inert source macro bytes; never executed')
        if extra_macro:z.writestr('xl/vbaProjectSignature.bin',b'Unqualified extra binary part')
    return out.getvalue()


class NhcdcTests(unittest.TestCase):
    def test_readonly_worker_verifier_never_recreates_source_or_artifacts(self):
        c=contract()
        with tempfile.TemporaryDirectory() as root:
            result=intake.prepare(c,workbook(c),root)
            before={str(p):intake.file_sha(p) for p in Path(root).rglob('*') if p.is_file()}
            with patch.object(intake,'immutable',side_effect=AssertionError('No writes permitted')):
                self.assertEqual(intake.verify_batch(c,result['manifest'],root)['batch_id'],result['batch_id'])
            self.assertEqual(before,{str(p):intake.file_sha(p) for p in Path(root).rglob('*') if p.is_file()})
            with self.assertRaisesRegex(ValueError,'independent batch'):
                intake.verify_batch(c,result['manifest'],str(Path(root)/'other'))

    def test_selected_table_all_cells_full_original_context_and_inert_macro(self):
        c=contract();body=workbook(c)
        with tempfile.TemporaryDirectory() as root:
            result=intake.prepare(c,body,root);m=json.loads(Path(result['manifest']).read_text());base=Path(result['manifest']).parent
            self.assertEqual(Path(result['original']).read_bytes(),body);self.assertEqual(m['row_count'],6);self.assertEqual(m['sheet_count'],25)
            frame=pl.read_parquet(base/m['record_parts'][0]['name']);self.assertEqual(set(frame['SourceSheet']),{c['data_sheet']})
            rows={r['CellAddress']:r for r in frame.to_dicts()};self.assertEqual(rows['B2']['ValueText'],'0001');self.assertEqual(rows['B2']['RawValue'],'0')
            self.assertEqual(rows['C2']['RawValue'],'1.2300000000000001');self.assertIn('1+1',rows['C2']['FormulaXml'])
            self.assertFalse(rows['D2']['ValuePresent']);self.assertIsNone(rows['D2']['ValueText']);self.assertEqual(rows['E2']['ValueText'],'');self.assertNotIn('F2',rows)
            self.assertEqual(rows['G2']['ValueText'],'Nil');self.assertIn('hidden',rows['C2']['RowAttributesJson'])
            context=pl.read_parquet(base/m['context_parts'][0]['name']);other=context.filter(pl.col('Kind')=='other_worksheet_xml');self.assertEqual(len(set(other['SourceSheet'])),24)
            self.assertTrue(context.filter(pl.col('Kind')=='worksheet_context')['ContextXml'].str.contains('B2:B3').any())
            self.assertTrue(m['macro_present']);self.assertEqual(m['macro_parts'][0]['sha256'],intake.digest(b'Inert source macro bytes; never executed'))
            for key in ['macros_executed','formulas_executed','external_links_followed','native_verified']:self.assertFalse(m[key])
            self.assertTrue(intake.prepare(c,body,root)['replayed'])

    def test_twenty_four_independent_scopes_and_same_original_is_not_a_union(self):
        self.assertEqual(len(intake.TABLES),24)
        for dataset in intake.TABLES:self.assertEqual(intake.validate(contract(dataset))[0],dataset)
        first=contract();second=contract(list(intake.TABLES)[1]);body=workbook(first)
        with tempfile.TemporaryDirectory() as root:
            a=intake.prepare(first,body,Path(root)/'first');b=intake.prepare(second,body,Path(root)/'second')
            self.assertNotEqual(a['batch_id'],b['batch_id']);self.assertEqual(a['row_count'],b['row_count'])
            for c,out in [(first,a),(second,b)]:
                m=json.loads(Path(out['manifest']).read_text());f=pl.read_parquet(Path(out['manifest']).parent/m['record_parts'][0]['name']);self.assertEqual(set(f['DatasetId']),{c['dataset_id']});self.assertEqual(set(f['SourceSheet']),{c['data_sheet']})

    def test_changed_source_schema_or_macro_package_is_held_with_original(self):
        c=contract()
        for kwargs in [{'extra_macro':True},{'missing_macro':True},{'extra_sheet':True},{'title_drift':True}]:
            with self.subTest(kwargs=kwargs),tempfile.TemporaryDirectory() as root:
                body=workbook(c,**kwargs)
                with self.assertRaises(ValueError):intake.prepare(c,body,root)
                originals=list((Path(root)/'originals').glob('*/*'));self.assertEqual(len(originals),1);self.assertEqual(originals[0].read_bytes(),body)
                self.assertFalse(list((Path(root)/'batches').glob('*/manifest.json')))

    def test_cached_output_drift_refuses_repair(self):
        c=contract();body=workbook(c)
        with tempfile.TemporaryDirectory() as root:
            result=intake.prepare(c,body,root);m=json.loads(Path(result['manifest']).read_text());part=Path(result['manifest']).parent/m['record_parts'][0]['name'];part.write_bytes(b'Corrupt cached Parquet')
            with self.assertRaisesRegex(ValueError,'artifact drift'):intake.prepare(c,body,root)

    def test_conditional_replay_failed_refresh_and_other_lock_preservation(self):
        c=contract();body=workbook(c);http={'status':200,'sha256':intake.digest(body),'url':c['download_url'],'etag':'"source"'}
        with tempfile.TemporaryDirectory() as root:
            with patch.object(intake,'fetch',return_value=(body,http)):first=intake.acquire(c,root)
            with patch.object(intake,'fetch',return_value=(None,{'status':304})) as get:
                result=intake.acquire(c,root);self.assertTrue(result['replayed']);self.assertEqual(get.call_args.args[2],{'If-None-Match':'"source"'})
            with patch.object(intake,'fetch',return_value=(workbook(c,title_drift=True),http)):
                with self.assertRaises(ValueError):intake.acquire(c,root)
            state=json.loads((Path(root)/'state/acquisition.json').read_text());self.assertIn('refresh_pending',state);self.assertEqual(state['capture']['prepared']['batch_id'],first['batch_id'])
            lock=Path(root)/'acquisition.lock';lock.write_text('Other owner')
            with self.assertRaises(FileExistsError):intake.acquire(c,root)
            self.assertEqual(lock.read_text(),'Other owner')


if __name__=='__main__':unittest.main()
