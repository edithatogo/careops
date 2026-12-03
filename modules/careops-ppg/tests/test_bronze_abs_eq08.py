"""EQ08 source/date/vintage fidelity and independent replay/recovery.

SPDX-License-Identifier: Apache-2.0
"""
from datetime import date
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
import ppg_bronze_abs_eq08 as intake

URL='https://www.abs.gov.au/statistics/labour/employment-and-unemployment/labour-force-australia-detailed/mar-2026/EQ08.xlsx'


def contract():return json.loads(Path('config/bronze/abs_lfs_occupation_quarterly.json').read_text())


def workbook(c,*,date1904=False,duplicate=False,wrong_header=False,extra_column=False,macro=False,bad_date=False):
    ns=intake.NS['m'];package='http://schemas.openxmlformats.org/package/2006/relationships';out=io.BytesIO()
    def cell(row,col,text,kind='inlineStr',formula=None):
        e=ET.SubElement(row,'{'+ns+'}c',r=col+row.attrib['r'],t=kind,s='0')
        if formula is not None:ET.SubElement(e,'{'+ns+'}f').text=formula
        if kind=='inlineStr':ET.SubElement(ET.SubElement(e,'{'+ns+'}is'),'{'+ns+'}t').text=text
        elif text is not None:ET.SubElement(e,'{'+ns+'}v').text=text
    with ZipFile(out,'w') as z:
        wb=ET.Element('{'+ns+'}workbook');ET.SubElement(wb,'{'+ns+'}workbookPr',date1904='1' if date1904 else '0');sheets=ET.SubElement(wb,'{'+ns+'}sheets');rels=ET.Element('{'+package+'}Relationships')
        for i,name in enumerate(c['sheets'],1):
            ET.SubElement(sheets,'{'+ns+'}sheet',{'name':name,'sheetId':str(i),intake.REL:'r'+str(i)})
            ET.SubElement(rels,'{'+package+'}Relationship',Id='r'+str(i),Target='worksheets/sheet'+str(i)+'.xml',Type='http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet')
            tree=ET.Element('{'+ns+'}worksheet');data=ET.SubElement(tree,'{'+ns+'}sheetData')
            if name=='Data 1':
                for n,text in [(1,'Australian Bureau of Statistics'),(2,c['required_table_title']),(3,'Publisher release text')]:r=ET.SubElement(data,'{'+ns+'}row',r=str(n));cell(r,'A',text)
                r=ET.SubElement(data,'{'+ns+'}row',r='4')
                for n,header in enumerate(c['source_headers']):cell(r,chr(65+n),'New geography vintage' if wrong_header and n==2 else header)
                if extra_column:cell(r,'AB','New column')
                serial=str((date(1986,8,1)-date(1904,1,1)).days) if date1904 else '31625'
                for n,sex in enumerate(['Males','Males' if duplicate else 'Females','Persons'],5):
                    r=ET.SubElement(data,'{'+ns+'}row',r=str(n),hidden='1' if n==5 else '0')
                    cell(r,'A','60' if bad_date else serial,'n');cell(r,'B',sex);cell(r,'C','New South Wales');cell(r,'D','0111 Leading-zero occupation label')
                    cell(r,'E','0' if n==6 else '10.37396674','n');cell(r,'F',None if n==6 else '520.68818141999998','n',formula='1+1' if n==5 else None);cell(r,'G',None,'n')
            else:
                r=ET.SubElement(data,'{'+ns+'}row',r='1');cell(r,'A','State and territory (STT): ASGS (2016)')
            z.writestr('xl/worksheets/sheet'+str(i)+'.xml',ET.tostring(tree))
        z.writestr('xl/workbook.xml',ET.tostring(wb));z.writestr('xl/_rels/workbook.xml.rels',ET.tostring(rels))
        z.writestr('xl/styles.xml','<styleSheet xmlns="'+ns+'"><cellXfs><xf numFmtId="0"/></cellXfs></styleSheet>')
        if macro:z.writestr('xl/vbaProject.bin',b'Never executed')
    return out.getvalue()


