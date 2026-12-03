// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {execute,validate} from '../scripts/study_admission_store.mjs';
assert.ok(process.env.REPO_PYTHON,'Explicit repository Python required');
const plan=JSON.parse(execFileSync(process.env.REPO_PYTHON,['-c',"import json;from tests.test_study_source_admission import StudyAdmissionTests;print(json.dumps(StudyAdmissionTests().plan()))"],{encoding:'utf8'}));
const t={site:'https://example.sharepoint.com/personal/example_operator',archiveFolder:'/Documents/Fictional archive',title:'Fictional Studies',listUrl:"https://example.sharepoint.com/personal/example_operator/_api/web/lists(guid'11111111-1111-1111-1111-111111111111')"};
const pin={resources:['https://example.sharepoint.com'],archiveFolder:t.archiveFolder,readUrlPrefixes:[t.listUrl],studyAdmissionTarget:t};
function fixture({existing=false,conflict=false,corrupt=false,uncertain=false}={}){
 const notes=new Set(['FullStudyTitle','OfficialTitle','LeadSponsor','StartDateSource','CompletionDateSource','LastUpdateSource','ArchiveFileURL']);
 let row=existing?{Id:7,...plan.after,...(conflict?{Title:'Human edit'}:{})}:null,blob=existing?Buffer.from(plan.archive.base64,'base64'):null;const calls=[],saved={};
 const send=async c=>{
  calls.push(c);const {method:m,url}=c;
  if(m==='POST'&&url.endsWith('/items')){row={Id:7,...JSON.parse(c.data)};if(uncertain)throw Error('timeout');return {status:201,data:{}};}
  if(m==='POST'){blob=Buffer.from(c.data);return {status:201,data:{}};}
  if(url.includes('/$value'))return {status:blob?200:404,data:corrupt&&blob?Buffer.from('bad'):blob};
  if(url.includes('GetFolder'))return {status:200,data:{d:{Exists:true,UniqueId:'fixture',ServerRelativeUrl:'/personal/example_operator'+t.archiveFolder}}};
  if(url.includes('/fields'))return {status:200,data:{d:{results:Object.keys(plan.after).map(InternalName=>({InternalName,TypeAsString:notes.has(InternalName)?'Note':'Text',ReadOnlyField:false,Indexed:InternalName==='SourceKey',EnforceUniqueValues:InternalName==='SourceKey'}))}}};
  if(url.includes('/items?'))return {status:200,data:{d:{results:row?[row]:[]}}};
  return {status:200,data:{d:{Id:'11111111-1111-1111-1111-111111111111',Title:t.title,EnableVersioning:true}}};
 };
 return {send,calls,saved,save:(n,v)=>{assert.ok(!(n in saved));saved[n]=v;}};
}
test('exact private pins and derived archive required',()=>{assert.deepEqual(validate(pin,plan),t);assert.throws(()=>validate({...pin,readUrlPrefixes:[]},plan));assert.throws(()=>validate({...pin,archiveFolder:'/Documents/Other'},plan));assert.throws(()=>validate({...pin,archiveFolder:undefined},plan));});
test('archive verified before the one source create',async()=>{const f=fixture();const r=await execute({target:t,plan,...f});assert.equal(r.outcome,'study_present');assert.equal(r.writes,1);assert.equal(r.archive_writes,1);assert.equal(f.calls.filter(c=>c.method==='POST').length,2);assert.ok(f.saved['archive-readback.json']);});
test('matching replay does not write or replace human fields',async()=>{const f=fixture({existing:true});const r=await execute({target:t,plan,...f});assert.equal(r.outcome,'unchanged_replay');assert.equal(f.calls.filter(c=>c.method==='POST').length,0);});
test('existing source conflict stops before any archive/list mutation',async()=>{const f=fixture({existing:true,conflict:true});await assert.rejects(execute({target:t,plan,...f}),/preserve edits/);assert.equal(f.calls.filter(c=>c.method==='POST').length,0);});
test('corrupt archived bytes block the register write',async()=>{const f=fixture({corrupt:true});await assert.rejects(execute({target:t,plan,...f}),/Archive readback/);assert.equal(f.calls.filter(c=>c.method==='POST'&&c.url.endsWith('/items')).length,0);});
test('uncertain create has one send and no automatic retry',async()=>{const f=fixture({uncertain:true});await assert.rejects(execute({target:t,plan,...f}),/Unknown native outcome/);assert.equal(f.calls.filter(c=>c.method==='POST'&&c.url.endsWith('/items')).length,1);assert.ok(f.saved['send-intent.json']);});
