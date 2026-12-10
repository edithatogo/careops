# SPDX-License-Identifier: Apache-2.0
"""Offline proposals for the optional, isolated Dataverse staging table only.
Not a native schema deployment or command invocation. Staging acceptance is not employment acceptance.
"""
import argparse
import json
import os
from pathlib import Path
from .reconcile import CONTRACT, Hold, require, uid, local_key, integer, text, norm_time, stamp

MAPPING={'jmow_localkey':'jmow_key','jmow_scopekey':'ScopeKey','jmow_epoch':'Epoch','jmow_candidatekey':'CandidateKey',
         'jmow_facility':'Facility','jmow_service':'Service','jmow_clinicalyear':'ClinicalYear','jmow_localstage':'StageText',
         'jmow_sourceitemid':'SourceListItemId','jmow_sourceversion':'SourceVersion','jmow_sourcemodifiedutc':'SourceModifiedUtc'}
FIELDS=set(MAPPING)|{'jmow_bridgekey','jmow_sourcesiteref','jmow_sourcelistref'}


def plan_staging(c,b,queue,target,*,source_complete=False,target_complete=False):
    """Create/update proposals by unique bridge key, with exact target version; never delete.
    The source owner must separately qualify active alternate key, service account and complete native scope readback.
    """
    result={'status':'Hold','counts':{'create':0,'update':0,'unchanged':0},'proposals':[]}
    try:
        mode=c.get('mode','Off')
        if mode=='Off':return {**result,'status':'Off'}
        require(mode in ('Observe','Publish') and c.get('authority')=='Lists','wrong-mode-or-authority')
        cap=integer(c['row_cap'],1);require(cap<=CONTRACT['max_rows'],'invalid-cap')
        require(source_complete is True and target_complete is True,'incomplete-readback')
        require(isinstance(queue,list) and isinstance(target,list) and len(queue)<=cap and len(target)<=cap,'row-cap')
        # Original application-list binding, not queue or staging row IDs.
        from .build_flow import site
        source_site=site(b['source_site']);source_list=uid(b['source_list'])
        require(source_list!=uid(b['target_list']) and source_list!=uid(b['control_list']),'invalid-list-identity')
        scope=uid(c['scope_key']);epoch=integer(c['epoch'],1);year=integer(c['year'],2000)
        require(year<=2200,'invalid-year');facility=text(c['facility'],True);service=text(c['service'],True)
        approval=text(c['approval'],True)
        require((scope,epoch,year,facility,service,cap,approval)==(uid(b['scope_key']),b['epoch'],b['year'],b['facility'],b['service'],b['row_cap'],b['approval_ref']),'binding-mismatch')
        from .build_flow import L
        known=next(f['choices'] for li in L['lists'] if li['id']=='applications' for f in li['fields'] if f['name']=='RecruitmentStage')
        allowed=b['approved_states'];require(isinstance(allowed,list) and len(allowed)>0 and all(x in known for x in allowed) and len(set(allowed))==len(allowed),'invalid-states')
        def validate(row):
            require(set(row)==FIELDS,'missing-or-extra-fields')
            p=dict(row)
            k=local_key(p['jmow_localkey']);candidate=local_key(p['jmow_candidatekey']);require(k==p['jmow_localkey'] and candidate==p['jmow_candidatekey'],'noncanonical-key')
            require(p['jmow_bridgekey']==scope+'_'+k and p['jmow_scopekey']==scope and integer(p['jmow_epoch'],1)==epoch and
                    p['jmow_facility']==facility and p['jmow_service']==service and integer(p['jmow_clinicalyear'],2000)==year and
                    p['jmow_sourcesiteref']==source_site and p['jmow_sourcelistref']==source_list,'scope-or-binding-mismatch')
            require(p['jmow_localstage'] in allowed,'unapproved-stage-label')
            integer(p['jmow_sourceitemid'],1);text(p['jmow_sourceversion'],True);p['jmow_sourcemodifiedutc']=norm_time(p['jmow_sourcemodifiedutc'])
            return p
        desired={};existing={}
        for row in queue:
            require(set(row)==set(MAPPING.values())|{'Title'} and row['Title']==row['jmow_key'],'unexpected-queue-shape')
            p={out:row[src] for out,src in MAPPING.items()};p.update(jmow_bridgekey=scope+'_'+row['jmow_key'],jmow_sourcesiteref=source_site,jmow_sourcelistref=source_list)
            p=validate(p);k=p['jmow_bridgekey'];require(k not in desired,'duplicate-queue-key');desired[k]=p
        for row in target:
            require(set(row)==FIELDS|{'@odata.etag'},'unexpected-staging-shape')
            p=validate({k:row[k] for k in FIELDS});k=p['jmow_bridgekey'];require(k not in existing,'duplicate-target-key')
            existing[k]=(p,text(row['@odata.etag'],True))
        require(len({p['jmow_sourceitemid'] for p in desired.values()})==len(desired) and len({p['jmow_sourceitemid'] for p,_ in existing.values()})==len(existing),'duplicate-native-source-id')
        require(set(existing)<=set(desired),'missing-or-moved-source-record')
        counts={'create':0,'update':0,'unchanged':0};proposals=[]
        for k,p in sorted(desired.items()):
            if k not in existing:
                counts['create']+=1;proposals.append({'action':'create','fields':p});continue
            old,etag=existing[k]
            if old['jmow_sourceversion']==p['jmow_sourceversion']:
                require(old==p,'same-version-drift');counts['unchanged']+=1;continue
            require(stamp(p['jmow_sourcemodifiedutc'])>stamp(old['jmow_sourcemodifiedutc']),'stale-or-ambiguous-source')
            # A local key cannot silently switch candidate or source item identity.
            require(all(old[n]==p[n] for n in ('jmow_candidatekey','jmow_sourceitemid')),'identity-change-requires-review')
            counts['update']+=1;proposals.append({'action':'update','key':k,'if_match':etag,'fields':p})
        return {'status':mode,'counts':counts,'proposals':proposals if mode=='Publish' else [],'destination':'proposed isolated staging only'}
    except (ValueError,TypeError,KeyError,AttributeError) as exc:
        return {**result,'reason':str(exc) if isinstance(exc,Hold) else 'invalid-input'}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    try:
        d=json.loads(a.input.read_text(encoding='utf-8'));r=plan_staging(d['control'],d['binding'],d['queue'],d['target'],source_complete=d.get('source_complete'),target_complete=d.get('target_complete'))
        with os.fdopen(os.open(a.output,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'w',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
        print(r['status']);return 2 if r['status']=='Hold' else 0
    except (OSError,ValueError,KeyError,TypeError):print('Hold: invalid input or output unavailable');return 2
if __name__=='__main__':raise SystemExit(main())
