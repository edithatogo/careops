"""Build a DRAFT (Off) solution cloud-flow create request, not an import ZIP.
The output is for authorised dev-environment makers, never submitted by this script.
Native connector payloads require live designer validation before use.
"""
import argparse,json,re
from pathlib import Path
from urllib.parse import urlsplit
from uuid import UUID
ROOT=Path(__file__).resolve().parents[1]
C=json.loads((ROOT/'sync/sync-contract.json').read_text()); L=json.loads((ROOT/'reference/list-contract.json').read_text())
D=json.loads((ROOT/'reference/dataverse-projection-schema.json').read_text())
SP='shared_sharepointonline'; DV='shared_commondataserviceforapps'
def require(test,message):
    if not test: raise ValueError(message)
def guid(s): return str(UUID(s))
def site(s):
    require(isinstance(s,str),'SharePoint site URL must be text')
    p=urlsplit(s)
    require(p.scheme=='https' and p.hostname and p.hostname.endswith('.sharepoint.com') and not(p.username or p.password or p.port or p.query or p.fragment) and p.path.startswith('/sites/') and len(p.path)>7,'SharePoint HTTPS /sites URL required')
    return s.rstrip('/')
def quote(s):return "'"+s.replace("'","''")+"'"
def lit(s):return quote(str(s))
def exp(s):return '@'+s
def obj(s):return "body('"+s+"')"
def sp_rows(s):return obj(s)+"?['d']?['results']"
def first_control(s='Read_control'):return "first("+sp_rows(s)+")"
def field(ref,name):return ref+"?['"+name+"']"
def e(s):return '@'+s
def and_(*xs):return 'and('+','.join(xs)+')'
def or_(*xs):return 'or('+','.join(xs)+')'
def eq(x,y):return f'equals({x},{y})'
def not_(x):return f'not({x})'
def empty(x):return f'empty({x})'
def nonempty(x):return not_(empty(x))
def action(t,inputs=None,after=None,**kw):
    r={'type':t,'runAfter':{} if after is None else {after:['Succeeded']}}
    if inputs is not None:r['inputs']=inputs
    return {**r,**kw}
def stop(status,code):return action('Terminate',{'runStatus':status,**({'runError':{'code':code,'message':code}} if status=='Failed' else {})})
def guard(expr,after,code):return action('If',after=after,expression=e(expr),actions={},**{'else':{'actions':{'Hold_'+code:stop('Failed',code)}}})
def conn(api,op,params,after=None,secure=True):
    d=action('OpenApiConnection',{'host':{'apiId':'/providers/Microsoft.PowerApps/apis/'+api,'connectionName':api,'operationId':op},'parameters':params,'authentication':"@parameters('$authentication')"},after)
    if secure:d['runtimeConfiguration']={'secureData':{'properties':['inputs','outputs']}}
    return d
def rest(site,uri,after=None,method='GET',body=None,headers=None):
    p={'dataset':site,'parameters/method':method,'parameters/uri':uri,'parameters/headers':{'Accept':'application/json;odata=verbose',**(headers or {})}}
    if body is not None:p['parameters/body']=body
    return conn(SP,'HttpRequest',p,after)
def select(src,mapping,after):return action('Select',{'from':e(src),'select':mapping},after)
def query(src,where,after):return action('Query',{'from':e(src),'where':e(where)},after)
def append(var,value,after=None):return action('AppendToArrayVariable',{'name':var,'value':value},after)
def valid_key(x,dv=False):
    y=f"toLower(string({x}))"; stripped=y
    for ch in '0123456789abcdef-':stripped=f"replace({stripped},'{ch}','')"
    guidshape=and_(eq(f'length({y})','36'),eq(f"length(replace({y},'-',''))",'32'),*[eq(f"nthIndexOf({y},'-',{i})",str(pos)) for i,pos in enumerate((8,13,18,23),1)])
    shape=guidshape if dv else or_(guidshape,and_(eq(f'length({y})','64'),eq(f"length(replace({y},'-',''))",'64')))
    return and_(nonempty(x),shape,eq(stripped,"''"))
