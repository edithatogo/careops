"""Bounded OpenAIRE V3 bronze capture; no canonical admission.

SPDX-License-Identifier: Apache-2.0
"""
import json
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request
from urllib.error import HTTPError
from scripts.source_capture_receipt import create_output, write_verified, commit_generation, validate_dois, strict_json
from scripts.source_http_retry import guarded_urlopen

API = 'https://api.openaire.eu/graph/v3/research-products'


def query_url(ids, page):
    validate_dois(ids)
    if len(ids) > 5 or type(page) is not int or not 1 <= page <= 100:
        raise ValueError('At most five exact DOI values and bounded offset pages')
    return API+'?'+urlencode({'pid':' OR '.join(json.dumps(x) for x in ids),'pageSize':100,'page':page})


def validate_page(raw, page, total=None):
    value = strict_json(raw)
    header, rows = value.get('header', {}), value.get('results')
    found = header.get('numFound')
    if type(found) is not int or not 0 <= found <= 10000 or not isinstance(rows,list):
        raise ValueError('Complete bounded result envelope required')
    if header.get('page') != page or header.get('pageSize') != 100 or (total is not None and found != total):
        raise ValueError('Paging/count drift')
    expected = min(100, max(0,found-(page-1)*100))
    if len(rows) != expected or any(not isinstance(r,dict) or not isinstance(r.get('id'),str) or not r['id'] for r in rows):
        raise ValueError('Truncated or invalid raw records')
    keys=[r['id'] for r in rows]
    if len(set(keys)) != len(keys):
        raise ValueError('Duplicate record identity')
    return found,rows


def capture(ids, output, *, seed=None, opener=guarded_urlopen, max_requests=40):
    ids=validate_dois(ids)
    if not 1 <= max_requests <= 50:
        raise ValueError('Bounded anonymous request budget required')
    output=create_output(Path(output));rows=[];requests=0
    manifest={'source':'openaire','api':'v3','attribution':'OpenAIRE Graph (CC-BY)',
              'scope':'exact connected-publication DOI queries; source assertions only',
              'requested_ids':ids,'captured_utc':datetime.now(UTC).isoformat(),'files':[],'queries':[]}
    try:
        for batch,start in enumerate(range(0,len(ids),5)):
            selected=ids[start:start+5];page=1;total=None;seen=set()
            while True:
                url=query_url(selected,page)
                if seed and seed['url']==url:
                    raw=seed['raw'];headers=seed['headers'];reused=True
                else:
                    if requests >= max_requests:raise ValueError('Anonymous budget exhausted; retained pages remain partial')
                    requests+=1
                    try:
                        with opener(Request(url,headers={'Accept':'application/json','User-Agent':'CHHHS-RIMS-source-retention/1.0'}),timeout=45) as response:
                            raw=response.read(16000001);headers=dict(response.headers)
                    except HTTPError as error:
                        entry=write_verified(output,f'http-error-{requests:03d}.bin',error.read(16000001))
                        manifest['files'].append({**entry,'source_url':url,'http':error.code,'response_headers':dict(error.headers)})
                        raise
                    reused=False
                if len(raw)>16000000:raise ValueError('Raw page exceeds bounded size')
                entry=write_verified(output,f'query-{batch:03d}-page-{page:03d}.json',raw)
                manifest['files'].append({**entry,'source_url':url,'http':200,'response_headers':headers,'reused':reused})
                total,records=validate_page(raw,page,total)
                keys={r['id'] for r in records}
                if seen.intersection(keys):raise ValueError('Repeated source ID across pages')
                seen.update(keys);rows.extend(records)
                if len(seen)==total:break
                page+=1
            manifest['queries'].append({'doi_ids':selected,'total':total,'pages':page,'complete':True})
        manifest.update(requests_this_capture=requests,raw_records=len(rows))
        return commit_generation(output,'research-products.json',rows,manifest)
    except Exception as error:
        write_verified(output,'failure.json',json.dumps({**manifest,'complete':False,'requests_this_capture':requests,'error_type':type(error).__name__,'error':str(error)},ensure_ascii=False).encode())
        raise


if __name__ == '__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ids-file',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args()
    result=capture(strict_json(args.ids_file.read_bytes())['doi_ids'],args.output)
    print(json.dumps({'complete':result['complete'],'raw_records':result['raw_records']}))
