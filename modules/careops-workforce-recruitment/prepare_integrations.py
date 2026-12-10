# SPDX-License-Identifier: Apache-2.0
"""Optional offline handoffs and checklist proposals; never invoke a provider."""
import argparse
import csv
import io
import json
import os
import re
from collections import Counter
from datetime import date
from pathlib import Path
from statistics import median
from uuid import UUID, uuid5

from automation.offline_rules import plan_followups
from prepare_migration import json_digest, nonblank, normalized, require, ValidationError
from prepare_outputs import day, matched, workforce_report
from sync.reconcile import local_key, norm_time

NAMESPACE=UUID('ef4ae694-3673-4c64-927c-679e548906e4')
ACTIVE={'New','Selected','Checks','Offer drafting','Offer issued','Accepted','Ready'}


def checklist(prepared,observed,request,*,mode='Off',complete=False):
    """Draft only. Checklist editions are immutable and reviewed due dates are explicit.
    ponytail: no policy interpreter or inferred deadlines; the owner supplies the reviewed edition.
    """
    result={'status':'Hold','counts':{'create':0,'unchanged':0},'proposals':[]}
    if mode=='Off':return {**result,'status':'Off'}
    try:
        require(mode in ('Observe','Publish'),'invalid-mode')
        rows=matched(prepared,observed,complete,('applications','reference','tasks'))
        require(set(request)=={'applicationKey','checklistKey','reviewRef','effectiveDate'} and nonblank(request['reviewRef']),'missing-review-input')
        when=day(request['effectiveDate']); app_key=local_key(request['applicationKey']); ref_key=local_key(request['checklistKey'])
        app=next(r for r in rows['applications'] if r['jmow_key']==app_key)
        require(app['RecruitmentStage'] in ACTIVE,'application-not-active')
        ref=next(r for r in rows['reference'] if r['jmow_key']==ref_key)
        require(ref['ReferenceKind']=='Checklist' and ref['ReferenceState']=='Approved' and nonblank(ref['ApprovalRef']) and ref['EffectiveFrom'] and
                ref['EffectiveFrom']<=when<=(ref['EffectiveTo'] or '9999-12-31'),'unapproved-or-ineffective-checklist')
        require(not any(r['jmow_key']!=ref_key and r['ReferenceKind']=='Checklist' and r['ReferenceCode'].strip().casefold()==ref['ReferenceCode'].strip().casefold() and
                        r['ReferenceState']=='Approved' and r['EffectiveFrom'] and r['EffectiveFrom']<=when<=(r['EffectiveTo'] or '9999-12-31') for r in rows['reference']),
                'ambiguous-checklist-edition')
        spec=json.loads(ref['ReferenceValue']);require(set(spec)=={'milestones'} and isinstance(spec['milestones'],list) and 0<len(spec['milestones'])<=100,'invalid-checklist')
        require(not any(r['ApplicationKey']==app_key and (r.get('SourceRef') or '').startswith('checklist:') and not r['SourceRef'].startswith('checklist:'+ref_key+':') for r in rows['tasks']), 'checklist-edition-change-requires-review')
        existing={r['jmow_key']:r for r in rows['tasks']};seen=set();proposals=[];unchanged=0
        for m in spec['milestones']:
            require(set(m)=={'code','category','type','owner','dueDate'} and isinstance(m['code'],str) and re.fullmatch('[A-Z0-9_-]{1,40}',m['code']) and m['code'] not in seen,'invalid-milestone')
            seen.add(m['code']); due=day(m['dueDate']);require(nonblank(m['owner']),'missing-task-owner')
            key=str(uuid5(NAMESPACE,json.dumps(['checklist-v1',app_key,ref_key,ref['Edition'],m['code']],separators=(',',':'))))
            proposal=normalized('tasks',{'jmow_key':key,'ApplicationKey':app_key,'Service':app['Service'],'TaskCategory':m['category'],
                'TaskType':m['type'],'TaskOwner':m['owner'],'TaskState':'Open','DueDate':due,'PolicyRef':ref['ApprovalRef'],'SourceRef':'checklist:'+ref_key+':'+m['code']})
            old=existing.get(key)
            if old is not None:
                require(all(old[k]==proposal[k] for k in ('ApplicationKey','Service','TaskCategory','TaskType','TaskOwner','DueDate','PolicyRef','SourceRef')),'existing-checklist-task-conflict')
                unchanged+=1
            else:
                # Never replace another reviewed task with the same source milestone.
                require(not any(r['ApplicationKey']==app_key and r.get('SourceRef')==proposal['SourceRef'] for r in rows['tasks']),'different-key-for-milestone')
                proposals.append(proposal)
        return {'status':mode,'counts':{'create':len(proposals),'unchanged':unchanged},'proposals':proposals if mode=='Publish' else [],
                'reviewRef':request['reviewRef'],'checklistDigest':json_digest(ref),'sourceRecordsDigest':prepared['receipt']['recordsDigest']}
    except (ValueError,TypeError,KeyError,AttributeError,StopIteration,ArithmeticError):return result


