"""Bounded, read-only provider harvests with local immutable response receipts.

The contract distinguishes source-query completeness from institutional census
completeness. There is no scheduler, background job, paid entitlement enrolment,
private registry input or automatic publication of harvested records.
"""
from __future__ import annotations
import errno,hashlib,json,os,re,tempfile
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import quote,urlencode,urlsplit,parse_qsl,urlunsplit
from . import model,adapters,transport


def _id(selector,key):
    value=model.identifier(key,selector.get(key))
    if not value:raise ValueError('valid '+key+' is required')
    return value

SELECTORS={'openalex':{'institution','openalex'},'crossref':{'doi'},'pubmed':{'pmids'},
 'europepmc':{'query'},'clinicaltrials':{'nct'},'datacite':{'doi'},'orcid':{'orcid'},
 'ror':{'ror'},'icite':{'pmids'},'unpaywall':{'doi'},'semanticscholar':{'doi'},
 'dimensions_analytics':{'doi'},'dimensions_metrics':{'doi'},'opencitations':{'doi'},
 'openaire':{'query'},'arc':set(),'nhmrc':set()}

def validate_selector(provider,selector):
    if not isinstance(selector,dict):raise ValueError('selector must be an object')
    if provider in SELECTORS:
        if set(selector)-SELECTORS[provider]:raise ValueError('unexpected selector keys; credentials belong only in environment')
        if provider=='openalex' and set(selector)=={'institution','openalex'}:raise ValueError('choose one exact-record or institution query mode')
    elif selector:raise ValueError('selector for unqualified provider is not accepted')

