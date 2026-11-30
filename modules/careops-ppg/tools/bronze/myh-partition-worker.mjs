// SPDX-License-Identifier: Apache-2.0
// Full original-response/Parquet/List delivery; one literal caller and private state.
import fs from 'node:fs';import path from 'node:path';import{randomUUID}from 'node:crypto';import{execFileSync}from 'node:child_process';
import{connect,sha,quote}from './sharepoint-client.mjs';import{partitionScope,canonical,hash}from './myh-partition-scope.mjs';
import{partitionFiles}from './myh-partition-files.mjs';import{stageIndex,validateControl}from './myh-partition-stage.mjs';
import{loadRows,reconcileRows}from './myh-partition-rows.mjs';import{publishCompleteView}from './complete-view.mjs';import{ensurePartitionViews}from './myh-partition-views.mjs';
import{nativeThrottleHold,throttlePending}from './reconcile.mjs';
const hex=x=>typeof x==='string'&&/^[a-f0-9]{64}$/.test(x);
export async function run(dataset){
 const s=partitionScope(dataset),args=process.argv.slice(2),i=args.indexOf('--binding');if(i<0||!args[i+1])throw Error('PRIVATE_BINDING_REQUIRED');
 const file=path.resolve(args[i+1]),b=JSON.parse(fs.readFileSync(file)),root=path.dirname(file),c=s.c;
 if(b.datasetId!==dataset||b.dataRoot!==s.dataRoot||b.artifactRoot!==s.artifactRoot||b.contractSHA256!==sha(fs.readFileSync(s.contractFile))||canonical(b.titles)!==canonical(s.titles)||Object.keys(b.objects??{}).sort().join(',')!=='batches,files,rows'||new Set(Object.values(b.objects).map(o=>o.id)).size!==3)throw Error('EXACT_OWNED_DATASET_BINDING_REQUIRED');
 if(execFileSync(s.python,['--version'],{encoding:'utf8'}).trim()!=='Python '+fs.readFileSync('.python-version','utf8').trim())throw Error('PYTHON_PIN_MISMATCH');
 const token={pid:process.pid,token:randomUUID()},lock=root+'/worker.lock',fd=fs.openSync(lock,'wx',0o600);fs.writeSync(fd,JSON.stringify(token));fs.fsyncSync(fd);
 const receipt={at:new Date().toISOString(),dataset_id:dataset,captures:[],complete:false};
 try{
  const hold=fs.existsSync(root+'/throttle-state.json')?JSON.parse(fs.readFileSync(root+'/throttle-state.json')):null;if(throttlePending(hold)){receipt.deferred=true;return;}
  const stageOnly=args.includes('--stage-originals');
  if(!stageOnly||b.flowId)receipt.flowPreflight=JSON.parse(execFileSync(process.execPath,['scripts/ppg_bronze_flow_preflight.mjs',file],{encoding:'utf8',timeout:90000}));
  const native=await connect(b),folder=b.objects.files.path,control="lists(guid'"+b.objects.batches.id+"')",files=partitionFiles(native,folder);
  for(const[k,title]of[['rows',s.titles[0]],['batches',s.titles[1]],['files',s.titles[2]]]){
   const object=b.objects[k],found=await native.get("lists(guid'"+object.id+"')?$select=Id,Title,RootFolder/ServerRelativeUrl&$expand=RootFolder");
   if(object.title!==title||found.Id!==object.id||found.Title!==title||found.RootFolder.ServerRelativeUrl!==object.path)throw Error('NATIVE_OBJECT_SCOPE_DRIFT');await native.effects(object.id);
  }
  let acquire=args.includes('--acquire-now');
  if(args.includes('--acquire')){
   const now=new Date(),day=new Intl.DateTimeFormat('en-CA',{timeZone:'Australia/Brisbane',year:'numeric',month:'2-digit',day:'2-digit'}).format(now),hour=Number(new Intl.DateTimeFormat('en-GB',{timeZone:'Australia/Brisbane',hour:'2-digit',hourCycle:'h23'}).format(now)),previous=fs.existsSync(root+'/acquisition-state.json')?JSON.parse(fs.readFileSync(root+'/acquisition-state.json')):{};
   if(hour>=7&&previous.day!==day){acquire=true;fs.writeFileSync(root+'/acquisition-state.json',JSON.stringify({day,attemptedAt:now.toISOString()}),{mode:0o600});}
  }
  if(acquire){const out=fs.openSync(root+'/acquisition.stdout','a',0o600),err=fs.openSync(root+'/acquisition.stderr','a',0o600);try{execFileSync(s.python,['scripts/ppg_bronze_'+dataset+'.py','--output',b.dataRoot],{stdio:['ignore',out,err],timeout:1800000});}finally{fs.closeSync(out);fs.closeSync(err);}}
  const plans=new Map(),manifests=new Map();
  function bundle(mfile,capture){
   const extra=capture?['--capture-receipt',capture]:[],plan=JSON.parse(execFileSync(s.python,['scripts/ppg_bronze_aihw_native_bundle.py','--contract',s.contractFile,'--manifest',mfile,'--source-root',b.dataRoot,'--artifact-root',b.artifactRoot,...extra],{encoding:'utf8',timeout:1800000,maxBuffer:8000000}));
   const old=plans.get(plan.capture_key);if(old&&canonical({...old,receipt_kind:null})!==canonical({...plan,receipt_kind:null}))throw Error('CAPTURE_PLAN_IDENTITY_DRIFT');plans.set(plan.capture_key,plan);return plan;
  }
  for(const entry of fs.readdirSync(b.artifactRoot+'/batches',{withFileTypes:true}))if(entry.isDirectory()&&hex(entry.name)){
   const mfile=b.artifactRoot+'/batches/'+entry.name+'/manifest.json',m=JSON.parse(fs.readFileSync(mfile));if(m.dataset_id!==dataset||m.contract_sha256!==hash(c))throw Error('UNKNOWN_LOCAL_SOURCE_CONTRACT');manifests.set(m.batch_id,{m,mfile});bundle(mfile);
  }
  for(const name of fs.readdirSync(b.dataRoot+'/captures').filter(n=>n.endsWith('.json'))){
   const capture=b.dataRoot+'/captures/'+name,value=JSON.parse(fs.readFileSync(capture));if(!value.partition_originals||!value.source_snapshot)throw Error('UNQUALIFIED_CAPTURE_RECEIPT');const m=manifests.get(value.prepared.batch_id);if(!m)throw Error('UNKNOWN_CAPTURE_BATCH');bundle(m.mfile,capture);
  }
  if(!plans.size||!Array.isArray(b.requiredBatchIds)||!b.requiredBatchIds.length||b.requiredBatchIds.some(id=>!manifests.has(id)))throw Error('ALL_INITIAL_SOURCE_BATCHES_REQUIRED');
  if(!Array.isArray(b.requiredCaptureKeys)||!b.requiredCaptureKeys.length||b.requiredCaptureKeys.some(k=>!plans.has(k)))throw Error('ALL_INITIAL_CAPTURE_RECEIPTS_REQUIRED');
  const currentSource=JSON.parse(fs.readFileSync(b.dataRoot+'/state/acquisition.json'));
  if(currentSource.capture?.partition_originals&&!fs.existsSync(b.dataRoot+'/captures/'+currentSource.capture.session_id+'.json'))throw Error('CURRENT_SOURCE_CAPTURE_RECEIPT_MISSING');
  const captures=await native.all(control+'/items?$orderby=ID'),known=new Map();
  for(const capture of captures){if(!hex(capture.CaptureKey)||known.has(capture.CaptureKey)||!plans.has(capture.CaptureKey))throw Error('UNKNOWN_OR_DUPLICATE_NATIVE_CAPTURE');known.set(capture.CaptureKey,capture);}
  const completeBatches=new Set(),staged=new Map();
  // Freeze existing Complete originals before any new create. Missing history holds.
  for(const capture of captures.filter(x=>x.ProcessingState==='Complete')){
   const plan=plans.get(capture.CaptureKey),value=await stageIndex(files,b,c,plan,{allowCreate:false});validateControl(capture,value);staged.set(plan.capture_key,value);completeBatches.add(plan.batch_id);
  }
  for(const plan of plans.values()){
   let capture=known.get(plan.capture_key),value=staged.get(plan.capture_key);
   if(!value)value=await stageIndex(files,b,c,plan,{allowCreate:capture?.ProcessingState!=='Complete'});staged.set(plan.capture_key,value);
   if(!capture){await native.req('POST',control+'/items',{Title:c.measure_code+' complete-source response index',...value.fields,ObservedAt:new Date(plan.originals.at(-1).http.retrieved_at).toISOString(),ProcessingState:'Acquired'});
    const found=await native.all(control+'/items?$filter='+encodeURIComponent("SourceKey eq '"+value.fields.SourceKey+"'"));if(found.length!==1)throw Error('CAPTURE_CREATE_READBACK');capture=found[0];known.set(plan.capture_key,capture);}
   validateControl(capture,value);
  }
  if(stageOnly){receipt.stagingComplete=true;receipt.capture_indexes=plans.size;return;}
  async function deliver(capture,plan,value){
   const {m,mfile}=manifests.get(plan.batch_id),dir=path.dirname(mfile),wasComplete=capture.ProcessingState==='Complete',allowCreate=!completeBatches.has(plan.batch_id);
   const rowState=root+'/delivery-state-'+plan.capture_key+'.json',progress={capture_key:plan.capture_key,batch_id:plan.batch_id,complete:false};
   const save=()=>fs.writeFileSync(rowState,JSON.stringify(progress,null,2),{mode:0o600});save();
   const batchFolder=await files.ensureFolder(plan.batch_id,allowCreate),stored={};
   for(const name of ['records.parquet','source-context.json']){const bytes=fs.readFileSync(dir+'/'+name);if(sha(bytes)!==m.artifacts[name])throw Error('LOCAL_ARTIFACT_DRIFT');const x=await files.ensureFile(plan.batch_id+'/'+name,bytes,allowCreate);stored[name]={path:x.path,sha256:x.sha256,bytes:x.bytes};}
   progress.originals='verified';progress.parquet='verified';save();
   const desired=loadRows(dir+'/sharepoint-rows.jsonl',c,m),rows=await reconcileRows(native,b,desired,root,{allowCreate,pauseMs:b.listWritePauseMs??15000,onStage:async state=>{progress.sharepoint_list=state;save();}});
   const expected={dataset_id:dataset,batch_id:plan.batch_id,capture_key:plan.capture_key,source_url:c.endpoint,source_version:m.source_version,schema_version:m.schema_version,contract_sha256:hash(c),row_count:m.row_count,status:'complete',native_verified:true,source_index:value.indexFile,publisher_originals:value.index.publisher_originals,parquet:stored['records.parquet'],source_context:stored['source-context.json'],sharepoint_list:{id:rows.id,verified_rows:rows.verified_rows},attribution:c.attribution,licence_status:c.licence_status};
   const name='capture-'+plan.capture_key+'.manifest.json.source',old=await files.getFile(name);
   if(old){if(canonical(JSON.parse(old.bytes))!==canonical(expected))throw Error('IMMUTABLE_NATIVE_MANIFEST_DRIFT');}else{if(wasComplete)throw Error('COMPLETE_MANIFEST_MISSING');await files.ensureFile(name,Buffer.from(JSON.stringify(expected,null,2)+'\n'),true);}
   const uri=control+'/items('+capture.ID+')',raw=await native.get(uri,{headers:{Accept:'application/json;odata=verbose'}}),pre=raw.d??raw;validateControl(pre,value);
   if(!wasComplete){if(pre.ProcessingState!=='CapturedAwaitingBronzeWorker'||!pre.__metadata?.etag)throw Error('ADMITTED_ETAG_PREIMAGE_REQUIRED');await native.req('POST',uri,{ProcessingState:'Complete',ManifestPath:folder+'/'+name,ParquetPath:batchFolder+'/records.parquet',CompletedAt:new Date().toISOString()},{headers:{'X-HTTP-Method':'MERGE','IF-MATCH':pre.__metadata.etag}});}
   const after=await native.get(uri);validateControl(after,value);if(after.ProcessingState!=='Complete'||after.ManifestPath!==folder+'/'+name||after.ParquetPath!==batchFolder+'/records.parquet')throw Error('COMPLETE_CHECKPOINT_READBACK');
   completeBatches.add(plan.batch_id);progress.complete=true;save();return {capture_key:plan.capture_key,batch_id:plan.batch_id,readback:rows.verified_rows,created:rows.created};
  }
  for(const plan of plans.values()){const capture=known.get(plan.capture_key);if(capture.ProcessingState==='CapturedAwaitingBronzeWorker'||capture.ProcessingState==='Complete'&&args.includes('--verify-all'))receipt.captures.push(await deliver(capture,plan,staged.get(plan.capture_key)));}
  const completed=await native.all(control+'/items?$filter='+encodeURIComponent("ProcessingState eq 'Complete'")),done=new Set(completed.map(x=>x.CaptureKey)),source=JSON.parse(fs.readFileSync(b.dataRoot+'/state/acquisition.json'));
  if(done.size!==completed.length||completed.some(x=>!plans.has(x.CaptureKey)))throw Error('COMPLETE_CAPTURE_IDENTITY_DRIFT');
  for(const capture of completed)validateControl(capture,staged.get(capture.CaptureKey));
  receipt.views=await ensurePartitionViews(native,b);receipt.consumerView=await publishCompleteView(native,b);receipt.known_captures=plans.size;receipt.completed_captures=done.size;receipt.refresh_pending=source.refresh_pending??null;
  receipt.complete=!source.refresh_pending&&[...plans.keys()].every(k=>done.has(k));if(receipt.complete)fs.writeFileSync(root+'/native-state.json',JSON.stringify({dataset_id:dataset,at:new Date().toISOString(),capture_keys:[...plans.keys()]},null,2),{mode:0o600});
 }catch(error){receipt.error=error.message;receipt.details=error.details??null;const hold=nativeThrottleHold(error.details);if(hold)fs.writeFileSync(root+'/throttle-state.json',JSON.stringify(hold),{mode:0o600});throw error;}
 finally {
  try {
   fs.writeFileSync(root+'/worker-receipt-'+Date.now()+'.json',JSON.stringify(receipt,null,2),{flag:'wx',mode:0o600});
  } finally {
   fs.closeSync(fd);
   const owner=JSON.parse(fs.readFileSync(lock));
   if(owner.pid!==process.pid||owner.token!==token.token)throw Error('WORKER_LOCK_OWNER_CHANGED');
   fs.unlinkSync(lock);
  }
 }
}
