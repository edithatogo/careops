"""Normalised source observations, not institutional publication decisions."""
from __future__ import annotations
import hashlib
import json
import math
import re
from datetime import datetime, date
from urllib.parse import urlsplit, parse_qsl, unquote

VERSION='1.0.0'
PROVIDERS={'openalex','crossref','pubmed','europepmc','datacite','orcid','ror','icite',
           'unpaywall','semanticscholar','opencitations','clinicaltrials','arc','nhmrc',
           'dimensions_metrics','dimensions_analytics','openaire'}
KINDS={'work','person','organisation','trial','grant'}
SECRET_KEYS={'api_key','key','token','access_token','client_secret','authorization','email','mailto'}

def canonical_bytes(value) -> bytes:
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')

def identifier(scheme: str, value) -> str | None:
    if value is None or isinstance(value,bool): return None
    s=str(value).strip()
    if scheme=='doi':
        s=re.sub(r'^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)','',s,flags=re.I).lower()
        return s if re.fullmatch(r'10\.\d{4,9}/\S+',s) and not any(ord(c)<32 for c in s) else None
    if scheme=='pmid':
        s=re.sub(r'^https?://pubmed\.ncbi\.nlm\.nih\.gov/','',s).rstrip('/')
        return str(int(s)) if s.isascii() and s.isdigit() and int(s)>0 else None
    if scheme=='pmcid':
        return s.upper() if re.fullmatch(r'PMC[1-9]\d*',s,re.I) else None
    if scheme=='openalex':
        s=s.rstrip('/').split('/')[-1]
        return s if re.fullmatch(r'W[1-9]\d*',s) else None
    if scheme=='orcid':
        s=s.rstrip('/').split('/')[-1].upper()
        if not re.fullmatch(r'\d{4}-\d{4}-\d{4}-\d{3}[\dX]',s): return None
        flat=s.replace('-','');total=0
        for c in flat[:-1]: total=(total+int(c))*2
        checksum=(12-(total%11))%11
        return s if flat[-1]==('X' if checksum==10 else str(checksum)) else None
    if scheme=='ror':
        s=s.rstrip('/').split('/')[-1].lower()
        return s if re.fullmatch(r'0[a-hj-km-np-tv-z0-9]{6}[0-9]{2}',s) else None
    if scheme=='actrn':
        return s[:-1].upper()+'p' if re.fullmatch(r'ACTRN\d{14}p',s,re.I) else s.upper() if re.fullmatch(r'ACTRN\d{14}',s,re.I) else None
    if scheme=='nct':
        return s.upper() if re.fullmatch(r'NCT\d{8}',s,re.I) else None
    if scheme=='s2':
        return s if re.fullmatch(r'[A-Fa-f0-9]{40}',s) else None
    raise ValueError('unsupported identifier namespace: '+scheme)

def instant(text: str) -> datetime:
    if not isinstance(text,str) or 'T' not in text: raise ValueError('timestamp must be timezone-aware ISO 8601')
    try: d=datetime.fromisoformat(text.replace('Z','+00:00'))
    except (ValueError,TypeError) as exc: raise ValueError('invalid timestamp') from exc
    if d.tzinfo is None or d.utcoffset() is None: raise ValueError('timestamp timezone is required')
    return d

def date_item(value, role='publication') -> dict | None:
    if value is None or value=='': return None
    if isinstance(value,(list,tuple)):
        if not 1<=len(value)<=3: raise ValueError('invalid date parts')
        value='-'.join([f'{int(value[0]):04d}']+[f'{int(v):02d}' for v in value[1:]])
    value=str(value).strip()
    patterns={4:('year','-01-01'),7:('month','-01'),10:('day','')}
    if len(value) not in patterns: raise ValueError('unsupported publication date precision')
    precision,suffix=patterns[len(value)]
    if not re.fullmatch(r'\d{4}(?:-\d{2}){0,2}',value): raise ValueError('malformed date')
    date.fromisoformat(value+suffix)
    return {'role':role,'value':value,'precision':precision}

def observation(provider,record_id,observed_at,url,payload: bytes,kind='work') -> dict:
    if provider not in PROVIDERS or not str(record_id).strip() or kind not in KINDS:
        raise ValueError('unknown provider, empty source identity or invalid entity kind')
    instant(observed_at)
    return {'schema_version':VERSION,'provider':provider,'source_record_id':str(record_id),
      'observed_at':observed_at,'request_url':url,'payload_sha256':hashlib.sha256(payload).hexdigest(),
      'kind':kind,'identifiers':{},'title':None,'work_type':None,'dates':[],
      'authorships':[],'references':[],'metrics':[],'topics':[],'relations':[],
      'rights':{'metadata_redistribution':'unreviewed','full_text':'not_retrieved'},
      'attribution':{'status':'candidate','basis':'provider_assertion_not_adjudication'}}

def validate(o: dict) -> None:
    required={'schema_version','provider','source_record_id','observed_at','request_url','payload_sha256',
              'kind','identifiers','title','work_type','dates','authorships','references','metrics',
              'topics','relations','rights','attribution'}
    if not isinstance(o,dict) or set(o)!=required: raise ValueError('source observation fields do not match contract')
    if o['schema_version']!=VERSION or o['provider'] not in PROVIDERS or o['kind'] not in KINDS:
        raise ValueError('unsupported source schema, provider or entity kind')
    if not isinstance(o['source_record_id'],str) or not o['source_record_id'].strip():raise ValueError('missing source ID')
    instant(o['observed_at'])
    u=urlsplit(o['request_url'])
    if u.scheme!='https' or not u.hostname or u.username or u.password: raise ValueError('unsafe request URL')
    if any(k.lower() in SECRET_KEYS for k,v in parse_qsl(u.query)): raise ValueError('credentials/contact must be removed from receipt URL')
    if not re.fullmatch(r'[0-9a-f]{64}',o['payload_sha256']): raise ValueError('missing payload digest')
    if not isinstance(o['identifiers'],dict):raise ValueError('identifiers object required')
    for scheme,v in o['identifiers'].items():
        if identifier(scheme,v)!=v: raise ValueError('noncanonical identifier '+scheme)
    if o['attribution']!={'status':'candidate','basis':'provider_assertion_not_adjudication'}:
        raise ValueError('source records cannot confer reviewed attribution')
    if o['rights'].get('metadata_redistribution') not in {'unreviewed','allowed','restricted'}:
        raise ValueError('missing metadata rights status')
    for field in ('dates','authorships','references','metrics','topics','relations'):
        if not isinstance(o[field],list) or any(not isinstance(item,dict) for item in o[field]):
            raise ValueError('nested source collection must contain objects: '+field)
    for field in ('title','work_type'):
        if o[field] is not None and not isinstance(o[field],str):raise ValueError('optional source text must be text')
    for d in o['dates']:
        if set(d)!={'value','precision','role'} or date_item(d['value'],d['role'])!=d: raise ValueError('invalid source date')
        if d['role'] not in {'publication','online','print','index','deposit','modified','created'}: raise ValueError('unknown date role')
    for r in o['references']:
        if set(r)!={'scheme','id'} or identifier(r['scheme'],r['id'])!=r['id']:raise ValueError('invalid reference identifier')
    for metric in o['metrics']:
        if set(metric)!={'name','value','definition'}:raise ValueError('unexpected metric fields')
        if not isinstance(metric.get('name'),str) or not metric.get('definition'): raise ValueError('undefined metric')
        value=metric.get('value')
        if value is not None and (isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or value<0):
            raise ValueError('metric is missing or finite nonnegative numeric, never NaN/boolean')
    canonical_bytes(o)