class Eq08Tests(unittest.TestCase):
    def test_declared_entities_are_rejected_in_all_parsed_workbook_parts(self):
        c=contract();source=workbook(c)
        parts=['xl/workbook.xml','xl/_rels/workbook.xml.rels',
            'xl/sharedStrings.xml','xl/worksheets/sheet3.xml']
        for member in parts:
            for encoding in ('utf-8','utf-16'):
                with self.subTest(member=member,encoding=encoding), tempfile.TemporaryDirectory() as directory:
                    output=io.BytesIO()
                    with ZipFile(io.BytesIO(source)) as original, ZipFile(output,'w') as changed:
                        names=original.namelist()
                        for name in names:
                            content=original.read(name)
                            if name==member:
                                content=('<!DOCTYPE root [<!ENTITY payload "expanded">]>'+content.decode()).encode(encoding)
                            changed.writestr(name,content)
                        if member not in names:
                            changed.writestr(member,('<!DOCTYPE root [<!ENTITY payload "expanded">]>'
                                '<sst xmlns="'+intake.NS['m']+'"/>').encode(encoding))
                    body=output.getvalue();root=Path(directory)
                    with self.assertRaisesRegex(ValueError,'declarations and external entities'):
                        intake.prepare(c,body,URL,root)
                    originals=list((root/'originals').glob('*/*'))
                    self.assertEqual(len(originals),1);self.assertEqual(originals[0].read_bytes(),body)
                    self.assertFalse(list((root/'batches').glob('*/manifest.json')))

    def test_stream_checks_split_declarations_before_forwarding_and_keeps_builtin_entities(self):
        valid=intake.CheckedXmlStream(io.BytesIO(b'<root>one &amp; two</root>'))
        self.assertEqual(ET.parse(valid).getroot().text,'one & two')
        external=b'<!DOCTYPE root SYSTEM "file:///fictional-secret"><root/>'
        checked=intake.CheckedXmlStream(io.BytesIO(external))
        with self.assertRaisesRegex(ValueError,'declarations and external entities'):
            while checked.read(1): pass

    def test_database_limit_requires_an_explicit_positive_integer_before_writes(self):
        for value in (None, True, 0, -1, 4095, 4096.0, '4096; DROP TABLE records'):
            with self.subTest(value=value), tempfile.TemporaryDirectory() as directory:
                c=contract();c['memory_db_limit_bytes']=value;root=Path(directory)/'new'
                with self.assertRaisesRegex(ValueError, 'whole-byte database limit'):
                    intake.prepare(c, b'fictional source', URL, root)
                self.assertFalse(root.exists())

    def test_read_only_verifier_preserves_all_files_and_cannot_recreate_batch(self):
        c=contract()
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();body=workbook(c);r=intake.prepare(c,body,URL,root)
            before={str(p):p.stat().st_mtime_ns for p in root.rglob('*') if p.is_file()}
            with patch.object(intake,'immutable',side_effect=AssertionError('No writes')),patch.object(intake.tempfile,'mkdtemp',side_effect=AssertionError('No new stage')):
                result=intake.verify_batch(c,r['manifest'],root)
            self.assertTrue(result['replayed']);self.assertEqual(result['row_count'],3)
            self.assertEqual(before,{str(p):p.stat().st_mtime_ns for p in root.rglob('*') if p.is_file()})
            target=Path(r['manifest']).parent;target.rename(target.with_name('held-fixture'))
            with self.assertRaisesRegex(ValueError,'cannot create'):
                intake.prepare(c,body,URL,root,verify_only=True)
            self.assertFalse(target.exists())

    def test_full_source_values_context_dates_and_cached_replay(self):
        c=contract();body=workbook(c)
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();r=intake.prepare(c,body,URL,root);m=json.loads(Path(r['manifest']).read_text());base=Path(r['manifest']).parent;frame=pl.read_parquet(base/m['record_parts'][0]['name']);rows=frame.to_dicts()
            self.assertEqual(Path(r['original']).read_bytes(),body);self.assertEqual(len(rows),3);self.assertEqual(len(set(frame['SourceKey'])),3);self.assertEqual(set(frame['MonthIsoText']),{'1986-08-01'});self.assertEqual(set(frame['MonthSerialText']),{'31625'})
            self.assertEqual(set(frame['OccupationText']),{'0111 Leading-zero occupation label'});self.assertIn('0',frame['EmployedTotalThousandsText']);self.assertIn(None,frame['HoursWorkedThousandsText']);self.assertIn('520.68818141999998',frame['HoursWorkedThousandsText'])
            payload=[json.loads(row['SourceRecordJson']) for row in rows];self.assertTrue(any('1+1' in (p[-1]['formula_xml'] or '') for p in payload));self.assertTrue(all('G' in row['SourceExtraCellsJson'] for row in rows))
            context=pl.read_parquet(base/m['context_parts'][0]['name']);self.assertTrue(context['ContextXml'].str.contains('ASGS').any())
            self.assertFalse(m['native_verified']);self.assertTrue(m['source_key_uniqueness_verified']);self.assertTrue(intake.prepare(c,body,URL,root)['replayed'])

    def test_date1904_is_interpreted_without_relabeling_source(self):
        c=contract()
        with tempfile.TemporaryDirectory() as directory:
            r=intake.prepare(c,workbook(c,date1904=True),URL,directory);m=json.loads(Path(r['manifest']).read_text());f=pl.read_parquet(Path(r['manifest']).parent/m['record_parts'][0]['name']);self.assertTrue(m['date1904']);self.assertEqual(set(f['MonthIsoText']),{'1986-08-01'});self.assertNotEqual(set(f['MonthSerialText']),{'31625'})

    def test_unknown_vintage_column_macro_date_or_duplicate_holds_original(self):
        c=contract()
        for kwargs in [{'wrong_header':True},{'extra_column':True},{'macro':True},{'duplicate':True},{'bad_date':True}]:
            with self.subTest(kwargs=kwargs),tempfile.TemporaryDirectory() as directory:
                body=workbook(c,**kwargs)
                with self.assertRaises(ValueError):intake.prepare(c,body,URL,directory)
                originals=list((Path(directory)/'originals').glob('*/*'));self.assertEqual(len(originals),1);self.assertEqual(originals[0].read_bytes(),body)
                self.assertFalse(list((Path(directory)/'batches').glob('*/manifest.json')))

    def test_current_link_discovery_conditional_replay_and_other_lock(self):
        c=contract();body=workbook(c);landing=('<a href="'+URL+'">EQ08</a>').encode();http={'status':200,'url':URL,'sha256':intake.digest(body),'etag':'"source"'}
        self.assertEqual(intake.discover(c,landing),URL)
        with self.assertRaises(ValueError):intake.discover(c,b'<a href="https://example.com/EQ08.xlsx">Foreign</a>')
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve()
            with patch.object(intake,'fetch',side_effect=[(landing,{'status':200}),(body,http)]):first=intake.acquire(c,root)
            with patch.object(intake,'fetch',side_effect=[(landing,{'status':200}),(None,{'status':304})]) as get:
                r=intake.acquire(c,root);self.assertTrue(r['replayed']);self.assertEqual(get.call_args.args[2],{'If-None-Match':'"source"'})
            state=json.loads((root/'state/acquisition.json').read_text());self.assertEqual(state['capture']['prepared']['batch_id'],first['batch_id'])
            lock=root/'acquisition.lock';lock.write_text('Other owner')
            with self.assertRaises(FileExistsError):intake.acquire(c,root)
            self.assertEqual(lock.read_text(),'Other owner')

    def test_cached_artifact_drift_refuses_repair(self):
        c=contract();body=workbook(c)
        with tempfile.TemporaryDirectory() as directory:
            r=intake.prepare(c,body,URL,directory);m=json.loads(Path(r['manifest']).read_text());p=Path(r['manifest']).parent/m['record_parts'][0]['name'];p.write_bytes(b'Drift')
            with self.assertRaisesRegex(ValueError,'artifact drift'):intake.prepare(c,body,URL,directory)


if __name__=='__main__':unittest.main()
