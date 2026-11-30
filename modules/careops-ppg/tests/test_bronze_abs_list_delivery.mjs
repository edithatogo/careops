// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';import assert from 'node:assert/strict';
import{deliverAbsBatch}from '../tools/bronze/abs-list-delivery.mjs';
test('combined ABS adapter writes one missing row then replays without writes',async()=>{
 const b={datasetId:'abs_lfs_monthly',objects:{rows:{id:'00000001-0000-0000-0000-000000000000'}}},batch='a'.repeat(64);
 const desired=[1,2].map(n=>({BronzeDatasetId:b.datasetId,BatchId:batch,SourceKey:String(n).padStart(64,'0'),ObservationKey:String(n+10).padStart(64,'0'),SourceRecordJson:'{"OBS_VALUE":"0"}',OBS_VALUE:'0'}));
 const rows=[{...desired[0],ID:1,Notes:'preserve'}];let writes=0;
 const native={c:{siteUrl:'https://fictional.invalid/sites/owned'},get:async route=>{
  assert.ok(route.endsWith('ID desc&$top=1'));return {value:[{ID:rows.length}]};
 },all:async()=>rows.map(r=>({...r})),req:async(method,url,body)=>{
  writes++;assert.equal(method,'POST');assert.ok(url.endsWith('/_api/$batch'));
  const payloads=body.split('\r\n').filter(s=>s.startsWith('{')).map(s=>JSON.parse(s));
  assert.equal(payloads.length,1);rows.push({...payloads[0],ID:2,Notes:null});return 'HTTP/1.1 201 Created\r\n';
 }};
 const options={pause:async()=>{}};
 await assert.rejects(deliverAbsBatch(native,{...b,listWritePauseMs:1000},desired,['OBS_VALUE'],options),/ABS_LIST_WRITE_PAUSE_OUT_OF_RANGE/);
 assert.deepEqual(await deliverAbsBatch(native,b,desired,['OBS_VALUE'],options),{created:1,verified:2});
 assert.deepEqual(await deliverAbsBatch(native,b,desired,['OBS_VALUE'],{...options,allowCreate:false}),{created:0,verified:2});
 assert.equal(writes,1);assert.equal(rows[0].Notes,'preserve');
});
