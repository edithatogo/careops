// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';import assert from 'node:assert/strict';import{completeAbsCapture}from '../tools/bronze/abs-checkpoint.mjs';
test('ABS Complete requires unchanged admitted preimage and uses its exact ETag',async()=>{
 const batch='a'.repeat(64),b={datasetId:'abs_lfs_monthly',objects:{files:{path:'/fictional'},rows:{id:'rows'},batches:{id:'controls'}}},capture={ID:1,BatchId:batch,RecordCount:2,SourceKey:'original:'+batch,CaptureSHA256:'b'.repeat(64),StructureSHA256:'c'.repeat(64),SourceContractSHA256:'d'.repeat(64),CaptureFileId:'fictional',CapturePath:'/fictional/original',CaptureByteCount:10,SourceLink:'https://fictional.invalid'};
 const manifest={dataset_id:b.datasetId,batch_id:batch,status:'complete',native_verified:true,row_count:2,sharepoint_list:{id:'rows',verified_rows:2}};
 let row={...capture,ProcessingState:'CapturedAwaitingBronzeWorker',__metadata:{etag:'"7"'}},writes=0;
 const native={get:async()=>({...row}),req:async(method,uri,data,options)=>{writes++;assert.equal(options.headers['IF-MATCH'],'"7"');row={...row,...data};}};
 assert.equal((await completeAbsCapture(native,b,capture,manifest)).ProcessingState,'Complete');assert.equal(writes,1);
 row={...capture,SourceKey:'changed',ProcessingState:'CapturedAwaitingBronzeWorker',__metadata:{etag:'"8"'}};
 await assert.rejects(completeAbsCapture(native,b,capture,manifest),/PREIMAGE_DRIFT/);assert.equal(writes,1);
});
