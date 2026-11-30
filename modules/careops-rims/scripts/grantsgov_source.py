"""Complete declared Grants.gov search and exact details; no eligibility decisions.

SPDX-License-Identifier: Apache-2.0
"""
import json,time
from concurrent.futures import ThreadPoolExecutor,as_completed
from datetime import UTC,datetime
from pathlib import Path
from urllib.request import Request
from urllib.error import HTTPError
from scripts.source_http_retry import guarded_urlopen
from scripts.source_capture_receipt import create_output,write_verified,commit_generation,strict_json

BASE='https://api.grants.gov/v1/api/'


def validate_search(raw,request,total=None):
    value=strict_json(raw)
    if type(value.get('errorcode'))is not int or value.get('errorcode')!=0:raise ValueError('Provider search error envelope')
    data=value.get('data',{});found=data.get('hitCount');rows=data.get('oppHits');start=request['startRecordNum']
    if type(found)is not int or not 0<=found<=10000 or not isinstance(rows,list):raise ValueError('Bounded search envelope required')
    if data.get('startRecord')!=start or (total is not None and total!=found):raise ValueError('Search count/paging drift')
    params=data.get('searchParams',{})
    if any(params.get(k)!=v for k,v in request.items()):raise ValueError('Echoed source query differs')
    if len(rows)!=min(request['rows'],max(0,found-start)):raise ValueError('Truncated search response')
    ids=[]
    for row in rows:
        if not isinstance(row,dict) or not str(row.get('id','')).isdigit() or not isinstance(row.get('number'),str) or row.get('oppStatus') not in request['oppStatuses'].split('|'):raise ValueError('Invalid source opportunity identity/status')
        ids.append(str(row['id']))
    if len(ids)!=len(set(ids)):raise ValueError('Duplicate source opportunity')
    return found,rows


def validate_detail(raw,hit):
    value=strict_json(raw);data=value.get('data',{})
    if type(value.get('errorcode'))is not int or value.get('errorcode')!=0 or str(data.get('id'))!=str(hit['id']) or data.get('opportunityNumber')!=hit['number']:raise ValueError('Exact opportunity detail identity differs')
    return data


def capture(query,output,*,seed=None,retained=None,retained_search=None,opener=guarded_urlopen,workers=4):
    if set(query)!={'keyword','oppStatuses','rows','startRecordNum'} or not isinstance(query['keyword'],str) or not query['keyword'].strip() or query['oppStatuses']!='forecasted|posted' or query['rows']!=100 or query['startRecordNum']!=0:raise ValueError('Explicit bounded discovery profile required')
    if type(workers)is not int or not 1<=workers<=4:raise ValueError('Bounded read concurrency required')
    output=create_output(Path(output));manifest={'source':'grantsgov','scope':'declared lexical posted/forecasted opportunity search plus exact details; mixed source dates explicit','query':query,'captured_utc':datetime.now(UTC).isoformat(),'files':[],'reused_details':[]};hits=[];details=[];total=None;start=0
    def read(endpoint,body):
        try:
            with opener(Request(BASE+endpoint,data=json.dumps(body).encode(),headers={'Content-Type':'application/json','Accept':'application/json'},method='POST'),timeout=45) as response:return response.status,dict(response.headers),response.read(16000001)
        except HTTPError as error:
            try:return error.code,dict(error.headers),error.read(16000001)
            finally:error.close()
    def store(name,raw,http,headers,endpoint,body,reused=False):
        if len(raw)>16000000:raise ValueError('Raw response exceeds bounded size')
        entry=write_verified(output,name,raw)
        metadata={**entry,'endpoint':BASE+endpoint,'request':body,'http':http,'headers':headers,'reused':reused,'observed_utc':datetime.now(UTC).isoformat()}
        receipt=write_verified(output,'receipt-'+name,json.dumps(metadata,sort_keys=True).encode())
        manifest['files'].extend([metadata,{**receipt,'role':'capture_metadata','endpoint':BASE+endpoint}])
        if http!=200:raise ValueError('Provider HTTP '+str(http)+'; no retry')
    try:
        while True:
            body={**query,'startRecordNum':start}
            cached=(retained_search or {}).get(start)
            if cached and cached['request']==body:http,headers,raw=200,cached['headers'],cached['raw'];reused=True
            elif seed and seed['request']==body:http,headers,raw=200,seed['headers'],seed['raw'];reused=True
            else:http,headers,raw=read('search2',body);reused=False
            store(f'search-{start:05d}.json',raw,http,headers,'search2',body,reused)
            total,page=validate_search(raw,body,total);hits.extend(page)
            if len({str(h['id']) for h in hits})!=len(hits):raise ValueError('Repeated search ID across pages')
            if len(hits)==total:break
            start+=100
        pending=[]
        for hit in hits:
            old=(retained or {}).get(str(hit['id']))
            if old:
                validate_detail(old['raw'],hit);store('detail-'+str(hit['id'])+'.json',old['raw'],200,old['headers'],'fetchOpportunity',{'opportunityId':int(hit['id'])},True);manifest['reused_details'].append(old['provenance']);details.append(validate_detail(old['raw'],hit))
            else:pending.append(hit)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures={pool.submit(read,'fetchOpportunity',{'opportunityId':int(hit['id'])}):hit for hit in pending}
            try:
                for future in as_completed(futures):
                    hit=futures[future];http,headers,raw=future.result();store('detail-'+str(hit['id'])+'.json',raw,http,headers,'fetchOpportunity',{'opportunityId':int(hit['id'])});details.append(validate_detail(raw,hit))
                    if len(details)%50==0:print(json.dumps({'details_retained':len(details),'total':len(hits)}),flush=True)
            except Exception:
                for future in futures:future.cancel()
                raise
        if len(details)!=total:raise ValueError('Missing opportunity details')
        manifest.update(opportunities=total,detail_responses=len(details));return commit_generation(output,'opportunities.json',details,manifest)
    except Exception as error:
        write_verified(output,'failure.json',json.dumps({**manifest,'complete':False,'error':str(error)}).encode());raise
