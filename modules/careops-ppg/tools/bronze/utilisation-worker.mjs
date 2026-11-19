// SPDX-License-Identifier: Apache-2.0
// Stateless implementation, invoked by two literal entry points. No common queue.
import fs from 'node:fs';
import path from 'node:path';
import {randomUUID} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import {connect,sha,quote} from './sharepoint-client.mjs';
import {nativeThrottleHold,throttlePending} from './reconcile.mjs';
import {ensureUtilisationViews} from './utilisation-views.mjs';

const ordered=x=>Array.isArray(x)?x.map(ordered):x&&typeof x==='object'?Object.fromEntries(Object.keys(x).sort().map(k=>[k,ordered(x[k])])):x;
const canonical=x=>JSON.stringify(ordered(x));
const hash=x=>sha(Buffer.from(canonical(x)));
const hex=x=>typeof x==='string'&&/^[a-f0-9]{64}$/.test(x);
export function selectedBatch(entry,resource,pending){
 return !pending&&entry&&canonical(entry.resource)===canonical(resource)&&hex(entry.prepared?.batch_id)?entry.prepared.batch_id:undefined;
}
export function scope(dataset){
 const label={mbs_item_monthly:'MBS',pbs_item_monthly:'PBS'}[dataset];
 if(!label)throw Error('EXACT_UTILISATION_DATASET_REQUIRED');
 return {label,titles:['Bronze '+label+' Item Batches','Bronze '+label+' Item Files'],
  dataRoot:(process.env.BRONZE_DATA_ROOT || '.local/ppg-bronze-intake-20261106') + '/'+dataset,
  sourcePrefix:'https://data.gov.au/data/dataset/c8cee0b0-7b3a-4555-9bbb-f2acc0e4182b/resource/'};
}

export function validateCapture(capture,dataset,folder){
 const s=scope(dataset),r=JSON.parse(capture.ResourceJson);
 if(!hex(capture.BatchId)||!hex(capture.CaptureSHA256)||!hex(capture.MetadataSHA256)
  ||capture.SourceKey!=='original:'+capture.BatchId
  ||capture.CapturePath!==folder+'/original-'+capture.BatchId+'.csv.source'
  ||!Number.isSafeInteger(capture.CaptureByteCount)||capture.CaptureByteCount<=0||capture.CaptureByteCount>67108864
  ||!Number.isSafeInteger(capture.RecordCount)||capture.RecordCount<=0
  ||r.id!==capture.ResourceId||r.url!==capture.SourceLink
  ||!new RegExp('^.+ - '+s.label+' Item Data\\s*$').test(r.name)||String(r.format).toUpperCase()!=='CSV'
  ||!capture.SourceLink.startsWith(s.sourcePrefix+r.id+'/download/')||!capture.SourceLink.endsWith('.csv'))throw Error('CAPTURE_SCOPE_DRIFT');
 return r;
}

