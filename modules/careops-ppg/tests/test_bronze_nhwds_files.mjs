// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';import assert from 'node:assert/strict';import{nhwdsFiles}from '../tools/bronze/nhwds-files.mjs';
const batch='b'.repeat(64),folder='/fictional';
function fakeFiles({uncertain=false,unstable=false}={}){
 const files=new Map();let writes=0,reads=0;
 const native={async get(route){
  const matched=route.match(/decodedurl='([^']+)'/);assert.ok(matched);const name=matched[1];
  const bytes=files.get(name);if(!bytes){const e=Error('404');e.details={status:404};throw e;}
  if(route.endsWith('/$value'))return bytes;
  return {UniqueId:'frozen-id',Length:bytes.length,ETag:unstable?String(++reads):'fixed-etag',ServerRelativeUrl:name};
 },async req(method,route,bytes){
  assert.equal(method,'POST');assert.ok(route.endsWith('overwrite=false)'));
  const matches=[...route.matchAll(/decodedurl='([^']+)'/g)];const name=matches[0][1]+'/'+matches[1][1];
  assert.ok(!files.has(name));files.set(name,Buffer.from(bytes));writes++;
  if(uncertain){uncertain=false;throw Error('ACK_LOST');}
 }};
 return {files,native,writes:()=>writes};
}
test('uncertain upload recovers by readback without a repeated create',async()=>{
 const fake=fakeFiles({uncertain:true}),api=nhwdsFiles(fake.native,folder),name=batch+'/cells.parquet',body=Buffer.from('fictional exact binary');
 await assert.rejects(api.ensureFile(name,body,true),/ACK_LOST/);
 const replay=await api.ensureFile(name,body,true);assert.equal(replay.created,false);assert.equal(fake.writes(),1);
 await assert.rejects(api.ensureFile(name,Buffer.from('drift'),true),/HASH_DRIFT/);assert.equal(fake.writes(),1);
 await assert.rejects(api.ensureFile(batch+'/manifest.json',body,false),/COMPLETE_FILE_MISSING/);assert.equal(fake.writes(),1);
 await assert.rejects(api.ensureFile('../outside',body,true),/OUTSIDE_NHWDS_FILE_SCOPE/);
});
test('unstable file versions never establish complete output',async()=>{
 const fake=fakeFiles({unstable:true}),api=nhwdsFiles(fake.native,folder),name='original-'+batch+'.html.source';
 fake.files.set(folder+'/'+name,Buffer.from('source'));
 await assert.rejects(api.getFile(name),/UNSTABLE_FILE_READ/);assert.equal(fake.writes(),0);
});

test('publisher notices use exact inert file scope',async()=>{
 const fake=fakeFiles(),api=nhwdsFiles(fake.native,folder),name='notice-copyright-'+batch+'.html.source';
 const stored=await api.ensureFile(name,Buffer.from('<html>publisher notice</html>'),true);assert.equal(stored.created,true);
 const replay=await api.ensureFile(name,Buffer.from('<html>publisher notice</html>'),false);assert.equal(replay.created,false);assert.equal(fake.writes(),1);
});
