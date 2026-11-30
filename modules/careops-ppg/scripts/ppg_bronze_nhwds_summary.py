"""Private bronze HTML cell preservation; no table joins or derived summaries.

SPDX-License-Identifier: Apache-2.0
"""
from html.parser import HTMLParser
from html import unescape
from pathlib import Path
import json
import polars as pl
from ppg_bronze_utilisation import canonical,digest,immutable,file_sha


class Tables(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False);self.tables=[];self.table=None;self.row=None;self.cell=None
    def handle_starttag(self,tag,attrs):
        raw=self.get_starttag_text()
        if tag=='table':
            if self.table is not None:raise ValueError('Nested summary tables require qualification')
            self.table=[];self.tables.append(self.table)
        elif tag=='tr' and self.table is not None:
            if self.row is not None:raise ValueError('Unclosed summary row')
            self.row=[];self.table.append(self.row)
        elif tag in {'td','th'} and self.table is not None:
            if self.row is None or self.cell is not None:raise ValueError('Invalid summary cell structure')
            self.cell={'tag':tag,'attrs':attrs,'raw':raw,'text':''};self.row.append(self.cell)
        elif self.cell is not None:self.cell['raw']+=raw
    def handle_endtag(self,tag):
        if self.cell is not None:self.cell['raw']+='</'+tag+'>'
        if tag in {'td','th'} and self.cell is not None:
            if tag!=self.cell['tag']:raise ValueError('Summary cell end mismatch')
            self.cell=None
        elif tag=='tr' and self.table is not None:
            if self.cell is not None:raise ValueError('Unclosed summary cell')
            self.row=None
        elif tag=='table' and self.table is not None:
            if self.row is not None:raise ValueError('Unclosed summary row')
            self.table=None
    def handle_data(self,text):
        if self.cell is not None:self.cell['raw']+=text;self.cell['text']+=text
    def handle_entityref(self,name):
        if self.cell is not None:self.cell['raw']+='&'+name+';';self.cell['text']+=unescape('&'+name+';')
    def handle_charref(self,name):
        if self.cell is not None:self.cell['raw']+='&#'+name+';';self.cell['text']+=unescape('&#'+name+';')



SOURCES={'nhwds_nursing_summary':'summary-nrmw.html','nhwds_medical_summary':'summary-mdcl.html','nhwds_allied_summary':'summary-all.html'}
def validate(c):
    d=c['dataset_id']
    if d not in SOURCES or c['private_use_authorisation'] is not True or c['flow_name']!='bronze_'+d+'_intake' or c['source_url']!='https://hwd.health.gov.au/resources/data/'+SOURCES[d]:raise ValueError('Exact private NHWDS summary source required')

def _prepare(c,body,output,*,verify_only=False):
    validate(c)
    root=Path(output).resolve();source=digest(body);original=root/'originals'/source/'source.html'
    if verify_only:
        if not original.is_file() or file_sha(original)!=source:raise ValueError('NHWDS read-only original required')
    else:immutable(original,body)
    parser=Tables();parser.feed(body.decode('utf-8'));parser.close()
    if parser.table is not None or len(parser.tables)!=len(c['tables']):raise ValueError('Complete summary table inventory drift')
    batch=digest(canonical([c,source]).encode());rows=[]
    for i,(table,expected) in enumerate(zip(parser.tables,c['tables'])):
        headers=[' '.join(cell['text'].split()) for cell in table[0]] if table else []
        if len(table)!=expected['row_count'] or headers!=expected['first_header_row']:raise ValueError('Publisher summary schema/year drift')
        for r,row in enumerate(table):
            for k,cell in enumerate(row):rows.append({'DatasetId':c['dataset_id'],'BatchId':batch,'TableIndex':i,'RowIndex':r,'CellIndex':k,'CellTag':cell['tag'],'AttributesJson':canonical(cell['attrs']),'RawHtml':cell['raw'],'DecodedText':cell['text']})
    schema={k:pl.String for k in ['DatasetId','BatchId','CellTag','AttributesJson','RawHtml','DecodedText']};schema.update({k:pl.Int64 for k in ['TableIndex','RowIndex','CellIndex']})
    frames={'cells.parquet':pl.DataFrame(rows,schema=schema),'page.parquet':pl.DataFrame({'SHA256':[source],'Bytes':[body]},schema={'SHA256':pl.String,'Bytes':pl.Binary})}
    folder=root/'batches'/batch
    if verify_only:
        if not folder.is_dir():raise ValueError('NHWDS read-only batch required')
    else:folder.mkdir(parents=True,exist_ok=True)
    for name,frame in frames.items():
        file=folder/name
        if not file.exists():
            if verify_only:raise ValueError('NHWDS read-only artifact missing')
            frame.write_parquet(file);file.chmod(0o600)
        if not pl.read_parquet(file).equals(frame):raise ValueError('NHWDS complete Parquet drift')
    m={'dataset_id':c['dataset_id'],'batch_id':batch,'source_sha256':source,'contract_sha256':digest(canonical(c).encode()),'table_count':len(parser.tables),'cell_count':len(rows),'artifacts':{name:file_sha(folder/name) for name in frames},'status':'prepared_local','native_verified':False,'licence':c['licence']}
    encoded=(canonical(m)+'\n').encode()
    if verify_only:
        if (folder/'manifest.json').read_bytes()!=encoded:raise ValueError('NHWDS read-only manifest drift')
    else:immutable(folder/'manifest.json',encoded)
    return m


