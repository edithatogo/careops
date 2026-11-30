"""Private MET bronze cell/package preservation; never execute workbook content.

SPDX-License-Identifier: Apache-2.0
Publisher content retains its own notices and private-use restrictions.
"""
from pathlib import Path
import io
import json
import re
from zipfile import ZipFile
import xml.etree.ElementTree as ET
from ppg_workbook_xml import CheckedXmlStream, checked_xml_bytes
import polars as pl
from ppg_bronze_utilisation import canonical,digest,immutable,file_sha
from ppg_bronze_jsa_ivi4 import NS,REL,cell_value,string_text,xml


def validate(c):
    if not re.fullmatch(r'met_2019_(?:table|chapter)_[a-z0-9_]+',c['dataset_id']) or c['flow_name']!='bronze_'+c['dataset_id']+'_intake' or c['private_use_authorisation'] is not True:
        raise ValueError('Exact separate private MET source contract required')
    if not c['download_url'].startswith('https://hwd.health.gov.au/resources/data/summary-met4-2019-'):
        raise ValueError('Exact publisher source required')


def _prepare(c,body,output,*,verify_only=False):
    validate(c)
    root=Path(output).resolve();source=digest(body);batch=digest(canonical([c,source]).encode())
    original=root/'originals'/source/'source.xlsx'
    if verify_only:
        if not original.is_file() or file_sha(original)!=source:raise ValueError('MET read-only original required')
    else:immutable(original,body)
    rows=[];package=[]
    with ZipFile(io.BytesIO(body)) as archive:
        names=archive.namelist()
        if len(names)!=len(set(names)) or len(names)>10000 or sum(i.file_size for i in archive.infolist())>32000000 or any(n.startswith('/') or '..' in n.split('/') or '\\' in n or 'vbaproject' in n.lower() for n in names):
            raise ValueError('Unsafe or macro source; original retained')
        for name in names:
            raw=archive.read(name);package.append({'PartName':name,'SHA256':digest(raw),'Bytes':raw})
        strings=[string_text(e) for e in checked_xml_bytes(archive.read('xl/sharedStrings.xml')).findall('m:si',NS)] if 'xl/sharedStrings.xml' in names else []
        wb=checked_xml_bytes(archive.read('xl/workbook.xml'))
        sheets=wb.findall('m:sheets/m:sheet',NS)
        if [s.attrib['name'] for s in sheets]!=c['sheets']:raise ValueError('MET worksheet inventory drift')
        relationships=list(checked_xml_bytes(archive.read('xl/_rels/workbook.xml.rels')));rels={r.attrib['Id']:r.attrib for r in relationships}
        if len(rels)!=len(relationships):raise ValueError('Duplicate workbook relationship')
        seen=set();bound=set()
        import posixpath
        for sheet in sheets:
            rel=rels[sheet.attrib[REL]];target=rel['Target'];part=posixpath.normpath(target.lstrip('/') if target.startswith('/') else 'xl/'+target)
            if rel.get('TargetMode')=='External' or not rel['Type'].endswith('/worksheet') or not part.startswith('xl/worksheets/') or part in bound:raise ValueError('Unsafe worksheet binding')
            bound.add(part)
            for cell in checked_xml_bytes(archive.read(part)).findall('.//m:sheetData/m:row/m:c',NS):
                address=cell.attrib.get('r','');identity=(sheet.attrib['name'],address)
                if not re.fullmatch('[A-Z]+[1-9][0-9]*',address) or identity in seen:raise ValueError('Duplicate/invalid cell identity')
                seen.add(identity);raw,text=cell_value(cell,strings);key=digest(canonical([c['dataset_id'],*identity]).encode())
                rows.append({'DatasetId':c['dataset_id'],'BatchId':batch,'SourceSheet':identity[0],'CellRef':address,'SourceKey':key,'RawValue':raw,'DecodedText':text,'CellXml':xml(cell)})
        if {n for n in names if re.fullmatch(r'xl/worksheets/[^/]+\.xml',n)}!=bound:raise ValueError('Unbound source worksheet')
    frames={'cells.parquet':pl.DataFrame(rows,schema={k:pl.String for k in ['DatasetId','BatchId','SourceSheet','CellRef','SourceKey','RawValue','DecodedText','CellXml']}),
            'package.parquet':pl.DataFrame(package,schema={'PartName':pl.String,'SHA256':pl.String,'Bytes':pl.Binary})}
    target=root/'batches'/batch
    if verify_only:
        if not target.is_dir():raise ValueError('MET read-only verification cannot create a batch')
    else:target.mkdir(parents=True,exist_ok=True)
    for name,frame in frames.items():
        file=target/name
        if not file.exists():
            if verify_only:raise ValueError('MET read-only artifact missing')
            frame.write_parquet(file);file.chmod(0o600)
        if not pl.read_parquet(file).equals(frame):raise ValueError('Full MET Parquet roundtrip drift')
    manifest={'dataset_id':c['dataset_id'],'batch_id':batch,'source_sha256':source,'contract_sha256':digest(canonical(c).encode()),'source_url':c['download_url'],'cell_count':len(rows),'package_parts':len(package),'artifacts':{n:file_sha(target/n) for n in frames},'status':'prepared_local','native_verified':False,'workbook_executed':False,'licence':c['licence'],'attribution':c['attribution']}
    encoded=(canonical(manifest)+'\n').encode()
    if verify_only:
        if (target/'manifest.json').read_bytes()!=encoded:raise ValueError('MET read-only manifest drift')
    else:immutable(target/'manifest.json',encoded)
    return manifest


