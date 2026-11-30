// SPDX-License-Identifier: Apache-2.0
// Dataset-specific CLI worker: raw capture -> Parquet + source-grain List.
import fs from 'node:fs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
import {randomUUID} from 'node:crypto';
import {connect,sha,quote} from '../tools/bronze/sharepoint-client.mjs';
import {rowFields,nativeRow,deliverPrepared,validateCompletedManifest,nativeThrottleHold,throttlePending} from '../tools/bronze/reconcile.mjs';
import {publishCompleteView} from '../tools/bronze/complete-view.mjs';
const args=process.argv.slice(2),arg=k=>args[args.indexOf(k)+1];
if(!args.includes('--binding'))throw Error('PRIVATE_BINDING_REQUIRED');
const bindingPath=path.resolve(arg('--binding')),b=JSON.parse(fs.readFileSync(bindingPath));
if(b.datasetId!=='aihw_myh0001'||!b.objects?.rows||!b.objects?.batches||!b.objects?.files)throw Error('EXACT_MYH0001_BINDING_REQUIRED');
const contractPath='config/bronze/aihw_myh0001.json';
if(sha(fs.readFileSync(contractPath))!==b.contractSHA256)throw Error('SOURCE_CONTRACT_PIN_DRIFT');
const root=path.dirname(bindingPath),lock=root+'/worker.lock';
const pythonVersion=execFileSync(path.resolve('.venv/bin/python'),['--version'],{encoding:'utf8'}).trim();
if(pythonVersion!=='Python '+fs.readFileSync('.python-version','utf8').trim())throw Error('REPO_LOCAL_PYTHON_PIN_MISMATCH');
let fd;
try{fd=fs.openSync(lock,'wx',0o600);fs.writeSync(fd,JSON.stringify({pid:process.pid,at:new Date().toISOString()}));fs.fsyncSync(fd);}catch{throw Error('WORKER_LOCK_PRESENT_DO_NOT_REMOVE_WITHOUT_OWNER_RECONCILIATION');}
const receipt={at:new Date().toISOString(),datasetId:b.datasetId,captures:[],complete:false};
try{
 const hold=fs.existsSync(root+'/throttle-state.json')?JSON.parse(fs.readFileSync(root+'/throttle-state.json')):null;
 if(throttlePending(hold)){receipt.deferred=true;receipt.throttle=hold;}
 else{
 receipt.flowPreflight=JSON.parse(execFileSync(process.execPath,['scripts/ppg_bronze_flow_preflight.mjs',bindingPath],{encoding:'utf8',timeout:90000}));
 const c=await connect(b),rowsBase="lists(guid'"+b.objects.rows.id+"')",batchesBase="lists(guid'"+b.objects.batches.id+"')";
 const folder=b.objects.files.path;
 const fileUrl=name=>folder+'/'+name;
 const endpoint=name=>"GetFileByServerRelativePath(decodedurl='"+quote(fileUrl(name))+"')";
 async function getFile(name){
  let before;try{before=await c.get(endpoint(name)+'?$select=UniqueId,ETag,Length,ServerRelativeUrl');}catch(e){if(e.details?.status===404)return null;throw e;}
  const bytes=await c.get(endpoint(name)+'/$value',{binary:true});
  const after=await c.get(endpoint(name)+'?$select=UniqueId,ETag,Length,ServerRelativeUrl');
  if(!before.UniqueId||!before.ETag||before.ETag!==after.ETag||before.UniqueId!==after.UniqueId||Number(after.Length)!==bytes.length)throw Error('UNSTABLE_FILE_READ');
  return {bytes,pin:after};
 }
 async function ensureFile(name,bytes){
  let found=await getFile(name);
  if(!found){await c.req('POST',"GetFolderByServerRelativePath(decodedurl='"+quote(folder)+"')/Files/AddUsingPath(decodedurl='"+quote(name)+"',overwrite=false)",bytes);found=await getFile(name);}
  if(!found||sha(found.bytes)!==sha(bytes))throw Error('FILE_READBACK_MISMATCH_'+name);
  return {path:fileUrl(name),sha256:sha(bytes),pin:found.pin};
 }
 async function readRows(){return c.all(rowsBase+'/items?$top=2000&$orderby=ID asc&$select=ID,Notes,'+rowFields.join(','));}
 async function writeChunk(records){
  const boundary='batch_'+randomUUID(),change='changeset_'+randomUUID(),cr='\r\n';
  const body=['--'+boundary,'Content-Type: multipart/mixed; boundary='+change,''];
  records.forEach((record,i)=>body.push('--'+change,'Content-Type: application/http','Content-Transfer-Encoding: binary','Content-ID: '+(i+1),'',
   'POST '+c.c.siteUrl+'/_api/web/'+rowsBase+'/items HTTP/1.1','Accept: application/json;odata=nometadata','Content-Type: application/json;odata=nometadata','',JSON.stringify({Title:record.SourceKey,...record}),''));
  body.push('--'+change+'--','--'+boundary+'--','');
  const response=await c.req('POST',c.c.siteUrl+'/_api/$batch',body.join(cr),{headers:{'Content-Type':'multipart/mixed; boundary='+boundary}});
  const text=typeof response==='string'?response:JSON.stringify(response);
  const statuses=[...text.matchAll(/HTTP\/1\.1 (\d{3})/g)].map(m=>Number(m[1]));
  if(statuses.length!==records.length||statuses.some(x=>x<200||x>=300)){
   const error=Error('BATCH_INCOMPLETE_RECONCILE_BEFORE_RESEND');
   if(statuses.includes(429)||statuses.includes(503))error.details={status:statuses.includes(429)?429:503,retryAfter:[...text.matchAll(/retry-after:\s*([^\r\n]+)/gi)].map(m=>m[1].trim())};
   fs.writeFileSync(root+'/batch-failure-'+Date.now()+'.txt',text,{flag:'wx',mode:0o600});throw error;
  }
 }
 await c.effects(b.objects.rows.id);await c.effects(b.objects.batches.id);await c.effects(b.objects.files.id);
 if(args.includes('--seed'))throw Error('CLOUD_ADMISSION_REQUIRED');
 let acquire = args.includes('--acquire-now');
 if(args.includes('--acquire')){
  const day = new Intl.DateTimeFormat('en-CA',{timeZone:'Australia/Brisbane',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
  const hour = Number(new Intl.DateTimeFormat('en-GB',{timeZone:'Australia/Brisbane',hour:'2-digit',hourCycle:'h23'}).format(new Date()));
  const previous = fs.existsSync(root+'/acquisition-state.json') ? JSON.parse(fs.readFileSync(root+'/acquisition-state.json')) : {};
  if(hour>=7 && previous.day!==day){
   acquire=true;
   fs.writeFileSync(root+'/acquisition-state.json',JSON.stringify({day,attemptedAt:new Date().toISOString(),status:'attempted'}),{mode:0o600});
  }
 }
 if(acquire){
  const output=JSON.parse(execFileSync(path.resolve('.venv/bin/python'),['scripts/ppg_bronze_myhospitals.py','--contract','config/bronze/aihw_myh0001.json','--output',root+'/prepared'],{encoding:'utf8',timeout:180000}));
  const raw=fs.readFileSync(output.new_capture),name='capture-'+sha(raw)+'.capture.json';await ensureFile(name,raw);
  const key='capture:'+sha(raw);
  const existing=await c.all(batchesBase+"/items?$filter="+encodeURIComponent("SourceKey eq '"+key+"'"));
  if(existing.length>1)throw Error('CAPTURE_IDENTITY_DRIFT');
  if(!existing.length)await c.req('POST',batchesBase+'/items',{Title:'MYH0001 original capture',SourceKey:key,ObservedAt:new Date().toISOString(),CapturePath:fileUrl(name),RecordCount:output.row_count,SourceLink:JSON.parse(fs.readFileSync('config/bronze/aihw_myh0001.json')).endpoint,ProcessingState:'Acquired'});
 }
 const captures=await c.all(batchesBase+'/items?$top=1000&$filter='+encodeURIComponent("ProcessingState eq 'CapturedAwaitingBronzeWorker'")+'&$orderby=ID asc');
 for(const capture of captures){
  if(!capture.CapturePath?.startsWith(folder+'/')||capture.CapturePath.slice(folder.length+1).includes('/'))throw Error('UNBOUND_CAPTURE_PATH');
  const original=await getFile(capture.CapturePath.slice(folder.length+1));if(!original)throw Error('MISSING_ORIGINAL');
  const originalSHA=sha(original.bytes);
  if(capture.CapturePath!==fileUrl('capture-'+originalSHA+'.capture.json')||capture.SourceKey!=='capture:'+originalSHA||capture.SourceLink!==JSON.parse(fs.readFileSync(contractPath)).endpoint)throw Error('CAPTURE_SOURCE_OR_HASH_DRIFT');
  const localRaw=root+'/capture-'+capture.ID+'-'+sha(original.bytes)+'.json';
  if(fs.existsSync(localRaw)&&sha(fs.readFileSync(localRaw))!==sha(original.bytes))throw Error('LOCAL_CAPTURE_DRIFT');
  if(!fs.existsSync(localRaw))fs.writeFileSync(localRaw,original.bytes,{flag:'wx',mode:0o600});
  const output=JSON.parse(execFileSync(path.resolve('.venv/bin/python'),['scripts/ppg_bronze_myhospitals.py','--contract','config/bronze/aihw_myh0001.json','--capture',localRaw,'--output',root+'/prepared'],{encoding:'utf8',timeout:180000}));
  const prepared=JSON.parse(fs.readFileSync(output.manifest)),batch=output.batch_id,dir=path.dirname(output.manifest);
  if(capture.RecordCount!==output.row_count)throw Error('CAPTURE_COUNT_MISMATCH');
  const desired=fs.readFileSync(dir+'/sharepoint-rows.jsonl','utf8').trim().split('\n').map(line=>nativeRow(JSON.parse(line)));
  const captureReceipt={capture:capture.ID,batch_id:batch,row_count:desired.length,original_sha256:sha(original.bytes),destinations:{},complete:false};
  receipt.captures.push(captureReceipt);
  const result=await deliverPrepared({batch,desired,readRows,writeChunk,
   onStage:async state=>{
    Object.assign(captureReceipt.destinations,state);
    if(state.checkpoint==='verified')captureReceipt.complete=true;
    const stateFile=root+'/delivery-state-'+capture.ID+'.json';
    fs.writeFileSync(stateFile+'.tmp',JSON.stringify({...captureReceipt,at:new Date().toISOString()},null,2),{mode:0o600});fs.renameSync(stateFile+'.tmp',stateFile);
   },
   progress:n=>console.log(JSON.stringify({phase:'list-write',created:n})),
   uploadArtifacts:async()=>({
    parquet:await ensureFile(batch+'.parquet',fs.readFileSync(dir+'/records.parquet')),
    firstOriginal:await ensureFile(batch+'.original.json',fs.readFileSync(prepared.capture_path))
   }),
   publishManifest:async({parquet,firstOriginal})=>{
  const manifest={dataset_id:b.datasetId,batch_id:batch,source_url:prepared.source_url,source_version:prepared.source_version,schema_version:prepared.schema_version,row_count:desired.length,status:'complete',destinations:{parquet,original:firstOriginal,sharepoint_list:{id:b.objects.rows.id,verified_rows:desired.length}},attribution:'Australian Institute of Health and Welfare, MyHospitals API',source_licence_reference:'https://www.aihw.gov.au/hospitals/other-resources/myhospitals-api',source_api_licence_statement:'CC-BY 3.0 (publisher API page; preserve publisher wording)',native_verified:true};
  const manifestName=batch+'.manifest.json';
  let stored=await getFile(manifestName);
  if(stored){const old=JSON.parse(stored.bytes);validateCompletedManifest(old,manifest);}
  else await ensureFile(manifestName,Buffer.from(JSON.stringify(manifest,null,2)+'\n'));
   },
   commitCapture:async({parquet})=>{
    const manifestName=batch+'.manifest.json';
  const route=batchesBase+'/items('+capture.ID+')';const current=await c.get(route,{headers:{Accept:'application/json;odata=verbose'}});
  const item=current.d??current;if(item.ProcessingState!=='CapturedAwaitingBronzeWorker'||item.CapturePath!==capture.CapturePath)throw Error('CAPTURE_PREIMAGE_DRIFT');
  const etag=item.__metadata?.etag;if(!etag)throw Error('CAPTURE_ETAG_REQUIRED');
  await c.req('POST',route,{ProcessingState:'Complete',BatchId:batch,ParquetPath:parquet.path,ManifestPath:fileUrl(manifestName),CaptureSHA256:sha(original.bytes),CompletedAt:new Date().toISOString()}, {headers:{'X-HTTP-Method':'MERGE','IF-MATCH':etag}});
  const done=await c.get(route);if(done.ProcessingState!=='Complete'||done.BatchId!==batch||done.CaptureSHA256!==sha(original.bytes))throw Error('CHECKPOINT_READBACK');
   }
  });
  const created=result.created;
  Object.assign(captureReceipt,{created,readback:result.readback,complete:true});
  console.log(JSON.stringify(receipt.captures.at(-1)));
 }
 receipt.consumerView=await publishCompleteView(c,b);
 receipt.complete=true;
 }
}catch(e){receipt.error=e.message;receipt.errorDetails=e.details??null;
 const hold=nativeThrottleHold(e.details);if(hold)fs.writeFileSync(root+'/throttle-state.json',JSON.stringify(hold,null,2),{mode:0o600});
 throw e;}
finally{
 fs.writeFileSync(root+'/worker-receipt-'+Date.now()+'.json',JSON.stringify(receipt,null,2),{flag:'wx',mode:0o600});
 fs.closeSync(fd);fs.unlinkSync(lock);
}
