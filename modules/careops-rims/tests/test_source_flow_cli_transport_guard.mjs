import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {createGuardedFetch, normalizeDefinition} from '../scripts/source_flow_cli_transport_guard.mjs';

function setup(t, options={}) {
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'source-guard-'));t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
  const workflowId='11111111-2222-3333-4444-555555555555';
  const url=`https://example.crm6.dynamics.com/api/data/v9.2/workflows(${workflowId})`;
  const before={actions:{Existing:{type:'Compose',inputs:'before'}},triggers:{manual:{type:'Request'}}};
  const candidate=structuredClone(before);candidate.actions.Existing.inputs='after';
  const clientdata={schemaVersion:'1.0',properties:{definition:before,connectionReferences:{original:{logical:'same'}}}};
  const plan={flowId:'aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee',workflowId,workflowUrl:url,beforeDefinition:before,candidateDefinition:candidate,journalPath:path.join(dir,'journal'),preimagePath:path.join(dir,'preimage'),allowedGetOrigins:['https://example.crm6.dynamics.com']};
  const calls=[];
  const transport=async(input,init)=>{calls.push({input,init});if(init.method==='PATCH'){if(options.throwPatch)throw new Error('network fault');return new Response(null,{status:204});}return Response.json({workflowid:workflowId,'@odata.etag':'W/"123"',clientdata:JSON.stringify(clientdata)});};
  const fetch=createGuardedFetch(plan,transport);
  const body=()=>{const x=structuredClone(clientdata);x.properties.definition=candidate;return{clientdata:JSON.stringify(x)}};
  return{fetch,calls,plan,url,body,clientdata};
}
test('one exact CAS PATCH, immutable preimage and no fallback mutation',async t=>{
 const s=setup(t);await s.fetch(s.url+'?$select=clientdata');
 await s.fetch(s.url,{method:'PATCH',headers:{'If-Match':'*'},body:JSON.stringify(s.body())});
 assert.equal(s.calls[1].init.headers.get('If-Match'),'W/"123"');assert.equal(s.calls[1].init.redirect,'error');
 assert.equal(JSON.parse(fs.readFileSync(s.plan.preimagePath)).etag,'W/"123"');
 await assert.rejects(s.fetch(s.url,{method:'PATCH',body:JSON.stringify(s.body())}),/second/);
 await assert.rejects(s.fetch('https://api.flow.microsoft.com/flows/any',{method:'PATCH',body:'{}'}),/outside/);
 assert.equal(s.calls.length,2);assert.throws(()=>createGuardedFetch(s.plan,()=>{}),/prior intent/);
});
test('rejects missing preflight, unexpected fields, changed logical refs or candidate',async t=>{
 const s=setup(t);await assert.rejects(s.fetch(s.url,{method:'PATCH',body:JSON.stringify(s.body())}),/read required/);
 await s.fetch(s.url+'?$select=clientdata');
 for(const mutation of [body=>body.statecode=1,body=>{const x=JSON.parse(body.clientdata);x.properties.connectionReferences={changed:true};body.clientdata=JSON.stringify(x);},body=>{const x=JSON.parse(body.clientdata);x.properties.definition.actions.Existing.inputs='wrong';body.clientdata=JSON.stringify(x);}] ){
  const b=s.body();mutation(b);await assert.rejects(s.fetch(s.url,{method:'PATCH',body:JSON.stringify(b)}),/clientdata|candidate/);
 }
 assert.equal(s.calls.length,1);
});
test('transport failure consumes mutation intent and denies retry/fallback',async t=>{
 const s=setup(t,{throwPatch:true});await s.fetch(s.url+'?$select=clientdata');
 await assert.rejects(s.fetch(s.url,{method:'PATCH',body:JSON.stringify(s.body())}),/network/);
 await assert.rejects(s.fetch(s.url,{method:'PATCH',body:JSON.stringify(s.body())}),/second/);
 await assert.rejects(s.fetch(s.url,{method:'POST',body:'{}'}),/outside/);assert.equal(s.calls.length,2);
});
test('normalizes only qualified connector annotation and host naming convention',()=>{
 const value={actions:{a:{type:'OpenApiConnection',inputs:{authentication:"@parameters('$authentication')",host:{connectionName:'existing'}}},b:{type:'Compose',inputs:{authentication:'retained'}}}};
 const result=normalizeDefinition(value);assert.equal(result.actions.a.inputs.authentication,undefined);assert.equal(result.actions.a.inputs.host.connectionReferenceName,'existing');assert.equal(result.actions.b.inputs.authentication,'retained');assert.ok(value.actions.a.inputs.authentication);
});
test('refuses current definition drift or a missing rowversion before any write',async t=>{
 for(const defect of ['definition','etag']){
  const s=setup(t);
  const fetch=createGuardedFetch({...s.plan,preimagePath:s.plan.preimagePath+'-'+defect},async()=>{
   const row={workflowid:s.plan.workflowId,'@odata.etag':'W/"123"',clientdata:JSON.stringify(s.clientdata)};
   if(defect==='definition'){const x=JSON.parse(row.clientdata);x.properties.definition.actions.Existing.inputs='drift';row.clientdata=JSON.stringify(x);}else delete row['@odata.etag'];
   return Response.json(row);
  });
  await assert.rejects(fetch(s.url+'?$select=clientdata'),/drift|rowversion/);
  assert.equal(fs.existsSync(s.plan.preimagePath+'-'+defect+'.observed.json'),true);
  assert.equal(fs.existsSync(s.plan.preimagePath+'-'+defect),false);
  const refusal=fs.readFileSync(s.plan.journalPath,'utf8').trim().split('\n').map(JSON.parse);
  assert.ok(refusal.every(x=>x.event==='guard-refusal'));
  assert.ok(refusal.every(x=>!('headers' in x)&&!('authorization' in x)));
  await assert.rejects(fetch(s.url,{method:'PATCH',body:JSON.stringify(s.body())}),/read required/);
 }
});
test('omits evaluated recurrence only when it exactly copies recurrence',()=>{
 const recurrence={frequency:'Week',interval:1,timeZone:'E. Australia Standard Time',schedule:{weekDays:['Thursday'],hours:[5],minutes:[0]}};
 const source={triggers:{Recurrence:{type:'Recurrence',recurrence,evaluatedRecurrence:structuredClone(recurrence)}}};
 const result=normalizeDefinition(source);
 assert.equal(result.triggers.Recurrence.evaluatedRecurrence,undefined);
 assert.deepEqual(result.triggers.Recurrence.recurrence,recurrence);
 assert.ok(source.triggers.Recurrence.evaluatedRecurrence);
 source.triggers.Recurrence.evaluatedRecurrence.schedule.hours=[6];
 assert.deepEqual(normalizeDefinition(source).triggers.Recurrence.evaluatedRecurrence.schedule.hours,[6]);
});
test('metadata-only context reads pass without capturing or authorizing a write',async t=>{
 const s=setup(t);const calls=[];
 const fetch=createGuardedFetch(s.plan,async(input,init)=>{
  calls.push(init);
  if(init.method==='PATCH')return new Response(null,{status:204});
  const url=new URL(String(input));
  if(!(url.searchParams.get('$select')||'').split(',').includes('clientdata'))return Response.json({workflowid:s.plan.workflowId,statecode:1});
  return Response.json({'@odata.etag':'W/"456"',clientdata:JSON.stringify(s.clientdata)});
 });
 await fetch(s.url+'?$select=workflowid,statecode');
 assert.equal(fs.existsSync(s.plan.preimagePath),false);
 await assert.rejects(fetch(s.url,{method:'PATCH',body:JSON.stringify(s.body())}),/read required/);
 await fetch(s.url+'?$select=clientdata');
 await fetch(s.url,{method:'PATCH',body:JSON.stringify(s.body())});
 assert.equal(calls[2].headers.get('If-Match'),'W/"456"');
});
test('diagnostic-only plan captures exact GET and blocks all writes before intent',async t=>{
 const s=setup(t);let writes=0;
 const fetch=createGuardedFetch({...s.plan,diagnosticOnly:true},async(input,init)=>{
  if((init.method||'GET')!=='GET'){writes++;throw new Error('unexpected native mutation');}
  return Response.json({'@odata.etag':'W/"123"',clientdata:JSON.stringify(s.clientdata)});
 });
 await fetch(s.url+'?$select=clientdata');
 assert.equal(fs.existsSync(s.plan.preimagePath+'.observed.json'),true);
 for(const method of ['PATCH','POST','DELETE','PUT'])await assert.rejects(fetch(s.url,{method,body:JSON.stringify(s.body())}),/diagnostic-only/);
 assert.equal(writes,0);
 const events=fs.readFileSync(s.plan.journalPath,'utf8').trim().split('\n').map(JSON.parse);
 assert.equal(events.some(x=>x.event==='patch-intent'),false);
});