def request(provider: str, selector: dict, credentials: dict | None=None) -> dict:
    validate_selector(provider,selector)
    c=credentials or {};h={};expected=None;mode='exact';params={}
    if provider in {'dimensions_analytics','openaire','arc','nhmrc','opencitations'}:
        raise transport.AccessBlocked('registered/import-only provider: live request route not qualified in this release')
    if provider=='openalex':
        if not c.get('OPENALEX_API_KEY'):raise transport.AccessBlocked('OpenAlex API key required for repeatable production use')
        params['api_key']=c['OPENALEX_API_KEY']
        if selector.get('institution'):
            institution=selector['institution']
            if not re.fullmatch(r'I[1-9]\d*',institution):raise ValueError('OpenAlex institution ID is required, not a title keyword')
            url='https://api.openalex.org/works';params.update({'filter':'authorships.institutions.id:'+institution,'cursor':'*','per-page':100});mode='cursor'
        else:
            wid=_id(selector,'openalex');url='https://api.openalex.org/works/'+wid;expected=[wid]
    elif provider=='dimensions_metrics':
        if c.get('DIMENSIONS_METRICS_REGISTERED')!='true':
            raise transport.AccessBlocked('Dimensions organisational registration/terms approval not attested')
        doi=_id(selector,'doi')
        url='https://metrics-api.dimensions.ai/doi/'+quote(doi,safe='')
        expected=[doi]
    elif provider=='crossref':
        doi=_id(selector,'doi');url='https://api.crossref.org/works/'+quote(doi,safe='');expected=[doi]
        if c.get('CONTACT_EMAIL'):params['mailto']=c['CONTACT_EMAIL']
    elif provider=='pubmed':
        ids=selector.get('pmids') or []
        if not ids or len(ids)>200 or any(model.identifier('pmid',x) is None for x in ids):raise ValueError('PubMed expects 1–200 valid PMIDs')
        ids=[model.identifier('pmid',x) for x in ids]
        if len(ids)!=len(set(ids)):raise ValueError('duplicate requested PMID')
        url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi';params={'db':'pubmed','retmode':'xml','id':','.join(ids)};expected=ids
        h['Accept']='application/xml'
        if c.get('NCBI_API_KEY'):params['api_key']=c['NCBI_API_KEY']
    elif provider=='europepmc':
        query=selector.get('query')
        if not isinstance(query,str) or not query.strip() or len(query)>2000:raise ValueError('bounded Europe PMC query required')
        url='https://www.ebi.ac.uk/europepmc/webservices/rest/search';params={'query':query,'format':'json','resultType':'core','pageSize':100,'cursorMark':'*'};mode='cursor'
    elif provider=='clinicaltrials':
        nct=_id(selector,'nct');url='https://clinicaltrials.gov/api/v2/studies/'+nct;expected=[nct]
    elif provider=='datacite':
        doi=_id(selector,'doi');url='https://api.datacite.org/dois/'+quote(doi,safe='');expected=[doi]
    elif provider=='orcid':
        oid=_id(selector,'orcid')
        if not c.get('ORCID_TOKEN'):raise transport.AccessBlocked('ORCID read-public access token required')
        url='https://pub.orcid.org/v3.0/'+oid+'/record';h={'Authorization':'Bearer '+c['ORCID_TOKEN'],'Accept':'application/vnd.orcid+json'};expected=[oid]
    elif provider=='ror':
        rid=_id(selector,'ror');url='https://api.ror.org/v2/organizations/'+rid;expected=[rid]
    elif provider=='icite':
        ids=selector.get('pmids') or []
        if not ids or len(ids)>200 or any(model.identifier('pmid',x) is None for x in ids):raise ValueError('iCite expects 1–200 valid PMIDs')
        expected=[model.identifier('pmid',x) for x in ids]
        if len(expected)!=len(set(expected)):raise ValueError('duplicate requested PMID')
        url='https://icite.od.nih.gov/api/pubs';params={'pmids':','.join(expected)}
    elif provider=='unpaywall':
        doi=_id(selector,'doi');email=c.get('UNPAYWALL_EMAIL')
        if not email or '@' not in email or email.lower().endswith(('@example.org','@example.com','@example.invalid')):
            raise transport.AccessBlocked('a legitimate project contact email must be configured for Unpaywall')
        url='https://api.unpaywall.org/v2/'+quote(doi,safe='');params={'email':email};expected=[doi]
    elif provider=='semanticscholar':
        doi=_id(selector,'doi');url='https://api.semanticscholar.org/graph/v1/paper/DOI:'+quote(doi,safe='')
        params={'fields':'paperId,title,year,publicationDate,externalIds,citationCount,referenceCount,references.externalIds,references.paperId'}
        if c.get('SEMANTIC_SCHOLAR_KEY'):h['x-api-key']=c['SEMANTIC_SCHOLAR_KEY']
    else:raise ValueError('unimplemented live provider')
    if params:url+='?'+urlencode(params)
    transport.validate_url(provider,url)
    return {'url':url,'headers':h,'mode':mode,'expected_source_ids':expected}

def _cursor_url(url,provider,cursor):
    p=urlsplit(url);q=dict(parse_qsl(p.query,keep_blank_values=True));q['cursor' if provider=='openalex' else 'cursorMark']=cursor
    return urlunsplit((p.scheme,p.netloc,p.path,urlencode(q),''))

def _write(path,body,*,replace=False):
    if isinstance(body,str):body=body.encode('utf-8')
    if path.exists() and not replace:
        if path.read_bytes()!=body:raise ValueError('immutable snapshot collision')
        return
    name=None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent,prefix='.harvest-',delete=False) as tmp:
            name=tmp.name;tmp.write(body);tmp.flush();os.fsync(tmp.fileno())
        os.replace(name,path)
    finally:
        if name is not None and os.path.exists(name):os.unlink(name)


def _checkpoint_write(path: Path, provider: str, selector: dict, receipts: list[dict]):
    """Atomic recovery receipt. The selector is credential-free and URLs are redacted."""
    payload={'schema_version':'1.0.0','provider':provider,'selector':selector,'receipts':receipts}
    _write(path,json.dumps(payload,ensure_ascii=False,sort_keys=True,allow_nan=False)+'\n',replace=True)