def scoped_followups(prepared,observed,queue,local_date,*,mode='Off',complete=False,queue_complete=False):
    """F02 reference using independently matched scope records and same-cycle queue."""
    if mode=='Off':return plan_followups([],[],local_date,mode='Off')
    try:
        rows=matched(prepared,observed,complete,('applications','tasks'))
        app={r['jmow_key']:r for r in rows['applications']};scope=prepared['receipt']['scope']
        require(len(app)<=1000 and len(rows['tasks'])<=1000 and all(r['Service']==scope['service'] and r['ApplicationKey'] in app for r in rows['tasks']),'unscoped-task')
        # Inactive applications must not generate follow-up; preserve validation of their task keys.
        tasks=[{**r,'TaskState':'Held'} if app[r['ApplicationKey']]['RecruitmentStage'] in ('Declined','Withdrawn','Held') else r for r in rows['tasks']]
        return plan_followups(tasks,queue,local_date,mode=mode,complete=queue_complete)
    except (ValueError,TypeError,KeyError,AttributeError,ArithmeticError):
        return plan_followups([],[],local_date,mode=mode,complete=False)


def observations(prepared,observed,observed_at,*,mode='Off',complete=False):
    """Existing Process observation contract 0.1.0, not lifecycle or decision events.
    Only stable opaque application references and minimised reconciliation evidence.
    """
    result={'status':'Hold','count':0,'events':[]}
    if mode=='Off':return {**result,'status':'Off'}
    try:
        require(mode in ('Observe','Publish'),'invalid-mode')
        rows=matched(prepared,observed,complete,('applications',))
        at=norm_time(observed_at);events=[]
        for app in rows['applications']:
            # A hash is not authentication; the receiver verifies independent readback and source provenance.
            source_ref='application:'+app['jmow_key']
            payload={'sourceRecordRef':source_ref,'sourceVersion':prepared['receipt']['sourceVersion'],
                     'sourceRecordsDigest':prepared['receipt']['recordsDigest'],'reconciliation':'Matched'}
            observation_hash=json_digest(payload)
            event_id=json_digest(['recruitment-reconciliation-v1',source_ref,observation_hash,at])
            events.append(dict(contract_version='0.1.0',event_id=event_id,event_type='source_record_reconciled',occurred_at=at,
                source_system='careops-workforce-recruitment',source_record_ref=source_ref,observation_hash=observation_hash,reconciliation_state='confirmed'))
        return {'status':mode,'count':len(events),'events':events if mode=='Publish' else [],'delivery':'Proposal only; receiver and access unqualified'}
    except (ValueError,TypeError,KeyError,AttributeError,ArithmeticError):return result


def timing_report(prepared,observed,as_of,*,complete=False):
    """Current-snapshot elapsed days, not unobserved stage-transition durations."""
    try:
        rows=matched(prepared,observed,complete,('applications','tasks'))
        point=date.fromisoformat(day(as_of));completed=[];opened=[];unknown=Counter();overdue=Counter()
        for app in rows['applications']:
            stage=app['RecruitmentStage']; start=app['RecruitmentStart']; actual=app['ActualStart']
            if stage not in ACTIVE|{'Commenced'}:
                unknown['otherStage']+=1;continue
            if not start:
                unknown['missingRecruitmentStart']+=1;continue
            begin=date.fromisoformat(start);require(begin<=point,'future-start')
            if stage=='Commenced':
                if not actual:unknown['missingActualStart']+=1;continue
                end=date.fromisoformat(actual);require(begin<=end<=point,'invalid-commencement-interval');completed.append((end-begin).days)
            else:
                require(actual is None,'inconsistent-current-stage');opened.append((point-begin).days)
        eligible_app_keys={r['jmow_key'] for r in rows['applications'] if r['RecruitmentStage'] not in ('Declined','Withdrawn','Held')}
        for task in rows['tasks']:
            if task['ApplicationKey'] not in eligible_app_keys:
                unknown['taskOnInactiveApplication']+=1;continue
            if task['TaskState'] in ('Open','Waiting'):
                if task['DueDate'] is None:unknown['missingTaskDueDate']+=1
                elif task['DueDate']<as_of:overdue[task['TaskCategory']]+=1
        def summary(values):return {'n':len(values),'median':median(values) if values else None,'maximum':max(values) if values else None}
        return {'status':'Prepared','asOfDate':as_of,'scope':prepared['receipt']['scope'],'sourceRecordsDigest':prepared['receipt']['recordsDigest'],
                'elapsedDays':{'open':summary(opened),'commenced':summary(completed)},'unmeasured':dict(unknown),'overdueByCategory':dict(sorted(overdue.items())),
                'basis':'Current reconciled snapshot; elapsed calendar days from explicitly recorded start. Not stage waiting times.',
                'publication':'Restricted internal review; no small-cell or receiving-feed acceptance'}
    except (ValueError,TypeError,KeyError,AttributeError,ArithmeticError) as exc:
        return {'status':'Hold','reason':str(exc) if isinstance(exc,ValidationError) else 'invalid-report-input'}


