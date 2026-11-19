"""Complete ABS transport/CSV accounting without native or public test requests.

SPDX-License-Identifier: Apache-2.0
"""
import copy
import csv
import gzip
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import ppg_bronze_abs as intake


def contract(dataset='abs_census2021_age_sa2'):
    return json.loads(Path('config/bronze/'+dataset+'.json').read_text())


def metadata(c,version=None,ref_id=None):
    root=ET.Element('Structure');flows=ET.SubElement(root,'Flows');structures=ET.SubElement(root,'Structures')
    flow=ET.SubElement(flows,intake.S+'Dataflow',id=c['dataflow'],agencyID='ABS',version=version or c['version'])
    ET.SubElement(flow,'Ref',{'id':ref_id or c['dataflow'],'version':c['version'],'agencyID':'ABS','package':'datastructure','class':'DataStructure'})
    dsd=ET.SubElement(structures,intake.S+'DataStructure',id=c['dataflow'],agencyID='ABS',version=version or c['version']);dims=ET.SubElement(dsd,intake.S+'DimensionList')
    for n,name in enumerate(c['dimension_names'],1):ET.SubElement(dims,intake.S+('TimeDimension' if name=='TIME_PERIOD' else 'Dimension'),id=name,position=str(n))
    attrs=ET.SubElement(dsd,intake.S+'AttributeList')
    for name in set(c['csv_columns'])-{'DATAFLOW','OBS_VALUE',*c['dimension_names']}:ET.SubElement(attrs,intake.S+'Attribute',id=name)
    return ET.tostring(root)


def csv_body(c,*,wrong_width=False,wrong_flow=False,empty_dimension=False):
    out=io.StringIO(newline='');writer=csv.writer(out);writer.writerow(c['csv_columns'])
    for value in ['1.2300000000000001','','..']:
        row={k:'001' for k in c['csv_columns']};row.update(DATAFLOW='ABS:'+c['dataflow']+'('+c['version']+')',TIME_PERIOD='2021',OBS_VALUE=value)
        if 'REGION_TYPE' in row:row['REGION_TYPE']='SA2'
        if wrong_flow:row['DATAFLOW']='ABS:OTHER(1.0.0)'
        if empty_dimension:row[c['dimension_names'][0]]=''
        values=[row[k] for k in c['csv_columns']];writer.writerow(values[:-1] if wrong_width else values)
    return out.getvalue().encode()


def original(root,c,kind,body,*,truncate=False):
    packed=gzip.compress(body,mtime=0)
    if truncate:packed=packed[:-5]
    checksum=intake.digest(packed);p=root/'originals'/checksum/(kind+'.gz');p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(packed)
    return {'path':str(p),'http':{'url':c['structure_url'] if kind=='structure' else c['data_url'],'method':'GET','status':200,'content_encoding':'gzip','transport_complete':True,'sha256':checksum,'bytes':len(packed)}}


class AbsCaptureTests(unittest.TestCase):
    def test_four_literal_full_query_scopes_forbid_sampling(self):
        self.assertEqual(len(intake.FLOWS),4)
        for dataset in intake.FLOWS:
            c=contract(dataset);self.assertEqual(intake.validate(c),dataset)
            for parameter in ['&firstNObservations=1','&lastNObservations=1','&startPeriod=2021','&updatedAfter=2026']:
                changed=copy.deepcopy(c);changed['data_url']+=parameter
                with self.assertRaises(ValueError):intake.validate(changed)

    def test_original_gzip_and_all_source_rows_are_checked_to_eof(self):
        c=contract()
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();structure=original(root,c,'structure',metadata(c));data=original(root,c,'data',csv_body(c))
            self.assertEqual(intake.inspect_structure(c,structure,root)['dimension_names'],c['dimension_names'])
            result=intake.inspect_csv(c,data,root);self.assertEqual(result['row_count'],3);self.assertTrue(result['gzip_eof_verified']);self.assertEqual(result['decoded_sha256'],intake.digest(csv_body(c)));self.assertEqual(result['region_type_codes'],['SA2'])
            self.assertEqual(gzip.decompress(Path(data['path']).read_bytes()),csv_body(c))

    def test_schema_version_csv_width_scope_and_gzip_truncation_hold(self):
        c=contract()
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();bad=original(root,c,'structure',metadata(c,version='9.0'))
            with self.assertRaises(ValueError):intake.inspect_structure(c,bad,root)
            foreign=original(root,c,'structure',metadata(c,ref_id='OTHER'))
            with self.assertRaisesRegex(ValueError,'reference drift'):intake.inspect_structure(c,foreign,root)
            for kwargs in [{'wrong_width':True},{'wrong_flow':True},{'empty_dimension':True}]:
                data=original(root,c,'data',csv_body(c,**kwargs))
                with self.assertRaises(ValueError):intake.inspect_csv(c,data,root)
                self.assertTrue(Path(data['path']).exists())
            data=original(root,c,'data',csv_body(c),truncate=True)
            with self.assertRaises((EOFError,gzip.BadGzipFile)):intake.inspect_csv(c,data,root)

    def test_structure_rejects_dtd_in_utf8_and_utf16(self):
        c=contract()
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve()
            body=metadata(c).decode('utf-8')
            for encoding in ['utf-8','utf-16']:
                xml=('<?xml version="1.0" encoding="'+encoding+'"?>'
                     '<!DOCTYPE Structure [<!ENTITY injected "fictional">]>'+body).encode(encoding)
                with self.subTest(encoding=encoding):
                    source=original(root,c,'structure',xml)
                    with self.assertRaisesRegex(ValueError,'DTD'):
                        intake.inspect_structure(c,source,root)

    def test_held_refresh_preserves_prior_capture_and_another_owners_lock(self):
        c=contract()
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();good={'structure':original(root,c,'structure',metadata(c)),'data':original(root,c,'data',csv_body(c))}
            with patch.object(intake,'download',side_effect=lambda c,root,kind:good[kind]):first=intake.acquire(c,root)
            receipt=json.loads(Path(first['capture']).read_text());self.assertEqual(receipt['status'],'captured_source_only');self.assertFalse(receipt['parquet_prepared']);self.assertFalse(receipt['sharepoint_list_verified']);self.assertFalse(receipt['native_verified'])
            self.assertEqual(intake.acquire(c,root,first['capture'])['row_count'],3)
            bad={'structure':good['structure'],'data':original(root,c,'data',csv_body(c,wrong_width=True))}
            with patch.object(intake,'download',side_effect=lambda c,root,kind:bad[kind]):
                with self.assertRaises(ValueError):intake.acquire(c,root)
            state=json.loads((root/'state/acquisition.json').read_text());self.assertEqual(state['last_captured'],first['capture']);self.assertIn('refresh_pending',state)
            lock=root/'acquisition.lock';lock.write_text('Other live owner')
            with self.assertRaises(FileExistsError):intake.acquire(c,root)
            self.assertEqual(lock.read_text(),'Other live owner')

    def test_offline_receipt_rejects_foreign_query_proof(self):
        c=contract()
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory).resolve();data=original(root,c,'data',csv_body(c));data['http']['url']=c['data_url']+'&firstNObservations=1'
            with self.assertRaises(ValueError):intake.validate_source(c,data,'data')


if __name__=='__main__':unittest.main()
