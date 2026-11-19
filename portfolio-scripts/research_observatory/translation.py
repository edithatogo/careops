"""Typed research links and public trial/grant imports; linkage is not impact."""
from __future__ import annotations
import hashlib,math,re
from urllib.parse import urlsplit,parse_qs
from .model import identifier,instant,canonical_bytes,date_item
from .transport import safe_url

DIRECTIONS={'cites':{('work','work')},'funds':{('grant','work'),('grant','trial')},
 'reports':{('work','trial')},'authored':{('person','work')},
 'affiliated_with':{('person','organisation')},'cited_in_policy':{('work','policy')},
 'cited_in_patent':{('work','patent')},'supplements':{('work','work')}}

def link(source_id,source_kind,target_id,target_kind,relation,provider,observed_at,evidence_url):
    if not source_id or not target_id or source_id==target_id or (source_kind,target_kind) not in DIRECTIONS.get(relation,set()):
        raise ValueError('invalid typed relationship or direction')
    if not isinstance(provider,str) or not provider.strip():raise ValueError('source provider required')
    instant(observed_at);p=urlsplit(evidence_url)
    if p.scheme!='https' or not p.hostname or p.username or p.password:raise ValueError('secure source evidence URL required')
    key=[source_id,source_kind,target_id,target_kind,relation,provider,observed_at,safe_url(evidence_url)]
    return {'edge_id':hashlib.sha256(canonical_bytes(key)).hexdigest(),'source_id':source_id,'target_id':target_id,
      'source_kind':source_kind,'target_kind':target_kind,'relation':relation,'provider':provider,'observed_at':observed_at,
      'evidence_url':safe_url(evidence_url),'evidence_level':'source_assertion','causal_effect_claim':False}

def trial(record,observed_at):
    instant(observed_at);p=record.get('protocolSection') or {};ident=p.get('identificationModule') or {}
    nct=identifier('nct',ident.get('nctId'))
    if not nct:raise ValueError('ClinicalTrials.gov v2 NCT identifier required')
    evidence='https://clinicaltrials.gov/study/'+nct;links={}
    for ref in (p.get('referencesModule') or {}).get('references',[]):
        pmid=identifier('pmid',ref.get('pmid'))
        if pmid and ref.get('type')=='RESULT':
            edge=link('pmid:'+pmid,'work','nct:'+nct,'trial','reports','clinicaltrials',observed_at,evidence)
            links[edge['edge_id']]=edge
    return {'entity_id':'nct:'+nct,'kind':'trial','title':ident.get('briefTitle'),
       'status':(p.get('statusModule') or {}).get('overallStatus'),
       'phases':(p.get('designModule') or {}).get('phases'),
       'has_results':record.get('hasResults'),'links':list(links.values()),'clinical_benefit':None,
       'scope':'Registered study and linked result publications, not site participation or clinical benefit.'}

def grants(rows,provider,observed_at):
    if provider not in {'arc','nhmrc','mrff'}:raise ValueError('unqualified public grant-import provider')
    instant(observed_at);out=[];seen=set()
    allowed={'grant_id','funder_id','title','amount','currency','source_url','amount_basis','start_date','end_date'}
    for r in rows:
        if set(r)-allowed or not str(r.get('grant_id','')).strip() or not str(r.get('funder_id','')).strip():
            raise ValueError('public grant identity requires agency/funder and award ID')
        url=r.get('source_url','');p=urlsplit(url)
        if p.scheme!='https' or not p.hostname or p.username or p.password:raise ValueError('grant evidence URL required')
        amount=r.get('amount');currency=r.get('currency')
        if amount is not None:
            if isinstance(amount,bool) or not isinstance(amount,(int,float)) or not math.isfinite(amount) or amount<0 or not re.fullmatch(r'[A-Z]{3}',currency or ''):
                raise ValueError('finite nonnegative award amount and ISO currency required')
        key=[provider,str(r['funder_id']).strip(),str(r['grant_id']).strip()]
        identity='grant:'+hashlib.sha256(canonical_bytes(key)).hexdigest()
        if identity in seen:raise ValueError('duplicate grant identity in import')
        seen.add(identity)
        out.append({'entity_id':identity,'kind':'grant','provider':provider,'funder_id':key[1],'award_id':key[2],
          'title':r.get('title'),'amount':amount,'currency':currency,'amount_basis':r.get('amount_basis','not_reported'),
          'evidence_url':safe_url(url),'observed_at':observed_at,'linked_output_count':None,'causal_effect_claim':False})
    return out

def award_total(grant_rows):
    if not grant_rows or any(x['amount'] is None for x in grant_rows):raise ValueError('complete award amount denominator required')
    currencies={x['currency'] for x in grant_rows};bases={x['amount_basis'] for x in grant_rows}
    if len(currencies)!=1 or len(bases)!=1:raise ValueError('award currencies/bases cannot be added without explicit conversion')
    return {'amount':sum(x['amount'] for x in grant_rows),'currency':next(iter(currencies)),
            'amount_basis':next(iter(bases)),'interpretation':'award metadata total, not expenditure or cost-effectiveness'}


def anzctr_trials(rows,observed_at):
    """Import mapped ANZCTR public export rows; not automatic site attribution.

    Input rows come from a separately reviewed public download and an
    explicit header mapping. ANZCTR supports both registered and provisional
    ACTRN identifiers. Secondary NCT identifiers are evidence claims only.
    """
    instant(observed_at)
    expected={'actrn','public_title','recruitment_status','registered_on','secondary_nct','source_url'}
    found=set();out=[]
    for r in rows:
        if not isinstance(r,dict) or set(r)!=expected:
            raise ValueError('only reviewed ANZCTR export-mapping fields are accepted')
        actrn=identifier('actrn',r['actrn'])
        if not actrn or actrn in found:
            raise ValueError('invalid or duplicate ACTRN identifier')
        found.add(actrn)
        if not isinstance(r['public_title'],str) or not r['public_title'].strip():
            raise ValueError('trial title is required')
        if r['recruitment_status'] is not None and not isinstance(r['recruitment_status'],str):
            raise ValueError('trial recruitment status must be text or missing')
        registered=date_item(r['registered_on'])
        if registered is None or registered['precision']!='day':
            raise ValueError('ANZCTR date of registration must be an exact calendar day')
        nct=None
        if r['secondary_nct'] is not None:
            nct=identifier('nct',r['secondary_nct'])
            if nct is None:raise ValueError('invalid related ClinicalTrials.gov NCT claim')
        url=r['source_url'];p=urlsplit(url)
        if p.scheme!='https' or p.hostname not in {'anzctr.org.au','www.anzctr.org.au'} or p.port not in (None,443) or p.username or p.password or p.path.lower()!='/trial/registration/trialreview.aspx':
            raise ValueError('official ANZCTR public registration evidence URL required')
        actrn_param=parse_qs(p.query).get('ACTRN',parse_qs(p.query).get('actrn'))
        if actrn_param and (len(actrn_param)!=1 or identifier('actrn','ACTRN'+actrn_param[0].removeprefix('ACTRN'))!=actrn):
            raise ValueError('ANZCTR URL identity does not match imported trial')
        out.append({'entity_id':'actrn:'+actrn,'registry':'anzctr','kind':'trial','title':r['public_title'],
            'registered_on':registered['value'],'status':r['recruitment_status'],'related_nct':nct,
            'observed_at':observed_at,'evidence_url':safe_url(url),
            'site_participation':None,'clinical_benefit':None,
            'interpretation':'Registered trial, not evidence of CHHHS site participation, sponsorship or benefit.'})
    return out
