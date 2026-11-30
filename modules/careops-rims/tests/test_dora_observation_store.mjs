// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';
import assert from 'node:assert/strict';
import {request,validatePlan,validateTarget} from '../scripts/dora_observation_store.mjs';
function fixture(){
 const facts=Object.fromEntries(Array.from({length:24},(_,i)=>['field'+i,'retained']));
 facts.DORAActivityKey='dora-activity:11111111-1111-1111-1111-111111111111:1';
 const schema=Object.fromEntries(Object.keys(facts).map(k=>[k,{TypeAsString:'Text'}]));
 schema.DORAObservedUTC={TypeAsString:'Note',ReadOnlyField:false,RichText:false,AppendOnly:false};
 return {row:{source_key:facts.DORAActivityKey,observed_utc:'2026-10-27T16:30:13+00:00',facts},
         current:{...facts,Id:7,__metadata:{etag:'"3"'},DORAObservedUTC:'2026-10-05T10:26:29Z',HumanNotes:'preserved'},schema};
}
test('only observation date is written using the fresh item and ETag',()=>{
 const f=fixture(),w=request(f.row,f.current,f.schema);
 assert.deepEqual(w.body,{DORAObservedUTC:f.row.observed_utc});
 assert.equal(w.headers['IF-MATCH'],'"3"');assert.equal(w.path,'/items(7)');
 assert.equal(f.current.HumanNotes,'preserved');
});
test('fact drift, missing ETag and schema drift refuse a write',()=>{
 const f=fixture();f.current.field3='changed';assert.throws(()=>request(f.row,f.current,f.schema));
 const g=fixture();delete g.current.__metadata;assert.throws(()=>request(g.row,g.current,g.schema));
 const h=fixture();h.schema.DORAObservedUTC.AppendOnly=true;assert.throws(()=>request(h.row,h.current,h.schema));
});
test('equal and newer observations are not regressed',()=>{
 for(const date of ['2026-10-27T16:30:13Z','2026-11-01T00:00:00Z']){
  const f=fixture();f.current.DORAObservedUTC=date;assert.equal(request(f.row,f.current,f.schema),null);
 }
});
test('unbound targets and duplicate/incomplete activity sets are refused',()=>{
 const f=fixture();assert.throws(()=>validatePlan({format:'dora-observation-only-v1',source_sha256:'a'.repeat(64),rows:[f.row]}));
 assert.throws(()=>validatePlan({format:'dora-observation-only-v1',source_sha256:'a'.repeat(64),rows:Array(442).fill(f.row)}));
 assert.throws(()=>validateTarget({resources:[],readUrlPrefixes:[]},{listUrl:"https://example.invalid/personal/example_operator/_api/web/lists(guid'11111111-1111-1111-1111-111111111111')",title:'DORA Activity Registry'}));
});
