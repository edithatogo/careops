import test from 'node:test';import assert from 'node:assert/strict';
import {nativeRow,validateExisting,writeGroups} from '../tools/bronze/reconcile.mjs';
const row={ObservationKey:'a',SourceKey:'source',DatasetId:'dataset',DataSetId:7,ValueJson:'null',BatchId:'batch'};
test('bounded concurrency can serialize a large seed without changing records',async()=>{
 let active=0,max=0;const chunks=[],desired=Array.from({length:250},(_,n)=>n);
 const created=await writeGroups(desired,async chunk=>{active++;max=Math.max(max,active);await Promise.resolve();chunks.push(...chunk);active--;},()=>{},async()=>{},1);
 assert.equal(max,1);assert.equal(created,250);assert.deepEqual(chunks,desired);
 await assert.rejects(writeGroups(desired,async()=>{},()=>{},async()=>{},0),/INVALID_BATCH_CONCURRENCY/);
});
test('native case-insensitive field collision is avoided without changing values',()=>{
 const native=nativeRow(row);assert.equal(native.PublisherDataSetId,7);assert.equal(native.DatasetId,'dataset');assert.ok(!('DataSetId' in native));
});
test('existing human notes survive while source drift refuses writes',()=>{
 const native=nativeRow(row),old={...native,ID:3,Notes:'human edit'};
 assert.equal(validateExisting([old],[native]).get('a').Notes,'human edit');
 assert.throws(()=>validateExisting([{...old,ValueJson:'0'}],[native]),/FIELD_DRIFT/);
 assert.throws(()=>validateExisting([old,old],[native]),/IDENTITY_DRIFT/);
});
test('failed disjoint batch group settles all in-flight work then stops before another group',async()=>{
 let active=0,max=0,calls=0,finished=0;
 await assert.rejects(writeGroups(Array.from({length:900},(_,i)=>i),async chunk=>{
  active++;max=Math.max(max,active);calls++;
  await new Promise(r=>setTimeout(r,10));active--;finished++;
  if(chunk[0]===100)throw Error('uncertain');
 },()=>{},async()=>{}),/uncertain/);
 assert.equal(calls,4);assert.equal(finished,4);assert.equal(active,0);assert.equal(max,4);
});
test('reconciliation identifies only missing observations after a partial write',()=>{
 const records=Array.from({length:3},(_,i)=>({...nativeRow(row),ObservationKey:String(i)}));
 const current=validateExisting([{...records[0],ID:1,Notes:'keep'}],records);
 assert.deepEqual(records.filter(r=>!current.has(r.ObservationKey)).map(r=>r.ObservationKey),['1','2']);
});

import {subscriptionFingerprint,activeSubscriptions} from '../tools/bronze/sharepoint-client.mjs';
test('owned flow effect pin distinguishes clients sharing the same Microsoft callback host',()=>{
 const original={notificationUrl:'https://fictional.invalid/connector',clientState:'owned',resource:'list',resourceData:{a:1,b:2},scenarios:[]};
 const renewed={...original,id:'new',expirationDateTime:'later',resourceData:{b:2,a:1}};
 assert.equal(subscriptionFingerprint(original),subscriptionFingerprint(renewed));
 assert.notEqual(subscriptionFingerprint(original),subscriptionFingerprint({...original,clientState:'another-flow'}));
});


test('expired subscriptions are retained but active, malformed and near-expiry effects remain guarded',()=>{
 const now=Date.parse('2026-11-06T10:00:00Z');
 const expired={expirationDateTime:'2026-11-06T02:10:10.9904607Z'};
 const active={expirationDateTime:'2026-11-07T10:00:00Z'};
 const near={expirationDateTime:'2026-11-06T09:59:00Z'};
 const missing={},invalid={expirationDateTime:'123'};
 assert.deepEqual(activeSubscriptions([expired,active,near,missing,invalid],now),[active,near,missing,invalid]);
 assert.equal(expired.expirationDateTime,'2026-11-06T02:10:10.9904607Z');
});


import {completeBatchQuery,normalizedQuery} from '../tools/bronze/complete-view.mjs';
test('complete view accepts native CAML spacing but requires an exact batch filter',()=>{
 const query=completeBatchQuery('a'.repeat(64));
 assert.equal(normalizedQuery(query.replaceAll('/>',' />')),normalizedQuery(query));
 assert.notEqual(normalizedQuery(completeBatchQuery('b'.repeat(64))),normalizedQuery(query));
 assert.throws(()=>completeBatchQuery('unverified'),/INVALID_COMPLETE/);
});

