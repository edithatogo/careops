// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';import assert from 'node:assert/strict';
import {geographyDatasets,geographyScope,captureSchema,hash} from '../tools/bronze/geography-scope.mjs';
import {validatePrepared,validateCapture} from '../tools/bronze/geography-worker.mjs';
import {geographyFiles} from '../tools/bronze/geography-files.mjs';
const checksum='a'.repeat(64),folder='/sites/fictional/owned',batch='b'.repeat(64);
test('six disjoint stores and exact source/CRS/contract captures',()=>{
 assert.equal(geographyDatasets.length,6);
 assert.equal(new Set(geographyDatasets.map(d=>geographyScope(d).dataRoot)).size,6);
 assert.equal(new Set(geographyDatasets.flatMap(d=>geographyScope(d).titles)).size,12);
 assert.throws(()=>geographyScope('geography_all'));
 for(const dataset of geographyDatasets){
  const {c}=geographyScope(dataset),x={BatchId:batch,CaptureSHA256:checksum,SourceKey:'original:'+batch,CapturePath:folder+'/original-'+batch+'.zip.source',SourceLink:c.download_url,CaptureByteCount:100,RecordCount:2,...captureSchema(c)};
  validateCapture(x,c,folder);
  for(const changed of [{SourceCrsSHA256:'c'.repeat(64)},{LayerName:'Sibling.dbf'},{LayerCount:2},{GeoParquetVersion:'1.0.0'},{SourceContractSHA256:'d'.repeat(64)},{SourceLink:'https://fictional.invalid/source.zip'},{CapturePath:'/outside/original.zip'},{RecordCount:0}])assert.throws(()=>validateCapture({...x,...changed},c,folder));
 }
});
test('every GeoParquet part and original contract must reconcile',()=>{
 const c=geographyScope(geographyDatasets[0]).c,m={dataset_id:c.dataset_id,contract_sha256:hash(c),source_sha256:checksum,batch_id:hash([hash(c),checksum]),source_url:c.download_url,native_verified:false,status:'prepared_local',licence:c.licence,attribution:c.attribution,geometry_repaired:false,coordinates_transformed:false,row_count:7,geo:{version:'1.1.0',primary_column:'geometry',columns:{geometry:{encoding:'WKB',crs:{name:'source'}}}},record_parts:[{name:'records-0000.parquet',rows:7,bytes:42,sha256:checksum,content_sha256:checksum}],artifacts:{'records-0000.parquet':checksum,'archive-context.json':checksum}};
 assert.equal(validatePrepared(m,c),m);
 for(const mutate of [m=>m.row_count=8,m=>m.geometry_repaired=true,m=>m.coordinates_transformed=true,m=>m.geo.columns.geometry.encoding='WKT',m=>delete m.geo.columns.geometry.crs,m=>m.record_parts[0].name='../other.parquet',m=>m.record_parts[0].bytes=134217729,m=>delete m.artifacts['archive-context.json'],m=>m.licence={title:'Apache-2.0'}]){const changed=structuredClone(m);mutate(changed);assert.throws(()=>validatePrepared(changed,c));}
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
 const fake=fakeFiles({uncertain:true}),api=geographyFiles(fake.native,folder),name=batch+'/records-0000.parquet',body=Buffer.from('fictional exact binary');
 await assert.rejects(api.ensureFile(name,body,true),/ACK_LOST/);
 const replay=await api.ensureFile(name,body,true);assert.equal(replay.created,false);assert.equal(fake.writes(),1);
 await assert.rejects(api.ensureFile(name,Buffer.from('drift'),true),/HASH_DRIFT/);assert.equal(fake.writes(),1);
 await assert.rejects(api.ensureFile(batch+'/manifest.json',body,false),/COMPLETE_FILE_MISSING/);assert.equal(fake.writes(),1);
 await assert.rejects(api.ensureFile('../outside',body,true),/OUTSIDE_GEOGRAPHY_FILE_SCOPE/);
});
test('unstable file versions never establish complete output',async()=>{
 const fake=fakeFiles({unstable:true}),api=geographyFiles(fake.native,folder),name='original-'+batch+'.zip.source';
 fake.files.set(folder+'/'+name,Buffer.from('source'));
 await assert.rejects(api.getFile(name),/UNSTABLE_FILE_READ/);assert.equal(fake.writes(),0);
});
