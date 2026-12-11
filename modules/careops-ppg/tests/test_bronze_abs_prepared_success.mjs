import{stageAbsCapture}from '../tools/bronze/abs-capture-stage.mjs';
// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import path from 'node:path';
import{deliverPreparedAbs}from '../tools/bronze/abs-prepared-delivery.mjs';import{absScope,canonical}from '../tools/bronze/abs-native-scope.mjs';import{sha}from '../tools/bronze/sharepoint-client.mjs';
test('composed ABS delivery publishes all stores and Complete, then replays with zero writes',async t=>{
 const s=absScope('abs_lfs_monthly'),c=s.c,batch='a'.repeat(64),folder='/sites/fictional/files';
 const b={datasetId:c.dataset_id,dataRoot:s.dataRoot,artifactRoot:s.artifactRoot,titles:s.titles,objects:{files:{path:folder},rows:{id:'00000001-0000-0000-0000-000000000000'},batches:{id:'00000002-0000-0000-0000-000000000000'}}};
 const local=new Map(),capture={};
 for(const role of ['data','structure']){const body=Buffer.from('fictional '+role),checksum=sha(body),file=path.resolve(s.dataRoot,'originals',checksum,role);local.set(file,body);capture[role]={path:file,http:{url:c[role==='data'?'data_url':'structure_url'],status:200,transport_complete:true,received_at:'2026-11-07T00:00:00Z',bytes:body.length,sha256:checksum}};}
 const bytes=Buffer.from('fixture opaque part; decoder qualified separately'),checksum=sha(bytes),context=Buffer.from('{}');
 local.set(path.resolve(s.dataRoot,'batches',batch,'records-000000.parquet'),bytes);local.set(path.resolve(s.dataRoot,'batches',batch,'schema-context.json'),context);
 const m={dataset_id:c.dataset_id,contract_sha256:sha(Buffer.from(canonical(c))),status:'prepared_local',native_verified:false,source_key_uniqueness_verified:true,batch_id:batch,row_count:1,primary_capture:capture,record_parts:[{name:'records-000000.parquet',rows:1,bytes:bytes.length,sha256:checksum,content_sha256:checksum}],artifacts:{'records-000000.parquet':checksum,'schema-context.json':sha(context)}};
 const source=Object.fromEntries(c.csv_columns.map(k=>[k,'0'])),desired=[{...source,BronzeDatasetId:c.dataset_id,BatchId:batch,SourceKey:'b'.repeat(64),ObservationKey:'c'.repeat(64),SourceRecordJson:canonical(source)}];
 let control={ID:1,SourceKey:'original:'+batch,BatchId:batch,CaptureSHA256:capture.data.http.sha256,StructureSHA256:capture.structure.http.sha256,CaptureFileId:'file-id',CapturePath:folder+'/original-data-'+capture.data.http.sha256+'.source',CaptureByteCount:capture.data.http.bytes,RecordCount:1,SourceLink:c.data_url,SourceContractSHA256:m.contract_sha256,ProcessingState:'CapturedAwaitingBronzeWorker',__metadata:{etag:'"1"'}};
 const read=fs.readFileSync,real=fs.realpathSync,stat=fs.statSync;
 t.mock.method(fs,'readFileSync',(p,...args)=>local.has(String(p))?local.get(String(p)):read(p,...args));
 t.mock.method(fs,'realpathSync',(p,...args)=>local.has(String(p))?String(p):real(p,...args));
 t.mock.method(fs,'statSync',(p,...args)=>local.has(String(p))?{size:local.get(String(p)).length}:stat(p,...args));
 const remote=new Map(),folders=new Set(),rows=[];let writes=0;
 const missing=()=>{throw Object.assign(Error('404'),{details:{status:404}});};
 const native={c:{siteUrl:'https://fictional.invalid/sites/owned'},all:async route=>route.includes(b.objects.batches.id)?(control?[{...control}]:[]):rows.map(r=>({...r})),get:async route=>{
  if(route.includes('ID desc'))return {value:rows.length?[{ID:rows.length}]:[],'odata.nextLink':'must-not-follow'};
  if(route.startsWith('lists('))return {...control};
  const p=route.match(/decodedurl='([^']+)'/)?.[1];
  if(route.startsWith('GetFolder'))return folders.has(p)?{Exists:true,UniqueId:'folder-id',ServerRelativeUrl:p}:missing();
  if(!remote.has(p))return missing();const body=remote.get(p);
  return route.endsWith('/$value')?body:{UniqueId:'file-id',ETag:'"1"',Length:body.length,ServerRelativeUrl:p};
 },req:async(method,route,data,options)=>{
  writes++;assert.equal(method,'POST');
  if(route.endsWith('/_api/$batch')){for(const line of data.split('\r\n').filter(x=>x.startsWith('{')))rows.push({...JSON.parse(line),ID:rows.length+1,Notes:null});return 'HTTP/1.1 201 Created\r\n';}
  if(route.startsWith('lists(')&&!options){assert.equal(control,null);control={ID:1,...data,__metadata:{etag:'"1"'}};return {};}
  if(route.startsWith('lists(')){assert.equal(options.headers['IF-MATCH'],'"1"');control={...control,...data};return {};}
  const paths=[...route.matchAll(/decodedurl='([^']+)'/g)].map(x=>x[1]);
  if(route.startsWith('folders/')){folders.add(paths[0]);return {};}
  const p=paths.join('/');assert.ok(!remote.has(p));remote.set(p,Buffer.from(data));return {};
 }};
 control=null;
 const staged=await stageAbsCapture(native,b,c,m);assert.equal(staged.ProcessingState,'Acquired');assert.equal(staged.CaptureFileId,'file-id');
 // Simulate the separately tested flow's admission; no cloud run is claimed.
 control.ProcessingState='CapturedAwaitingBronzeWorker';
 const result=await deliverPreparedAbs(native,b,c,m,{...control},desired,{pause:async()=>{}});
 assert.equal(result.verified_rows,1);assert.equal(control.ProcessingState,'Complete');assert.equal(remote.size,6);
 rows[0].Notes='retain human annotation';const prior=writes;
 const replay=await deliverPreparedAbs(native,b,c,m,{...control},desired,{verifyOnly:true,pause:async()=>{}});
 await stageAbsCapture(native,b,c,m);
 assert.equal(replay.created_rows,0);assert.equal(writes,prior);assert.equal(rows[0].Notes,'retain human annotation');
 const original=control.CapturePath,body=remote.get(original);remote.delete(original);
 await assert.rejects(stageAbsCapture(native,b,c,m),/COMPLETE_FILE_MISSING/);assert.equal(writes,prior);remote.set(original,body);
 control.CaptureFileId='changed-file-id';await assert.rejects(stageAbsCapture(native,b,c,m),/CAPTURE_FIELD_DRIFT/);assert.equal(writes,prior);
});
