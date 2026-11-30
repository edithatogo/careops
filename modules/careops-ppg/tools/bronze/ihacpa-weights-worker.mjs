// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';import path from 'node:path';import{randomUUID}from 'node:crypto';import{execFileSync}from 'node:child_process';
import{connect,sha,quote}from './sharepoint-client.mjs';
import{nativeThrottleHold,throttlePending}from './reconcile.mjs';
import{weightScope}from './ihacpa-weights-scope.mjs';
import{reconcileWeights}from './ihacpa-weights-rows.mjs';
import{ensurePhiduViews}from './phidu-views.mjs';
import{completeBatchQuery,normalizedQuery}from './complete-view.mjs';
const ordered=x=>Array.isArray(x)?x.map(ordered):x&&typeof x==='object'?Object.fromEntries(Object.keys(x).sort().map(k=>[k,ordered(x[k])])):x;
const canonical=x=>JSON.stringify(ordered(x)),hash=x=>sha(Buffer.from(canonical(x))),hex=x=>typeof x==='string'&&/^[a-f0-9]{64}$/.test(x);
export function validatePrepared(m,c){
 if(m.dataset_id!==c.dataset_id||m.contract_sha256!==hash(c)||m.batch_id!==hash([c,m.source_sha256])||!hex(m.source_sha256)||m.source_url!==c.download_url||m.source_sheet!==c.data_sheet||m.financial_year!==c.financial_year||m.classification!==c.classification||m.status!=='prepared_local'||m.native_verified!==false||canonical(m.licence)!==canonical(c.licence)||!Number.isSafeInteger(m.row_count)||m.row_count<1||!Number.isSafeInteger(m.context_cells)||m.context_cells<1||m.macros_executed!==false||m.formulas_executed!==false||m.external_links_followed!==false)throw Error('FULL_PREPARED_WEIGHT_SCOPE_DRIFT');
 if(canonical(Object.keys(m.artifacts).sort())!==canonical(['records.parquet','context.parquet','workbook-context.json','pending-list.json'].sort())||Object.values(m.artifacts).some(v=>!hex(v)))throw Error('ALL_WEIGHT_ARTIFACTS_REQUIRED');return m;
}
export function validateCapture(x,c,folder){
 if(!hex(x.BatchId)||!hex(x.CaptureSHA256)||x.SourceKey!=='original:'+x.BatchId||x.CapturePath!==folder+'/original-'+x.BatchId+'.xlsx.source'||x.SourceLink!==c.download_url||x.SourceSheetSchema!==c.dataset_id.replace('ihacpa_nwau_weights_','')||x.SheetCount!==9||!Number.isSafeInteger(x.CaptureByteCount)||x.CaptureByteCount<1||x.CaptureByteCount>c.acquisition_max_bytes||!Number.isSafeInteger(x.RecordCount)||x.RecordCount<1)throw Error('WEIGHT_CAPTURE_SCOPE_DRIFT');
}
async function completeView(c,b,config){
 const control="lists(guid'"+b.objects.batches.id+"')",base="lists(guid'"+b.objects.rows.id+"')",completed=await c.all(control+'/items?$filter='+encodeURIComponent("ProcessingState eq 'Complete'")+'&$orderby=CompletedAt desc,ID desc&$top=1');
 if(!completed.length)return {published:false,reason:'NO_COMPLETE_BATCH',writes:0};
 const row=completed[0];validateCapture(row,config,b.objects.files.path);if(row.ManifestPath!==b.objects.files.path+'/'+row.BatchId+'.manifest.json')throw Error('COMPLETE_MANIFEST_SCOPE_DRIFT');
 const m=JSON.parse(await c.get("GetFileByServerRelativePath(decodedurl='"+quote(row.ManifestPath)+"')/$value",{binary:true}));
 if(m.dataset_id!==b.datasetId||m.status!=='complete'||!m.native_verified||m.batch_id!==row.BatchId||m.row_count!==row.RecordCount||m.sharepoint_list.id!==b.objects.rows.id||m.sharepoint_list.verified_rows!==row.RecordCount)throw Error('COMPLETE_MANIFEST_VIEW_REQUIRED');
 const title='Current complete batch',query=completeBatchQuery(row.BatchId),fields=[...Object.values(config.record_columns),'FinancialYear','ClassificationText','BatchId','SourceRecordJson','Notes'];
 let views=await c.all(base+'/views?$select=Id,Title,ViewQuery,DefaultView,Paged,RowLimit,ServerRelativeUrl'),found=views.filter(v=>v.Title===title),writes=0;
 if(found.length>1)throw Error('VIEW_IDENTITY_DRIFT');
 if(!found.length){await c.req('POST',base+'/views/add',{parameters:{Title:title,ViewFields:{results:fields},Query:query,PersonalView:false,SetAsDefaultView:true,Paged:true,RowLimit:100}},{headers:{'Content-Type':'application/json;odata=verbose'}});writes++;}
 else if(normalizedQuery(found[0].ViewQuery)!==normalizedQuery(query)||!found[0].DefaultView||!found[0].Paged||found[0].RowLimit!==100){await c.req('POST',base+"/views(guid'"+found[0].Id+"')",{ViewQuery:query,DefaultView:true,Paged:true,RowLimit:100},{headers:{'X-HTTP-Method':'MERGE','IF-MATCH':'*'}});writes++;}
 views=await c.all(base+'/views?$select=Id,Title,ViewQuery,DefaultView,Paged,RowLimit,ServerRelativeUrl');found=views.filter(v=>v.Title===title);
 if(found.length!==1||normalizedQuery(found[0].ViewQuery)!==normalizedQuery(query)||!found[0].DefaultView||!found[0].Paged||found[0].RowLimit!==100)throw Error('COMPLETE_VIEW_READBACK');
 if(canonical((await c.get(base+"/views(guid'"+found[0].Id+"')/ViewFields")).Items)!==canonical(fields))throw Error('COMPLETE_VIEW_SOURCE_FIELDS_DRIFT');
 return {published:true,batchId:row.BatchId,rows:row.RecordCount,url:new URL(c.c.siteUrl).origin+found[0].ServerRelativeUrl,writes};
}
export async function run(dataset){
 const s=weightScope(dataset),c=s.c,args=process.argv.slice(2),i=args.indexOf('--binding');if(i<0||!args[i+1])throw Error('PRIVATE_BINDING_REQUIRED');
 const file=path.resolve(args[i+1]),b=JSON.parse(fs.readFileSync(file)),root=path.dirname(file);
 if(b.datasetId!==dataset||b.dataRoot!==s.dataRoot||b.contractSHA256!==sha(fs.readFileSync(s.contractFile))||canonical(b.titles)!==canonical(s.titles))throw Error('EXACT_WEIGHT_SOURCE_AND_STORE_PINS_REQUIRED');
 if(execFileSync('.venv/bin/python',['--version'],{encoding:'utf8'}).trim()!=='Python '+fs.readFileSync('.python-version','utf8').trim())throw Error('PYTHON_PIN_MISMATCH');
 const owner={pid:process.pid,token:randomUUID()},lock=root+'/worker.lock',fd=fs.openSync(lock,'wx',0o600);fs.writeSync(fd,JSON.stringify(owner));fs.fsyncSync(fd);
 const receipt={at:new Date().toISOString(),dataset_id:dataset,staged:[],captures:[],complete:false};
 try{
  const hold=fs.existsSync(root+'/throttle-state.json')?JSON.parse(fs.readFileSync(root+'/throttle-state.json')):null;if(throttlePending(hold)){receipt.deferred=true;receipt.throttle=hold;return;}
  const stageOnly=args.includes('--stage-originals');if(!stageOnly||b.flowId)receipt.flowPreflight=JSON.parse(execFileSync(process.execPath,['scripts/ppg_bronze_flow_preflight.mjs',file],{encoding:'utf8',timeout:90000}));
  const native=await connect(b),folder=b.objects.files.path,control="lists(guid'"+b.objects.batches.id+"')";
  if(canonical(Object.keys(b.objects).sort())!==canonical(['batches','files','rows'])||new Set(Object.values(b.objects).map(x=>x.id)).size!==3)throw Error('DISTINCT_WEIGHT_STORES_REQUIRED');
  for(const[key,title]of[['rows',s.titles[0]],['batches',s.titles[1]],['files',s.titles[2]]]){const x=b.objects[key],actual=await native.get("lists(guid'"+x.id+"')?$select=Id,Title,RootFolder/ServerRelativeUrl&$expand=RootFolder");if(x.title!==title||actual.Id!==x.id||actual.Title!==title||actual.RootFolder.ServerRelativeUrl!==x.path)throw Error('NATIVE_WEIGHT_STORE_DRIFT');await native.effects(x.id);}
  const route=name=>"GetFileByServerRelativePath(decodedurl='"+quote(folder+'/'+name)+"')";
  async function getFile(name){let before;try{before=await native.get(route(name)+'?$select=UniqueId,Length,ETag,ServerRelativeUrl');}catch(e){if(e.details?.status===404)return null;throw e;}const bytes=await native.get(route(name)+'/$value',{binary:true}),after=await native.get(route(name)+'?$select=UniqueId,Length,ETag,ServerRelativeUrl');if(!before.UniqueId||!before.ETag||before.UniqueId!==after.UniqueId||before.ETag!==after.ETag||Number(after.Length)!==bytes.length)throw Error('UNSTABLE_FILE_READ');return {bytes,pin:after};}
  async function ensureFile(name,bytes,allow){let found=await getFile(name),created=false;if(!found){if(!allow)throw Error('COMPLETE_FILE_MISSING');await native.req('POST',"GetFolderByServerRelativePath(decodedurl='"+quote(folder)+"')/Files/AddUsingPath(decodedurl='"+quote(name)+"',overwrite=false)",bytes);created=true;found=await getFile(name);}if(!found||sha(found.bytes)!==sha(bytes))throw Error('NATIVE_FILE_HASH_DRIFT');return {path:found.pin.ServerRelativeUrl,sha256:sha(bytes),bytes:bytes.length,pin:found.pin,created};}
  const python=extra=>JSON.parse(execFileSync('.venv/bin/python',['scripts/ppg_bronze_'+dataset+'.py','--output',b.dataRoot,...extra],{encoding:'utf8',timeout:300000,maxBuffer:4000000}));
  const sourceState=b.dataRoot+'/state/acquisition.json';let source=fs.existsSync(sourceState)?JSON.parse(fs.readFileSync(sourceState)):{};
  let acquire=args.includes('--acquire-now');
  if(args.includes('--acquire')){const now=new Date(),day=new Intl.DateTimeFormat('en-CA',{timeZone:'Australia/Brisbane',year:'numeric',month:'2-digit',day:'2-digit'}).format(now),hour=Number(new Intl.DateTimeFormat('en-GB',{timeZone:'Australia/Brisbane',hour:'2-digit',hourCycle:'h23'}).format(now)),previous=fs.existsSync(root+'/acquisition-state.json')?JSON.parse(fs.readFileSync(root+'/acquisition-state.json')):{};if(hour>=7&&(previous.day!==day||source.refresh_pending)){acquire=true;fs.writeFileSync(root+'/acquisition-state.json',JSON.stringify({day,at:now.toISOString()}),{mode:0o600});}}
  if(acquire)receipt.acquisition=python([]);
  source=fs.existsSync(sourceState)?JSON.parse(fs.readFileSync(sourceState)):{};
  const batchRoot=b.dataRoot+'/batches',manifests=fs.readdirSync(batchRoot).filter(hex).map(id=>validatePrepared(JSON.parse(fs.readFileSync(batchRoot+'/'+id+'/manifest.json')),c));
  if(!manifests.length||!b.requiredSeedSourceSHA256?.length||b.requiredSeedSourceSHA256.some(v=>!manifests.some(m=>m.source_sha256===v)))throw Error('FULL_SEED_INVENTORY_REQUIRED');
  const stateFile=root+'/native-state.json',beforeState=fs.existsSync(stateFile)?JSON.parse(fs.readFileSync(stateFile)):null;
  if(beforeState&&(beforeState.dataset_id!==dataset||beforeState.completed_batches.some(id=>!manifests.some(m=>m.batch_id===id))))throw Error('KNOWN_SOURCE_BATCH_DISAPPEARED');
  const proofsFile=root+'/source-http-proofs.json',proofs=fs.existsSync(proofsFile)?JSON.parse(fs.readFileSync(proofsFile)):{};
  for(const m of manifests){
   const raw=fs.readFileSync(m.original_path);if(!path.resolve(m.original_path).startsWith(b.dataRoot+'/originals/')||sha(raw)!==m.source_sha256)throw Error('LOCAL_ORIGINAL_SCOPE_DRIFT');
   let http=proofs[m.batch_id];
   if(!http){const candidates=fs.readdirSync(b.dataRoot+'/captures').filter(n=>n.endsWith('.json')).map(n=>JSON.parse(fs.readFileSync(b.dataRoot+'/captures/'+n)).http).filter(h=>h.status===200&&h.sha256===m.source_sha256&&h.url===c.download_url&&h.bytes===raw.length).sort((a,b)=>a.retrieved_at.localeCompare(b.retrieved_at));if(!candidates.length)throw Error('ACTUAL_SOURCE_HTTP_PROOF_REQUIRED');http={...candidates[0]};delete http.revalidation;proofs[m.batch_id]=http;fs.writeFileSync(proofsFile,JSON.stringify(proofs,null,2),{mode:0o600});}
   if(http.status!==200||http.url!==c.download_url||http.sha256!==m.source_sha256||http.bytes!==raw.length||!Number.isFinite(Date.parse(http.retrieved_at)))throw Error('SOURCE_HTTP_PROOF_DRIFT');
   const prior=await native.all(control+'/items?$filter='+encodeURIComponent("SourceKey eq 'original:"+m.batch_id+"'"));if(prior.length>1)throw Error('SOURCE_CONTROL_IDENTITY_DRIFT');if(!prior.length&&beforeState?.completed_batches.includes(m.batch_id))throw Error('COMPLETE_CONTROL_MISSING');
   const allow=!prior.length||prior[0].ProcessingState!=='Complete',original=await ensureFile('original-'+m.batch_id+'.xlsx.source',raw,allow),proof=await ensureFile('source-http-'+m.batch_id+'.json.source',Buffer.from(canonical(http)+'\n'),allow);
   if(!prior.length)await native.req('POST',control+'/items',{Title:c.data_sheet+' '+c.financial_year+' original',SourceKey:'original:'+m.batch_id,BatchId:m.batch_id,SourceSheetSchema:dataset.replace('ihacpa_nwau_weights_',''),SheetCount:9,CaptureSHA256:m.source_sha256,ObservedAt:http.retrieved_at,CapturePath:original.path,CaptureFileId:original.pin.UniqueId,CaptureByteCount:raw.length,RecordCount:m.row_count,SourceLink:c.download_url,ProcessingState:'Acquired'});
   const after=await native.all(control+'/items?$filter='+encodeURIComponent("SourceKey eq 'original:"+m.batch_id+"'"));if(after.length!==1)throw Error('SOURCE_CONTROL_READBACK');validateCapture(after[0],c,folder);if(after[0].CaptureFileId!==original.pin.UniqueId||after[0].CaptureSHA256!==m.source_sha256||after[0].RecordCount!==m.row_count)throw Error('SOURCE_CONTROL_VALUE_DRIFT');
   receipt.staged.push({batch_id:m.batch_id,rows:m.row_count,control_created:!prior.length,original_created:original.created,http_created:proof.created});
  }
  if(stageOnly){receipt.stagingComplete=true;return;}
  async function deliver(capture,commit){
   validateCapture(capture,c,folder);const raw=await getFile('original-'+capture.BatchId+'.xlsx.source');if(!raw||sha(raw.bytes)!==capture.CaptureSHA256||raw.pin.UniqueId!==capture.CaptureFileId||raw.bytes.length!==capture.CaptureByteCount)throw Error('NATIVE_ORIGINAL_DRIFT');
   const local=root+'/recovery-'+capture.BatchId+'.xlsx.source';if(fs.existsSync(local)&&sha(fs.readFileSync(local))!==capture.CaptureSHA256)throw Error('LOCAL_RECOVERY_DRIFT');if(!fs.existsSync(local))fs.writeFileSync(local,raw.bytes,{flag:'wx',mode:0o600});
   const result=python(['--capture',local]),m=validatePrepared(JSON.parse(fs.readFileSync(result.manifest)),c),dir=path.dirname(result.manifest);if(m.batch_id!==capture.BatchId||m.row_count!==capture.RecordCount)throw Error('FULL_REPREPARATION_SCOPE_DRIFT');
   let creates=0;const files={};for(const[name,checksum]of Object.entries(m.artifacts)){const bytes=fs.readFileSync(dir+'/'+name);if(sha(bytes)!==checksum)throw Error('LOCAL_ARTIFACT_DRIFT');const stored=await ensureFile(m.batch_id+'.'+name,bytes,commit);creates+=stored.created?1:0;files[name]={path:stored.path,sha256:checksum,bytes:bytes.length};}
   const desired=JSON.parse(fs.readFileSync(result.list_payload));if(desired.length!==m.row_count||desired.some(r=>r.BatchId!==m.batch_id))throw Error('FULL_LIST_PAYLOAD_REQUIRED');
   const list=await reconcileWeights(native,b,c,desired,root,{allowCreate:commit});
   const manifest={dataset_id:dataset,batch_id:m.batch_id,status:'complete',native_verified:true,source_sha256:m.source_sha256,source_url:c.download_url,source_filename:m.source_filename,source_sheet:m.source_sheet,financial_year:m.financial_year,classification:m.classification,row_count:m.row_count,context_cells:m.context_cells,sharepoint_list:{id:list.id,verified_rows:list.verified_rows,blank_display_policy:'Empty/space-only display fields are null; mandatory SourceRecordJson retains exact raw lexemes and presence distinctions.'},original:{path:capture.CapturePath,sha256:m.source_sha256,bytes:raw.bytes.length},source_http:{path:folder+'/source-http-'+m.batch_id+'.json.source',...proofs[m.batch_id]},artifacts:files,licence:c.licence,licence_reference:c.licence_reference,attribution:c.attribution,macros_executed:false,formulas_executed:false,external_links_followed:false};
   const name=m.batch_id+'.manifest.json',old=await getFile(name);if(old){if(canonical(JSON.parse(old.bytes))!==canonical(manifest))throw Error('IMMUTABLE_NATIVE_MANIFEST_DRIFT');}else{await ensureFile(name,Buffer.from(canonical(manifest)+'\n'),commit);creates++;}
   if(commit){const uri=control+'/items('+capture.ID+')',pre=await native.get(uri,{headers:{Accept:'application/json;odata=verbose'}}),x=pre.d??pre;validateCapture(x,c,folder);if(x.ProcessingState!=='CapturedAwaitingBronzeWorker'||x.CaptureSHA256!==capture.CaptureSHA256||x.CaptureFileId!==capture.CaptureFileId||x.RecordCount!==m.row_count||!x.__metadata?.etag)throw Error('ADMITTED_CONTROL_PREIMAGE_REQUIRED');await native.req('POST',uri,{ProcessingState:'Complete',ManifestPath:folder+'/'+name,ParquetPath:files['records.parquet'].path,CompletedAt:new Date().toISOString()},{headers:{'X-HTTP-Method':'MERGE','IF-MATCH':x.__metadata.etag}});const after=await native.get(uri);if(after.ProcessingState!=='Complete'||after.BatchId!==m.batch_id||after.ManifestPath!==folder+'/'+name||after.ParquetPath!==files['records.parquet'].path)throw Error('COMPLETE_CHECKPOINT_READBACK');}
   else if(capture.ProcessingState!=='Complete'||capture.ManifestPath!==folder+'/'+name||capture.ParquetPath!==files['records.parquet'].path)throw Error('UNCHANGED_COMPLETE_PREIMAGE_REQUIRED');
   return {batch_id:m.batch_id,rows:m.row_count,artifact_creates:creates,list_creates:list.created,list_rows:list.verified_rows,verified:true};
  }
  const ready=await native.all(control+'/items?$filter='+encodeURIComponent("ProcessingState eq 'CapturedAwaitingBronzeWorker'")+'&$orderby=ID asc');for(const capture of ready){receipt.captures.push(await deliver(capture,true));console.log(JSON.stringify(receipt.captures.at(-1)));}
  if(args.includes('--verify-all')){receipt.replays=[];const completed=await native.all(control+'/items?$filter='+encodeURIComponent("ProcessingState eq 'Complete'")+'&$orderby=ID asc');if(!completed.length)throw Error('NO_COMPLETE_BATCHES');for(const capture of completed)receipt.replays.push(await deliver(capture,false));}
  const completed=await native.all(control+'/items?$filter='+encodeURIComponent("ProcessingState eq 'Complete'")+'&$select=BatchId');source=JSON.parse(fs.readFileSync(sourceState));receipt.known_batches=manifests.length;receipt.completed_batches=manifests.filter(m=>completed.some(x=>x.BatchId===m.batch_id)).length;receipt.refresh_pending=source.refresh_pending??null;receipt.views=await ensurePhiduViews(native,b);receipt.consumerView=await completeView(native,b,c);receipt.complete=!receipt.refresh_pending&&receipt.known_batches===receipt.completed_batches;
  if(receipt.complete)fs.writeFileSync(stateFile,JSON.stringify({dataset_id:dataset,at:new Date().toISOString(),completed_batches:manifests.map(m=>m.batch_id)},null,2),{mode:0o600});
 }catch(e){receipt.complete=false;receipt.error=e.message;receipt.details=e.details??null;const hold=nativeThrottleHold(e.details);if(hold)fs.writeFileSync(root+'/throttle-state.json',JSON.stringify(hold),{mode:0o600});throw e;}
 finally {
  try {
   fs.writeFileSync(root+'/worker-receipt-'+Date.now()+'.json',JSON.stringify(receipt,null,2),{flag:'wx',mode:0o600});
  } finally {
   fs.closeSync(fd);
   const current=JSON.parse(fs.readFileSync(lock));
   if(current.pid!==process.pid||current.token!==owner.token)throw Error('WORKER_LOCK_OWNER_CHANGED');
   fs.unlinkSync(lock);
  }
 }
}