def prepare(c,body,output):
    import os,uuid
    root=Path(output).resolve();root.mkdir(parents=True,exist_ok=True);lock=root/'acquisition.lock';token=str(uuid.uuid4())+':'+str(os.getpid())
    with lock.open('x') as stream:lock.chmod(0o600);stream.write(token)
    try:return _prepare(c,body,root)
    finally:
        if lock.read_text()!=token:raise ValueError('NHWDS acquisition lock owner changed')
        lock.unlink()


def acquire(c,output):
    import os,uuid
    from datetime import datetime,timezone
    from ppg_bronze_utilisation import fetch
    from ppg_bronze_abs import save_state
    validate(c)
    root=Path(output).resolve()
    if root.name!=c['dataset_id']:raise ValueError('Separate NHWDS dataset root required')
    root.mkdir(parents=True,exist_ok=True);lock=root/'intake.lock';token=str(uuid.uuid4())+':'+str(os.getpid())
    with lock.open('x') as stream:lock.chmod(0o600);stream.write(token)
    try:
        state_file=root/'state/acquisition.json';state=json.loads(state_file.read_text()) if state_file.exists() else {'dataset_id':c['dataset_id'],'source_url':c['source_url']}
        if state['dataset_id']!=c['dataset_id'] or state['source_url']!=c['source_url']:raise ValueError('NHWDS independent source state drift')
        state['refresh_pending']={'at':datetime.now(timezone.utc).isoformat()};save_state(state_file,state)
        prior=state.get('capture');headers={}
        if prior:
            original=root/'originals'/prior['http']['sha256']/'source.html'
            if file_sha(original)!=prior['http']['sha256']:raise ValueError('NHWDS retained original drift')
            if prior['http'].get('etag'):headers['If-None-Match']=prior['http']['etag']
            elif prior['http'].get('last_modified'):headers['If-Modified-Since']=prior['http']['last_modified']
        body,http=fetch(c['source_url'],10000000,headers)
        if body is None:
            if not prior or not headers:raise ValueError('Unbound NHWDS not-modified response')
            body=original.read_bytes();http={**prior['http'],'revalidation':http}
        attempt={'http':http};immutable(root/'http-attempts'/(digest(canonical(attempt).encode())+'.json'),(canonical(attempt)+'\n').encode())
        manifest=prepare(c,body,root);capture={'http':http,'batch_id':manifest['batch_id'],'cell_count':manifest['cell_count']}
        immutable(root/'captures'/(digest(canonical(capture).encode())+'.json'),(canonical(capture)+'\n').encode())
        state['capture']=capture;state.pop('refresh_pending');save_state(state_file,state);return manifest
    finally:
        if lock.read_text()!=token:raise ValueError('NHWDS intake lock owner changed')
        lock.unlink()



def verify_batch(c,manifest,output):
    import re
    root=Path(output).resolve();file=Path(manifest).resolve();m=json.loads(file.read_text())
    if not re.fullmatch('[a-f0-9]{64}',m['source_sha256']) or file!=root/'batches'/m['batch_id']/'manifest.json':raise ValueError('Exact NHWDS manifest required')
    return _prepare(c,(root/'originals'/m['source_sha256']/'source.html').read_bytes(),root,verify_only=True)


def run_cli(dataset):
    import argparse,signal
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--capture',type=Path);parser.add_argument('--verify-manifest',type=Path)
    args=parser.parse_args();c=json.loads(Path('config/bronze/nhwds_summary',dataset+'.json').read_text())
    if c['dataset_id']!=dataset:raise ValueError('Literal NHWDS source identity drift')
    def terminated(signum,frame):raise SystemExit(128+signum)
    previous=signal.signal(signal.SIGTERM,terminated)
    try:
        if args.verify_manifest:
            if args.capture:raise ValueError('Read-only verification cannot acquire')
            result=verify_batch(c,args.verify_manifest,args.output)
        else:result=prepare(c,args.capture.read_bytes(),args.output) if args.capture else acquire(c,args.output)
        print(json.dumps(result))
    finally:signal.signal(signal.SIGTERM,previous)
