// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';import assert from 'node:assert/strict';import{absBatchWriter}from '../tools/bronze/abs-list-write.mjs';
test('ABS writer sends once, requires individual acknowledgements and excludes Notes',async()=>{
 const b={datasetId:'abs_lfs_monthly',objects:{rows:{id:'00000001-0000-0000-0000-000000000000'}}},row={BronzeDatasetId:b.datasetId,BatchId:'batch',ObservationKey:'key',OBS_VALUE:'0'};
 let calls=0,response='HTTP/1.1 201 Created\r\n';
 const writer=absBatchWriter({c:{siteUrl:'https://fictional.invalid/sites/owned'},req:async(method,url,body)=>{calls++;assert.equal(method,'POST');assert.ok(body.includes('"OBS_VALUE":"0"'));return response;}},b);
 await writer([row]);assert.equal(calls,1);
 response='HTTP/1.1 429 Throttled\r\nRetry-After: 120\r\n';
 await assert.rejects(writer([row]),e=>e.details.retryAfter[0]==='120');assert.equal(calls,2);
 response='';await assert.rejects(writer([row]),/UNCERTAIN/);assert.equal(calls,3);
 await assert.rejects(writer([{...row,Notes:'do not overwrite'}]),/WRITE_GROUP/);assert.equal(calls,3);
});
