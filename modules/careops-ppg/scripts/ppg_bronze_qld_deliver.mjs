// SPDX-License-Identifier: Apache-2.0
// Dedicated facilities delivery; no flow activation or unrelated native writes.
import {randomUUID}from 'node:crypto';
import {writeGroups}from '../tools/bronze/reconcile.mjs';
import fs from 'node:fs';import path from 'node:path';import {pathToFileURL}from 'node:url';
import {connect,sha,quote}from '../tools/bronze/sharepoint-client.mjs';
export async function deliver(bindingFile,manifestFile,client=null){
if(!bindingFile||!manifestFile)throw Error('PRIVATE_BINDING_AND_PREPARED_MANIFEST_REQUIRED');
const b=JSON.parse(fs.readFileSync(bindingFile)),m=JSON.parse(fs.readFileSync(manifestFile));
if(!['qld_hospital_facilities','qld_hospital_metrics','qld_hospital_busyness'].includes(b.datasetId)||m.dataset_id!==b.datasetId||m.status!=='prepared_local'||m.delivery_schema_version!==2||!/^\w{64}$/.test(m.batch_id))throw Error('EXACT_FACILITIES_CONTRACT_REQUIRED');
const lock=path.join(path.dirname(path.resolve(bindingFile)),'worker.lock');let lockFd,ownsLock=false;
try{
if(fs.existsSync(lock)){if(!client||JSON.parse(fs.readFileSync(lock)).pid!==process.pid)throw Error('WORKER_LOCK_PRESENT_RECONCILE_OWNER');}
else{lockFd=fs.openSync(lock,'wx',0o600);fs.writeSync(lockFd,JSON.stringify({pid:process.pid,at:new Date().toISOString()}));fs.fsyncSync(lockFd);ownsLock=true;}
if(client&&(client.binding.datasetId!==b.datasetId||client.binding.sourceConfig!==b.sourceConfig||Object.entries(b.objects).some(([k,v])=>client.binding.objects[k]?.id!==v.id)))throw Error('QUALIFIED_CLIENT_BINDING_DRIFT');
const c=client??await connect(b),folder=b.objects.files.path,base="lists(guid'"+b.objects.rows.id+"')";
for(const obj of Object.values(b.objects))await c.effects(obj.id);
async function file(name,bytes){
 const route="GetFileByServerRelativePath(decodedurl='"+quote(folder+'/'+name)+"')";
 let existing;try{existing=await c.get(route+'/$value',{binary:true});}catch(e){if(e.details?.status!==404)throw e;}
 if(!existing){await c.req('POST',"GetFolderByServerRelativePath(decodedurl='"+quote(folder)+"')/Files/AddUsingPath(decodedurl='"+quote(name)+"',overwrite=false)",bytes);existing=await c.get(route+'/$value',{binary:true});}
 if(sha(existing)!==sha(bytes))throw Error('IMMUTABLE_FILE_DRIFT');
 return {path:folder+'/'+name,sha256:sha(bytes)};
}
const original=[];
for(const page of m.original_pages){const bytes=fs.readFileSync(page.path);if(sha(bytes)!==page.sha256)throw Error('LOCAL_ORIGINAL_DRIFT');original.push(await file(page.sha256+'.original.json',bytes));}
const dir=path.resolve(path.dirname(manifestFile),'../../batches',m.batch_id);
const parquetBytes=fs.readFileSync(dir+'/records.parquet'),payload=fs.readFileSync(dir+'/sharepoint-rows.jsonl');
if(sha(parquetBytes)!==m.parquet_sha256||sha(payload)!==m.list_payload_sha256)throw Error('LOCAL_ARTIFACT_DRIFT');
const parquet=await file(m.batch_id+'.parquet',parquetBytes),desired=payload.toString('utf8').trim().split('\n').map(JSON.parse);
if(desired.length!==m.row_count||new Set(desired.map(r=>r.ObservationKey)).size!==desired.length||desired.some(r=>r.BatchId!==m.batch_id||r.DatasetId!==b.datasetId))throw Error('PAYLOAD_IDENTITY_DRIFT');
const read=()=>c.all(base+'/items?$top=2000&$select=ID,Notes,DatasetId,SourceKey,SourceId,FacilityCodeJson,SourceRecordJson,BatchId,ObservationKey');
function validate(rows){const index=new Map();for(const r of rows){if(index.has(r.ObservationKey))throw Error('DUPLICATE_NATIVE_KEY');index.set(r.ObservationKey,r);}for(const d of desired){const r=index.get(d.ObservationKey);if(r&&Object.keys(d).some(k=>r[k]!==d[k]))throw Error('NATIVE_SOURCE_DRIFT');}return index;}
const before=await read(),index=validate(before);let created=0;
// Disjoint non-retried batches; every resumption first reconciles native keys.
const missing=desired.filter(row=>!index.has(row.ObservationKey));
created=await writeGroups(missing,async records=>{
 const boundary='batch_'+randomUUID(),change='changeset_'+randomUUID(),body=['--'+boundary,'Content-Type: multipart/mixed; boundary='+change,''];
 records.forEach((row,i)=>body.push('--'+change,'Content-Type: application/http','Content-Transfer-Encoding: binary','Content-ID: '+(i+1),'','POST '+c.c.siteUrl+'/_api/web/'+base+'/items HTTP/1.1','Accept: application/json;odata=nometadata','Content-Type: application/json;odata=nometadata','',JSON.stringify({Title:row.SourceKey,...row}),''));
 body.push('--'+change+'--','--'+boundary+'--','');
 const response=await c.req('POST',c.c.siteUrl+'/_api/$batch',body.join('\r\n'),{headers:{'Content-Type':'multipart/mixed; boundary='+boundary}});
 const text=typeof response==='string'?response:JSON.stringify(response),statuses=[...text.matchAll(/HTTP\/1\.1 (\d{3})/g)].map(m=>Number(m[1]));
 if(statuses.length!==records.length||statuses.some(code=>code<200||code>=300)){
  fs.writeFileSync(bindingFile+'.batch-failure-'+Date.now()+'-'+randomUUID()+'.txt',text,{flag:'wx',mode:0o600});const error=Error('BATCH_INCOMPLETE_RECONCILE_BEFORE_RESEND');
  if(statuses.includes(429)||statuses.includes(503))error.details={status:429,retryAfter:[...text.matchAll(/retry-after:\s*([^\r\n]+)/gi)].map(m=>m[1].trim())};throw error;
 }
},count=>console.log(JSON.stringify({phase:'list-write',created:count,required:missing.length})));
const after=await read(),verified=validate(after);
if(desired.some(r=>!verified.has(r.ObservationKey))||after.filter(r=>r.BatchId===m.batch_id).length!==m.row_count||before.some(r=>{const now=verified.get(r.ObservationKey);return !now||now.ID!==r.ID||now.Notes!==r.Notes;}))throw Error('INCOMPLETE_OR_ANNOTATION_DRIFT');
const complete={dataset_id:b.datasetId,batch_id:m.batch_id,status:'complete',native_verified:true,row_count:m.row_count,source_fields:m.source_fields,original_pages:original,parquet,sharepoint_list:{id:b.objects.rows.id,verified_rows:desired.length},source_licence:'CC BY 4.0; Queensland publisher terms retained',source_metadata_url:'https://www.data.qld.gov.au/api/3/action/package_show?id=hospital-performance'};
const manifestRoute="GetFileByServerRelativePath(decodedurl='"+quote(folder+'/'+m.batch_id+'.manifest.json')+"')/$value";
let priorManifest;try{priorManifest=JSON.parse(await c.get(manifestRoute,{binary:true}));}catch(e){if(e.details?.status!==404)throw e;}
if(priorManifest){
 const order=v=>Array.isArray(v)?v.map(order):v&&typeof v==='object'?Object.fromEntries(Object.keys(v).sort().map(k=>[k,order(v[k])])):v;
 for(const key of ['dataset_id','batch_id','status','native_verified','row_count','source_fields','parquet','sharepoint_list'])if(JSON.stringify(order(priorManifest[key]))!==JSON.stringify(order(complete[key])))throw Error('COMPLETED_MANIFEST_DRIFT');
 if(!Array.isArray(priorManifest.original_pages)||!priorManifest.original_pages.length)throw Error('ORIGINAL_PROVENANCE_REQUIRED');
 for(const page of priorManifest.original_pages){
  if(!page.path?.startsWith(folder+'/')||!/^[a-f0-9]{64}$/.test(page.sha256))throw Error('ORIGINAL_REFERENCE_DRIFT');
  const bytes=await c.get("GetFileByServerRelativePath(decodedurl='"+quote(page.path)+"')/$value",{binary:true});if(sha(bytes)!==page.sha256)throw Error('ORIGINAL_REFERENCE_CHECKSUM');
 }
}else await file(m.batch_id+'.manifest.json',Buffer.from(JSON.stringify(complete,null,2)+'\n'));
const receipt={at:new Date().toISOString(),dataset_id:b.datasetId,batch_id:m.batch_id,created,verified:desired.length,complete:true};
fs.writeFileSync(bindingFile+'.delivery-'+Date.now()+'.json',JSON.stringify(receipt,null,2),{flag:'wx',mode:0o600});return receipt;
}finally{if(ownsLock){fs.closeSync(lockFd);fs.unlinkSync(lock);}}
}
if(process.argv[1]&&import.meta.url===pathToFileURL(path.resolve(process.argv[1])).href)console.log(JSON.stringify(await deliver(...process.argv.slice(2))));
