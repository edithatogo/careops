# SPDX-License-Identifier: Apache-2.0
"""Generate a manually triggered, standard SharePoint follow-up draft. No API submission.
Use dedicated scope Lists and qualify the date-only/time-zone semantics in the tenant.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'sync'))
from build_flow import (C,SP,require,guid,site,lit,eq,and_,or_,not_,empty,nonempty,
                        field,e,obj,sp_rows,first_control,action,stop,guard,rest,
                        select,query,append,valid_key,valid_timestamp,datetime_eq)


def build_followups(b):
    # Reuse the installed projection generator's binding format and standard REST actions.
    control,source,target=(site(b[k]) for k in ('control_site','source_site','target_site'))
    ctl,src,dst,apps=(guid(b[k]) for k in ('control_list','source_list','target_list','applications_list'))
    require(len({ctl,src,dst,apps})==4,'four distinct lists required')
    scope,env=(guid(b[k]) for k in ('scope_key','environment_id'))
    cap,epoch,year=(b[k] for k in ('row_cap','epoch','year'))
    require(type(cap) is int and 1<=cap<=C['max_rows'] and type(epoch) is int and epoch>0 and type(year) is int and 2000<=year<=2200,'invalid bound')
    facility,service,approval,tz=(b[k] for k in ('facility','service','approval_ref','time_zone'))
    for value in (facility,service,approval,tz):require(isinstance(value,str) and value.strip() and len(value)<=254,'missing scope or timezone')
    # Native Windows timezone identifiers are validated by the authorised maker; reject expression syntax.
    require(re.fullmatch(r'[A-Za-z0-9 ._+-]{1,100}',tz),'invalid timezone text')
    ref=b['sharepoint_connection_ref'];require(isinstance(ref,str) and re.fullmatch(r'[A-Za-z0-9_]+',ref),'invalid connection reference')
    lp=lambda i:"_api/web/lists(guid'"+i+"')"
    controluri=lp(ctl)+"/items?$select=Id,jmow_key,Authority,Mode,Epoch,Facility,Service,ClinicalYear,ApprovalRef,RowCap,EnvironmentRef,SourceSiteRef,DestinationSiteRef&$top=2"
    row='item()';x=lambda name:field(row,name)
    etag=lambda value:value+"?['__metadata']?['etag']"
    next_page=lambda name:obj(name)+"?['d']?['__next']"
    complete=lambda name:and_(not_(eq(sp_rows(name),'null')),f'lessOrEquals(length({sp_rows(name)}),{cap})',empty(next_page(name)))
    key=lambda value:and_(valid_key(value,True),eq(value,f'toLower(string({value}))'))
    appkey=lambda value:and_(valid_key(value),eq(value,f'toLower(string({value}))'))
    day=lambda value:f"convertTimeZone({value},'UTC',{lit(tz)},'yyyy-MM-dd')"
    today=day('utcNow()');cycle="outputs('Cycle')";daily_key=lambda value:f"concat('R-',{value},'-',replace({cycle},'-',''))"
    valid_id=lambda value:and_(f'isInt(string({value}))',f'greater({value},0)')
    valid_owner=lambda value:and_(nonempty(f'trim(string({value}))'),f'lessOrEquals(length(string({value})),254)')
    def values(value,allowed):return or_(*[eq(value,lit(v)) for v in allowed])
    def no_duplicates(name):return eq(f'length({obj(name)})',f'length(union({obj(name)},{obj(name)}))')
    actions={'Read_control':rest(control,controluri)}
    actions['Check_single_control']=guard(and_(eq(f'length({sp_rows("Read_control")})','1'),empty(next_page('Read_control'))),'Read_control','control-cardinality')
    cr=first_control();cf=lambda k:field(cr,k)
    actions['Off_exit']=action('If',after='Check_single_control',expression=e(eq(cf('Mode'),"'Off'")),actions={'Stop_off':stop('Succeeded','')},**{'else':{'actions':{}}})
    expected={'jmow_key':scope,'Authority':'Lists','Epoch':epoch,'Facility':facility,'Service':service,'ClinicalYear':year,'ApprovalRef':approval,'RowCap':cap,'EnvironmentRef':env,'SourceSiteRef':source,'DestinationSiteRef':target}
    actions['Check_binding']=guard(and_(*[eq(cf(k),lit(v) if isinstance(v,str) else str(v)) for k,v in expected.items()],values(cf('Mode'),('Observe','Publish')),nonempty(etag(cr))),'Off_exit','binding-mismatch')
    actions['Cycle']=action('Compose',e(today),'Check_binding')
    appcols='Id,jmow_key,Facility,Service,ClinicalYear,RecruitmentStage'
    taskcols='Id,jmow_key,ApplicationKey,Service,TaskState,DueDate,TaskOwner'
    qcols='Id,jmow_key,TaskKey,ApplicationKey,ReminderCycle,DueDate,ReviewOwner,ReviewState'
    # Dedicated Lists, not a filtered subset whose missing rows could be misread as complete.
    actions['Read_applications']=rest(source,lp(apps)+f'/items?$select={appcols}&$top={cap+1}','Cycle')
    actions['Read_tasks']=rest(source,lp(src)+f'/items?$select={taskcols}&$top={cap+1}','Read_applications')
    uri=e(f"concat({lit(lp(dst)+'/items?$select='+qcols+'&$filter=ReminderCycle%20eq%20%27')},{cycle},{lit('%27&$top='+str(cap+1))})")
    actions['Read_queue']=rest(target,uri,'Read_tasks')
    actions['Check_complete']=guard(and_(*[complete(n) for n in ('Read_applications','Read_tasks','Read_queue')]),'Read_queue','incomplete-snapshot')
    appstate=('New','Selected','Checks','Offer drafting','Offer issued','Accepted','Ready','Commenced','Declined','Withdrawn','Held')
    actions['Invalid_applications']=query(sp_rows('Read_applications'),not_(and_(appkey(x('jmow_key')),valid_id(x('Id')),nonempty(etag(row)),eq(x('Facility'),lit(facility)),eq(x('Service'),lit(service)),eq(x('ClinicalYear'),str(year)),values(x('RecruitmentStage'),appstate))),'Check_complete')
    actions['Application_keys']=select(sp_rows('Read_applications'),{'key':e(x('jmow_key'))},'Invalid_applications')
    # Validate every task's identity, scope and application reference. Invalid date parsing fails before writes.
    actions['Invalid_tasks']=query(sp_rows('Read_tasks'),not_(and_(key(x('jmow_key')),appkey(x('ApplicationKey')),f"contains({obj('Application_keys')},addProperty(json('{{}}'),'key',{x('ApplicationKey')}))",valid_id(x('Id')),nonempty(etag(row)),eq(x('Service'),lit(service)),values(x('TaskState'),('Open','Waiting','Complete','Held','Not applicable')),valid_timestamp(x('DueDate'),optional=True),f"endsWith(string(coalesce({x('DueDate')},'1900-01-01T00:00:00Z')),'Z')")),'Application_keys')
    actions['Task_keys']=select(sp_rows('Read_tasks'),{'key':e(x('jmow_key'))},'Invalid_tasks')
    actions['Invalid_queue']=query(sp_rows('Read_queue'),not_(and_(key(x('TaskKey')),appkey(x('ApplicationKey')),eq(x('jmow_key'),daily_key(x('TaskKey'))),eq(x('ReminderCycle'),cycle),valid_timestamp(x('DueDate')),f"endsWith(string({x('DueDate')}),'Z')",valid_owner(x('ReviewOwner')),values(x('ReviewState'),('Pending review','Dismissed','Completed manually','Held')))),'Task_keys')
    actions['Queue_keys']=select(sp_rows('Read_queue'),{'key':e(x('jmow_key'))},'Invalid_queue')
    actions['Check_preflight']=guard(and_(*[empty(obj(n)) for n in ('Invalid_applications','Invalid_tasks','Invalid_queue')],*[no_duplicates(n) for n in ('Application_keys','Task_keys','Queue_keys')]),'Queue_keys','invalid-or-duplicate-input')
    # Null due dates are explicitly not eligible; coalesce only for parsing, never as a real deadline.
    due=x('DueDate');due_safe=f"coalesce({due},'9999-01-01T00:00:00Z')"
    actions['Active_applications']=query(sp_rows('Read_applications'),not_(values(x('RecruitmentStage'),('Declined','Withdrawn','Held'))),'Check_preflight')
    actions['Active_application_keys']=select(obj('Active_applications'),{'key':e(x('jmow_key'))},'Active_applications')
    actions['Eligible']=query(sp_rows('Read_tasks'),and_(values(x('TaskState'),('Open','Waiting')),nonempty(due),f'less(ticks({day(due_safe)}),ticks({cycle}))',f"contains({obj('Active_application_keys')},addProperty(json('{{}}'),'key',{x('ApplicationKey')}))"),'Active_application_keys')
    actions['Missing_owner']=query(obj('Eligible'),not_(valid_owner(x('TaskOwner'))),'Eligible')
    actions['Check_owner']=guard(empty(obj('Missing_owner')),'Missing_owner','missing-owner')
    actions['Eligible_keys']=select(obj('Eligible'),{'key':e(daily_key(x('jmow_key')))},'Check_owner')
    actions['Review_stale']=query(sp_rows('Read_queue'),and_(eq(x('ReviewState'),"'Pending review'"),not_(f"contains({obj('Eligible_keys')},addProperty(json('{{}}'),'key',{x('jmow_key')}))")),'Eligible_keys')
    actions['Init_plan']=action('InitializeVariable',{'variables':[{'name':'Plan','type':'array','value':[]}]},'Review_stale')
    actions['Init_holds']=action('InitializeVariable',{'variables':[{'name':'Holds','type':'array','value':[]}]},'Init_plan')
    item="items('Plan_tasks')";t=lambda n:field(item,n);old="first(body('Find_queue'))";o=lambda n:field(old,n)
    # Preserve reviewer state, and never reopen an already dismissed or completed queue record.
    match=and_(eq(o('ApplicationKey'),t('ApplicationKey')),eq(o('TaskKey'),t('jmow_key')),eq(day(o('DueDate')),day(t('DueDate'))),eq(o('ReviewOwner'),t('TaskOwner')))
    planrow={'taskId':e(t('Id')),'taskEtag':e(etag(item)),'applicationId':e(field("first(body('Find_application'))",'Id')),
             'applicationEtag':e(etag("first(body('Find_application'))")),
             'fields':{'jmow_key':e(daily_key(t('jmow_key'))),'Title':e(daily_key(t('jmow_key'))),'TaskKey':e(t('jmow_key')),'ApplicationKey':e(t('ApplicationKey')),
                       'ReminderCycle':e(cycle),'DueDate':e(t('DueDate')),'ReviewOwner':e(t('TaskOwner')),'ReviewState':'Pending review','DraftText':'Review the outstanding task and its evidence before taking further action.'}}
    compare=action('If',expression=e(match),actions={},**{'else':{'actions':{'Queue_conflict':append('Holds','queue-conflict')}}})
    actions['Plan_tasks']=action('Foreach',after='Init_holds',foreach=e(obj('Eligible')),actions={
        'Find_application':query(sp_rows('Read_applications'),eq(x('jmow_key'),t('ApplicationKey')),None),
        'Find_queue':query(sp_rows('Read_queue'),eq(x('jmow_key'),daily_key(t('jmow_key'))),'Find_application'),
        'Create_or_compare':action('If',after='Find_queue',expression=e(empty(obj('Find_queue'))),actions={'Propose':append('Plan',planrow)},**{'else':{'actions':{'Compare':compare}}})},runtimeConfiguration={'concurrency':{'repetitions':1}})
    actions['Check_plan']=guard(empty("variables('Holds')"),'Plan_tasks','queue-conflict')
    actions['Observe_summary']=action('Compose',{'cycle':e(cycle),'proposed':e("length(variables('Plan'))"),'existing_stale_pending':e(f'length({obj("Review_stale")})'),'mode':e(cf('Mode'))},'Check_plan')
    actions['Observe_exit']=action('If',after='Observe_summary',expression=e(eq(cf('Mode'),"'Observe'")),actions={'Stop_observe':stop('Succeeded','')},**{'else':{'actions':{}}})
    actions['Read_target_key_schema']=rest(target,lp(dst)+"/fields/getbyinternalnameortitle('jmow_key')?$select=InternalName,EnforceUniqueValues,Indexed",'Observe_exit')
    fld=obj('Read_target_key_schema')+"?['d']"
    actions['Check_target_key_schema']=guard(and_(eq(field(fld,'InternalName'),"'jmow_key'"),eq(field(fld,'EnforceUniqueValues'),'true'),eq(field(fld,'Indexed'),'true')),'Read_target_key_schema','target-key-not-unique')
    actions['Read_target_type']=rest(target,lp(dst)+'?$select=ListItemEntityTypeFullName,Id','Check_target_key_schema')
    typ=obj('Read_target_type')+"?['d']?['ListItemEntityTypeFullName']"
    actions['Check_target_type']=guard(nonempty(typ),'Read_target_type','target-type')
    item="items('Publish_rows')";v=lambda n:field(item,n)
    geturi=lambda listid,idfield,cols:e(f"concat({lit(lp(listid)+'/items(')},string({v(idfield)}),{lit(')?$select='+cols)})")
    body=e(f"string(addProperty({v('fields')},'__metadata',addProperty(json('{{}}'),'type',{typ})))")
    create=rest(target,lp(dst)+'/items',method='POST',body=body,headers={'Content-Type':'application/json;odata=verbose'});create['inputs']['retryPolicy']={'type':'none'}
    # Recheck both source records, then the same live switch and day immediately before each create.
    rc=first_control('Recheck_control')
    same=and_(eq(etag(obj('Recheck_task')+"?['d']"),v('taskEtag')),eq(etag(obj('Recheck_application')+"?['d']"),v('applicationEtag')),
              eq(f'length({sp_rows("Recheck_control")})','1'),empty(next_page('Recheck_control')),eq(etag(rc),etag(cr)),eq(field(rc,'Mode'),"'Publish'"),eq(today,cycle))
    apply=action('Scope',actions={'Recheck_task':rest(source,geturi(src,'taskId',taskcols)),
        'Recheck_application':rest(source,geturi(apps,'applicationId',appcols),'Recheck_task'),
        'Recheck_control':rest(control,controluri,'Recheck_application'),
        'Check_live_switch':action('If',after='Recheck_control',expression=e(same),actions={'Create_item':create},**{'else':{'actions':{'Source_changed':append('Holds','changed-source-control-or-cycle')}}})})
    catch=append('Holds','publication-failed');catch['runAfter']={'Apply_one':['Failed','TimedOut']}
    actions['Publish_rows']=action('Foreach',after='Check_target_type',foreach=e("variables('Plan')"),actions={'Continue_if_clear':action('If',expression=e(empty("variables('Holds')")),actions={'Apply_one':apply,'Record_failure':catch},**{'else':{'actions':{}}})},runtimeConfiguration={'concurrency':{'repetitions':1}})
    actions['Check_publication']=guard(empty("variables('Holds')"),'Publish_rows','partial-or-paused')
    actions['Published_summary']=action('Compose',{'mode':'Publish','proposed':e("length(variables('Plan'))"),'status':'create calls succeeded; independent readback required'},'Check_publication')
    def protect(mapping):
        for name,a in mapping.items():
            if a['type'] in ('Select','Query','AppendToArrayVariable','Compose','InitializeVariable') and name not in ('Observe_summary','Published_summary'):
                a.setdefault('runtimeConfiguration',{})['secureData']={'properties':['inputs','outputs']}
            if 'actions' in a:protect(a['actions'])
            if 'else' in a:protect(a['else']['actions'])
    protect(actions)
    definition={'$schema':'https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#','contentVersion':'1.0.0.0','parameters':{'$connections':{'defaultValue':{},'type':'Object'},'$authentication':{'defaultValue':{},'type':'SecureObject'}},'triggers':{'manual':{'type':'Request','kind':'Button','inputs':{'schema':{'type':'object','properties':{},'required':[]}},'runtimeConfiguration':{'concurrency':{'runs':1}}}},'actions':actions,'outputs':{}}
    refs={SP:{'runtimeSource':'embedded','connection':{'connectionReferenceLogicalName':ref},'api':{'name':SP}}}
    return {'category':5,'name':'JMO follow-up draft - '+scope[:8],'type':1,'description':'Manual restricted internal queue only; created Off; validate native connector and date semantics.','primaryentity':'none','clientdata':json.dumps({'properties':{'connectionReferences':refs,'definition':definition},'schemaVersion':'1.0.0.0'},separators=(',',':'))}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('binding',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    try:
        draft=build_followups(json.loads(a.binding.read_text(encoding='utf-8')))
        with os.fdopen(os.open(a.output,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'w',encoding='utf-8') as f:json.dump(draft,f,indent=2);f.write('\n')
        print('Off-state creation draft written; no tenant operation');return 0
    except (OSError,ValueError,KeyError,TypeError):print('Hold: invalid binding or output unavailable');return 2
if __name__=='__main__':raise SystemExit(main())
