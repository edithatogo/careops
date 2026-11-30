// SPDX-License-Identifier: Apache-2.0
// Stateless code; three literal entry points own different stores/flows/state.
import fs from 'node:fs';import path from 'node:path';import{randomUUID}from 'node:crypto';import{execFileSync}from 'node:child_process';
import{connect,sha,quote}from './sharepoint-client.mjs';
import{nativeThrottleHold,throttlePending}from './reconcile.mjs';
import{ensurePhiduViews}from './phidu-views.mjs';
const ordered=x=>Array.isArray(x)?x.map(ordered):x&&typeof x==='object'?Object.fromEntries(Object.keys(x).sort().map(k=>[k,ordered(x[k])])):x;
const canonical=x=>JSON.stringify(ordered(x)),hash=x=>sha(Buffer.from(canonical(x))),hex=x=>typeof x==='string'&&/^[a-f0-9]{64}$/.test(x);
export function scope(dataset){
 const label={phidu_pha_qld:'PHIDU PHA QLD',phidu_lga_qld:'PHIDU LGA QLD',phidu_phn_pha:'PHIDU PHN PHA'}[dataset];if(!label)throw Error('EXACT_PHIDU_DATASET_REQUIRED');
 return {label,titles:['Bronze '+label+' Batches','Bronze '+label+' Files'],dataRoot:(process.env.BRONZE_DATA_ROOT || '.local/ppg-bronze-intake-20261106') + '/'+dataset};
}
const variants=c=>c.sheet_schemas??[{id:'base',sheets:c.sheets}];
export function validatePrepared(m,c){
 scope(c.dataset_id);
 if(m.dataset_id!==c.dataset_id||m.contract_sha256!==hash(c)||!hex(m.source_sha256)||m.batch_id!==hash([c,m.source_sha256])
  ||m.source_url!==c.download_url||m.native_verified!==false||m.status!=='prepared_local'
  ||canonical(m.licence)!==canonical(c.licence)||m.licence.title!=='CC BY-NC-SA 3.0 AU'
  ||m.macros_executed!==false||m.formulas_executed!==false||m.external_links_followed!==false)throw Error('PREPARED_SOURCE_CONTRACT_DRIFT');
 const schema=m.source_sheet_schema??'base';if(!variants(c).some(v=>v.id===schema&&v.sheets.length===m.sheet_count))throw Error('SOURCE_SHEET_SCHEMA_DRIFT');
 const names=[];
 for(const[kind,prefix,total]of[['record_parts','records',m.row_count],['context_parts','context',m.context_records]]){
  if(!Array.isArray(m[kind])||!m[kind].length||!Number.isSafeInteger(total)||total<1)throw Error('FULL_PARTITION_INVENTORY_REQUIRED');
  let count=0;
  for(const[p,index]of m[kind].map((p,i)=>[p,i])){
   if(p.name!==prefix+'-'+String(index).padStart(6,'0')+'.parquet'||!Number.isSafeInteger(p.rows)||p.rows<1||!hex(p.sha256)||p.sha256!==m.artifacts[p.name]||p.bytes>134217728)throw Error('PARTITION_IDENTITY_DRIFT');
   count+=p.rows;names.push(p.name);
  }
  if(count!==total)throw Error('PARTITION_COUNT_DRIFT');
 }
 names.push('workbook-context.json');if(canonical(Object.keys(m.artifacts).sort())!==canonical(names.sort()))throw Error('ARTIFACT_INVENTORY_DRIFT');
 return m;
}
export function validateCapture(x,c,folder){
 if(!hex(x.BatchId)||!hex(x.CaptureSHA256)||x.SourceKey!=='original:'+x.BatchId
  ||x.CapturePath!==folder+'/original-'+x.BatchId+'.xlsx.source'||x.SourceLink!==c.download_url
  ||!Number.isSafeInteger(x.CaptureByteCount)||x.CaptureByteCount<1||x.CaptureByteCount>c.acquisition_max_bytes
  ||!Number.isSafeInteger(x.RecordCount)||x.RecordCount<1
  ||!variants(c).some(v=>v.id===x.SourceSheetSchema&&v.sheets.length===x.SheetCount))throw Error('CAPTURE_SCOPE_DRIFT');
}
export async function run(dataset){
 const s=scope(dataset),args=process.argv.slice(2),i=args.indexOf('--binding');if(i<0||!args[i+1])throw Error('PRIVATE_BINDING_REQUIRED');
 const file=path.resolve(args[i+1]),b=JSON.parse(fs.readFileSync(file)),root=path.dirname(file),contractFile='config/bronze/'+dataset+'.json',c=JSON.parse(fs.readFileSync(contractFile));
 if(b.datasetId!==dataset||b.dataRoot!==s.dataRoot||canonical(b.titles)!==canonical(s.titles)||sha(fs.readFileSync(contractFile))!==b.contractSHA256)throw Error('EXACT_SOURCE_AND_STORE_PINS_REQUIRED');
 if(execFileSync('.venv/bin/python',['--version'],{encoding:'utf8'}).trim()!=='Python '+fs.readFileSync('.python-version','utf8').trim())throw Error('PYTHON_PIN_MISMATCH');
 const token={pid:process.pid,token:randomUUID()},lock=root+'/worker.lock',fd=fs.openSync(lock,'wx',0o600);fs.writeSync(fd,JSON.stringify(token));fs.fsyncSync(fd);
 const receipt={at:new Date().toISOString(),dataset_id:dataset,staged:[],captures:[],complete:false};
 try{
  const hold=fs.existsSync(root+'/throttle-state.json')?JSON.parse(fs.readFileSync(root+'/throttle-state.json')):null;
  if(throttlePending(hold)){receipt.deferred=true;receipt.throttle=hold;return;}
  const stageOnly=args.includes('--stage-originals');
  if(!stageOnly||b.flowId)receipt.flowPreflight=JSON.parse(execFileSync(process.execPath,['scripts/ppg_bronze_flow_preflight.mjs',file],{encoding:'utf8',timeout:90000}));
  const contracts=new Map([[hash(c),{value:c,path:contractFile}]]);
  for(const[checksum,filename]of Object.entries(b.frozenContracts??{})){
   const value=JSON.parse(fs.readFileSync(filename));if(hash(value)!==checksum||value.dataset_id!==dataset||value.download_url!==c.download_url||canonical(value.licence)!==canonical(c.licence))throw Error('FROZEN_CONTRACT_SCOPE_DRIFT');contracts.set(checksum,{value,path:filename});
  }
  const contractFor=m=>{const found=contracts.get(m.contract_sha256);if(!found)throw Error('UNKNOWN_CAPTURE_CONTRACT');return found;};
  const native=await connect(b),folder=b.objects.files.path,control="lists(guid'"+b.objects.batches.id+"')";
  if(Object.keys(b.objects).sort().join(',')!=='batches,files'||b.objects.batches.id===b.objects.files.id)throw Error('DISTINCT_STORES_REQUIRED');
  for(const[key,title]of[['batches',s.titles[0]],['files',s.titles[1]]]){
   const object=b.objects[key],found=await native.get("lists(guid'"+object.id+"')?$select=Id,Title,RootFolder/ServerRelativeUrl&$expand=RootFolder");
   if(object.title!==title||found.Id!==object.id||found.Title!==title||found.RootFolder.ServerRelativeUrl!==object.path)throw Error('NATIVE_STORE_DRIFT');await native.effects(object.id);
  }
  const route=name=>"GetFileByServerRelativePath(decodedurl='"+quote(folder+'/'+name)+"')";
  async function getFile(name){
   let before;try{before=await native.get(route(name)+'?$select=UniqueId,Length,ETag,ServerRelativeUrl');}catch(e){if(e.details?.status===404)return null;throw e;}
   const bytes=await native.get(route(name)+'/$value',{binary:true}),after=await native.get(route(name)+'?$select=UniqueId,Length,ETag,ServerRelativeUrl');
   if(!before.UniqueId||!before.ETag||before.UniqueId!==after.UniqueId||before.ETag!==after.ETag||Number(after.Length)!==bytes.length)throw Error('UNSTABLE_FILE_READ');return {bytes,pin:after};
  }
  async function ensureFile(name,bytes,allow){
   let found=await getFile(name),created=false;
   if(!found){if(!allow)throw Error('COMPLETE_FILE_MISSING');const parent=name.includes('/')?folder+'/'+name.slice(0,name.lastIndexOf('/')):folder,leaf=name.split('/').at(-1);
    await native.req('POST',"GetFolderByServerRelativePath(decodedurl='"+quote(parent)+"')/Files/AddUsingPath(decodedurl='"+quote(leaf)+"',overwrite=false)",bytes);created=true;found=await getFile(name);}
   if(!found||sha(found.bytes)!==sha(bytes))throw Error('NATIVE_FILE_HASH_DRIFT');return {path:found.pin.ServerRelativeUrl,sha256:sha(bytes),bytes:bytes.length,created,pin:found.pin};
  }
  async function ensureFolder(batch,allow){
   const expected=folder+'/'+batch,route="GetFolderByServerRelativePath(decodedurl='"+quote(expected)+"')?$select=Exists,UniqueId,ServerRelativeUrl";
   let found;try{found=await native.get(route);}catch(e){if(e.details?.status!==404)throw e;}
   if(!found){if(!allow)throw Error('COMPLETE_FOLDER_MISSING');await native.req('POST',"folders/AddUsingPath(decodedurl='"+quote(expected)+"')");found=await native.get(route);}
   if(!found.Exists||!found.UniqueId||found.ServerRelativeUrl!==expected)throw Error('BATCH_FOLDER_READBACK');return expected;
  }
  const historyFile=root+'/frozen-contracts.json';fs.writeFileSync(historyFile,JSON.stringify(b.frozenContracts??{}),{mode:0o600});
  const python=extra=>JSON.parse(execFileSync('.venv/bin/python',['scripts/ppg_bronze_'+dataset+'.py','--output',b.dataRoot,'--contract-history',historyFile,...extra],{encoding:'utf8',timeout:1800000,maxBuffer:4000000}).trim());
  let acquire=args.includes('--acquire-now');
  if(args.includes('--acquire')){
   const now=new Date(),day=new Intl.DateTimeFormat('en-CA',{timeZone:'Australia/Brisbane',year:'numeric',month:'2-digit',day:'2-digit'}).format(now),hour=Number(new Intl.DateTimeFormat('en-GB',{timeZone:'Australia/Brisbane',hour:'2-digit',hourCycle:'h23'}).format(now));
   const previous=fs.existsSync(root+'/acquisition-state.json')?JSON.parse(fs.readFileSync(root+'/acquisition-state.json')):{};
   if(hour>=7&&previous.day!==day){acquire=true;fs.writeFileSync(root+'/acquisition-state.json',JSON.stringify({day,attemptedAt:now.toISOString()}),{mode:0o600});}
  }
  if(acquire)receipt.acquisition=python([]);
  const inventoryPath=root+'/inventory.json',bindingHash=hash({dataset,objects:b.objects});
  const validBindingHashes=new Set([bindingHash,...[...contracts.values()].map(x=>hash({dataset,objects:b.objects,contract:x.value}))]);
  const inventory=fs.existsSync(inventoryPath)?JSON.parse(fs.readFileSync(inventoryPath)):{bindingHash,batches:{}};
  if(!validBindingHashes.has(inventory.bindingHash))throw Error('INVENTORY_BINDING_DRIFT');inventory.bindingHash=bindingHash;
  for(const entry of fs.readdirSync(b.dataRoot+'/batches',{withFileTypes:true})){
   if(!entry.isDirectory()||!hex(entry.name))continue;
   const filename=b.dataRoot+'/batches/'+entry.name+'/manifest.json',m=JSON.parse(fs.readFileSync(filename));
   if(!contracts.has(m.contract_sha256))continue;validatePrepared(m,contractFor(m).value);if(entry.name!==m.batch_id)throw Error('LOCAL_BATCH_PATH_DRIFT');inventory.batches[m.batch_id]=filename;
  }
  if(!Object.keys(inventory.batches).length)throw Error('NO_FULL_SOURCE_BATCHES');
  const manifests=Object.values(inventory.batches).map(p=>{const m=JSON.parse(fs.readFileSync(p));return validatePrepared(m,contractFor(m).value);});
  if(!Array.isArray(b.requiredSeedSourceSHA256)||b.requiredSeedSourceSHA256.some(x=>!manifests.some(m=>m.source_sha256===x)))throw Error('ALL_OBSERVED_SEED_REVISIONS_REQUIRED');
  fs.writeFileSync(inventoryPath,JSON.stringify(inventory,null,2),{mode:0o600});
  const httpPath=root+'/source-http-proofs.json',httpProof=fs.existsSync(httpPath)?JSON.parse(fs.readFileSync(httpPath)):{};
  function sourceHttp(m){
   if(!httpProof[m.batch_id]){
    const attempts=b.dataRoot+'/http-attempts';
    const candidates=[...(b.seedHttpReceiptPaths??[]),...fs.readdirSync(b.dataRoot+'/captures').filter(n=>n.endsWith('.json')).map(n=>b.dataRoot+'/captures/'+n),...(fs.existsSync(attempts)?fs.readdirSync(attempts).filter(n=>n.endsWith('.json')).map(n=>attempts+'/'+n):[])]
     .map(p=>JSON.parse(fs.readFileSync(p)).http).filter(h=>h&&h.status===200&&h.url===c.download_url&&h.sha256===m.source_sha256&&Number.isFinite(Date.parse(h.retrieved_at))).sort((a,b)=>Date.parse(a.retrieved_at)-Date.parse(b.retrieved_at));
    if(!candidates.length)throw Error('ACTUAL_SOURCE_HTTP_PROVENANCE_REQUIRED');
    const selected=candidates[0];httpProof[m.batch_id]=Object.fromEntries(Object.entries(selected).filter(([k])=>k!=='revalidation'));fs.writeFileSync(httpPath,JSON.stringify(httpProof,null,2),{mode:0o600});
   }
   const h=httpProof[m.batch_id];if(h.url!==c.download_url||h.sha256!==m.source_sha256||!Number.isFinite(Date.parse(h.retrieved_at)))throw Error('SOURCE_HTTP_PROOF_DRIFT');return h;
  }
  const stagedPath=root+'/staged-batches.json',staging=fs.existsSync(stagedPath)?JSON.parse(fs.readFileSync(stagedPath)):{bindingHash,batches:{}};
  if(!validBindingHashes.has(staging.bindingHash))throw Error('STAGING_BINDING_DRIFT');staging.bindingHash=bindingHash;
  for(const m of manifests){
   if(staging.batches[m.batch_id]&&!acquire&&!stageOnly)continue;
   const raw=fs.readFileSync(m.original_path);if(!m.original_path.startsWith(b.dataRoot+'/originals/'+m.source_sha256+'/')||sha(raw)!==m.source_sha256)throw Error('LOCAL_ORIGINAL_DRIFT');
   const key='original:'+m.batch_id,prior=await native.all(control+'/items?$filter='+encodeURIComponent("SourceKey eq '"+key+"'"));if(prior.length>1)throw Error('CONTROL_IDENTITY_DRIFT');
   const original=await ensureFile('original-'+m.batch_id+'.xlsx.source',raw,prior[0]?.ProcessingState!=='Complete');
   const http=sourceHttp(m);if(http.bytes!==raw.length)throw Error('SOURCE_HTTP_BYTE_COUNT_DRIFT');
   const httpFile=await ensureFile('source-http-'+m.batch_id+'.json.source',Buffer.from(canonical(http)+'\n'),prior[0]?.ProcessingState!=='Complete');
   const fields={Title:s.label+' source capture ('+m.sheet_count+' sheets)',SourceKey:key,BatchId:m.batch_id,CaptureSHA256:m.source_sha256,CapturePath:original.path,CaptureFileId:original.pin.UniqueId,CaptureByteCount:raw.length,RecordCount:m.row_count,SourceLink:m.source_url,SourceSheetSchema:m.source_sheet_schema??'base',SheetCount:m.sheet_count};
   validateCapture(fields,c,folder);
   if(!prior.length)await native.req('POST',control+'/items',{...fields,ObservedAt:new Date(http.retrieved_at).toISOString(),ProcessingState:'Acquired'});
   const after=await native.all(control+'/items?$filter='+encodeURIComponent("SourceKey eq '"+key+"'"));if(after.length!==1)throw Error('CONTROL_CREATE_READBACK');
   for(const[k,v]of Object.entries(fields))if(k!=='Title'&&after[0][k]!==v)throw Error('CONTROL_FIELD_DRIFT_'+k);
   if(!['Acquired','CapturedAwaitingBronzeWorker','Complete'].includes(after[0].ProcessingState))throw Error('CONTROL_STATE_HOLD');
   staging.batches[m.batch_id]={control:after[0].ID,source_sha256:m.source_sha256};fs.writeFileSync(stagedPath,JSON.stringify(staging,null,2),{mode:0o600});
   receipt.staged.push({batch_id:m.batch_id,cells:m.row_count,sheets:m.sheet_count,control_created:!prior.length,original_created:original.created,http_created:httpFile.created});console.log(JSON.stringify(receipt.staged.at(-1)));
  }
  if(stageOnly){receipt.stagingComplete=true;return;}
  async function deliver(capture,commit){
   validateCapture(capture,c,folder);const original=await getFile('original-'+capture.BatchId+'.xlsx.source');
   if(!original||sha(original.bytes)!==capture.CaptureSHA256||original.pin.UniqueId!==capture.CaptureFileId||original.bytes.length!==capture.CaptureByteCount)throw Error('ORIGINAL_IDENTITY_DRIFT');
   const local=b.dataRoot+'/originals/'+capture.CaptureSHA256+'/'+new URL(c.download_url).pathname.split('/').at(-1);fs.mkdirSync(path.dirname(local),{recursive:true,mode:0o700});
   if(fs.existsSync(local)){if(sha(fs.readFileSync(local))!==capture.CaptureSHA256)throw Error('LOCAL_RECOVERY_DRIFT');}else fs.writeFileSync(local,original.bytes,{flag:'wx',mode:0o600});
   const knownPath=inventory.batches[capture.BatchId];if(!knownPath)throw Error('UNPINNED_CAPTURE_CONTRACT');
   const known=JSON.parse(fs.readFileSync(knownPath)),historical=contractFor(known);
   const output=python(['--capture',local,'--contract',historical.path]),m=validatePrepared(JSON.parse(fs.readFileSync(output.manifest)),historical.value),dir=path.dirname(output.manifest);
   const http=sourceHttp(m),httpFile=await getFile('source-http-'+m.batch_id+'.json.source');if(!httpFile||canonical(JSON.parse(httpFile.bytes))!==canonical(http))throw Error('NATIVE_SOURCE_HTTP_PROVENANCE_DRIFT');
   if(m.batch_id!==capture.BatchId||m.row_count!==capture.RecordCount||m.sheet_count!==capture.SheetCount||(m.source_sheet_schema??'base')!==capture.SourceSheetSchema)throw Error('PREPARED_CAPTURE_DRIFT');
   const batchFolder=await ensureFolder(m.batch_id,commit),files={};let creates=0,processed=0;
   for(const[name,checksum]of Object.entries(m.artifacts)){
    const bytes=fs.readFileSync(dir+'/'+name);if(sha(bytes)!==checksum)throw Error('LOCAL_ARTIFACT_DRIFT');
    const stored=await ensureFile(m.batch_id+'/'+name,bytes,commit);creates+=stored.created?1:0;files[name]={path:stored.path,sha256:stored.sha256,bytes:stored.bytes};
    processed++;if(processed%20===0||processed===Object.keys(m.artifacts).length)console.log(JSON.stringify({batch_id:m.batch_id,verified_artifacts:processed,total_artifacts:Object.keys(m.artifacts).length,artifact_creates:creates,mode:commit?'delivery':'replay'}));
   }
   const manifest={dataset_id:dataset,batch_id:m.batch_id,status:'complete',native_verified:true,source_sha256:m.source_sha256,source_url:m.source_url,source_filename:m.source_filename,observed_at:capture.ObservedAt,
    original:{path:capture.CapturePath,sha256:m.source_sha256,bytes:original.bytes.length},source_http:{path:httpFile.pin.ServerRelativeUrl,sha256:sha(httpFile.bytes),metadata:http},schema_version:m.schema_version,contract_sha256:m.contract_sha256,source_sheet_schema:capture.SourceSheetSchema,sheet_count:m.sheet_count,row_count:m.row_count,context_records:m.context_records,
    record_parts:m.record_parts.map(p=>({...p,...files[p.name]})),context_parts:m.context_parts.map(p=>({...p,...files[p.name]})),artifacts:files,licence:m.licence,attribution:m.attribution,
    source_key_policy:historical.value.source_key_policy,revision_observation:historical.value.revision_observation??null,macros_executed:false,formulas_executed:false,external_links_followed:false};
   const name=m.batch_id+'/manifest.json',old=await getFile(name);if(old){if(canonical(JSON.parse(old.bytes))!==canonical(manifest))throw Error('IMMUTABLE_MANIFEST_DRIFT');}
   else{if(!commit)throw Error('COMPLETE_MANIFEST_MISSING');await ensureFile(name,Buffer.from(JSON.stringify(manifest,null,2)+'\n'),true);creates++;}
   const uri=control+'/items('+capture.ID+')',pre=await native.get(uri,{headers:{Accept:'application/json;odata=verbose'}}),item=pre.d??pre;
   for(const k of ['SourceKey','CaptureSHA256','CapturePath','CaptureFileId','CaptureByteCount','RecordCount','SourceLink','BatchId','SourceSheetSchema','SheetCount'])if(item[k]!==capture[k])throw Error('CONTROL_PREIMAGE_DRIFT_'+k);
   if(commit){
    if(item.ProcessingState!=='CapturedAwaitingBronzeWorker'||!item.__metadata?.etag)throw Error('ADMITTED_PREIMAGE_REQUIRED');
    await native.req('POST',uri,{ProcessingState:'Complete',ManifestPath:batchFolder+'/manifest.json',ParquetPath:batchFolder,CompletedAt:new Date().toISOString()},{headers:{'X-HTTP-Method':'MERGE','IF-MATCH':item.__metadata.etag}});
    const after=await native.get(uri);if(after.ProcessingState!=='Complete'||after.ManifestPath!==batchFolder+'/manifest.json'||after.ParquetPath!==batchFolder)throw Error('COMPLETE_CHECKPOINT_READBACK');
   }else if(item.ProcessingState!=='Complete'||item.ManifestPath!==batchFolder+'/manifest.json'||item.ParquetPath!==batchFolder)throw Error('COMPLETE_REPLAY_PREIMAGE_REQUIRED');
   return {capture:capture.ID,batch_id:m.batch_id,cells:m.row_count,sheets:m.sheet_count,artifact_creates:creates,verified:true};
  }
  const ready=await native.all(control+'/items?$filter='+encodeURIComponent("ProcessingState eq 'CapturedAwaitingBronzeWorker'")+'&$orderby=ID asc');
  for(const capture of ready){receipt.captures.push(await deliver(capture,true));console.log(JSON.stringify(receipt.captures.at(-1)));}
  if(args.includes('--verify-all')){
   receipt.replays=[];const completed=await native.all(control+'/items?$filter='+encodeURIComponent("ProcessingState eq 'Complete'")+'&$orderby=ID asc');if(!completed.length)throw Error('NO_COMPLETE_BATCHES');
   for(const capture of completed){receipt.replays.push(await deliver(capture,false));console.log(JSON.stringify(receipt.replays.at(-1)));}
  }
  const completed=await native.all(control+'/items?$filter='+encodeURIComponent("ProcessingState eq 'Complete'"));
  for(const x of completed)validateCapture(x,c,folder);if(new Set(completed.map(x=>x.BatchId)).size!==completed.length)throw Error('DUPLICATE_COMPLETE_BATCH');
  for(const m of manifests){const x=completed.find(x=>x.BatchId===m.batch_id);if(x&&(x.CaptureSHA256!==m.source_sha256||x.RecordCount!==m.row_count||x.SheetCount!==m.sheet_count))throw Error('COMPLETE_SOURCE_CHECKPOINT_DRIFT');}
  const source=JSON.parse(fs.readFileSync(b.dataRoot+'/state/acquisition.json'));if(source.dataset_id!==dataset)throw Error('INDEPENDENT_SOURCE_STATE_REQUIRED');
  receipt.refresh_pending=source.refresh_pending??null;receipt.known_batches=manifests.length;receipt.completed_batches=manifests.filter(m=>completed.some(x=>x.BatchId===m.batch_id)).length;
  receipt.views=await ensurePhiduViews(native,b);receipt.complete=!source.refresh_pending&&receipt.known_batches===receipt.completed_batches;
  if(receipt.complete)fs.writeFileSync(root+'/native-state.json',JSON.stringify({dataset_id:dataset,at:new Date().toISOString(),completed_batches:manifests.map(m=>m.batch_id)},null,2),{mode:0o600});
 }catch(e){receipt.complete=false;receipt.error=e.message;receipt.details=e.details??null;const hold=nativeThrottleHold(e.details);if(hold)fs.writeFileSync(root+'/throttle-state.json',JSON.stringify(hold),{mode:0o600});throw e;}
 finally {
  try {
   fs.writeFileSync(root+'/worker-receipt-'+Date.now()+'.json',JSON.stringify(receipt,null,2),{flag:'wx',mode:0o600});
  } finally {
   fs.closeSync(fd);
   const owner=JSON.parse(fs.readFileSync(lock));
   if(owner.pid!==token.pid||owner.token!==token.token)throw Error('WORKER_LOCK_OWNER_CHANGED');
   fs.unlinkSync(lock);
  }
 }
}
