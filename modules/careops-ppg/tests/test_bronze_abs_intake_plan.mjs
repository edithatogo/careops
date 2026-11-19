// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';import assert from 'node:assert/strict';import{planAbsIntake}from '../tools/bronze/abs-intake-plan.mjs';
test('ABS intake routes every batch by admission state without losing Complete history',()=>{
 const dataset='abs_lfs_monthly',ms=[1,2,3,4].map(n=>({dataset_id:dataset,status:'prepared_local',batch_id:String(n).padStart(64,'0'),row_count:2}));
 const cs=ms.slice(1).map((m,i)=>({ID:i+1,BatchId:m.batch_id,SourceKey:'original:'+m.batch_id,RecordCount:2,ProcessingState:['Acquired','CapturedAwaitingBronzeWorker','Complete'][i]}));
 assert.deepEqual(planAbsIntake(dataset,ms,cs).map(x=>x.action),['stage','wait-admission','deliver','retain-complete']);
 assert.equal(planAbsIntake(dataset,ms,cs,{verifyAll:true})[3].action,'verify');
 assert.throws(()=>planAbsIntake(dataset,ms,[...cs,cs[0]]),/HISTORY_DRIFT/);
 assert.throws(()=>planAbsIntake(dataset,ms,[{...cs[0],ProcessingState:'Failed'}]),/STATE_HOLD/);
 assert.throws(()=>planAbsIntake(dataset,ms,[{...cs[0],RecordCount:1}]),/HISTORY_DRIFT/);
});
