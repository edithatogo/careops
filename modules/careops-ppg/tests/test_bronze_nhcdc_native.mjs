// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';import assert from 'node:assert/strict';
import {nhcdcDatasets,nhcdcScope,captureSchema,hash} from '../tools/bronze/nhcdc-scope.mjs';
import {validatePrepared,validateCapture} from '../tools/bronze/nhcdc-worker.mjs';
import {nhcdcFiles} from '../tools/bronze/nhcdc-files.mjs';
const checksum='a'.repeat(64),folder='/sites/fictional/owned',batch='b'.repeat(64);
test('twenty-four distinct table scopes and pinned sheet/edition/macro captures',()=>{
 assert.equal(nhcdcDatasets.length,24);
 assert.equal(new Set(nhcdcDatasets.map(d=>nhcdcScope(d).dataRoot)).size,24);
 assert.equal(new Set(nhcdcDatasets.flatMap(d=>nhcdcScope(d).titles)).size,48);
 assert.throws(()=>nhcdcScope('nhcdc_all'));
 for(const dataset of nhcdcDatasets){
  const {c}=nhcdcScope(dataset),x={BatchId:batch,CaptureSHA256:checksum,SourceKey:'original:'+batch,CapturePath:folder+'/original-'+batch+'.xlsm.source',SourceLink:c.download_url,CaptureByteCount:100,RecordCount:2,...captureSchema(c)};
  validateCapture(x,c,folder);
  for(const changed of [{SourceSheetName:'Sibling'},{SheetCount:24},{PublicationEdition:'other'},{MacroPolicy:'execute'},{SourceContractSHA256:'d'.repeat(64)},{SourceLink:'https://fictional.invalid/source.zip'},{CapturePath:'/outside/original.zip'},{RecordCount:0}])assert.throws(()=>validateCapture({...x,...changed},c,folder));
 }
});
test('all cell/context partitions and inert macro inventory must reconcile',()=>{
 const c=nhcdcScope(nhcdcDatasets[0]).c,m={dataset_id:c.dataset_id,contract_sha256:hash(c),source_sha256:checksum,batch_id:hash([c,checksum]),source_url:c.download_url,native_verified:false,status:'prepared_local',licence:c.licence,attribution:c.attribution,selected_sheet:c.data_sheet,publication_edition:c.publication_edition,source_sheet_schema:'base',sheet_count:25,macros_executed:false,formulas_executed:false,external_links_followed:false,macro_present:true,macro_parts:[{name:'xl/vbaProject.bin',bytes:10,sha256:checksum}],row_count:7,context_records:3,record_parts:[{name:'records-000000.parquet',rows:7,bytes:42,sha256:checksum,content_sha256:checksum}],context_parts:[{name:'context-000000.parquet',rows:3,bytes:21,sha256:checksum,content_sha256:checksum}],artifacts:{'records-000000.parquet':checksum,'context-000000.parquet':checksum,'workbook-context.json':checksum}};
 assert.equal(validatePrepared(m,c),m);
 for(const mutate of [m=>m.row_count=8,m=>m.macros_executed=true,m=>m.formulas_executed=true,m=>m.external_links_followed=true,m=>m.selected_sheet='Sibling',m=>m.macro_parts=[],m=>m.context_parts[0].rows=4,m=>m.record_parts[0].name='../other.parquet',m=>m.record_parts[0].bytes=134217729,m=>delete m.artifacts['workbook-context.json'],m=>m.licence={title:'Apache-2.0'}]){const changed=structuredClone(m);mutate(changed);assert.throws(()=>validatePrepared(changed,c));}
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
 const fake=fakeFiles({uncertain:true}),api=nhcdcFiles(fake.native,folder),name=batch+'/records-000000.parquet',body=Buffer.from('fictional exact binary');
 await assert.rejects(api.ensureFile(name,body,true),/ACK_LOST/);
 const replay=await api.ensureFile(name,body,true);assert.equal(replay.created,false);assert.equal(fake.writes(),1);
 await assert.rejects(api.ensureFile(name,Buffer.from('drift'),true),/HASH_DRIFT/);assert.equal(fake.writes(),1);
 await assert.rejects(api.ensureFile(batch+'/manifest.json',body,false),/COMPLETE_FILE_MISSING/);assert.equal(fake.writes(),1);
 await assert.rejects(api.ensureFile('../outside',body,true),/OUTSIDE_NHCDC_FILE_SCOPE/);
});
test('unstable file versions never establish complete output',async()=>{
 const fake=fakeFiles({unstable:true}),api=nhcdcFiles(fake.native,folder),name='original-'+batch+'.xlsm.source';
 fake.files.set(folder+'/'+name,Buffer.from('source'));
 await assert.rejects(api.getFile(name),/UNSTABLE_FILE_READ/);assert.equal(fake.writes(),0);
});