@contextmanager
def _snapshot_writer(output):
    """The OS releases the writer lock if a harvesting process is interrupted."""
    with (output / '.harvest.lock').open('a+b') as lock:
        try:
            if os.name == 'nt':
                import msvcrt
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            if exc.errno in (errno.EACCES, errno.EAGAIN):
                raise ValueError('another harvest is using this snapshot directory') from exc
            raise
        yield


def _checkpoint_open(path: Path, provider: str, selector: dict) -> list[dict]:
    if path.stat().st_size>2_000_000:raise ValueError('oversized recovery checkpoint')
    obj=json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(obj,dict) or obj.get('schema_version')!='1.0.0' or obj.get('provider')!=provider or obj.get('selector')!=selector:
        raise ValueError('recovery checkpoint source or selector mismatch')
    receipts=obj.get('receipts')
    if not isinstance(receipts,list) or not receipts or len(receipts)>100:
        raise ValueError('invalid recovery page receipts')
    return receipts


def _replay_checkpoint(output: Path, provider: str, receipts: list[dict], ledger):
    """Reparse and checksum prior pages; never trust checkpoint totals or identities."""
    records=[]
    for index,receipt in enumerate(receipts):
        if not isinstance(receipt,dict) or receipt.get('provider')!=provider or receipt.get('page')!=index+1:
            raise ValueError('recovery page identity mismatch')
        rel=receipt.get('payload_path')
        suffix='.xml' if provider=='pubmed' else '.json'
        if not isinstance(rel,str) or not re.fullmatch(r'raw/[0-9a-f]{64}'+re.escape(suffix),rel):
            raise ValueError('recovery page path is unsafe')
        body=(output/rel).read_bytes()
        if hashlib.sha256(body).hexdigest()!=receipt.get('payload_sha256'):
            raise ValueError('recovery page digest mismatch')
        source_url=receipt.get('request_url','')
        transport.validate_url(provider,source_url)
        if transport.safe_url(source_url)!=source_url:
            raise ValueError('recovery URL must not contain contact or credentials')
        rows=adapters.parse(provider,body,receipt['observed_at'],source_url)
        if len(rows)!=receipt.get('record_count'):
            raise ValueError('recovery record count mismatch')
        cursor=receipt.get('next_cursor')
        if cursor is not None and (not isinstance(cursor,str) or len(cursor)>10000 or not cursor):
            raise ValueError('invalid recovery cursor')
        ledger.add([r['source_record_id'] for r in rows],total=receipt['reported_total'],next_cursor=cursor)
        records.extend(rows)
    return records,receipts[-1].get('next_cursor')


def run(provider,selector,output:Path,*,client=None,credentials=None,max_pages=10,resume=False):
    validate_selector(provider,selector)
    if not 1<=max_pages<=100:raise ValueError('page budget must be 1–100')
    output=Path(output)
    output.mkdir(parents=True,exist_ok=True)
    with _snapshot_writer(output):
        return _harvest(provider,selector,output,client,credentials,max_pages,resume)