import {deliverPrepared,validateCompletedManifest,nativeThrottleHold,throttlePending} from '../tools/bronze/reconcile.mjs';
test('Parquet-success and uncertain partial List write resume only missing rows before Complete',async()=>{
 const desired=Array.from({length:3},(_,i)=>({...nativeRow(row),BatchId:'new',ObservationKey:'new'+i}));
 const prior={...nativeRow(row),BatchId:'old',ObservationKey:'old',ID:1,Notes:'keep owner note'};
 const stored=[prior];let artifacts=0,manifests=0,checkpoints=0,fail=true,submitted=[];const stages={};
 const options={batch:'new',desired,onStage:async state=>Object.assign(stages,state),uploadArtifacts:async()=>{artifacts++;return {};},readRows:async()=>structuredClone(stored),pause:async()=>{},
  writeChunk:async chunk=>{submitted.push(chunk.length);if(fail){stored.push({...chunk[0],ID:2,Notes:null});fail=false;throw Error('uncertain reply');}for(const item of chunk)stored.push({...item,ID:stored.length+1,Notes:null});},
  publishManifest:async()=>{manifests++;},commitCapture:async()=>{checkpoints++;}};
 await assert.rejects(deliverPrepared(options),/uncertain/);
 assert.equal(artifacts,1);assert.equal(manifests,0);assert.equal(checkpoints,0);assert.equal(stored.length,2);assert.equal(stages.parquet,'verified');assert.equal(stages.sharepoint_list,'reconciling');assert.equal(stages.checkpoint,'pending');
 const resumed=await deliverPrepared(options);assert.equal(resumed.created,2);assert.equal(stages.checkpoint,'verified');assert.equal(checkpoints,1);assert.deepEqual(submitted,[3,2]);
 const replay=await deliverPrepared(options);assert.equal(replay.created,0);assert.deepEqual(submitted,[3,2]);
 assert.equal(stored.length,4);assert.equal(stored[0].Notes,'keep owner note');assert.equal(stored[0].ID,1);
});
test('incomplete readback and invalid completed manifest cannot advance checkpoint',async()=>{
 const desired=[nativeRow(row)];let calls=0,checkpoint=false;
 await assert.rejects(deliverPrepared({batch:'batch',desired,uploadArtifacts:async()=>({}),readRows:async()=>{calls++;return [];},writeChunk:async()=>{},pause:async()=>{},publishManifest:async()=>assert.fail('manifest before reconciliation'),commitCapture:async()=>{checkpoint=true;}}),/INCOMPLETE_ROW_READBACK/);
 assert.equal(calls,2);assert.equal(checkpoint,false);
 const manifest={dataset_id:'d',batch_id:'b',source_url:'u',source_version:{v:1},schema_version:1,row_count:1,status:'complete',native_verified:true,destinations:{parquet:{path:'p',sha256:'p'},original:{path:'o',sha256:'o'},sharepoint_list:{id:'owned',verified_rows:1}}};
 validateCompletedManifest(structuredClone(manifest),manifest);
 const drift=structuredClone(manifest);drift.destinations.sharepoint_list.id='elsewhere';
 await assert.rejects(deliverPrepared({batch:'batch',desired,uploadArtifacts:async()=>({}),readRows:async()=>[{...desired[0],ID:1,Notes:'keep'}],writeChunk:async()=>assert.fail('replay must not write'),publishManifest:async()=>validateCompletedManifest(drift,manifest),commitCapture:async()=>{checkpoint=true;}}),/MANIFEST_LIST_DRIFT/);
 assert.equal(checkpoint,false);
});
test('native Retry-After is retained across polling; unknown windows require operator reconciliation',()=>{
 const now=Date.parse('2026-11-06T10:00:00Z');
 assert.equal(nativeThrottleHold({status:429,retryAfter:'1800'},now).until,'2026-11-06T10:30:00.000Z');
 assert.equal(nativeThrottleHold({status:503,retryAfter:['60','Fri, 06 Nov 2026 11:00:00 GMT']},now).until,'2026-11-06T11:00:00.000Z');
 assert.equal(nativeThrottleHold({status:429,retryAfter:null},now).manualHold,true);
 assert.equal(nativeThrottleHold({status:403},now),null);
});


test('all settled batch failures contribute their cooldown; malformed saved state fails closed',async()=>{
 let error;
 try{await writeGroups(Array.from({length:200},(_,i)=>i),async chunk=>{const e=Error('throttle');e.details={status:429,retryAfter:chunk[0]===0?'60':'1800'};throw e;},()=>{},async()=>{});}catch(e){error=e;}
 const now=Date.parse('2026-11-06T10:00:00Z');
 assert.equal(nativeThrottleHold(error.details,now).until,'2026-11-06T10:30:00.000Z');
 assert.equal(throttlePending({until:'2026-11-06T10:30:00Z'},now),true);
 assert.equal(throttlePending({until:'2026-11-06T09:00:00Z'},now),false);
 assert.equal(throttlePending({manualHold:true},now),true);
 assert.throws(()=>throttlePending({until:'broken'},now),/THROTTLE_STATE_INVALID/);
});
