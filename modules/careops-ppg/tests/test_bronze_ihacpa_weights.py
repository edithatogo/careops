"""Source fidelity and independent-recovery behavior, without native mutations.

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
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import ppg_bronze_ihacpa_weights as intake


def contract():
    c = json.loads(Path('config/bronze/ihacpa_nwau_weights_emergency_udg.json').read_text())
    c['required_header_cells'] = {'B6': 'UDG V1.3', 'C6': 'Description', 'D6': 'Price weight'}
    c['qualified_footer_texts'] = ['Source note: Nil is not zero']
    return c


def workbook(c, *, value='0.39579999999999999', duplicate=False, footer=None, header='UDG V1.3', extra_sheet=False, macro=False):
    ns = intake.NS['m']; relns = 'http://schemas.openxmlformats.org/package/2006/relationships'
    def cell(row, col, text, kind='inlineStr', formula=None):
        e = ET.SubElement(row, '{'+ns+'}c', r=col+row.attrib['r'], t=kind, s='0')
        if formula is not None: ET.SubElement(e, '{'+ns+'}f').text = formula
        if kind == 'inlineStr': ET.SubElement(ET.SubElement(e, '{'+ns+'}is'), '{'+ns+'}t').text = text
        elif text is not None: ET.SubElement(e, '{'+ns+'}v').text = text
    out = io.BytesIO()
    with ZipFile(out, 'w') as z:
        wb = ET.Element('{'+ns+'}workbook'); sheets = ET.SubElement(wb, '{'+ns+'}sheets'); relations = ET.Element('{'+relns+'}Relationships')
        for i, name in enumerate(c['workbook_sheets'] + (['Unexpected'] if extra_sheet else []), 1):
            ET.SubElement(sheets, '{'+ns+'}sheet', {'name':name, 'sheetId':str(i), intake.REL:'r'+str(i)})
            ET.SubElement(relations, '{'+relns+'}Relationship', Id='r'+str(i), Target='worksheets/sheet'+str(i)+'.xml')
            tree = ET.Element('{'+ns+'}worksheet'); data = ET.SubElement(tree, '{'+ns+'}sheetData')
            if name == c['data_sheet']:
                h = ET.SubElement(data, '{'+ns+'}row', r='6')
                for col, text in [('B',header),('C','Description'),('D','Price weight')]: cell(h,col,text)
                for n in ([7, 8] if duplicate else [7]):
                    r = ET.SubElement(data, '{'+ns+'}row', r=str(n));cell(r,'B','UDG01');cell(r,'C','Adm_T1');cell(r,'D',value,'n', '1/3')
                r = ET.SubElement(data, '{'+ns+'}row', r='10');cell(r,'B',footer or 'Source note: Nil is not zero')
                # A source explicit empty and a styled blank remain distinct.
                cell(r,'C','');cell(r,'D',None,'n')
            else:
                r=ET.SubElement(data,'{'+ns+'}row',r='1');cell(r,'B','Other sheet context')
            z.writestr('xl/worksheets/sheet'+str(i)+'.xml', ET.tostring(tree))
        z.writestr('xl/workbook.xml', ET.tostring(wb));z.writestr('xl/_rels/workbook.xml.rels', ET.tostring(relations))
        z.writestr('xl/styles.xml','<styleSheet xmlns="'+ns+'"><cellXfs><xf numFmtId="0"/></cellXfs></styleSheet>')
        if macro: z.writestr('xl/vbaProject.bin', b'Never executed')
    return out.getvalue()


class WeightCaptureTests(unittest.TestCase):
    def test_all_source_values_duplicates_context_and_cached_replay(self):
        c=contract();body=workbook(c,duplicate=True)
        with tempfile.TemporaryDirectory() as root:
            out=intake.prepare(c,body,root);m=json.loads(Path(out['manifest']).read_text());base=Path(out['manifest']).parent
            self.assertEqual(Path(out['original']).read_bytes(),body)
            rows=pl.read_parquet(base/'records.parquet').to_dicts();self.assertEqual(len(rows),2)
            self.assertEqual({r['WeightText'] for r in rows},{'0.39579999999999999'})
            self.assertEqual({r['DuplicateOccurrence'] for r in rows},{0,1})
            self.assertEqual(len({r['SourceKey'] for r in rows}),2)
            payload=json.loads(rows[0]['SourceRecordJson']);self.assertIn('1/3',payload[-1]['formula_xml'])
            context=pl.read_parquet(base/'context.parquet');self.assertEqual(set(context['SourceSheet']),set(c['workbook_sheets']))
            blank=context.filter((pl.col('CellAddress')=='D10') & (pl.col('SourceSheet')==c['data_sheet'])).to_dicts()[0]
            self.assertIsNone(blank['RawValue']);self.assertIn('D10',blank['CellXml'])
            self.assertFalse(m['native_verified']);self.assertFalse(m['formulas_executed'])
            self.assertTrue(intake.prepare(c,body,root)['replayed'])
            self.assertEqual(json.loads(Path(out['list_payload']).read_text()),[{k:v for k,v in r.items() if k not in {'DatasetId','DuplicateOccurrence'}} for r in rows])

    def test_nine_literal_scopes_and_source_changed_batch_preserve_history(self):
        self.assertEqual(len(intake.DATASETS),9)
        for ident in intake.DATASETS:
            c=json.loads(Path('config/bronze/'+ident+'.json').read_text());self.assertEqual(intake.validate(c)[0],ident)
        c=contract()
        with tempfile.TemporaryDirectory() as root:
            first=intake.prepare(c,workbook(c),root);second=intake.prepare(c,workbook(c,value='Nil'),root)
            self.assertNotEqual(first['batch_id'],second['batch_id']);self.assertTrue(Path(first['manifest']).exists())
            self.assertEqual(pl.read_parquet(Path(second['manifest']).parent/'records.parquet')['WeightText'][0],'Nil')
            c['dataset_id']='ihacpa_nwau_weights';c['flow_name']='bronze_ihacpa_nwau_weights_intake'
            with self.assertRaises(ValueError):intake.prepare(c,workbook(contract()),root)

    def test_schema_footer_and_macro_holds_preserve_originals(self):
        c=contract()
        for kwargs in [{'header':'Changed classification'}, {'footer':'Unknown new footer'}, {'extra_sheet':True}, {'macro':True}]:
            with self.subTest(kwargs=kwargs),tempfile.TemporaryDirectory() as root:
                body=workbook(c,**kwargs)
                with self.assertRaises(ValueError):intake.prepare(c,body,root)
                originals=list((Path(root)/'originals').glob('*/*'));self.assertEqual(len(originals),1);self.assertEqual(originals[0].read_bytes(),body)
                self.assertFalse(list((Path(root)/'batches').glob('*/manifest.json')))

    def test_cached_artifact_drift_is_held(self):
        c=contract();body=workbook(c)
        with tempfile.TemporaryDirectory() as root:
            out=intake.prepare(c,body,root);Path(out['list_payload']).write_text('[]')
            with self.assertRaisesRegex(ValueError,'artifact drift'):intake.prepare(c,body,root)

    def test_conditional_replay_failed_refresh_and_exclusive_lock(self):
        c=contract();body=workbook(c);http={'status':200,'sha256':intake.digest(body),'etag':'"source"','url':c['download_url']}
        with tempfile.TemporaryDirectory() as root:
            with patch.object(intake,'fetch',return_value=(body,http)):first=intake.acquire(c,root)
            with patch.object(intake,'fetch',return_value=(None,{'status':304})) as get:
                replay=intake.acquire(c,root);self.assertTrue(replay['replayed']);self.assertEqual(get.call_args.args[2],{'If-None-Match':'"source"'})
            with patch.object(intake,'fetch',return_value=(workbook(c,header='Drift'),http)):
                with self.assertRaises(ValueError):intake.acquire(c,root)
            state=json.loads((Path(root)/'state/acquisition.json').read_text());self.assertIn('refresh_pending',state);self.assertEqual(state['capture']['prepared']['batch_id'],first['batch_id'])
            lock=Path(root)/'acquisition.lock';lock.write_text('Other active owner')
            with self.assertRaises(FileExistsError):intake.acquire(c,root)
            self.assertEqual(lock.read_text(),'Other active owner')


if __name__ == '__main__': unittest.main()
