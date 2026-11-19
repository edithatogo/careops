// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';import assert from 'node:assert/strict';
import{reconcileAbsRows,deliverAbsRows}from '../tools/bronze/abs-list-reconcile.mjs';
test('full ABS reconciliation rejects loss, extra rows and source or Notes drift',()=>{
 const desired=[{ObservationKey:'one',OBS_VALUE:'0',OBS_STATUS:null,SourceRecordJson:'{"OBS_STATUS":""}'}],native=[{...desired[0],ID:1,Notes:'retain operator annotation'}];
 assert.equal(reconcileAbsRows(native,desired,{requireComplete:true,before:native}).verified,1);
 assert.equal(reconcileAbsRows([],desired).missing.length,1);
 assert.throws(()=>reconcileAbsRows([],desired,{requireComplete:true}),/INCOMPLETE/);
 for(const change of [{OBS_VALUE:0},{OBS_STATUS:''},{SourceRecordJson:'{}'}])assert.throws(()=>reconcileAbsRows([{...native[0],...change}],desired),/SOURCE_FIELD_DRIFT/);
 for(const change of [{ID:2},{Notes:'overwritten'}])assert.throws(()=>reconcileAbsRows([{...native[0],...change}],desired,{before:native}),/NOTES_OR_ID_DRIFT/);
 assert.throws(()=>reconcileAbsRows([...native,...native],desired),/IDENTITY_DRIFT/);
 assert.throws(()=>reconcileAbsRows(native,[{...desired[0],Notes:'source cannot own notes'}]),/OWNERSHIP/);
});
test('serial delivery creates only missing rows and stops an uncertain write',async()=>{
 const desired=[1,2].map(n=>({ObservationKey:String(n),BronzeDatasetId:'abs_lfs_monthly',BatchId:'batch',OBS_VALUE:String(n)}));
 let native=[{...desired[0],ID:1,Notes:'keep'}],writes=0;
 const readRows=async()=>native.map(r=>({...r})),pause=async()=>{};
 const result=await deliverAbsRows({desired,readRows,pause,writeChunk:async rows=>{writes++;assert.equal(rows.length,1);native.push({...rows[0],ID:2,Notes:null});}});
 assert.deepEqual(result,{created:1,verified:2});assert.equal(writes,1);
 assert.deepEqual(await deliverAbsRows({desired,readRows,pause,allowCreate:false,writeChunk:async()=>{throw Error('no write');}}),{created:0,verified:2});
 native=[];writes=0;
 await assert.rejects(deliverAbsRows({desired,readRows,pause,writeChunk:async()=>{writes++;throw Error('ACK_UNCERTAIN');}}),/ACK_UNCERTAIN/);
 assert.equal(writes,1);
 await assert.rejects(deliverAbsRows({desired,readRows,pause,allowCreate:false,writeChunk:async()=>{writes++;}}),/COMPLETE_ROWS_MISSING/);
 assert.equal(writes,1);
});
