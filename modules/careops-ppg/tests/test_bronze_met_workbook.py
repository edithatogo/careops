"""MET private cell/package fidelity and bounded recovery.

SPDX-License-Identifier: Apache-2.0
"""
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile
import polars as pl
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from ppg_bronze_met_workbook import prepare,verify_batch


def contract():
    return {'dataset_id':'met_2019_table_2_1','flow_name':'bronze_met_2019_table_2_1_intake','private_use_authorisation':True,'download_url':'https://hwd.health.gov.au/resources/data/summary-met4-2019-2.1.xlsx','sheets':['Data'],'licence':{'private':True},'attribution':'Publisher'}


def workbook(*,duplicate=False,macro=False):
    stream=io.BytesIO()
    with ZipFile(stream,'w') as z:
        z.writestr('xl/workbook.xml','<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Data" sheetId="1" r:id="r1"/></sheets></workbook>')
        z.writestr('xl/_rels/workbook.xml.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="r1" Target="worksheets/sheet1.xml" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet"/></Relationships>')
        cells='<c r="A1" t="inlineStr"><is><t>001</t></is></c><c r="B1"><v>0</v></c><c r="C1"><f>1+1</f><v>2</v></c>'
        if duplicate:cells+='<c r="A1"><v>3</v></c>'
        z.writestr('xl/worksheets/sheet1.xml','<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row r="1">'+cells+'</row></sheetData></worksheet>')
        if macro:z.writestr('xl/vbaProject.bin',b'never execute')
    return stream.getvalue()


class MetTests(unittest.TestCase):
    def test_exact_values_package_and_cached_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);body=workbook();m=prepare(contract(),body,root);folder=root/'batches'/m['batch_id']
            cells=pl.read_parquet(folder/'cells.parquet');self.assertEqual(cells['DecodedText'].to_list(),['001','0','2'])
            self.assertIn('1+1',cells['CellXml'][2]);self.assertFalse(m['workbook_executed'])
            with ZipFile(io.BytesIO(body)) as z:
                for row in pl.read_parquet(folder/'package.parquet').iter_rows(named=True):self.assertEqual(row['Bytes'],z.read(row['PartName']))
            before={str(p):p.stat().st_mtime_ns for p in root.rglob('*') if p.is_file()}
            self.assertEqual(prepare(contract(),body,root),m);self.assertEqual(before,{str(p):p.stat().st_mtime_ns for p in root.rglob('*') if p.is_file()})
            (folder/'cells.parquet').write_bytes(b'drift')
            with self.assertRaises(pl.exceptions.ComputeError):prepare(contract(),body,root)
            self.assertEqual(next((root/'originals').glob('*/source.xlsx')).read_bytes(),body)

    def test_read_only_verifier_refuses_missing_artifact(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);c=contract();m=prepare(c,workbook(),root);folder=root/'batches'/m['batch_id']
            self.assertEqual(verify_batch(c,folder/'manifest.json',root),m)
            (folder/'cells.parquet').unlink()
            with self.assertRaisesRegex(ValueError,'artifact missing'):verify_batch(c,folder/'manifest.json',root)
            self.assertFalse((folder/'cells.parquet').exists());self.assertFalse((root/'acquisition.lock').exists())

    def test_unsafe_sources_and_other_owner_lock(self):
        for option in [{'duplicate':True},{'macro':True}]:
            with self.subTest(option=option),tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp);body=workbook(**option)
                with self.assertRaises(ValueError):prepare(contract(),body,root)
                self.assertEqual(next((root/'originals').glob('*/source.xlsx')).read_bytes(),body)
                self.assertFalse((root/'acquisition.lock').exists())
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'acquisition.lock').write_text('other-owner')
            with self.assertRaises(FileExistsError):prepare(contract(),workbook(),root)
            self.assertEqual((root/'acquisition.lock').read_text(),'other-owner')


if __name__=='__main__':unittest.main()
