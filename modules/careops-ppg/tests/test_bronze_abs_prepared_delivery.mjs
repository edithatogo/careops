// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';import assert from 'node:assert/strict';
import{deliverPreparedAbs}from '../tools/bronze/abs-prepared-delivery.mjs';import{absScope}from '../tools/bronze/abs-native-scope.mjs';
test('composed ABS delivery rejects mismatched scope and incomplete batches before transport',async()=>{
 const s=absScope('abs_lfs_monthly'),batch='a'.repeat(64),data='b'.repeat(64),structure='c'.repeat(64);
 const b={datasetId:s.c.dataset_id,dataRoot:s.dataRoot,artifactRoot:s.artifactRoot,titles:s.titles,objects:{files:{path:'/fictional'}}};
 const m={batch_id:batch,row_count:2,primary_capture:{data:{http:{sha256:data}},structure:{http:{sha256:structure}}}};
 const capture={BatchId:batch,CaptureSHA256:data,StructureSHA256:structure,SourceLink:s.c.data_url,SourceKey:'original:'+batch,ProcessingState:'CapturedAwaitingBronzeWorker'};
 let calls=0;const native={get:async()=>{calls++;throw Error('unexpected transport');},req:async()=>{calls++;throw Error('unexpected transport');}};
 const desired=[1,2].map(n=>({BronzeDatasetId:b.datasetId,BatchId:batch,SourceRecordJson:'{}'}));
 for(const change of [{BatchId:'d'.repeat(64)},{CaptureSHA256:structure},{StructureSHA256:data},{SourceLink:s.c.structure_url},{SourceKey:'other'}])await assert.rejects(deliverPreparedAbs(native,b,s.c,m,{...capture,...change},desired),/EXACT_ABS_PREPARED/);
 await assert.rejects(deliverPreparedAbs(native,b,s.c,m,capture,[{}]),/EXACT_ABS_PREPARED/);
 await assert.rejects(deliverPreparedAbs(native,{...b,dataRoot:'/other'},s.c,m,capture,desired),/EXACT_ABS_PREPARED/);
 await assert.rejects(deliverPreparedAbs(native,b,s.c,m,{...capture,ProcessingState:'Acquired'},desired),/DELIVERY_STATE/);
 await assert.rejects(deliverPreparedAbs(native,b,s.c,m,capture,desired,{verifyOnly:true}),/DELIVERY_STATE/);
 await assert.rejects(deliverPreparedAbs(native,b,s.c,m,capture,desired.map(r=>({...r,BronzeDatasetId:'sibling'}))),/EXACT_ABS_PREPARED/);
 assert.equal(calls,0);
});