def _harvest(provider,selector,output,client,credentials,max_pages,resume):
    manifest = output/'manifest.json'
    checkpoint=output/'checkpoint.json'
    previous = None
    if manifest.exists():
        if not resume:raise FileExistsError('run directory already has a manifest; choose a new snapshot directory')
        previous = json.loads(manifest.read_bytes())
        if not isinstance(previous,dict) or previous.get('schema_version')!='1.0.0':
            raise ValueError('unrecognised recovery manifest')
        if previous.get('complete') is not False or previous.get('stop_reason') not in ('page_budget','blocked'):
            raise FileExistsError('this snapshot is final; choose a new snapshot directory')
        if previous.get('provider')!=provider or previous.get('query_scope')!=selector:
            raise ValueError('recovery manifest source or selector mismatch')
    saved = []
    if checkpoint.exists():
        if not resume:raise ValueError('interrupted run requires explicit resume')
        saved=_checkpoint_open(checkpoint,provider,selector)
    elif resume and not (previous and previous['stop_reason']=='blocked' and previous.get('receipts')==[]):
        raise ValueError('resume requires a saved recovery checkpoint')
    if previous is not None:
        prior_receipts = previous.get('receipts')
        if not isinstance(prior_receipts,list) or saved[:len(prior_receipts)]!=prior_receipts:
            raise ValueError('recovery checkpoint differs from the saved manifest')
    if len(saved)>max_pages:raise ValueError('page budget cannot be less than completed recovery pages')
    (output/'raw').mkdir(exist_ok=True)
    ledger=transport.PageLedger();receipts=[];records=[];stop='page_budget';error=None
    cli=client or transport.Client();plan=None
    try:
        last_cursor=None
        if saved:
            recovered,last_cursor=_replay_checkpoint(output,provider,saved,ledger)
            receipts.extend(saved);records.extend(recovered)
            if last_cursor is None:
                stop='complete_query' if ledger.complete else 'incomplete_source'
        if not saved or last_cursor is not None:
            plan=request(provider,selector,credentials or {})
            url=_cursor_url(plan['url'],provider,last_cursor) if saved else plan['url']
        for page in range(len(saved),max_pages):
            if saved and saved[-1].get('next_cursor') is None:break
            response=cli.get(provider,url,plan['headers']);body=response.pop('body')
            suffix='.xml' if provider=='pubmed' else '.json'
            rel='raw/'+response['payload_sha256']+suffix
            _write(output/rel,body)
            rows=adapters.parse(provider,body,response['observed_at'],response['request_url'])
            ids=[r['source_record_id'] for r in rows];cursor=None
            if plan['mode']=='cursor':
                obj=json.loads(body)
                if provider=='openalex':total=obj['meta']['count'];cursor=obj['meta'].get('next_cursor')
                else:total=obj['hitCount'];cursor=obj.get('nextCursorMark')
                # Europe PMC can repeat its last cursor: accept termination only if unique source count equals reported total.
                if total==len(ledger.ids)+len(ids):cursor=None
            else:
                total=len(plan['expected_source_ids']) if plan['expected_source_ids'] is not None else 1
                if plan['expected_source_ids'] is not None and set(ids)!=set(plan['expected_source_ids']):
                    raise ValueError('returned source IDs differ from requested exact identities')
            ledger.add(ids,total=int(total),next_cursor=cursor)
            records.extend(rows)
            receipts.append({**response,'page':page+1,'payload_path':rel,'record_count':len(rows),'reported_total':int(total),'next_cursor':cursor})
            _checkpoint_write(checkpoint,provider,selector,receipts)
            if cursor is None:
                stop='complete_query' if ledger.complete else 'incomplete_source';break
            url=_cursor_url(url,provider,cursor)
    except (transport.AccessBlocked,transport.RetryExhausted) as exc:
        stop='blocked';error=str(exc);ledger.complete=False
    except (ValueError,KeyError,TypeError) as exc:
        stop='invalid_source';error=type(exc).__name__+': '+str(exc)[:300];ledger.complete=False
    result={'schema_version':'1.0.0','provider':provider,'query_scope':selector,'page_ledger':ledger.summary(),
        'normalised_records':len(records),'complete':ledger.complete,'stop_reason':stop,'error':error,'receipts':receipts,
        'scope_warning':'Completeness is for this exact source query only, never a verified institutional census.',
        'credential_values_recorded':False,'cohort_admission':'none'}
    if len(receipts)<len(saved) and (previous is not None or (output/'observations.jsonl').exists()):
        raise ValueError('saved pages could not be replayed; previous outputs were preserved')
    _write(output/'observations.jsonl',''.join(model.canonical_bytes(r).decode()+'\n' for r in records),replace=resume)
    _write(manifest,json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+'\n',replace=resume)
    return result
