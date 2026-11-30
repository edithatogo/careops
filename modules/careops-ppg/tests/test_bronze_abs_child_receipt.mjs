// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';import assert from 'node:assert/strict';import{currentAbsChildReceipt}from '../tools/bronze/abs-child-receipt.mjs';
test('only the current dataset/batch attempt can supply a child failure receipt',()=>{
 const receipt={dataset_id:'abs_lfs_monthly',batch_id:'batch',details:{status:429}},old={writtenAt:99,receipt},current={writtenAt:101,receipt};
 assert.equal(currentAbsChildReceipt([old],'abs_lfs_monthly','batch',100),null);
 assert.equal(currentAbsChildReceipt([old,current],'abs_lfs_monthly','batch',100),receipt);
 assert.equal(currentAbsChildReceipt([current],'abs_erp_sa2','batch',100),null);
 assert.equal(currentAbsChildReceipt([current],'abs_lfs_monthly','other',100),null);
 assert.throws(()=>currentAbsChildReceipt([current,current],'abs_lfs_monthly','batch',100),/AMBIGUOUS/);
});
