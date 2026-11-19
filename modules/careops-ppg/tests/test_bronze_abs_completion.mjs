// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';import assert from 'node:assert/strict';
import{absCompletion}from '../tools/bronze/abs-completion.mjs';import{canonical}from '../tools/bronze/abs-native-scope.mjs';import{sha}from '../tools/bronze/sharepoint-client.mjs';
test('ABS Complete requires all stores and full List count',()=>{
 const c={dataset_id:'abs_lfs_monthly',licence:{title:'publisher terms'},attribution:'ABS'},checksum='a'.repeat(64),folder='/fictional',batch='b'.repeat(64),b={datasetId:c.dataset_id,objects:{files:{path:folder},rows:{id:'rows'}}};
 const m={dataset_id:c.dataset_id,contract_sha256:sha(Buffer.from(canonical(c))),batch_id:batch,row_count:2,primary_capture:{data:{http:{sha256:checksum,bytes:10}},structure:{http:{sha256:checksum,bytes:10}}},artifacts:{'schema-context.json':checksum}};
 const originals={originals:{data:{path:folder+'/data',sha256:checksum,bytes:10},structure:{path:folder+'/structure',sha256:checksum,bytes:10}},http:{path:folder+'/http',sha256:checksum,bytes:10}},artifacts={row_count:2,artifacts:{'schema-context.json':{path:folder+'/'+batch+'/schema-context.json',sha256:checksum,bytes:5}}},list={id:'rows',verified:2};
 assert.equal(absCompletion(c,m,b,originals,artifacts,list).native_verified,true);
 assert.throws(()=>absCompletion(c,m,b,originals,artifacts,{...list,verified:1}),/ALL_STORES/);
 assert.throws(()=>absCompletion(c,m,b,originals,{...artifacts,artifacts:{}},list),/INVENTORY/);
 originals.originals.data.sha256='bad';assert.throws(()=>absCompletion(c,m,b,originals,artifacts,list),/ORIGINAL/);
});
