// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';import assert from 'node:assert/strict';
import {eq08Scope,captureSchema,hash,validateSourceUrl} from '../tools/bronze/eq08-scope.mjs';
import {validatePrepared,validateCapture,validateSourceHttp} from '../tools/bronze/eq08-worker.mjs';
import {eq08Files} from '../tools/bronze/eq08-files.mjs';
const checksum='a'.repeat(64),folder='/sites/fictional/owned',batch='b'.repeat(64);
const c=eq08Scope('abs_lfs_occupation_quarterly').c,url=c.download_base+'mar-2026/EQ08.xlsx';
test('actual HTTP proof binds the full workbook and qualified source release',()=>{
 const m={source_url:url,source_sha256:checksum},h={url,status:200,sha256:checksum,bytes:56035700,retrieved_at:'2026-11-06T23:00:00+00:00'};
 assert.equal(validateSourceHttp(m,c,h),h);
 for(const change of [{status:304},{bytes:0},{sha256:'f'.repeat(64)},{url:c.download_base+'feb-2026/EQ08.xlsx'},{retrieved_at:'2026-11-06T23:00:00'}])assert.throws(()=>validateSourceHttp(m,c,{...h,...change}));
});
test('quarterly capture pins source release, sheet and workbook policy',()=>{
 assert.throws(()=>eq08Scope('abs_lfs_monthly'));
 const id=hash([c,url,checksum]),x={BatchId:id,CaptureSHA256:checksum,SourceKey:'original:'+id,CapturePath:folder+'/original-'+id+'.xlsx.source',SourceLink:url,CaptureByteCount:100,RecordCount:2,...captureSchema(c)};
 validateCapture(x,c,folder);
 for(const changed of [{SourceSheetName:'Sibling'},{SheetCount:2},{WorkbookExecutionPolicy:'execute'},{SourceContractSHA256:'d'.repeat(64)},{SourceLink:url+'?x=1'},{CapturePath:'/outside/original.xlsx'},{RecordCount:0},{BatchId:batch}])assert.throws(()=>validateCapture({...x,...changed},c,folder));
 for(const bad of [url.replace('www.abs.gov.au','fictional.invalid'),url.replace('mar-','unknown-'),url.replace('2026','202a'),url+'#fragment',url+'\n',url.replace('EQ08.xlsx','EQ09.xlsx')])assert.throws(()=>validateSourceUrl(c,bad));
});
test('every full record/context part and source contract must reconcile',()=>{
 const m={dataset_id:c.dataset_id,schema_version:c.schema_version,contract_sha256:hash(c),source_sha256:checksum,batch_id:hash([c,url,checksum]),source_url:url,source_filename:'EQ08.xlsx',native_verified:false,status:'prepared_local',licence:c.licence,attribution:c.attribution,selected_sheet:c.data_sheet,sheet_count:3,date1904:false,source_key_uniqueness_verified:true,macros_executed:false,formulas_executed:false,external_links_followed:false,row_count:7,context_records:3,record_parts:[{name:'records-000000.parquet',rows:7,bytes:42,sha256:checksum,content_sha256:checksum}],context_parts:[{name:'context-000000.parquet',rows:3,bytes:21,sha256:checksum,content_sha256:checksum}],artifacts:{'records-000000.parquet':checksum,'context-000000.parquet':checksum,'workbook-context.json':checksum}};
 assert.equal(validatePrepared(m,c),m);
 for(const mutate of [m=>m.row_count=8,m=>m.macros_executed=true,m=>m.formulas_executed=true,m=>m.external_links_followed=true,m=>m.selected_sheet='Sibling',m=>m.source_key_uniqueness_verified=false,m=>m.context_parts[0].rows=4,m=>m.record_parts[0].name='../other.parquet',m=>m.record_parts[0].bytes=134217729,m=>delete m.artifacts['workbook-context.json'],m=>m.licence={title:'Apache-2.0'}]){const changed=structuredClone(m);mutate(changed);assert.throws(()=>validatePrepared(changed,c));}
});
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
 const fake=fakeFiles({uncertain:true}),api=eq08Files(fake.native,folder),name=batch+'/records-000000.parquet',body=Buffer.from('fictional exact binary');
 await assert.rejects(api.ensureFile(name,body,true),/ACK_LOST/);
 const replay=await api.ensureFile(name,body,true);assert.equal(replay.created,false);assert.equal(fake.writes(),1);
 await assert.rejects(api.ensureFile(name,Buffer.from('drift'),true),/HASH_DRIFT/);assert.equal(fake.writes(),1);
 await assert.rejects(api.ensureFile(batch+'/manifest.json',body,false),/COMPLETE_FILE_MISSING/);assert.equal(fake.writes(),1);
 await assert.rejects(api.ensureFile('../outside',body,true),/OUTSIDE_EQ08_FILE_SCOPE/);
});
test('unstable file versions never establish complete output',async()=>{
 const fake=fakeFiles({unstable:true}),api=eq08Files(fake.native,folder),name='original-'+batch+'.xlsx.source';
 fake.files.set(folder+'/'+name,Buffer.from('source'));
 await assert.rejects(api.getFile(name),/UNSTABLE_FILE_READ/);assert.equal(fake.writes(),0);
});
