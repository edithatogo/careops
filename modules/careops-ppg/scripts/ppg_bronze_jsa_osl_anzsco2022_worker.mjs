// SPDX-License-Identifier: Apache-2.0
// One static product: original workbook and complete source/context Parquet.
import fs from 'node:fs';import path from 'node:path';import{execFileSync}from 'node:child_process';
import{reconcileOsl}from '../tools/bronze/osl-rows.mjs';
import{publishCompleteView}from '../tools/bronze/complete-view.mjs';
import{connect,sha,quote}from '../tools/bronze/sharepoint-client.mjs';
import{nativeThrottleHold,throttlePending}from '../tools/bronze/reconcile.mjs';
const args=process.argv.slice(2),file=args[args.indexOf('--binding')+1];if(!args.includes('--binding')||!file)throw Error('PRIVATE_BINDING_REQUIRED');
const b=JSON.parse(fs.readFileSync(file)),contractFile='config/bronze/jsa_osl_6digit_anzsco2022.json',contract=JSON.parse(fs.readFileSync(contractFile)),root=path.dirname(path.resolve(file));
if(b.datasetId!=='jsa_osl_6digit_anzsco2022'||sha(fs.readFileSync(contractFile))!==b.contractSHA256)throw Error('EXACT_SOURCE_CONTRACT_PIN_REQUIRED');
if(execFileSync('.venv/bin/python',['--version'],{encoding:'utf8'}).trim()!=='Python '+fs.readFileSync('.python-version','utf8').trim())throw Error('PYTHON_PIN_MISMATCH');
const lock=root+'/worker.lock',fd=fs.openSync(lock,'wx',0o600);fs.writeSync(fd,JSON.stringify({pid:process.pid,at:new Date().toISOString()}));fs.fsyncSync(fd);
const receipt={at:new Date().toISOString(),dataset_id:b.datasetId,captures:[],complete:false};
const canonical=x=>JSON.stringify(Array.isArray(x)?x.map(ordered):ordered(x));
function ordered(x){return Array.isArray(x)?x.map(ordered):x&&typeof x==='object'?Object.fromEntries(Object.keys(x).sort().map(k=>[k,ordered(x[k])])):x;}
try{
 const hold=fs.existsSync(root+'/throttle-state.json')?JSON.parse(fs.readFileSync(root+'/throttle-state.json')):null;
 if(throttlePending(hold)){receipt.deferred=true;receipt.throttle=hold;}
 else{
 receipt.flowPreflight=JSON.parse(execFileSync(process.execPath,['scripts/ppg_bronze_flow_preflight.mjs',file],{encoding:'utf8',timeout:90000}));
 const c=await connect(b),folder=b.objects.files.path,control="lists(guid'"+b.objects.batches.id+"')";
 if(Object.keys(b.objects).sort().join(',')!=='batches,files,rows'||b.objects.batches.id===b.objects.files.id)throw Error('DISTINCT_STATIC_STORES_REQUIRED');
 for(const[key,title]of[['rows','Bronze JSA OSL ANZSCO2022'],['batches','Bronze JSA OSL ANZSCO2022 Batches'],['files','Bronze JSA OSL ANZSCO2022 Files']]){
  const obj=b.objects[key];if(obj.title!==title||!/^[a-f0-9-]{36}$/i.test(obj.id))throw Error('STATIC_BINDING_DRIFT');
  const native=await c.get("lists(guid'"+obj.id+"')?$select=Id,Title,RootFolder/ServerRelativeUrl&$expand=RootFolder");
  if(native.Id!==obj.id||native.Title!==title||native.RootFolder.ServerRelativeUrl!==obj.path)throw Error('NATIVE_STATIC_STORE_DRIFT');
  await c.effects(obj.id);
 }
 const route=name=>"GetFileByServerRelativePath(decodedurl='"+quote(folder+'/'+name)+"')";
 async function getFile(name){
  let before;try{before=await c.get(route(name)+'?$select=UniqueId,Length,ETag,ServerRelativeUrl');}catch(e){if(e.details?.status===404)return null;throw e;}
  const bytes=await c.get(route(name)+'/$value',{binary:true}),after=await c.get(route(name)+'?$select=UniqueId,Length,ETag,ServerRelativeUrl');
  if(!before.UniqueId||!before.ETag||before.UniqueId!==after.UniqueId||before.ETag!==after.ETag||Number(after.Length)!==bytes.length)throw Error('UNSTABLE_FILE_READ');return {bytes,pin:after};
 }
 async function ensureFile(name,bytes){
  let found=await getFile(name);let created=false;
  if(!found){await c.req('POST',"GetFolderByServerRelativePath(decodedurl='"+quote(folder)+"')/Files/AddUsingPath(decodedurl='"+quote(name)+"',overwrite=false)",bytes);created=true;found=await getFile(name);}
  if(!found||sha(found.bytes)!==sha(bytes))throw Error('NATIVE_FILE_HASH_DRIFT');return {path:folder+'/'+name,sha256:sha(bytes),bytes:bytes.length,pin:found.pin,created};
 }
 const prepare=extra=>JSON.parse(execFileSync('.venv/bin/python',['scripts/ppg_bronze_jsa_osl_anzsco2022.py','--output',root+'/prepared',...extra],{encoding:'utf8',timeout:300000,maxBuffer:32*1024*1024}));
 let acquire=args.includes('--acquire-now');
 if(args.includes('--acquire')){
  const now=new Date(),day=new Intl.DateTimeFormat('en-CA',{timeZone:'Australia/Brisbane',year:'numeric',month:'2-digit',day:'2-digit'}).format(now),hour=Number(new Intl.DateTimeFormat('en-GB',{timeZone:'Australia/Brisbane',hour:'2-digit',hourCycle:'h23'}).format(now)),state=fs.existsSync(root+'/acquisition-state.json')?JSON.parse(fs.readFileSync(root+'/acquisition-state.json')):{};
  if(hour>=7&&state.day!==day){acquire=true;fs.writeFileSync(root+'/acquisition-state.json',JSON.stringify({day,attemptedAt:now.toISOString()}),{mode:0o600});}
 }
 if(acquire){
  const output=prepare([]),m=JSON.parse(fs.readFileSync(output.manifest)),raw=fs.readFileSync(output.original),hash=sha(raw);if(hash!==m.source_sha256)throw Error('LOCAL_ORIGINAL_DRIFT');
  const original=await ensureFile('original-'+hash+'.xlsx.source',raw),key='original:'+hash,prior=await c.all(control+'/items?$filter='+encodeURIComponent("SourceKey eq '"+key+"'"));if(prior.length>1)throw Error('SOURCE_IDENTITY_DRIFT');
  if(!prior.length)await c.req('POST',control+'/items',{Title:'TNV Data1 original workbook',SourceKey:key,CaptureSHA256:hash,ObservedAt:new Date().toISOString(),CapturePath:original.path,CaptureFileId:original.pin.UniqueId,CaptureByteCount:raw.length,RecordCount:output.row_count,SourceLink:output.source_url,ProcessingState:'Acquired'});
  receipt.acquisition={source_sha256:hash,rows:output.row_count,control_created:!prior.length,original_created:original.created,source_url:output.source_url};
 }
 async function deliver(capture,commit){
  const expected=capture.CaptureSHA256;if(!/^[a-f0-9]{64}$/.test(expected)||capture.SourceKey!=='original:'+expected||capture.CapturePath!==folder+'/original-'+expected+'.xlsx.source')throw Error('CAPTURE_SCOPE_DRIFT');
  const raw=await getFile('original-'+expected+'.xlsx.source');if(!raw||sha(raw.bytes)!==expected||raw.pin.UniqueId!==capture.CaptureFileId||raw.bytes.length!==capture.CaptureByteCount)throw Error('ORIGINAL_IDENTITY_DRIFT');
  const local=root+'/recovery-'+expected+'.xlsx.source';if(fs.existsSync(local)&&sha(fs.readFileSync(local))!==expected)throw Error('LOCAL_RECOVERY_DRIFT');if(!fs.existsSync(local))fs.writeFileSync(local,raw.bytes,{flag:'wx',mode:0o600});
  const output=prepare(['--capture',local,'--source-url',capture.SourceLink]),m=JSON.parse(fs.readFileSync(output.manifest)),dir=path.dirname(output.manifest);if(m.dataset_id!==b.datasetId||m.source_sha256!==expected||output.row_count!==capture.RecordCount||m.native_verified!==false)throw Error('PREPARED_SOURCE_DRIFT');
  const files={};let creates=0;
  for(const[name,hash]of Object.entries(m.artifacts)){
   if(!['records.parquet','context.parquet','workbook-context.json'].includes(name))throw Error('UNQUALIFIED_ARTIFACT');const bytes=fs.readFileSync(dir+'/'+name);if(sha(bytes)!==hash)throw Error('LOCAL_ARTIFACT_DRIFT');
   const stored=await ensureFile(m.batch_id+'.'+name,bytes);creates+=stored.created?1:0;files[name]={path:stored.path,sha256:stored.sha256,bytes:stored.bytes};
  }
  if(Object.keys(files).length!==3)throw Error('ALL_ARTIFACTS_REQUIRED');
  const desired=JSON.parse(fs.readFileSync(output.list_payload));if(desired.length!==m.row_count||desired.some(r=>r.BatchId!==m.batch_id||r.RatingYear!==m.release_year))throw Error('OSL_LIST_PAYLOAD_DRIFT');
  const list=await reconcileOsl(c,b,desired,root,{allowCreate:commit});
  const manifest={dataset_id:b.datasetId,batch_id:m.batch_id,status:'complete',native_verified:true,source_sha256:expected,source_url:m.source_url,source_filename:m.source_filename,release_month:m.release_month,release_year:m.release_year,sharepoint_list:{id:list.id,verified_rows:list.verified_rows},row_count:m.row_count,source_rows:m.source_rows,period_columns:m.period_columns,context_cells:m.context_cells,original:{path:capture.CapturePath,sha256:expected,bytes:raw.bytes.length},artifacts:files,licence_reference:m.licence_reference,licence_statement:m.licence_statement,attribution:m.attribution,macros_executed:false};
  const manifestName=m.batch_id+'.manifest.json',old=await getFile(manifestName);
  if(old){if(canonical(JSON.parse(old.bytes))!==canonical(manifest))throw Error('IMMUTABLE_MANIFEST_DRIFT');}
  else{await ensureFile(manifestName,Buffer.from(JSON.stringify(manifest,null,2)+'\n'));creates++;}
  if(commit){
   const uri=control+'/items('+capture.ID+')',pre=await c.get(uri,{headers:{Accept:'application/json;odata=verbose'}}),item=pre.d??pre;
   if(item.ProcessingState!=='CapturedAwaitingBronzeWorker'||item.CaptureSHA256!==expected||item.CapturePath!==capture.CapturePath||item.CaptureFileId!==capture.CaptureFileId||item.CaptureByteCount!==capture.CaptureByteCount||item.RecordCount!==capture.RecordCount||item.SourceLink!==capture.SourceLink||!item.__metadata?.etag)throw Error('CONTROL_PREIMAGE_DRIFT');
   await c.req('POST',uri,{ProcessingState:'Complete',BatchId:m.batch_id,ManifestPath:folder+'/'+manifestName,ParquetPath:files['records.parquet'].path,CompletedAt:new Date().toISOString()},{headers:{'X-HTTP-Method':'MERGE','IF-MATCH':item.__metadata.etag}});
   const after=await c.get(uri);if(after.ProcessingState!=='Complete'||after.BatchId!==m.batch_id)throw Error('COMPLETE_CHECKPOINT_READBACK');
  }else if(capture.ProcessingState!=='Complete'||capture.BatchId!==m.batch_id)throw Error('COMPLETE_REPLAY_PREIMAGE_REQUIRED');
  return {capture:capture.ID,batch_id:m.batch_id,rows:m.row_count,artifact_creates:creates,list_creates:list.created,list_rows:list.verified_rows,verified:true,checkpoint:commit?'Complete':'UnchangedComplete'};
 }
 const ready=await c.all(control+'/items?$filter='+encodeURIComponent("ProcessingState eq 'CapturedAwaitingBronzeWorker'")+'&$orderby=ID asc');
 for(const capture of ready)receipt.captures.push(await deliver(capture,true));
 if(args.includes('--verify-current')){
  const completed=await c.all(control+'/items?$filter='+encodeURIComponent("ProcessingState eq 'Complete'")+'&$orderby=CompletedAt desc,ID desc&$top=1');
  if(!completed.length)throw Error('NO_COMPLETE_BATCH_TO_VERIFY');receipt.replay=await deliver(completed[0],false);
 }
 receipt.consumerView=await publishCompleteView(c,b);
 receipt.complete=true;
 }
}catch(e){receipt.error=e.message;receipt.details=e.details??null;const hold=nativeThrottleHold(e.details);if(hold)fs.writeFileSync(root+'/throttle-state.json',JSON.stringify(hold),{mode:0o600});throw e;}
finally{fs.writeFileSync(root+'/worker-receipt-'+Date.now()+'.json',JSON.stringify(receipt,null,2),{flag:'wx',mode:0o600});fs.closeSync(fd);fs.unlinkSync(lock);}
