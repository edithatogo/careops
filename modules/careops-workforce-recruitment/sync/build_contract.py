"""Append bridge lists to the 0.1 schema; no live connection."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
path=ROOT/'reference/list-contract.json'; c=json.loads(path.read_text())
def f(n,t='Text',required=False,indexed=False,unique=False,**kw):
    v=dict(name=n,label=n,type=t,required=required,indexed=indexed,unique=unique,description='',dataverse='',relation='')
    if t=='Text': v['maxLength']=254
    if t=='Number': v['decimals']=0
    if t=='DateTime': v['dateOnly']=False
    return {**v,**kw}
def key(): return f('jmow_key',required=True,indexed=True,unique=True,maxLength=64)
def view(n,fields,default=False,query=''):
    return dict(name=n,fields=fields,default=default,query=query)
def li(id,title,description,fields,views):
    return dict(id=id,title=title,description=description,dataverseTarget='',template=100,fields=fields,views=views)
common=[key(),f('ScopeKey',required=True,indexed=True,maxLength=64),f('Epoch','Number',True),f('Facility',required=True,indexed=True),f('Service',required=True,indexed=True),f('SourceVersion',required=True),f('SourceModifiedUtc','DateTime',True,indexed=True)]
projections={}
base_mapping={'Facility':'jmow_facility','Service':'jmow_service','TermRef':'jmow_term','StateText':'jmow_state'}
new=[]
for id,title,src,extra,fields in [
 ('mirror-cases','JMO Dataverse Cases','jmow_case',{},[]),
 ('mirror-allocations','JMO Dataverse Allocations','jmow_assignment',{'StartUtc':'jmow_start','EndUtc':'jmow_end','FteMilli':'jmow_fte'},[f('StartUtc','DateTime'),f('EndUtc','DateTime'),f('FteMilli','Number')]),
 ('mirror-tasks','JMO Dataverse Tasks','jmow_workitem',{'KindText':'jmow_kind','DueUtc':'jmow_end'},[f('KindText',indexed=True),f('DueUtc','DateTime',indexed=True)])]:
    mapping={**base_mapping,**extra}; projections[id]=dict(authority='Dataverse',source=src,source_id=src+'id',mapping=mapping,source_version='@odata.etag',source_modified='modifiedon')
    vs=[view('All mirrored records',['Title','Facility','Service','TermRef','StateText',*extra,'SourceModifiedUtc'],True),view('By state',['Title','StateText','Service','TermRef','SourceModifiedUtc'],query='<OrderBy><FieldRef Name="StateText"/><FieldRef Name="Service"/></OrderBy>')]
    if id=='mirror-tasks':vs.append(view('By due date',['Title','KindText','StateText','DueUtc','Service'],query='<OrderBy><FieldRef Name="DueUtc"/></OrderBy>'))
    new.append(li(id,title,'Restricted, read-only Dataverse projection. Sync identity alone writes. Source title, personal details and command fields excluded.',common+[f('TermRef',required=True,indexed=True),f('StateText',indexed=True)]+fields,vs))
projections['migration-queue']=dict(authority='Lists',source='applications',source_id='jmow_key',mapping={'Facility':'Facility','Service':'Service','ClinicalYear':'ClinicalYear','CandidateKey':'CandidateKey','StageText':'RecruitmentStage','SourceListItemId':'ID'},source_version='etag',source_modified='Modified')
new.append(li('migration-queue','JMO Migration Queue','Lists-origin snapshot for reviewed migration only; not a Dataverse command or offer approval. Integration identity alone writes.',common+[f('ClinicalYear','Number',True,indexed=True),f('CandidateKey',required=True,maxLength=64),f('StageText',required=True,indexed=True),f('SourceListItemId','Number',True)], [view('Migration snapshots',['Title','ClinicalYear','Facility','Service','StageText','SourceModifiedUtc'],True)]))
new.append(li('sync-control','JMO Sync Control','Restricted configuration. No row is seeded; missing/duplicate/invalid control is Off or Hold. Only approved integration admins may edit.',[key(),f('Authority','Choice',True,choices=['Lists','Dataverse']),f('Mode','Choice',True,choices=['Off','Observe','Publish']),f('Epoch','Number',True),f('Facility',required=True),f('Service',required=True),f('TermRef'),f('ClinicalYear','Number',True),f('ApprovalRef'),f('RowCap','Number',True,min=1,max=1000),f('EnvironmentRef'),f('SourceSiteRef'),f('DestinationSiteRef')],[view('Control',['Title','Authority','Mode','Epoch','Facility','Service','TermRef','ClinicalYear','ApprovalRef'],True)]))
new.append(li('sync-runs','JMO Sync Runs','Restricted aggregate receipts; no names, source payloads, credentials or candidate identifiers in receipts.',[key(),f('ScopeKey',required=True,indexed=True),f('Epoch','Number',True),f('RunMode','Choice',True,choices=['Off','Observe','Publish']),f('Projection',required=True),f('RunState','Choice',True,choices=['Off','Observe','Complete','Hold','Partial']),f('SourceCount','Number'),f('TargetCount','Number'),f('CreateCount','Number'),f('UpdateCount','Number'),f('UnchangedCount','Number'),f('StartedUtc','DateTime',True),f('CompletedUtc','DateTime'),f('ReasonCode')],[view('Recent runs',['Title','Projection','RunMode','RunState','StartedUtc','CompletedUtc','ReasonCode'],True,'<OrderBy><FieldRef Name="StartedUtc" Ascending="FALSE"/></OrderBy>')]))
new.append(li('local-work','JMO Local Work','Local operational annotations only; no authoritative state or personal data by default. Never sync back. Restricted to same authorised audience as linked record.',[key(),f('ScopeKey',required=True,indexed=True),f('ProjectionKey',required=True,indexed=True,maxLength=64),f('ProjectionKind','Choice',True,choices=['Case','Allocation','Task']),f('LocalOwner'),f('LocalStatus','Choice',True,indexed=True,choices=['Open','Waiting','Done']),f('LocalDue','DateTime'),f('LocalNote','Note')],[view('Work queue',['Title','ProjectionKind','LocalOwner','LocalStatus','LocalDue'],True)]))
ids={l['id'] for l in new}; c['lists']=[l for l in c['lists'] if l['id'] not in ids]+new; c['version']='0.2.0'
path.write_text(json.dumps(c,indent=2)+'\n'); (ROOT/'sync/sync-contract.json').write_text(json.dumps(dict(version='0.2.0',default_mode='Off',max_rows=1000,projections=projections),indent=2)+'\n')
