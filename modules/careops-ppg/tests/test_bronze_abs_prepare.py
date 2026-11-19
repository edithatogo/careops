"""Full ABS observation fidelity, stable source identity and recovery.

SPDX-License-Identifier: Apache-2.0
"""
import csv
import gzip
import io
import json
from pathlib import Path
import sys
import tempfile
import subprocess
import selectors
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

import polars as pl
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ppg_bronze_abs as capture_api
import ppg_bronze_abs_prepare as prepare_api
from test_bronze_abs import contract, metadata


def capture(root,c,*,reverse=False,changed=False,duplicate=False,stamp='first',label='Original label'):
    source=ET.fromstring(metadata(c));header=ET.SubElement(source,'Header');ET.SubElement(header,'Prepared').text=stamp
    structures=next(e for e in source if e.tag.rsplit('}',1)[-1]=='Structures')
    codes=ET.SubElement(structures,'Codelist',id='Test source labels')
    for value in (['002','001'] if reverse else ['001','002']):ET.SubElement(ET.SubElement(codes,'Code',id=value),'Name').text=label+value
    out=io.StringIO(newline='');writer=csv.writer(out);writer.writerow(c['csv_columns']);records=[]
    for n,value in enumerate(['1.2300000000000001','','..']):
        row={k:'001' for k in c['csv_columns']};row.update(DATAFLOW='ABS:'+c['dataflow']+'('+c['version']+')',TIME_PERIOD='2021',OBS_VALUE='2.00' if changed and n==0 else value)
        row[c['dimension_names'][0]]=str(n).zfill(3)
        if 'REGION_TYPE' in row:row['REGION_TYPE']='SA2'
        records.append(row)
    ordered=list(reversed(records)) if reverse else records
    if duplicate:ordered=[*ordered,ordered[0]]
    for row in ordered:writer.writerow([row[k] for k in c['csv_columns']])
    raw={'structure':ET.tostring(source),'data':out.getvalue().encode()};originals={}
    for kind,body in raw.items():
        packed=gzip.compress(body,mtime=123 if reverse else 0);sha=capture_api.digest(packed);p=root/'originals'/sha/(kind+'.gz');p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(packed)
        originals[kind]={'path':str(p),'http':{'url':c['structure_url'] if kind=='structure' else c['data_url'],'method':'GET','status':200,'content_encoding':'gzip','transport_complete':True,'bytes':len(packed),'sha256':sha}}
    with patch.object(capture_api,'download',side_effect=lambda c,root,kind:originals[kind]):result=capture_api.acquire(c,root)
    return result,records