def metrics_csv(prepared,observed,as_of,term,*,complete=False):
    """Restricted long-form aggregate CSV for a separate Power Query report.
    No actual BI feed or small-cell release. Unknown is represented by null, never zero.
    """
    wf=workforce_report(prepared,observed,as_of,term,complete=complete)
    timing=timing_report(prepared,observed,as_of,complete=complete)
    require(wf['status']==timing['status']=='Prepared','reports-not-prepared')
    scope=wf['scope']
    # CSV is consumed by Power Query; also fail closed on formula-like source labels.
    for label in (scope['facility'],scope['service'],term,wf['sourceVersion']):
        require(nonblank(label) and label.lstrip()[:1] not in ('=','+','-','@') and not any(c in label for c in ('\t','\r','\n')), 'unsafe-csv-label')
    output=io.StringIO(newline='')
    columns=['Metric','Category','Unit','Value','ValueState','CoverageN','Facility','Service','ClinicalYear','TermRef','AsOfDate','SourceVersion','SourceRecordsDigest','Basis']
    writer=csv.DictWriter(output,fieldnames=columns);writer.writeheader()
    def emit(metric,category,unit,value,coverage,basis,term_ref):
        writer.writerow(dict(Metric=metric,Category=category,Unit=unit,Value=value,ValueState='Unknown' if value is None else 'Measured',
            CoverageN=coverage,Facility=scope['facility'],Service=scope['service'],ClinicalYear=scope['year'],TermRef=term_ref,AsOfDate=as_of,
            SourceVersion=wf['sourceVersion'],SourceRecordsDigest=wf['sourceRecordsDigest'],Basis=basis))
    # Pipeline/timing measures cover the whole clinical-year scope, not a term-specific cohort.
    for stage,count in sorted(wf['pipeline'].items()):emit('applicationStage',stage,'applications',count,None,wf['pipelineBasis'],'')
    for metric,value in wf['fteMilli'].items():emit(metric,'establishment','FTE thousandths',value,None,'Point-in-time; approved/funded/reviewed allocation; not actual or contracted FTE',term)
    for group,stats in timing['elapsedDays'].items():
        for measure in ('median','maximum'):emit('elapsedDays'+measure.title(),group,'calendar days',stats[measure],stats['n'],timing['basis'],'')
    for category,count in timing['overdueByCategory'].items():emit('overdueTasks',category,'tasks',count,None,'Current snapshot; Open/Waiting due before as-of date','')
    for category,count in timing['unmeasured'].items():emit('unmeasured',category,'records',count,None,'Missing or nonmeasurable timing evidence','')
    return output.getvalue()


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    c=sub.add_parser('checklist');c.add_argument('request',type=Path)
    o=sub.add_parser('observations');o.add_argument('observed_at')
    t=sub.add_parser('timing');t.add_argument('as_of')
    q=sub.add_parser('followups');q.add_argument('queue',type=Path);q.add_argument('local_date');q.add_argument('--queue-complete',action='store_true')
    m=sub.add_parser('metrics');m.add_argument('as_of');m.add_argument('term')
    for cmd in (c,o,t,q,m):
        cmd.add_argument('prepared',type=Path);cmd.add_argument('observed',type=Path);cmd.add_argument('output',type=Path);cmd.add_argument('--complete',action='store_true')
        if cmd in (c,o,q):cmd.add_argument('--mode',choices=('Off','Observe','Publish'),default='Off')
    a=p.parse_args()
    try:
        prepared=json.loads(a.prepared.read_text(encoding='utf-8'));observed=json.loads(a.observed.read_text(encoding='utf-8'))
        if a.command=='checklist':r=checklist(prepared,observed,json.loads(a.request.read_text(encoding='utf-8')),mode=a.mode,complete=a.complete)
        elif a.command=='observations':r=observations(prepared,observed,a.observed_at,mode=a.mode,complete=a.complete)
        elif a.command=='followups':r=scoped_followups(prepared,observed,json.loads(a.queue.read_text(encoding='utf-8')),a.local_date,mode=a.mode,complete=a.complete,queue_complete=a.queue_complete)
        elif a.command=='metrics':
            data=metrics_csv(prepared,observed,a.as_of,a.term,complete=a.complete)
            with os.fdopen(os.open(a.output,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'w',encoding='utf-8',newline='') as f:f.write(data)
            print('Prepared restricted aggregate metrics');return 0
        else:r=timing_report(prepared,observed,a.as_of,complete=a.complete)
        with os.fdopen(os.open(a.output,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'w',encoding='utf-8') as f:json.dump(r,f,ensure_ascii=False,indent=2);f.write('\n')
        print(r['status']);return 2 if r['status']=='Hold' else 0
    except (OSError,ValueError):print('Hold: input or output unavailable or invalid');return 2
if __name__=='__main__':raise SystemExit(main())
