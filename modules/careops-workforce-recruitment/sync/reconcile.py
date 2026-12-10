"""Offline reference planner. Never connects, writes, mails or invokes Dataverse commands.
Input contains already bounded complete source and target snapshots; do not use for real PII
outside approved environment. A plan is not proof of authorisation or successful publication.
"""
import argparse, json, re
from pathlib import Path
from datetime import datetime, timezone
from uuid import UUID
CONTRACT=json.loads(Path(__file__).with_name('sync-contract.json').read_text())
class Hold(ValueError): pass

def require(test,code):
    if not test: raise Hold(code)
def text(value,required=False,maxlen=254):
    if value is None or value=='':
        require(not required,'missing-field'); return None
    require(isinstance(value,str) and len(value)<=maxlen and bool(value.strip()),'invalid-text')
    return value
def uid(value):
    try:
        require(isinstance(value,str) and re.fullmatch(r'[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}',value),'invalid-guid')
        return str(UUID(value))
    except (TypeError,ValueError,AttributeError): raise Hold('invalid-guid')
def local_key(value):
    if isinstance(value,str) and re.fullmatch('[0-9a-f]{64}',value): return value
    return uid(value)
def integer(value,minimum=0):
    require(type(value) is int and value>=minimum,'invalid-integer'); return value
def stamp(value):
    try:
        require(isinstance(value,str),'invalid-timestamp')
        d=datetime.fromisoformat(value.replace('Z','+00:00')); require(d.tzinfo is not None,'timezone-required')
        return d.astimezone(timezone.utc)
    except (ValueError,TypeError,AttributeError): raise Hold('invalid-timestamp')
def norm_time(value): return stamp(value).isoformat().replace('+00:00','Z')
def project(c,s,row):
    isdv=s['authority']=='Dataverse'; key=uid(row.get(s['source_id'])) if isdv else local_key(row.get(s['source_id']))
    p={'jmow_key':key,'Title':key,'ScopeKey':uid(c['scope_key']),'Epoch':c['epoch'],
       'SourceVersion':text(row.get(s['source_version']),True),'SourceModifiedUtc':norm_time(row.get(s['source_modified']))}
    for out,src in s['mapping'].items():
        v=row.get(src)
        if out in ('Facility','Service','TermRef','StageText'): v=text(v,True)
        elif out=='CandidateKey': v=local_key(v)
        elif out in ('FteMilli','ClinicalYear','SourceListItemId'): v=integer(v,1 if out in ('ClinicalYear','SourceListItemId') else 0) if v is not None or out!='FteMilli' else None
        elif out in ('StartUtc','EndUtc','DueUtc'): v=norm_time(v) if v is not None else None
        else: v=text(v)
        if out=='FteMilli' and v is not None: require(v<=2147483647,'invalid-fte-range')
        p[out]=v
    require(p['Facility']==c['facility'] and p['Service']==c['service'],'outside-scope')
    if isdv: require(p['TermRef']==c['term'],'outside-term')
    else: require(p['ClinicalYear']==c['year'],'outside-year')
    if p.get('StartUtc') and p.get('EndUtc'): require(stamp(p['StartUtc'])<=stamp(p['EndUtc']),'inverted-dates')
    return p

def plan(c,kind,source,target,*,source_complete,target_complete):
    """Fail closed on missing/duplicate, stale, out-of-scope or drift. Never delete.
    Publish returns conditional proposed changes, not executed operations. Observe returns counts only.
    """
    result={'status':'Hold','reason':'','counts':{'create':0,'update':0,'unchanged':0},'writes':[]}
    try:
        require(isinstance(c,dict),'invalid-control')
        mode=c.get('mode','Off')
        if mode=='Off': return {**result,'status':'Off'}
        require(mode in ('Observe','Publish'),'invalid-mode')
        s=CONTRACT['projections'].get(kind); require(s is not None,'unknown-projection')
        require(c.get('authority')==s['authority'],'wrong-authority')
        uid(c.get('scope_key')); integer(c.get('epoch'),1); integer(c.get('year'),2000)
        text(c.get('facility'),True); text(c.get('service'),True); text(c.get('approval'),True)
        if s['authority']=='Dataverse': text(c.get('term'),True)
        cap=integer(c.get('row_cap'),1); require(cap<=CONTRACT['max_rows'],'invalid-cap')
        require(source_complete is True and target_complete is True,'incomplete-snapshot')
        require(isinstance(source,list) and isinstance(target,list),'invalid-snapshot')
        require(len(source)<=cap and len(target)<=cap,'row-cap')
        desired={}; existing={}
        for r in source:
            p=project(c,s,r); k=p['jmow_key']; require(k not in desired,'duplicate-source'); desired[k]=p
        for r in target:
            k=local_key(r.get('jmow_key')); require(k not in existing,'duplicate-target')
            require(r.get('ScopeKey')==uid(c['scope_key']) and r.get('Epoch')==c['epoch'],'target-scope-or-epoch')
            require(r.get('Facility')==c['facility'] and r.get('Service')==c['service'],'target-scope-or-epoch')
            if s['authority']=='Dataverse': require(r.get('TermRef')==c['term'],'target-scope-or-epoch')
            else: require(r.get('ClinicalYear')==c['year'],'target-scope-or-epoch')
            integer(r.get('ID'),1); text(r.get('etag'),True); text(r.get('SourceVersion'),True); stamp(r.get('SourceModifiedUtc'))
            existing[k]=r
        require(set(existing)<=set(desired),'missing-or-moved-source-record')
        writes=[]; counts=dict(create=0,update=0,unchanged=0)
        for k,p in sorted(desired.items()):
            old=existing.get(k)
            if old is None:
                counts['create']+=1; writes.append(dict(action='create',fields=p)); continue
            same_version=old['SourceVersion']==p['SourceVersion']; oldtime=stamp(old['SourceModifiedUtc']); newtime=stamp(p['SourceModifiedUtc'])
            if same_version:
                require(oldtime==newtime,'same-version-drift')
                for field,v in p.items():
                    a=old.get(field)
                    if field.endswith('Utc') and a is not None: a=norm_time(a)
                    require(a==v,'same-version-drift')
                counts['unchanged']+=1; continue
            require(newtime>oldtime,'stale-or-ambiguous-source')
            counts['update']+=1; writes.append(dict(action='update',id=old['ID'],if_match=old['etag'],fields=p))
        return {**result,'status':mode,'counts':counts,'writes':writes if mode=='Publish' else []}
    except Hold as exc: return {**result,'reason':str(exc)}
    except (TypeError,ValueError,KeyError,AttributeError): return {**result,'reason':'invalid-input'}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('input',type=Path); a=p.parse_args(); d=json.loads(a.input.read_text())
    r=plan(d['control'],d['projection'],d['source'],d['target'],source_complete=d.get('source_complete'),target_complete=d.get('target_complete'))
    print(json.dumps(r,indent=2)); return 2 if r['status']=='Hold' else 0
if __name__=='__main__': raise SystemExit(main())
