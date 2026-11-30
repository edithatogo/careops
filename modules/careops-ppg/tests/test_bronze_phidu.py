# SPDX-License-Identifier: Apache-2.0
import copy
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile, ZIP_DEFLATED

import polars as pl

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from ppg_bronze_phidu import prepare, acquire
import ppg_bronze_phidu as intake


def contract(dataset='phidu_pha_qld'):
    c = json.loads((ROOT / 'config/bronze' / (dataset + '.json')).read_text())
    c['sheets'] = ['Data', 'Notes']
    c.pop('sheet_schemas', None)
    return c


def workbook(change=None):
    parts = {
        'xl/workbook.xml': '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><workbookPr date1904="1"/><sheets><sheet name="Data" sheetId="1" r:id="rData"/><sheet name="Notes" sheetId="2" state="hidden" r:id="rNotes"/></sheets></workbook>',
        'xl/_rels/workbook.xml.rels': '<Relationships><Relationship Id="rData" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet9.xml"/><Relationship Id="rNotes" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/><Relationship Id="url" Type="hyperlink" Target="https://fictional.invalid/no-fetch" TargetMode="External"/></Relationships>',
        'xl/sharedStrings.xml': '<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><si><t>001</t></si><si><r><t xml:space="preserve">Rich </t></r><r><t>note</t></r></si></sst>',
        'xl/styles.xml': '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><numFmts><numFmt numFmtId="164" formatCode="0.00%"/></numFmts></styleSheet>',
        'xl/worksheets/sheet9.xml': '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><dimension ref="A1:D3"/><sheetData><row r="1" s="4"><c r="A1" t="s"><v>0</v></c><c r="B1" t="n" s="2"><f>1/3</f><v>0.33333333333333331</v></c><c r="C1" t="b"><v>0</v></c><c r="D1" t="e"><v>#N/A</v></c></row><row r="2"><c r="A2" t="inlineStr"><is><t>..</t></is></c><c r="B2" s="2"/><c r="D2"><v/></c></row><row r="3" hidden="1"/></sheetData><mergeCells count="1"><mergeCell ref="A1:A2"/></mergeCells></worksheet>',
        'xl/worksheets/sheet2.xml': '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row r="1"><c r="A1" t="s"><v>1</v></c></row></sheetData></worksheet>',
        'xl/media/logo.bin': b'fictional binary source context',
    }
    if change: change(parts)
    stream = io.BytesIO()
    with ZipFile(stream, 'w', compression=ZIP_DEFLATED) as archive:
        for name, body in parts.items(): archive.writestr(name, body)
    return stream.getvalue()


