"""Complete raw batched NIH RePORTER PMID searches; no award attribution.

SPDX-License-Identifier: Apache-2.0
"""
import json,time
from datetime import UTC,datetime
from pathlib import Path
from urllib.request import Request
from urllib.error import HTTPError
from scripts.source_http_retry import guarded_urlopen
from scripts.source_capture_receipt import create_output,write_verified,commit_generation,strict_json

ENDPOINT='https://api.reporter.nih.gov/v2/publications/search'


def request_body(pmids,offset):
    if not isinstance(pmids,list) or not 1<=len(pmids)<=250 or len(set(pmids))!=len(pmids) or any(type(p)is not int or not 0<p<2147483648 for p in pmids):
        raise ValueError('Exact unique int32 PMID batch required')
    if type(offset)is not int or not 0<=offset<=9999:raise ValueError('Bounded publication offset required')
    return {'criteria':{'pmids':pmids},'offset':offset,'limit':500,'sort_field':'core_project_nums','sort_order':'asc'}


def validate_page(raw,request,total=None):
    data=strict_json(raw);meta=data.get('meta',{});rows=data.get('results');found=meta.get('total')
    if type(found)is not int or not 0<=found<=10000 or not isinstance(rows,list):raise ValueError('Complete publication envelope required')
    if any(meta.get(k)!=request[k] for k in ['offset','limit','sort_field','sort_order']) or (total is not None and total!=found):raise ValueError('Paging/profile drift')
    if len(rows)!=min(500,max(0,found-request['offset'])):raise ValueError('Truncated result page')
    keys=[]
    for row in rows:
        if not isinstance(row,dict) or type(row.get('pmid'))is not int or row['pmid'] not in request['criteria']['pmids'] or not isinstance(row.get('coreproject'),str) or not row['coreproject'] or (row.get('applid')is not None and type(row['applid'])is not int):raise ValueError('Response identity outside exact batch')
        keys.append((row['pmid'],row['coreproject']))
    if len(set(keys))!=len(keys):raise ValueError('Duplicate PMID/core-project identity')
    return found,rows,keys


def capture(pmids,output,*,seed=None,opener=guarded_urlopen,sleep=time.sleep):
    if not isinstance(pmids,list) or not pmids or pmids!=sorted(set(pmids)):raise ValueError('Ordered unique PMID scope required')
    for start in range(0,len(pmids),250):request_body(pmids[start:start+250],0)
    output=create_output(Path(output));manifest={'source':'nih_reporter','scope':'known canonical publication PMID batches; full responses; not agency or institutional attribution','profile':'publication_batched_pmids_v1','requested_pmids':pmids,'captured_utc':datetime.now(UTC).isoformat(),'files':[],'queries':[]};rows=[];calls=0
    try:
        for batch,start in enumerate(range(0,len(pmids),250)):
            selected=pmids[start:start+250];offset=0;total=None;seen=set()
            while True:
                body=request_body(selected,offset)
                if seed and body==seed['request']:raw=seed['raw'];headers=seed['headers'];reused=True
                else:
                    sleep(1.05);calls+=1;reused=False
                    try:
                        with opener(Request(ENDPOINT,data=json.dumps(body).encode(),headers={'Content-Type':'application/json','Accept':'application/json'},method='POST'),timeout=45) as response:raw=response.read(16000001);headers=dict(response.headers)
                    except HTTPError as error:
                        entry=write_verified(output,f'http-error-{calls:03d}.bin',error.read(16000001));manifest['files'].append({**entry,'request':body,'http':error.code,'headers':dict(error.headers)});raise
                if len(raw)>16000000:raise ValueError('Oversized raw response')
                entry=write_verified(output,f'batch-{batch:03d}-offset-{offset:05d}.json',raw);manifest['files'].append({**entry,'endpoint':ENDPOINT,'request':body,'http':200,'headers':headers,'reused':reused})
                total,page,keys=validate_page(raw,body,total)
                if seen.intersection(keys):raise ValueError('Repeated source identity across pages')
                seen.update(keys);rows.extend(page)
                if len(seen)==total:break
                offset+=500
            manifest['queries'].append({'pmids':selected,'total':total,'complete':True})
        manifest.update(requests_this_capture=calls,records=len(rows));return commit_generation(output,'publication-project-references.json',rows,manifest)
    except Exception as error:
        write_verified(output,'failure.json',json.dumps({**manifest,'complete':False,'error':str(error),'requests_this_capture':calls}).encode());raise
