// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';import assert from 'node:assert/strict';
import {readAbsBatch}from '../tools/bronze/abs-list-read.mjs';
test('ABS reads bound ID windows and retain separate batch and dataset identities',async()=>{
 const b={datasetId:'abs_lfs_monthly',objects:{rows:{id:'fictional'}}},batch='a'.repeat(64),calls=[];
 const rows=[1,4000,4001].map(ID=>({ID,BronzeDatasetId:b.datasetId,BatchId:batch,SourceKey:ID.toString(16).padStart(64,'0'),ObservationKey:(ID+10).toString(16).padStart(64,'0'),Notes:'retain'}));
 const native={get:async route=>{assert.match(route,/ID desc&\$top=1$/);return {value:[{ID:4001}],'odata.nextLink':'must-not-follow'};},all:async route=>{calls.push(route);assert.doesNotMatch(route,/ID desc/);const [,start,end]=decodeURIComponent(route).match(/ID ge (\d+) and ID lt (\d+)/);return rows.filter(r=>r.ID>=+start&&r.ID<+end);}};
 assert.equal((await readAbsBatch(native,b,batch,['OBS_VALUE'])).length,3);
 assert.equal(calls.filter(s=>s.includes('$top=500')).length,2);
 const saved=rows[2].ObservationKey;rows[2].ObservationKey=rows[0].ObservationKey;await assert.rejects(readAbsBatch(native,b,batch,['OBS_VALUE']),/DUPLICATE_OBSERVATION/);rows[2].ObservationKey=saved;
 const source=rows[2].SourceKey;rows[2].SourceKey=rows[0].SourceKey;await assert.rejects(readAbsBatch(native,b,batch,['OBS_VALUE']),/DUPLICATE_OBSERVATION/);rows[2].SourceKey=source;
 rows[0].BronzeDatasetId='abs_erp_sa2';await assert.rejects(readAbsBatch(native,b,batch,['OBS_VALUE']),/SCOPE_DRIFT/);
});