def prepare(c,body,output):
    import os,uuid
    root=Path(output).resolve();root.mkdir(parents=True,exist_ok=True)
    lock=root/'acquisition.lock';token=str(uuid.uuid4())+':'+str(os.getpid())
    with lock.open('x') as stream:lock.chmod(0o600);stream.write(token)
    try:return _prepare(c,body,root)
    finally:
        if lock.read_text()!=token:raise ValueError('MET acquisition lock owner changed')
        lock.unlink()


def acquire(c,output):
    import os,uuid
    from datetime import datetime,timezone
    from ppg_bronze_utilisation import fetch
    from ppg_bronze_abs import save_state
    validate(c)
    root=Path(output).resolve()
    if root.name!=c['dataset_id']:raise ValueError('Separate MET dataset root required')
    root.mkdir(parents=True,exist_ok=True);lock=root/'intake.lock';token=str(uuid.uuid4())+':'+str(os.getpid())
    with lock.open('x') as stream:lock.chmod(0o600);stream.write(token)
    try:
        state_file=root/'state/acquisition.json';state=json.loads(state_file.read_text()) if state_file.exists() else {'dataset_id':c['dataset_id'],'source_url':c['download_url']}
        if state['dataset_id']!=c['dataset_id'] or state['source_url']!=c['download_url']:raise ValueError('MET independent source state drift')
        state['refresh_pending']={'at':datetime.now(timezone.utc).isoformat()};save_state(state_file,state)
        prior=state.get('capture');headers={}
        if prior:
            original=root/'originals'/prior['http']['sha256']/'source.xlsx'
            if file_sha(original)!=prior['http']['sha256']:raise ValueError('MET retained original drift')
            if prior['http'].get('etag'):headers['If-None-Match']=prior['http']['etag']
            elif prior['http'].get('last_modified'):headers['If-Modified-Since']=prior['http']['last_modified']
        body,http=fetch(c['download_url'],10000000,headers)
        if body is None:
            if not prior or not headers:raise ValueError('Unbound MET not-modified response')
            body=original.read_bytes();http={**prior['http'],'revalidation':http}
        attempt={'http':http};immutable(root/'http-attempts'/(digest(canonical(attempt).encode())+'.json'),(canonical(attempt)+'\n').encode())
        manifest=prepare(c,body,root);capture={'http':http,'batch_id':manifest['batch_id'],'cell_count':manifest['cell_count']}
        immutable(root/'captures'/(digest(canonical(capture).encode())+'.json'),(canonical(capture)+'\n').encode())
        state['capture']=capture;state.pop('refresh_pending');save_state(state_file,state);return manifest
    finally:
        if lock.read_text()!=token:raise ValueError('MET intake lock owner changed')
        lock.unlink()


def verify_batch(c,manifest,output):
    root=Path(output).resolve();file=Path(manifest).resolve();m=json.loads(file.read_text())
    if not re.fullmatch('[a-f0-9]{64}',m['source_sha256']) or file!=root/'batches'/m['batch_id']/'manifest.json':raise ValueError('Exact MET manifest required')
    return _prepare(c,(root/'originals'/m['source_sha256']/'source.xlsx').read_bytes(),root,verify_only=True)


def run_cli(dataset):
    import argparse,signal
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--capture',type=Path);parser.add_argument('--verify-manifest',type=Path)
    args=parser.parse_args();c=json.loads(Path('config/bronze/met_2019',dataset+'.json').read_text())
    if c['dataset_id']!=dataset:raise ValueError('Literal MET source identity drift')
    def terminated(signum,frame):raise SystemExit(128+signum)
    previous=signal.signal(signal.SIGTERM,terminated)
    try:
        if args.verify_manifest:
            if args.capture:raise ValueError('Read-only verification cannot acquire')
            result=verify_batch(c,args.verify_manifest,args.output)
        else:result=prepare(c,args.capture.read_bytes(),args.output) if args.capture else acquire(c,args.output)
        print(json.dumps(result))
    finally:signal.signal(signal.SIGTERM,previous)