def valid_timestamp(x,optional=False):
    # Parse every timestamp before planning writes, including newly created rows.
    value=f"coalesce({x},'1900-01-01T00:00:00Z')" if optional else x
    s=f'string({value})'
    zone=or_(f"endsWith({s},'Z')",and_(or_(eq(f'slice({s},-6,-5)',"'+'"),eq(f'slice({s},-6,-5)',"'-'")),eq(f'slice({s},-3,-2)',"':'")))
    return and_(nonempty(value),zone,f'greaterOrEquals(ticks({value}),0)')
def datetime_eq(a,b):
    sentinel="'1900-01-01T00:00:00Z'"
    return and_(eq(empty(a),empty(b)),eq(f'ticks(coalesce({a},{sentinel}))',f'ticks(coalesce({b},{sentinel}))'))
def build(b,kind):
    p=C['projections'][kind]; isdv=p['authority']=='Dataverse'
    controlsite=site(b['control_site']); source=site(b['source_site']); target=site(b['target_site']);
    ctl=guid(b['control_list']); dst=guid(b['target_list']); src=guid(b['source_list']) if not isdv else None
    scope=guid(b['scope_key']); epoch=b['epoch']; year=b['year']; cap=b['row_cap']; facility=b['facility']; service=b['service']; term=b['term']; approval=b['approval_ref']; env=guid(b['environment_id'])
    require(type(epoch) is int and epoch>0 and type(year) is int and 2000<=year<=2200 and type(cap) is int and 1<=cap<=C['max_rows'],'invalid epoch, year or row cap')
    for x in (facility,service,approval,term if isdv else 'local'):
        require(isinstance(x,str) and x.strip() and len(x)<=254,'scope and approval text required')
    require(src!=dst and ctl!=dst and ctl!=src,'source, target and control lists must differ')
    require(isinstance(b['sharepoint_connection_ref'],str) and re.fullmatch(r'[A-Za-z0-9_]+',b['sharepoint_connection_ref']),'invalid SharePoint connection reference')
    refs={SP:{'runtimeSource':'embedded','connection':{'connectionReferenceLogicalName':b['sharepoint_connection_ref']},'api':{'name':SP}}}
    if isdv:
        require(isinstance(b['dataverse_connection_ref'],str) and re.fullmatch(r'[A-Za-z0-9_]+',b['dataverse_connection_ref']),'invalid Dataverse connection reference')
        refs[DV]={'runtimeSource':'embedded','connection':{'connectionReferenceLogicalName':b['dataverse_connection_ref']},'api':{'name':DV}}
    state_values=b['approved_states']
    require(isinstance(state_values,list) and state_values and all(isinstance(x,str) and x.strip() and len(x)<=254 for x in state_values),'approved states must be a nonempty text list')
    if kind=='mirror-tasks':
        require(isinstance(b['approved_kinds'],list) and b['approved_kinds'] and all(isinstance(x,str) and x.strip() and len(x)<=254 for x in b['approved_kinds']),'approved kinds must be a nonempty text list')
    def list_path(i):return "_api/web/lists(guid'"+i+"')"
    controluri=list_path(ctl)+"/items?$select=Id,jmow_key,Authority,Mode,Epoch,Facility,Service,TermRef,ClinicalYear,ApprovalRef,RowCap,EnvironmentRef,SourceSiteRef,DestinationSiteRef&$top=2"
    actions={'Read_control':rest(controlsite,controluri),'Check_single_control':guard(and_(eq('length('+sp_rows('Read_control')+')','1'),empty(obj('Read_control')+"?['d']?['__next']")),'Read_control','control-cardinality')}
    cr=first_control(); cf=lambda n:field(cr,n)
    actions['Off_exit']=action('If',after='Check_single_control',expression=e(eq(cf('Mode'),"'Off'")),actions={'Stop_off':stop('Succeeded','')},**{'else':{'actions':{}}})
    expected={'jmow_key':scope,'Authority':p['authority'],'Epoch':epoch,'Facility':facility,'Service':service,'ClinicalYear':year,'ApprovalRef':approval,'RowCap':cap,'EnvironmentRef':env,'SourceSiteRef':source,'DestinationSiteRef':target}
    if isdv:expected['TermRef']=term
    check=[eq(cf(k),lit(v) if isinstance(v,str) else str(v)) for k,v in expected.items()]
    check+=[or_(eq(cf('Mode'),"'Observe'"),eq(cf('Mode'),"'Publish'")),nonempty(cr+"?['__metadata']?['etag']")]
    actions['Check_binding']=guard(and_(*check),'Off_exit','binding-mismatch')
    if isdv:
        filt=' and '.join('jmow_'+k+' eq '+quote(v) for k,v in [('facility',facility),('service',service),('term',term)])
        cols=','.join(dict.fromkeys([p['source_id'],*p['mapping'].values(),'modifiedon']))
        actions['Read_source']=conn(DV,'ListRecords',{'entityName':D['tables'][p['source']]['entitySet'],'$select':cols,'$filter':filt,'$top':cap+1},'Check_binding')
        source_rows=obj('Read_source')+"?['value']"; source_next=obj('Read_source')+"?['@odata.nextLink']"
        sk=field('item()',p['source_id']); sv=field('item()','@odata.etag'); sm=field('item()','modifiedon')
    else:
        cols=','.join(dict.fromkeys(['Id','jmow_key','CandidateKey','Facility','Service','ClinicalYear','RecruitmentStage','Modified']))
        filt=' and '.join(['Facility eq '+quote(facility),'Service eq '+quote(service),'ClinicalYear eq '+str(year)])
        from urllib.parse import quote as urlquote
        uri=list_path(src)+f'/items?$select={cols}&$filter={urlquote(filt,safe="")}&$top={cap+1}'
        actions['Read_source']=rest(source,uri,'Check_binding'); source_rows=sp_rows('Read_source');source_next=obj('Read_source')+"?['d']?['__next']"
        sk=field('item()','jmow_key');sv="item()?['__metadata']?['etag']";sm=field('item()','Modified')
    tgt_fields=['jmow_key','Title','ScopeKey','Epoch','Facility','Service','SourceVersion','SourceModifiedUtc',*p['mapping'].keys()]
    tgt_fields=list(dict.fromkeys(tgt_fields))
    actions['Read_target']=rest(target,list_path(dst)+'/items?$select=Id,'+','.join(tgt_fields)+f'&$top={cap+1}','Read_source')
    target_rows=sp_rows('Read_target')
    actions['Check_complete']=guard(and_(f'lessOrEquals(length({source_rows}),{cap})',f'lessOrEquals(length({target_rows}),{cap})',empty(source_next),empty(obj('Read_target')+"?['d']?['__next']")),'Read_target','bounded-snapshot')
    mapping={'jmow_key':e(f'toLower(string({sk}))'),'Title':e(f'toLower(string({sk}))'),'ScopeKey':scope,'Epoch':epoch,'SourceVersion':e(sv),'SourceModifiedUtc':e(sm)}
    for k,v in p['mapping'].items():mapping[k]=e(field('item()','Id' if v=='ID' else v))
    if not isdv:mapping['CandidateKey']=e("toLower(string(item()?['CandidateKey']))")
    actions['Desired']=select(source_rows,mapping,'Check_complete')
    a='item()'; x=lambda n:field(a,n)
    valid=[valid_key(x('jmow_key'),isdv),eq(x('Facility'),lit(facility)),eq(x('Service'),lit(service)),nonempty(x('SourceVersion')),valid_timestamp(x('SourceModifiedUtc'))]
    valid += [valid_timestamp(x(k),optional=True) for k in p['mapping'] if k.endswith('Utc')]
    status='StateText' if isdv else 'StageText'
    valid += [or_(*[eq(x(status),lit(v)) for v in state_values]) if len(state_values)>1 else eq(x(status),lit(state_values[0]))]
    if isdv:valid.append(eq(x('TermRef'),lit(term)))
    else:valid += [eq(x('ClinicalYear'),str(year)),valid_key(x('CandidateKey')),f'isInt(string({x("SourceListItemId")}))',f'greater({x("SourceListItemId")},0)']
    if kind=='mirror-tasks':valid.append(or_(*[eq(x('KindText'),lit(v)) for v in b['approved_kinds']]) if len(b['approved_kinds'])>1 else eq(x('KindText'),lit(b['approved_kinds'][0])))
    if kind=='mirror-allocations':valid += [f'isInt(string(coalesce({x("FteMilli")},0)))',f'greaterOrEquals(coalesce({x("FteMilli")},0),0)',f'lessOrEquals(coalesce({x("FteMilli")},0),2147483647)',f"lessOrEquals(ticks(coalesce({x('StartUtc')},'1900-01-01T00:00:00Z')),ticks(coalesce({x('EndUtc')},'9999-01-01T00:00:00Z')))" ]
    actions['Invalid_source']=query(obj('Desired'),not_(and_(*valid)),'Desired')
    actions['Desired_keys']=select(obj('Desired'),{'key':e(x('jmow_key'))},'Invalid_source')
    actions['Target_keys']=select(target_rows,{'key':e(f'toLower(string({x("jmow_key")}))')},'Desired_keys')
    actions['Missing_source_keys']=query(obj('Target_keys'),not_(f"contains({obj('Desired_keys')},item())"),'Target_keys')
    tv=[valid_key(x('jmow_key'),isdv),eq(x('ScopeKey'),lit(scope)),eq(x('Epoch'),str(epoch)),eq(x('Facility'),lit(facility)),eq(x('Service'),lit(service)),nonempty(x('SourceVersion')),valid_timestamp(x('SourceModifiedUtc')),nonempty("item()?['__metadata']?['etag']"),f"isInt(string({x('Id')}))",f"greater({x('Id')},0)"]
    tv += [valid_timestamp(x(k),optional=True) for k in p['mapping'] if k.endswith('Utc')]
    tv.append(eq(x('TermRef'),lit(term)) if isdv else eq(x('ClinicalYear'),str(year)))
    actions['Invalid_target']=query(target_rows,not_(and_(*tv)),'Missing_source_keys')
    dedup=lambda n:eq(f'length({obj(n)})',f'length(union({obj(n)},{obj(n)}))')
    actions['Check_preflight']=guard(and_(empty(obj('Invalid_source')),empty(obj('Invalid_target')),empty(obj('Missing_source_keys')),dedup('Desired_keys'),dedup('Target_keys')),'Invalid_target','scope-key-or-deletion')
    actions['Init_plan']=action('InitializeVariable',{'variables':[{'name':'Plan','type':'array','value':[]}]},'Check_preflight')
    actions['Init_holds']=action('InitializeVariable',{'variables':[{'name':'Holds','type':'array','value':[]}]},'Init_plan')
    desired="items('Plan_rows')"; old="first(body('Find_target'))"
    dp=lambda k:field(desired,k); op=lambda k:field(old,k)
    match=query(target_rows,eq(f'toLower(string({x("jmow_key")}))',dp('jmow_key')),None)
    create=append('Plan',{'action':'create','fields':e(desired)})
    update=append('Plan',{'action':'update','fields':e(desired),'id':e(op('Id')),'etag':e(old+"?['__metadata']?['etag']")})
    fields_equal=[]
    for k in tgt_fields:fields_equal.append(datetime_eq(op(k),dp(k)) if k.endswith('Utc') else eq(op(k),dp(k)))
    # Each old version is compared; equal version with unequal payload is drift.
    compare=action('If',expression=e(eq(op('SourceVersion'),dp('SourceVersion'))),actions={'Check_same_payload':action('If',expression=e(and_(*fields_equal)),actions={},**{'else':{'actions':{'Drift':append('Holds','same-version-drift')}}})},**{'else':{'actions':{'Check_newer':action('If',expression=e(f"greater(ticks({dp('SourceModifiedUtc')}),ticks({op('SourceModifiedUtc')}))"),actions={'Update_plan':update},**{'else':{'actions':{'Stale':append('Holds','stale-or-ambiguous')}}})}}})
    actions['Plan_rows']=action('Foreach',after='Init_holds',foreach=e(obj('Desired')),actions={'Find_target':match,'Create_or_compare':action('If',after='Find_target',expression=e(empty(obj('Find_target'))),actions={'Create_plan':create},**{'else':{'actions':{'Compare_version':compare}}})},runtimeConfiguration={'concurrency':{'repetitions':1}})
    actions['Check_plan']=guard(empty("variables('Holds')"),'Plan_rows','plan-conflict')
    actions['Observe_summary']=action('Compose',{'mode':e(cf('Mode')),'source_count':e(f'length({source_rows})'),'target_count':e(f'length({target_rows})'),'proposed_changes':e("length(variables('Plan'))")},'Check_plan')
    actions['Observe_exit']=action('If',after='Observe_summary',expression=e(eq(cf('Mode'),"'Observe'")),actions={'Stop_observe':stop('Succeeded','')},**{'else':{'actions':{}}})
    actions['Read_target_type']=rest(target,list_path(dst)+'?$select=ListItemEntityTypeFullName,Id','Observe_exit')
    actions['Check_target_type']=guard(nonempty(obj('Read_target_type')+"?['d']?['ListItemEntityTypeFullName']"),'Read_target_type','target-type')
    runitem="items('Publish_rows')"; body="string(addProperty("+field(runitem,'fields')+",'__metadata',addProperty(json('{}'),'type',"+obj('Read_target_type')+"?['d']?['ListItemEntityTypeFullName'])))"
    desturi=list_path(dst)+'/items'; headers={'Content-Type':'application/json;odata=verbose'}
    create_action=rest(target,desturi,method='POST',body=e(body),headers=headers)
    update_action=rest(target,e("concat('"+desturi.replace("'","''")+"(',string("+field(runitem,'id')+"),')')"),method='POST',body=e(body),headers={**headers,'X-HTTP-Method':'MERGE','IF-MATCH':e(field(runitem,'etag'))})
    create_action['inputs']['retryPolicy']={'type':'none'};update_action['inputs']['retryPolicy']={'type':'none'}
    read_control=rest(controlsite,controluri)
    newctrl=first_control('Recheck_control'); control_same=and_(eq(f'length({sp_rows("Recheck_control")})','1'),eq(newctrl+"?['__metadata']?['etag']",cr+"?['__metadata']?['etag']"),eq(field(newctrl,'Mode'),"'Publish'"))
    write=action('If',expression=e(eq(field(runitem,'action'),"'create'")),actions={'Create_item':create_action},**{'else':{'actions':{'Merge_item':update_action}}})
    check_write=action('If',after='Recheck_control',expression=e(control_same),actions={'Write_item':write},**{'else':{'actions':{'Control_changed':append('Holds','control-changed')}}})
    apply_scope=action('Scope',actions={'Recheck_control':read_control,'Check_live_switch':check_write})
    catch=append('Holds','publication-failed');catch['runAfter']={'Apply_one':['Failed','TimedOut']}
    actions['Publish_rows']=action('Foreach',after='Check_target_type',foreach=e("variables('Plan')"),actions={'Continue_if_clear':action('If',expression=e(empty("variables('Holds')")),actions={'Apply_one':apply_scope,'Record_failure':catch},**{'else':{'actions':{}}})},runtimeConfiguration={'concurrency':{'repetitions':1}})
    actions['Check_publication']=guard(empty("variables('Holds')"),'Publish_rows','partial-or-paused')
    actions['Published_summary']=action('Compose',{'mode':'Publish','source_count':e(f'length({source_rows})'),'planned_changes':e("length(variables('Plan'))"),'status':'writes returned success; independent read-back required'},'Check_publication')
    # Protect all record-level actions; no row payloads in ordinary run output. Makers with elevated rights still require governance.
    def protect(d):
        for n,a in d.items():
            if a['type'] in ('Select','Query','AppendToArrayVariable','Compose','InitializeVariable') and n not in ('Observe_summary','Published_summary'):
                a.setdefault('runtimeConfiguration',{})['secureData']={'properties':['inputs','outputs']}
            if 'actions' in a:protect(a['actions'])
            if 'else' in a:protect(a['else']['actions'])
    protect(actions)
    definition={'$schema':'https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#','contentVersion':'1.0.0.0','parameters':{'$connections':{'defaultValue':{},'type':'Object'},'$authentication':{'defaultValue':{},'type':'SecureObject'}},'triggers':{'manual':{'type':'Request','kind':'Button','inputs':{'schema':{'type':'object','properties':{},'required':[]}},'runtimeConfiguration':{'concurrency':{'runs':1}}}},'actions':actions,'outputs':{}}
    cd={'properties':{'connectionReferences':refs,'definition':definition},'schemaVersion':'1.0.0.0'}
    return {'category':5,'name':'JMO Sync draft - '+kind+' - '+scope[:8],'type':1,'description':'Restricted one-way dev draft. Off on creation. Runtime acceptance required; no Dataverse writes.','primaryentity':'none','clientdata':json.dumps(cd,separators=(',',':'))}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('binding',type=Path);p.add_argument('projection',choices=C['projections']);p.add_argument('output',type=Path);a=p.parse_args();a.output.write_text(json.dumps(build(json.loads(a.binding.read_text()),a.projection),indent=2)+'\n');print('Draft request written locally. No tenant action performed.')
if __name__=='__main__':main()