class PhiduTests(unittest.TestCase):
    def test_observed_schema_variants_stay_separate_without_sheet_or_indicator_aliases(self):
        c=contract();c['sheet_schemas']=[{'id':'first','sheets':['Data','Notes']},{'id':'second','sheets':['Data','NewNotes']}]
        first=workbook();second=workbook(lambda p:p.update({'xl/workbook.xml':p['xl/workbook.xml'].replace('name="Notes"','name="NewNotes"')}))
        with tempfile.TemporaryDirectory() as root:
            a=prepare(c,first,root);b=prepare(c,second,root)
            self.assertNotEqual(a['batch_id'],b['batch_id'])
            self.assertEqual(json.loads(Path(a['manifest']).read_text())['source_sheet_schema'],'first')
            self.assertEqual(json.loads(Path(b['manifest']).read_text())['source_sheet_schema'],'second')
            self.assertTrue(prepare(c,first,root)['replayed']);self.assertTrue(prepare(c,second,root)['replayed'])
    def test_all_cells_formulas_cached_values_context_and_original_are_lossless(self):
        c = contract(); raw = workbook()
        with tempfile.TemporaryDirectory() as root:
            result = prepare(c, raw, root); directory = Path(result['manifest']).parent
            manifest = json.loads(Path(result['manifest']).read_text())
            frame = pl.concat([pl.read_parquet(directory / p['name']) for p in manifest['record_parts']])
            self.assertEqual(frame.height, 8); self.assertEqual(frame['SourceKey'].n_unique(), 8)
            rows = {r['SourceSheet'] + ':' + r['CellAddress']: r for r in frame.to_dicts()}
            self.assertEqual(rows['Data:A1']['ValueText'], '001')
            self.assertEqual(rows['Data:B1']['RawValue'], '0.33333333333333331')
            self.assertIn('1/3', rows['Data:B1']['FormulaXml'])
            self.assertEqual(rows['Data:C1']['CellType'], 'b'); self.assertEqual(rows['Data:C1']['ValueText'], '0')
            self.assertEqual(rows['Data:D1']['ValueText'], '#N/A'); self.assertEqual(rows['Data:A2']['ValueText'], '..')
            self.assertFalse(rows['Data:B2']['ValuePresent']); self.assertTrue(rows['Data:D2']['ValuePresent'])
            self.assertNotIn('Data:C2', rows); self.assertEqual(rows['Notes:A1']['ValueText'], 'Rich note')
            self.assertTrue(all(r['SourcePart'].endswith('sheet9.xml') for r in rows.values() if r['SourceSheet']=='Data'))
            support = pl.concat([pl.read_parquet(directory / p['name']) for p in manifest['context_parts']])
            text = '\n'.join(support['ContextXml'])
            self.assertIn('mergeCell', text); self.assertIn('0.00%', text); self.assertIn('date1904="1"', text)
            self.assertIn('hidden="1"', text); self.assertIn('fictional.invalid/no-fetch', text)
            self.assertEqual(Path(result['original']).read_bytes(), raw)
            self.assertEqual(manifest['licence']['title'], 'CC BY-NC-SA 3.0 AU')
            self.assertFalse(manifest['macros_executed']); self.assertFalse(manifest['formulas_executed']); self.assertFalse(manifest['external_links_followed'])
            self.assertTrue(prepare(c, raw, root)['replayed'])

    def test_three_products_have_independent_batches_and_cell_keys(self):
        raw = workbook(); identities = []
        with tempfile.TemporaryDirectory() as root:
            for dataset in ['phidu_pha_qld', 'phidu_lga_qld', 'phidu_phn_pha']:
                result = prepare(contract(dataset), raw, Path(root)/dataset)
                manifest = json.loads(Path(result['manifest']).read_text())
                frame = pl.read_parquet(Path(result['manifest']).parent / manifest['record_parts'][0]['name'])
                identities.append((result['batch_id'], set(frame['SourceKey'])))
        self.assertEqual(len({x[0] for x in identities}), 3)
        self.assertFalse(identities[0][1] & identities[1][1]); self.assertFalse(identities[1][1] & identities[2][1])

    def test_schema_invalid_cells_unaccounted_parts_and_macro_hold_with_original(self):
        changes = [
            lambda p:p.update({'xl/worksheets/sheet9.xml':p['xl/worksheets/sheet9.xml'].replace('r="A1" t="s"','r="A2" t="s"')}),
            lambda p:p.update({'xl/worksheets/sheet9.xml':p['xl/worksheets/sheet9.xml'].replace('<v>0</v>','<v>99</v>',1)}),
            lambda p:p.update({'xl/worksheets/orphan.xml':p['xl/worksheets/sheet2.xml']}),
            lambda p:p.update({'xl/vbaProject.bin':b'not executed'}),
            lambda p:p.update({'../unsafe.xml':'<data/>'}),
            lambda p:p.update({'xl/workbook.xml':p['xl/workbook.xml'].replace('name="Notes"','name="NewNotes"')}),
        ]
        for change in changes:
            with self.subTest(change=change), tempfile.TemporaryDirectory() as root:
                raw = workbook(change)
                with self.assertRaises(ValueError): prepare(contract(), raw, root)
                originals = list(Path(root).glob('originals/*/*'))
                self.assertEqual(len(originals), 1); self.assertEqual(originals[0].read_bytes(), raw)
                self.assertEqual(list(Path(root).glob('batches/*/manifest.json')), [])

    def test_cached_partition_count_artifact_and_license_drift_hold(self):
        c = contract(); raw = workbook()
        with tempfile.TemporaryDirectory() as root:
            result = prepare(c, raw, root); path = Path(result['manifest']); original = path.read_bytes()
            m = json.loads(original); m['row_count'] += 1; path.write_text(json.dumps(m))
            with self.assertRaises(ValueError): prepare(c, raw, root)
            path.write_bytes(original); part = path.parent / m['record_parts'][0]['name']; part.write_bytes(b'drift')
            with self.assertRaises(ValueError): prepare(c, raw, root)
            bad = copy.deepcopy(c); bad['licence']['title'] = 'Apache-2.0'
            with self.assertRaises(ValueError): prepare(bad, raw, root)

    def test_failed_refresh_keeps_good_capture_pending_and_conditional_recovery(self):
        c = contract(); raw = workbook(); receipt = {'status':200, 'sha256':intake.digest(raw), 'etag':'"fictional"'}
        with tempfile.TemporaryDirectory() as root:
            with patch.object(intake, 'fetch', return_value=(raw, receipt)):
                first = acquire(c, root)
            bad = workbook(lambda p:p.update({'xl/vbaProject.bin':b'never executed'}))
            with patch.object(intake, 'fetch', return_value=(bad, {**receipt,'sha256':intake.digest(bad)})):
                with self.assertRaises(ValueError): acquire(c, root)
            path=Path(root)/'state/acquisition.json'; state=json.loads(path.read_text())
            self.assertIn('refresh_pending',state); self.assertEqual(state['capture']['prepared']['batch_id'],first['batch_id'])
            self.assertTrue((Path(root)/'originals'/intake.digest(bad)).is_dir())
            with patch.object(intake, 'fetch', return_value=(None,{'status':304})) as get:
                recovered=acquire(c,root)
            self.assertEqual(get.call_args.args[2],{'If-None-Match':'"fictional"'})
            self.assertTrue(recovered['replayed']); self.assertNotIn('refresh_pending',json.loads(path.read_text()))

    def test_existing_acquisition_lock_is_preserved(self):
        with tempfile.TemporaryDirectory() as root:
            lock=Path(root)/'acquisition.lock';lock.write_text('other owner')
            with self.assertRaises(FileExistsError): acquire(contract(),root)
            self.assertEqual(lock.read_text(),'other owner')

    def test_frozen_contract_replays_prior_capture_without_relabelling_or_duplication(self):
        old=contract();current=copy.deepcopy(old);current['schema_version']+=1
        current['sheet_schemas']=[{'id':'base','sheets':old['sheets']},{'id':'new','sheets':['Data','NewNotes']}]
        raw=workbook();http={'status':200,'sha256':intake.digest(raw),'etag':'"fixture"'}
        checksum=intake.digest(intake.canonical(old).encode())
        with tempfile.TemporaryDirectory() as root:
            with patch.object(intake,'fetch',return_value=(raw,http)):first=acquire(old,root)
            with patch.object(intake,'fetch',return_value=(None,{'status':304})):replay=acquire(current,root,frozen_contracts={checksum:old})
            self.assertEqual(first['batch_id'],replay['batch_id']);self.assertTrue(replay['replayed'])
            self.assertEqual(len(list((Path(root)/'batches').glob('*/manifest.json'))),1)
            self.assertEqual(json.loads(Path(replay['manifest']).read_text())['schema_version'],old['schema_version'])


if __name__ == '__main__': unittest.main()
