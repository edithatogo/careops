// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {readBatchRows,reconcileRows} from '../tools/bronze/myh-partition-rows.mjs';
import {partitionFiles} from '../tools/bronze/myh-partition-files.mjs';
import {rowFields} from '../tools/bronze/reconcile.mjs';
import {partitionDatasets,partitionScope} from '../tools/bronze/myh-partition-scope.mjs';
const batch='a'.repeat(64),other='b'.repeat(64);
const binding={datasetId:'aihw_myh0021',objects:{rows:{id:'fictional'}}};
const row=(ID,batchId=batch)=>({...Object.fromEntries(rowFields.map(k=>[k,'source'])),ID,Notes:'operator note',DatasetId:binding.datasetId,BatchId:batchId,SourceKey:'c'.repeat(64),ObservationKey:ID.toString(16).padStart(64,'0')});
test('all prepared measures have disjoint stores, source roots and flows',()=>{
 const scopes=partitionDatasets.map(partitionScope);
 assert.equal(scopes.length,23);
 for(const key of ['dataRoot','artifactRoot'])assert.equal(new Set(scopes.map(s=>s[key])).size,23);
 assert.equal(new Set(scopes.flatMap(s=>s.titles)).size,69);
 assert.equal(new Set(scopes.map(s=>s.c.flow_name)).size,23);
 const split=partitionScope('aihw_myh0024');assert.notEqual(split.dataRoot,split.artifactRoot);
 assert.throws(()=>partitionScope('aihw_myh0037'),/EXACT_PARTITIONED_MEASURE/);
 assert.throws(()=>partitionScope('aihw_myh0006'),/EXACT_PARTITIONED_MEASURE/);
});
function reader(rows,{changed=false}={}){
 let maxima=0;const calls=[];
 return {calls,get:async route=>{
  calls.push(route);
  assert.match(route,/\$orderby=ID desc&\$top=1$/);
  maxima++;
  return {value:rows.length?[{ID:Math.max(...rows.map(r=>r.ID))+(changed&&maxima>1?1:0)}]:[],'odata.nextLink':'must-not-follow'};
 },all:async route=>{
  calls.push(route);
  assert.doesNotMatch(route,/ID desc/);
  const filter=decodeURIComponent(route.match(/\$filter=([^&]+)/)[1]);
  const [,first,end]=filter.match(/ID ge (\d+) and ID lt (\d+)/).map(Number);
  return rows.filter(r=>r.ID>=first&&r.ID<end).map(r=>({...r}));
 }};
}
test('indexed reads cover window boundaries and exclude other batches',async()=>{
 const native=reader([row(1),row(4000),row(4001),row(8001,other)]);
 assert.deepEqual((await readBatchRows(native,binding,batch)).map(r=>r.ID),[1,4000,4001]);
 assert.equal(native.calls.filter(r=>r.includes('$filter=')).length,3);
 assert.ok(native.calls.filter(r=>r.includes('$filter=')).every(r=>r.includes('$top=500')));
 await assert.rejects(readBatchRows(reader([row(1)],{changed:true}),binding,batch),/LIST_CHANGED/);
 await assert.rejects(readBatchRows(native,binding,batch,5000),/BOUNDED/);
});
test('completed observations preserve IDs and Notes without mutations',async()=>{
 const existing=row(4),native=reader([existing]);native.req=()=>{throw Error('unexpected mutation');};
 const desired={...existing};delete desired.ID;delete desired.Notes;
 assert.deepEqual(await reconcileRows(native,binding,[desired],'.',{allowCreate:false,pauseMs:1000}),{id:'fictional',verified_rows:1,created:0});
 await assert.rejects(reconcileRows(reader([]),binding,[desired],'.',{allowCreate:false,pauseMs:1000}),/COMPLETE_REPLAY_ROWS_MISSING/);
});
test('uncertain batch response is retained and never automatically resent',async()=>{
 const root=fs.mkdtempSync(path.join(os.tmpdir(),'myh-partition-test-'));let writes=0;
 try{
  const native=reader([]);native.c={siteUrl:'https://fictional.invalid'};
  native.req=async()=>{writes++;return 'HTTP/1.1 429 Too Many Requests\r\nRetry-After: 120\r\n';};
  const desired=row(1);delete desired.ID;delete desired.Notes;
  await assert.rejects(reconcileRows(native,binding,[desired],root,{pauseMs:1000}),e=>e.message==='BATCH_UNCERTAIN_RECONCILE_BEFORE_RESEND'&&e.details.retryAfter[0]==='120');
  assert.equal(writes,1);assert.equal(fs.readdirSync(root).length,1);
 }finally{fs.rmSync(root,{recursive:true});}
});
test('completed files cannot be recreated and unrelated paths are rejected',async()=>{
 let writes=0;const files=partitionFiles({get:async()=>{throw Object.assign(Error('missing'),{details:{status:404}});},req:async()=>{writes++;}},'/fictional');
 await assert.rejects(files.ensureFile('original-'+batch+'.json.source',Buffer.from('{}'),false),/COMPLETE_FILE_MISSING/);
 await assert.rejects(files.getFile('../other'),/OUTSIDE_PARTITION_FILE_SCOPE/);
 assert.equal(writes,0);
});
