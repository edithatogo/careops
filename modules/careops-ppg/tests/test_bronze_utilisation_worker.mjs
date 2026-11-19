// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';
import assert from 'node:assert/strict';
import {scope,validateCapture,selectedBatch} from '../tools/bronze/utilisation-worker.mjs';
const resource={id:'11111111-1111-1111-1111-111111111111',name:'September 2026 - MBS Item Data',format:'CSV',url:'https://data.gov.au/data/dataset/c8cee0b0-7b3a-4555-9bbb-f2acc0e4182b/resource/11111111-1111-1111-1111-111111111111/download/fictional.csv'};
const capture={BatchId:'a'.repeat(64),CaptureSHA256:'b'.repeat(64),MetadataSHA256:'c'.repeat(64),SourceKey:'original:'+'a'.repeat(64),CapturePath:'/fictional/original-'+'a'.repeat(64)+'.csv.source',CaptureByteCount:42,RecordCount:2,ResourceJson:JSON.stringify(resource),ResourceId:resource.id,SourceLink:resource.url};
test('literal product scopes and record descriptors remain separate',()=>{
 assert.notEqual(scope('mbs_item_monthly').dataRoot,scope('pbs_item_monthly').dataRoot);
 assert.deepEqual(validateCapture(capture,'mbs_item_monthly','/fictional'),resource);
 assert.throws(()=>validateCapture(capture,'pbs_item_monthly','/fictional'));
 assert.throws(()=>scope('all_utilisation'));
});
test('cross-folder, truncated identity, count and source drift hold delivery',()=>{
 for(const changed of [{CapturePath:'/other/file.csv.source'},{BatchId:'a'.repeat(63)},{SourceKey:'original:wrong'},{CaptureByteCount:67108865},{CaptureByteCount:0},{RecordCount:1.5},{MetadataSHA256:'Z'.repeat(64)},{ResourceId:'different'},{SourceLink:resource.url+'?other=true'}]){
  assert.throws(()=>validateCapture({...capture,...changed},'mbs_item_monthly','/fictional'));
 }
});
test('a failed refresh or new descriptor cannot relabel an old completed batch as current',()=>{
 const entry={resource,prepared:{batch_id:capture.BatchId}};
 assert.equal(selectedBatch(entry,resource,undefined),capture.BatchId);
 assert.equal(selectedBatch(entry,resource,{attempted_at:'fictional failure'}),undefined);
 assert.equal(selectedBatch(entry,{...resource,name:'Revised September 2026 - MBS Item Data'},undefined),undefined);
 assert.equal(selectedBatch(undefined,resource,undefined),undefined);
});