class AbsPrepareTests(unittest.TestCase):
    def test_cli_termination_unwinds_its_own_lock_without_touching_source(self):
        c=contract()
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();source,_=capture(root,c)
            script='''import sys,time
sys.path.insert(0,'scripts')
import ppg_bronze_abs_prepare as preparation
def wait(self):
 print('LOCKED',flush=True)
 while True:time.sleep(1)
preparation.StorageBoundedParts.flush=wait
from ppg_bronze_abs import run_cli
sys.argv=['fixture','--output',sys.argv[1],'--prepare']
run_cli('abs_census2021_age_sa2')
'''
            child=subprocess.Popen([sys.executable,'-c',script,str(root)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
            try:
                with selectors.DefaultSelector() as selector:
                    selector.register(child.stdout,selectors.EVENT_READ)
                    self.assertTrue(selector.select(timeout=10),'fixture child must reach its owned lock')
                    self.assertEqual(child.stdout.readline().strip(),'LOCKED')
                self.assertTrue((root/'acquisition.lock').exists());child.terminate();self.assertEqual(child.wait(timeout=10),143)
                self.assertFalse((root/'acquisition.lock').exists());self.assertTrue(Path(source['capture']).exists())
                self.assertTrue(list((root/'originals').glob('*/*')))
            finally:
                if child.poll() is None:child.kill();child.wait()
                child.stdout.close();child.stderr.close()

    def test_full_fields_lexemes_keys_and_list_payload_roundtrip(self):
        c=contract()
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();source,rows=capture(root,c);out=prepare_api.prepare(c,root,source['capture']);m=json.loads(Path(out['manifest']).read_text())
            self.assertEqual(out['row_count'],3);self.assertFalse(out['replayed']);self.assertFalse(out['native_verified']);self.assertTrue(m['source_key_uniqueness_verified'])
            payload=list(prepare_api.list_payload_rows(c,out['manifest'],m['record_parts'][0]['name']))
            self.assertEqual({r['OBS_VALUE'] for r in payload},{'1.2300000000000001','','..'});self.assertEqual(len({r['SourceKey'] for r in payload}),3)
            for row in payload:self.assertEqual({k:row[k] for k in c['csv_columns']},json.loads(row['SourceRecordJson']));self.assertIn(json.loads(row['SourceRecordJson']),rows)
            self.assertFalse(m['sharepoint_list_verified']);self.assertTrue(m['list_payload_prepared_local'])

    def test_response_order_gzip_and_transport_metadata_do_not_create_a_batch(self):
        c=contract()
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();a,_=capture(root,c);first=prepare_api.prepare(c,root,a['capture']);paths={p.name:p.read_bytes() for p in Path(first['manifest']).parent.iterdir()}
            b,_=capture(root,c,reverse=True,stamp='later');second=prepare_api.prepare(c,root,b['capture'])
            self.assertNotEqual(a['capture'],b['capture']);self.assertEqual(first['batch_id'],second['batch_id']);self.assertTrue(second['replayed'])
            self.assertEqual(paths,{p.name:p.read_bytes() for p in Path(second['manifest']).parent.iterdir()});self.assertEqual(len(list((root/'batches').iterdir())),1)

    def test_source_value_or_metadata_label_revision_retains_prior_batch(self):
        c=contract()
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();a,_=capture(root,c);first=prepare_api.prepare(c,root,a['capture']);b,_=capture(root,c,changed=True);second=prepare_api.prepare(c,root,b['capture']);d,_=capture(root,c,changed=True,label='Changed classification label');third=prepare_api.prepare(c,root,d['capture'])
            self.assertEqual(len({first['batch_id'],second['batch_id'],third['batch_id']}),3)
            for out in [first,second,third]:self.assertTrue(Path(out['manifest']).exists())

    def test_duplicate_natural_keys_hold_without_erasing_prepared_checkpoint(self):
        c=contract()
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();a,_=capture(root,c);first=prepare_api.prepare(c,root,a['capture']);b,_=capture(root,c,duplicate=True)
            with self.assertRaisesRegex(ValueError,'Duplicate publisher'):prepare_api.prepare(c,root,b['capture'])
            state=json.loads((root/'state/preparation.json').read_text());self.assertEqual(state['last_prepared']['batch_id'],first['batch_id']);self.assertIn('error',state['preparation_pending']);self.assertTrue(Path(first['manifest']).exists())

    def test_cached_artifact_drift_and_foreign_source_scope_are_held(self):
        c=contract()
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();a,_=capture(root,c);out=prepare_api.prepare(c,root,a['capture']);m=json.loads(Path(out['manifest']).read_text());part=Path(out['manifest']).parent/m['record_parts'][0]['name'];part.write_bytes(b'Changed Parquet')
            with self.assertRaisesRegex(ValueError,'artifact drift'):prepare_api.prepare(c,root,a['capture'])
            with self.assertRaises(ValueError):list(prepare_api.list_payload_rows(c,out['manifest'],m['record_parts'][0]['name']))
            lock=root/'acquisition.lock';lock.write_text('Other owner')
            with self.assertRaises(FileExistsError):prepare_api.prepare(c,root,a['capture'])
            self.assertEqual(lock.read_text(),'Other owner')


if __name__=='__main__':unittest.main()
