const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const config=require('../config/consultation-handoff.json');
const source=fs.readFileSync(require.resolve('../tools/consultation/provision.js'),'utf8');
const id='11111111-1111-4111-8111-111111111111';
function fixture(change=()=>{}) {
  const data={
    lists:{value:[{Id:id,Title:config.listTitle}]},
    list:{Id:id,EnableVersioning:true,HasUniqueRoleAssignments:false,ValidationFormula:config.validationFormula,ValidationMessage:config.validationMessage},
    fields:{value:[{InternalName:'Title',Required:false},...config.fields.map(f=>({InternalName:f.name,TypeAsString:f.type,Required:f.required,Indexed:f.name==='EventUID',EnforceUniqueValues:f.name==='EventUID',ValidationFormula:f.name==='DocumentSHA256'?'=LEN(DocumentSHA256)=64':null,DefaultValue:config.defaults[f.name]??null,SchemaXml:'<Field>'+((config.choices[f.name]??[]).map(c=>'<CHOICE>'+c+'</CHOICE>').join(''))+'</Field>'}))]},
    views:{value:config.views.map(v=>({Id:id,Title:v.title,ViewQuery:v.query,DefaultView:v.title==='All consultation and handoff events'}))},
    columns:{Items:[...config.viewFields]}
  };
  change(data);return data;
}
function runner(data) {
  const calls=[];
  class DOMParser {parseFromString(xml){return {querySelectorAll:()=>[...xml.matchAll(/<CHOICE>(.*?)<\/CHOICE>/g)].map(m=>({textContent:m[1]}))};}}
  const context=vm.createContext({DOMParser,fetch:async(url,options)=>{
    calls.push({url,method:options?.method??'GET'});
    assert.equal(options?.method,'GET','existing native controls must never be rewritten');
    let body=url.includes('/ViewFields')?data.columns:url.includes('/fields?')?data.fields:url.includes('/views?')?data.views:url.includes('/lists?')?data.lists:data.list;
    return {ok:true,json:async()=>structuredClone(body)};
  }});
  vm.runInContext(source,context);
  return {calls,run:(overrides={})=>context.provisionConsultation({base:'/teams/Fictional',config,...overrides})};
}
test('existing exact contract adopts without digest or writes',async()=>{
  const r=runner(fixture());const result=await r.run();assert.equal(result.created,false);assert.equal(result.readOnly,true);assert.equal(result.adoption.length,5);assert.equal(r.calls.length,9);
});
test('unsafe site bindings fail before any request',async()=>{
  for(const base of ['//external.invalid','https://external.invalid','/teams/Fictional/../Other','/teams/Fictional?x=1','/teams/Fictional#x','/teams/Fictional%2fOther','/teams/Fictional/','/teams/Fictional\\Other']) {const r=runner(fixture());await assert.rejects(r.run({base}),/same-site/);assert.equal(r.calls.length,0);}
});
test('incomplete collections fail before any writes',async()=>{
  for(const key of ['lists','fields','views'])for(const alias of ['@odata.nextLink','odata.nextLink','__next']){
    const r=runner(fixture(d=>{d[key][alias]='fictional-next';}));await assert.rejects(r.run(),/Incomplete/);
  }
  const r=runner(fixture(d=>{d.lists.value=Array(5000).fill({Id:id});}));await assert.rejects(r.run(),/Incomplete/);
});
test('drifted controls are preserved and rejected',async()=>{
  for(const change of [d=>{d.list.EnableVersioning=false;},d=>{d.list.HasUniqueRoleAssignments=true;},d=>{d.list.ValidationFormula='=TRUE';},d=>{d.fields.value[1].EnforceUniqueValues=false;},d=>{d.fields.value[2].Required=false;},d=>{d.fields.value.find(f=>f.InternalName==='RecordState').DefaultValue='Accepted';},d=>{d.views.value[0].ViewQuery='';},d=>{d.columns.Items=[];}]){
    const r=runner(fixture(change));await assert.rejects(r.run(),/drift/);
  }
});
test('read-only audit refuses missing list and malformed native identities',async()=>{
  const missing=runner(fixture(d=>{d.lists.value=[];}));await assert.rejects(missing.run({readOnly:true}),/absent/);assert.equal(missing.calls.length,1);
  const bad=runner(fixture(d=>{d.lists.value[0].Id='not-a-guid';}));await assert.rejects(bad.run(),/identity/);assert.equal(bad.calls.length,1);
});