export async function run(dataset){
 const s=scope(dataset),args=process.argv.slice(2),index=args.indexOf('--binding');
 if(index<0||!args[index+1])throw Error('PRIVATE_BINDING_REQUIRED');
 const file=path.resolve(args[index+1]),b=JSON.parse(fs.readFileSync(file)),root=path.dirname(file);
 const contractFile='config/bronze/'+dataset+'.json',contract=JSON.parse(fs.readFileSync(contractFile));
 if(b.datasetId!==dataset||canonical(b.titles)!==canonical(s.titles)||b.dataRoot!==s.dataRoot
  ||sha(fs.readFileSync(contractFile))!==b.contractSHA256)throw Error('EXACT_SOURCE_AND_STORE_PINS_REQUIRED');
 if(execFileSync('.venv/bin/python',['--version'],{encoding:'utf8'}).trim()!=='Python '+fs.readFileSync('.python-version','utf8').trim())throw Error('PYTHON_PIN_MISMATCH');
 const lock=root+'/worker.lock',token={pid:process.pid,token:randomUUID(),at:new Date().toISOString()},fd=fs.openSync(lock,'wx',0o600);
 fs.writeSync(fd,JSON.stringify(token));fs.fsyncSync(fd);
 const receipt={at:new Date().toISOString(),dataset_id:dataset,staged:[],captures:[],complete:false};
 const write=(name,value)=>fs.writeFileSync(root+'/'+name,JSON.stringify(value,null,2)+'\n',{flag:'wx',mode:0o600});
 try{
  const hold=fs.existsSync(root+'/throttle-state.json')?JSON.parse(fs.readFileSync(root+'/throttle-state.json')):null;
  if(throttlePending(hold)){receipt.deferred=true;receipt.throttle=hold;return;}
  const stageOnly=args.includes('--stage-originals');
  if(!stageOnly||b.flowId)receipt.flowPreflight=JSON.parse(execFileSync(process.execPath,['scripts/ppg_bronze_flow_preflight.mjs',file],{encoding:'utf8',timeout:90000}));
  const c=await connect(b),folder=b.objects.files.path,control="lists(guid'"+b.objects.batches.id+"')";
  if(Object.keys(b.objects).sort().join(',')!=='batches,files'||b.objects.batches.id===b.objects.files.id)throw Error('DISTINCT_PRODUCT_STORES_REQUIRED');
  for(const[key,title]of[['batches',s.titles[0]],['files',s.titles[1]]]){
   const obj=b.objects[key];if(obj.title!==title||!/^[a-f0-9-]{36}$/i.test(obj.id))throw Error('STORE_BINDING_DRIFT');
   const native=await c.get("lists(guid'"+obj.id+"')?$select=Id,Title,RootFolder/ServerRelativeUrl&$expand=RootFolder");
   if(native.Id!==obj.id||native.Title!==title||native.RootFolder.ServerRelativeUrl!==obj.path)throw Error('NATIVE_STORE_DRIFT');
   await c.effects(obj.id);
  }
  const route=name=>"GetFileByServerRelativePath(decodedurl='"+quote(folder+'/'+name)+"')";
  async function getFile(name){
   let before;try{before=await c.get(route(name)+'?$select=UniqueId,Length,ETag,ServerRelativeUrl');}catch(e){if(e.details?.status===404)return null;throw e;}
   const bytes=await c.get(route(name)+'/$value',{binary:true}),after=await c.get(route(name)+'?$select=UniqueId,Length,ETag,ServerRelativeUrl');
   if(!before.UniqueId||!before.ETag||before.UniqueId!==after.UniqueId||before.ETag!==after.ETag||Number(after.Length)!==bytes.length)throw Error('UNSTABLE_FILE_READ');
   return {bytes,pin:after};
  }
  async function ensureFile(name,bytes,allowCreate=true){
   let found=await getFile(name),created=false;
   if(!found){if(!allowCreate)throw Error('COMPLETE_REPLAY_FILE_MISSING');await c.req('POST',"GetFolderByServerRelativePath(decodedurl='"+quote(folder)+"')/Files/AddUsingPath(decodedurl='"+quote(name)+"',overwrite=false)",bytes);created=true;found=await getFile(name);}
   if(!found||sha(found.bytes)!==sha(bytes))throw Error('NATIVE_FILE_HASH_DRIFT');
   return {path:folder+'/'+name,sha256:sha(bytes),bytes:bytes.length,pin:found.pin,created};
  }
  const python=extra=>{
   const stdout=execFileSync('.venv/bin/python',['scripts/ppg_bronze_'+dataset+'.py','--output',b.dataRoot,...extra],{encoding:'utf8',timeout:1800000,maxBuffer:8000000});
   return JSON.parse(stdout.trim().split('\n').at(-1));
  };
  let acquire=args.includes('--acquire-now');
  if(args.includes('--acquire')){
   const now=new Date(),day=new Intl.DateTimeFormat('en-CA',{timeZone:'Australia/Brisbane',year:'numeric',month:'2-digit',day:'2-digit'}).format(now),hour=Number(new Intl.DateTimeFormat('en-GB',{timeZone:'Australia/Brisbane',hour:'2-digit',hourCycle:'h23'}).format(now));
   const saved=fs.existsSync(root+'/acquisition-state.json')?JSON.parse(fs.readFileSync(root+'/acquisition-state.json')):{};
   if(hour>=7&&saved.day!==day){acquire=true;fs.writeFileSync(root+'/acquisition-state.json',JSON.stringify({day,attemptedAt:now.toISOString()}),{mode:0o600});}
  }
  if(acquire){const inventory=python([]);if(inventory.status!=='all_selected_resources_prepared_local'||inventory.dataset_id!==dataset||inventory.native_verified!==false)throw Error('FULL_RESOURCE_PREPARATION_REQUIRED');receipt.acquisition=inventory;}
  // Resume staging every locally qualified resource, including after an uncertain
  // upload/create. Each immutable control identity is looked up before any send.
  const state=JSON.parse(fs.readFileSync(b.dataRoot+'/state/acquisition.json'));
  if(state.dataset_id!==dataset)throw Error('INDEPENDENT_SOURCE_STATE_REQUIRED');
  const selected=state.selected_resources??Object.fromEntries(Object.entries(state.resources).map(([k,v])=>[k,v.resource]));
  const stagingPath=root+'/staged-resources.json',bindingHash=hash({dataset,objects:b.objects});
  const staging=fs.existsSync(stagingPath)?JSON.parse(fs.readFileSync(stagingPath)):{bindingHash,batches:{}};
  if(staging.bindingHash!==bindingHash)throw Error('STAGING_BINDING_DRIFT');
  const metadataProof=new Map();
  for(const resource of Object.values(selected)){
   const entry=state.resources[resource.id];if(!entry){receipt.incomplete_resource=resource.id;continue;}
   if(!selectedBatch(entry,resource,state.pending_resources?.[resource.id])){receipt.incomplete_resource=resource.id;continue;}
   const m=JSON.parse(fs.readFileSync(entry.prepared.manifest));
   if(m.dataset_id!==dataset||m.batch_id!==entry.prepared.batch_id||m.row_count!==entry.prepared.row_count||canonical(m.resource)!==canonical(resource)||m.native_verified!==false
    ||m.contract_sha256!==hash(contract)||m.batch_id!==hash([hash(contract),resource,m.source_sha256]))throw Error('LOCAL_PREPARED_RESOURCE_DRIFT');
   const staged=staging.batches[m.batch_id];
   if(staged){if(staged.source_sha256!==m.source_sha256||staged.resource_id!==resource.id)throw Error('CACHED_STAGING_IDENTITY_DRIFT');if(!stageOnly&&!acquire)continue;}
   const raw=fs.readFileSync(entry.prepared.original);if(sha(raw)!==m.source_sha256)throw Error('LOCAL_ORIGINAL_DRIFT');
   if(!entry.prepared.manifest.startsWith(b.dataRoot+'/batches/'+m.batch_id+'/')||!entry.prepared.original.startsWith(b.dataRoot+'/originals/'+m.source_sha256+'/'))throw Error('LOCAL_SOURCE_PATH_DRIFT');
   const key='original:'+m.batch_id,prior=await c.all(control+'/items?$filter='+encodeURIComponent("SourceKey eq '"+key+"'"));
   if(prior.length>1)throw Error('CONTROL_IDENTITY_DRIFT');
   const alreadyComplete=prior[0]?.ProcessingState==='Complete';
   const metadata=fs.readFileSync(b.dataRoot+'/metadata/'+entry.metadata_sha256+'.json');
   if(sha(metadata)!==entry.metadata_sha256)throw Error('SOURCE_METADATA_DRIFT');
   let metadataFile=metadataProof.get(entry.metadata_sha256);
   if(!metadataFile){metadataFile=await ensureFile('metadata-'+entry.metadata_sha256+'.json.source',metadata,!(alreadyComplete&&prior[0].MetadataSHA256===entry.metadata_sha256));metadataProof.set(entry.metadata_sha256,metadataFile);}
   else metadataFile={...metadataFile,created:false};
   const original=await ensureFile('original-'+m.batch_id+'.csv.source',raw,!alreadyComplete);
   const fields={Title:s.label+' item-data original: '+resource.name,SourceKey:key,CaptureSHA256:m.source_sha256,
    CapturePath:original.path,CaptureFileId:original.pin.UniqueId,CaptureByteCount:raw.length,RecordCount:m.row_count,
    SourceLink:m.source_url,BatchId:m.batch_id,ResourceJson:canonical(resource),ResourceId:resource.id,MetadataSHA256:entry.metadata_sha256};
   validateCapture(fields,dataset,folder);
   if(prior.length){
    // Metadata package can change independently of this resource revision. Keep
    // the original control's discovery binding; every new package is retained.
    for(const[k,v]of Object.entries(fields))if(!['Title','MetadataSHA256'].includes(k)&&prior[0][k]!==v)throw Error('EXISTING_CONTROL_FIELD_DRIFT_'+k);
    if(!['Acquired','CapturedAwaitingBronzeWorker','Complete'].includes(prior[0].ProcessingState))throw Error('CONTROL_STATE_HOLD');
   }else await c.req('POST',control+'/items',{...fields,ObservedAt:entry.http.revalidation?.retrieved_at??entry.http.retrieved_at??new Date().toISOString(),ProcessingState:'Acquired'});
   const after=await c.all(control+'/items?$filter='+encodeURIComponent("SourceKey eq '"+key+"'"));
   if(after.length!==1)throw Error('CONTROL_CREATE_READBACK');
   validateCapture(after[0],dataset,folder);
   for(const[k,v]of Object.entries(fields))if(!['Title','MetadataSHA256'].includes(k)&&after[0][k]!==v)throw Error('CONTROL_FIELD_READBACK_'+k);
   staging.batches[m.batch_id]={resource_id:resource.id,control:after[0].ID,source_sha256:m.source_sha256};
   fs.writeFileSync(stagingPath,JSON.stringify(staging,null,2),{mode:0o600});
   receipt.staged.push({resource_id:resource.id,batch_id:m.batch_id,rows:m.row_count,control_created:!prior.length,original_created:original.created,metadata_created:metadataFile.created});
   console.log(JSON.stringify(receipt.staged.at(-1)));
  }
  if(stageOnly){receipt.stagingComplete=!receipt.incomplete_resource;return;}
  async function deliver(capture,commit){
   const resource=validateCapture(capture,dataset,folder),raw=await getFile('original-'+capture.BatchId+'.csv.source');
   if(!raw||sha(raw.bytes)!==capture.CaptureSHA256||raw.pin.UniqueId!==capture.CaptureFileId||raw.bytes.length!==capture.CaptureByteCount)throw Error('ORIGINAL_IDENTITY_DRIFT');
   const metadata=await getFile('metadata-'+capture.MetadataSHA256+'.json.source');
   if(!metadata||sha(metadata.bytes)!==capture.MetadataSHA256)throw Error('NATIVE_DISCOVERY_DRIFT');
   const recovery=b.dataRoot+'/recovery';fs.mkdirSync(recovery,{recursive:true,mode:0o700});
   const filename=decodeURIComponent(new URL(capture.SourceLink).pathname.split('/').at(-1));
   if(!filename||filename.includes('/')||filename.includes('\\')||filename==='.'||filename==='..')throw Error('SOURCE_FILENAME_SCOPE');
   const originalDir=b.dataRoot+'/originals/'+capture.CaptureSHA256;fs.mkdirSync(originalDir,{recursive:true,mode:0o700});
   const local=originalDir+'/'+filename,descriptor=recovery+'/'+capture.BatchId+'.resource.json';
   for(const[p,bytes]of[[local,raw.bytes],[descriptor,Buffer.from(canonical(resource))]]){
    if(fs.existsSync(p)){if(sha(fs.readFileSync(p))!==sha(bytes))throw Error('LOCAL_RECOVERY_DRIFT');}
    else fs.writeFileSync(p,bytes,{flag:'wx',mode:0o600});
   }
   const output=python(['--capture',local,'--resource',descriptor]),m=JSON.parse(fs.readFileSync(output.manifest)),dir=path.dirname(output.manifest);
   if(m.batch_id!==capture.BatchId||m.dataset_id!==dataset||m.source_sha256!==capture.CaptureSHA256||m.row_count!==capture.RecordCount||m.native_verified!==false)throw Error('PREPARED_SOURCE_DRIFT');
   const files={};let creates=0;
   for(const[name,hash]of Object.entries(m.artifacts)){
    if(!['records.parquet','context.parquet','csv-context.json'].includes(name))throw Error('UNQUALIFIED_ARTIFACT');
    const bytes=fs.readFileSync(dir+'/'+name);if(sha(bytes)!==hash)throw Error('LOCAL_ARTIFACT_DRIFT');
    const stored=await ensureFile(m.batch_id+'.'+name,bytes,commit);creates+=stored.created?1:0;
    files[name]={path:stored.path,sha256:stored.sha256,bytes:stored.bytes};
   }
   if(Object.keys(files).length!==3)throw Error('ALL_ARTIFACTS_REQUIRED');
   const manifest={dataset_id:dataset,batch_id:m.batch_id,status:'complete',native_verified:true,
    resource:m.resource,source_sha256:m.source_sha256,source_url:m.source_url,source_filename:m.source_filename,
    row_count:m.row_count,context_records:m.context_records,contract_sha256:m.contract_sha256,schema_version:m.schema_version,
    original:{path:capture.CapturePath,sha256:m.source_sha256,bytes:raw.bytes.length},
    source_metadata:{path:metadata.pin.ServerRelativeUrl,sha256:capture.MetadataSHA256,bytes:metadata.bytes.length},
    artifacts:files,licence:m.licence,attribution:m.attribution};
   const name=m.batch_id+'.manifest.json',old=await getFile(name);
   if(old){if(canonical(JSON.parse(old.bytes))!==canonical(manifest))throw Error('IMMUTABLE_MANIFEST_DRIFT');}
   else{if(!commit)throw Error('COMPLETE_REPLAY_MANIFEST_MISSING');await ensureFile(name,Buffer.from(JSON.stringify(manifest,null,2)+'\n'));creates++;}
   const uri=control+'/items('+capture.ID+')',pre=await c.get(uri,{headers:{Accept:'application/json;odata=verbose'}}),item=pre.d??pre;
   for(const k of ['SourceKey','CaptureSHA256','CapturePath','CaptureFileId','CaptureByteCount','RecordCount','SourceLink','BatchId','ResourceJson','ResourceId','MetadataSHA256'])if(item[k]!==capture[k])throw Error('CONTROL_PREIMAGE_DRIFT_'+k);
   if(commit){
    if(item.ProcessingState!=='CapturedAwaitingBronzeWorker'||!item.__metadata?.etag)throw Error('ADMITTED_PREIMAGE_REQUIRED');
    await c.req('POST',uri,{ProcessingState:'Complete',ManifestPath:folder+'/'+name,ParquetPath:files['records.parquet'].path,CompletedAt:new Date().toISOString()},{headers:{'X-HTTP-Method':'MERGE','IF-MATCH':item.__metadata.etag}});
    const after=await c.get(uri);if(after.ProcessingState!=='Complete'||after.BatchId!==m.batch_id||after.ManifestPath!==folder+'/'+name||after.ParquetPath!==files['records.parquet'].path)throw Error('COMPLETE_CHECKPOINT_READBACK');
   }else if(item.ProcessingState!=='Complete'||item.ManifestPath!==folder+'/'+name||item.ParquetPath!==files['records.parquet'].path)throw Error('COMPLETE_REPLAY_PREIMAGE_REQUIRED');
   return {capture:capture.ID,resource_id:resource.id,batch_id:m.batch_id,rows:m.row_count,artifact_creates:creates,verified:true,checkpoint:commit?'Complete':'UnchangedComplete'};
  }
  const ready=await c.all(control+'/items?$filter='+encodeURIComponent("ProcessingState eq 'CapturedAwaitingBronzeWorker'")+'&$orderby=ID asc');
  for(const capture of ready){const result=await deliver(capture,true);receipt.captures.push(result);console.log(JSON.stringify(result));}
  if(args.includes('--verify-all')){
   receipt.replays=[];
   const completed=await c.all(control+'/items?$filter='+encodeURIComponent("ProcessingState eq 'Complete'")+'&$orderby=ID asc');
   if(!completed.length)throw Error('NO_COMPLETE_BATCHES_TO_VERIFY');
   for(const capture of completed){const result=await deliver(capture,false);receipt.replays.push(result);console.log(JSON.stringify(result));}
  }
  const all=await c.all(control+'/items?$filter='+encodeURIComponent("ProcessingState eq 'Complete'"));
  for(const capture of all)validateCapture(capture,dataset,folder);
  if(new Set(all.map(x=>x.SourceKey)).size!==all.length)throw Error('COMPLETE_CONTROL_DUPLICATE_IDENTITY');
  for(const resource of Object.values(selected)){
   const entry=state.resources[resource.id],batch=selectedBatch(entry,resource,state.pending_resources?.[resource.id]);
   const matches=all.filter(x=>x.BatchId===batch);
   if(matches.length>1)throw Error('COMPLETE_BATCH_IDENTITY_DRIFT');
   if(matches.length&&(matches[0].RecordCount!==entry.prepared.row_count||matches[0].ResourceId!==resource.id
    ||matches[0].CaptureSHA256!==entry.http.sha256||canonical(JSON.parse(matches[0].ResourceJson))!==canonical(resource)))throw Error('COMPLETE_SOURCE_CHECKPOINT_DRIFT');
  }
  const current=Object.values(selected).map(r=>selectedBatch(state.resources[r.id],r,state.pending_resources?.[r.id]));
  const complete=new Set(all.map(x=>x.BatchId));
  receipt.refresh_pending=state.refresh_pending??null;
  receipt.complete=!state.refresh_pending&&!receipt.incomplete_resource&&current.every(id=>hex(id)&&complete.has(id));
  receipt.selected_resources=current.length;receipt.completed_resources=current.filter(id=>complete.has(id)).length;
  receipt.views=await ensureUtilisationViews(c,b);
  if(receipt.complete)fs.writeFileSync(root+'/native-state.json',JSON.stringify({at:new Date().toISOString(),dataset_id:dataset,resources:Object.fromEntries(Object.values(selected).map(r=>[r.id,state.resources[r.id].prepared.batch_id]))},null,2),{mode:0o600});
 }catch(e){receipt.complete=false;receipt.error=e.message;receipt.details=e.details??null;const hold=nativeThrottleHold(e.details);if(hold)fs.writeFileSync(root+'/throttle-state.json',JSON.stringify(hold),{mode:0o600});throw e;}
 finally{
  write('worker-receipt-'+Date.now()+'.json',receipt);fs.closeSync(fd);
  const owner=JSON.parse(fs.readFileSync(lock));if(owner.token!==token.token||owner.pid!==process.pid)throw Error('WORKER_LOCK_OWNER_CHANGED');fs.unlinkSync(lock);
 }
}
