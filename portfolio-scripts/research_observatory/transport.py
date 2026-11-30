"""Bounded read-only API transport. Network use is opt-in and endpoints are fixed."""
from __future__ import annotations
import hashlib, json, time
from datetime import datetime, timezone
from urllib.parse import urlsplit,urlunsplit,parse_qsl,urlencode
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError
from .model import SECRET_KEYS

HOSTS={'crossref':'api.crossref.org','openalex':'api.openalex.org','pubmed':'eutils.ncbi.nlm.nih.gov',
 'europepmc':'www.ebi.ac.uk','datacite':'api.datacite.org','orcid':'pub.orcid.org','ror':'api.ror.org',
 'icite':'icite.od.nih.gov','unpaywall':'api.unpaywall.org','semanticscholar':'api.semanticscholar.org',
 'opencitations':'opencitations.net','clinicaltrials':'clinicaltrials.gov','dimensions_metrics':'metrics-api.dimensions.ai'}

class AccessBlocked(RuntimeError): pass
class RetryExhausted(RuntimeError): pass

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        raise AccessBlocked('redirect refused; provider endpoint must be explicitly reviewed')

def safe_url(url):
    p=urlsplit(url)
    if p.username or p.password: raise ValueError('credentials in URL authority forbidden')
    return urlunsplit((p.scheme,p.netloc,p.path,urlencode([(k,v) for k,v in parse_qsl(p.query,keep_blank_values=True) if k.lower() not in SECRET_KEYS]),''))

def validate_url(provider,url):
    p=urlsplit(url)
    if provider not in HOSTS or p.scheme!='https' or p.hostname!=HOSTS[provider] or p.port not in (None,443) or p.username or p.password:
        raise ValueError('provider URL is outside read-only allowlist')
    if any(ord(c)<32 for c in url):raise ValueError('control character in URL')

def _fetch(url,headers):
    try:
        with build_opener(NoRedirect).open(Request(url,headers=headers,method='GET'),timeout=25) as r:
            body=r.read(16_777_217)
            if len(body)>16_777_216: raise AccessBlocked('response size exceeds bound')
            return r.status,dict(r.headers),body
    except HTTPError as e:
        return e.code,dict(e.headers),b'' # Never log error body with possible tokens.

class Client:
    def __init__(self,*,live=False,fetch=None,sleep=time.sleep,max_attempts=3,min_interval=1.0):
        if max_attempts<1 or max_attempts>5 or min_interval<0: raise ValueError('unsafe retry/rate budget')
        self.live=live;self.fetch=fetch;self.sleep=sleep;self.attempts=max_attempts;self.interval=min_interval
    def get(self,provider,url,headers=None):
        validate_url(provider,url)
        if self.fetch is None and not self.live: raise AccessBlocked('network disabled; pass explicit live opt-in')
        h={'Accept':'application/json','User-Agent':'CareOps-ResearchObservatory/0.1.0'}
        h.update(headers or {})
        if self.fetch is None and provider=='orcid' and not h.get('Authorization'):
            raise AccessBlocked('ORCID /read-public token required; do not use anonymous search as a deployment strategy')
        fetch=self.fetch or _fetch
        for attempt in range(self.attempts):
            if self.interval: self.sleep(self.interval)
            try: status,rheaders,body=fetch(url,h)
            except AccessBlocked: raise
            except (OSError,TimeoutError):
                if attempt+1==self.attempts: raise RetryExhausted('network failure; no source result obtained') from None
                self.sleep(2**attempt);continue
            if status in (401,402,403):raise AccessBlocked('credential, entitlement or budget gate; no automatic retry')
            if 300<=status<400:raise AccessBlocked('redirect not automatically followed')
            if status in (429,500,502,503,504):
                if attempt+1==self.attempts:raise RetryExhausted('source retry budget exhausted')
                value=next((v for k,v in rheaders.items() if k.lower()=='retry-after'),None)
                try: delay=float(value) if value is not None else float(2**attempt)
                except (ValueError,TypeError):raise AccessBlocked('non-numeric retry-after; schedule later rather than retry early') from None
                if not 0<=delay<=60:raise AccessBlocked('retry wait exceeds this run budget')
                self.sleep(delay);continue
            if status!=200:raise AccessBlocked('source returned HTTP '+str(status))
            digest=hashlib.sha256(body).hexdigest()
            return {'provider':provider,'request_url':safe_url(url),'observed_at':datetime.now(timezone.utc).isoformat(),
                    'http_status':status,'payload_sha256':digest,'body':body,'attempts':attempt+1,
                    'etag':next((v for k,v in rheaders.items() if k.lower()=='etag'),None)}
        raise RetryExhausted('source retries exhausted')

class PageLedger:
    """Account for source pages without confusing a search hit count with a census."""
    def __init__(self): self.ids=set();self.cursors=set();self.total=None;self.complete=False;self.pages=0;self.failed=False
    def add(self,ids,*,total=None,next_cursor=None):
        self.complete=False
        if self.failed: raise ValueError('page ledger already failed')
        if total is not None and (isinstance(total,bool) or not isinstance(total,int) or total<0):self.failed=True;raise ValueError('invalid reported total')
        if self.total is not None and total is not None and self.total!=total:self.failed=True;raise ValueError('source total changed; restart a snapshot')
        if self.total is None:self.total=total
        if len(ids)!=len(set(ids)) or any(x in self.ids for x in ids) or (next_cursor is not None and next_cursor in self.cursors):
            self.failed=True;raise ValueError('duplicate source IDs or repeated cursor')
        self.ids.update(ids);self.pages+=1
        if next_cursor is not None:self.cursors.add(next_cursor)
        if self.total is not None and len(self.ids)>self.total:self.failed=True;raise ValueError('more IDs than source total')
        self.complete=next_cursor is None and self.total is not None and len(self.ids)==self.total
    def summary(self):
        return {'pages':self.pages,'unique_source_ids':len(self.ids),'reported_total':self.total,'complete':self.complete,'failed':self.failed}
