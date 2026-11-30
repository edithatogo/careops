// SPDX-License-Identifier: Apache-2.0
// One facilities dataset, its own queue, lock and acquisition state.
import fs from 'node:fs';import path from 'node:path';import {execFileSync}from 'node:child_process';
import {connect,sha,quote}from '../tools/bronze/sharepoint-client.mjs';
import {deliver}from './ppg_bronze_qld_deliver.mjs';
import {publishCompleteView}from '../tools/bronze/complete-view.mjs';
import {nativeThrottleHold,throttlePending}from '../tools/bronze/reconcile.mjs';
const args=process.argv.slice(2),file=args[args.indexOf('--binding')+1];if(!args.includes('--binding')||!file)throw Error('PRIVATE_BINDING_REQUIRED');
const b=JSON.parse(fs.readFileSync(file)),root=path.dirname(path.resolve(file));
if(b.datasetId!=='qld_hospital_facilities')throw Error('EXACT_FACILITIES_DATASET_REQUIRED');
if(execFileSync('.venv/bin/python',['--version'],{encoding:'utf8'}).trim()!=='Python '+fs.readFileSync('.python-version','utf8').trim())throw Error('PYTHON_PIN_MISMATCH');
const lock=root+'/worker.lock',fd=fs.openSync(lock,'wx',0o600);fs.writeSync(fd,JSON.stringify({pid:process.pid,at:new Date().toISOString()}));fs.fsyncSync(fd);
const receipt={at:new Date().toISOString(),dataset_id:b.datasetId,captures:[],complete:false};
try{
 const hold=fs.existsSync(root+'/throttle-state.json')?JSON.parse(fs.readFileSync(root+'/throttle-state.json')):null;
 if(throttlePending(hold)){receipt.deferred=true;receipt.throttle=hold;}
 else{
 receipt.flowPreflight=JSON.parse(execFileSync(process.execPath,['scripts/ppg_bronze_flow_preflight.mjs',file],{encoding:'utf8',timeout:90000}));
 const c=await connect(b),folder=b.objects.files.path,base="lists(guid'"+b.objects.batches.id+"')";
 for(const obj of Object.values(b.objects))await c.effects(obj.id);
 const endpoint='https://www.data.qld.gov.au/api/3/action/datastore_search?resource_id=ee37a52f-0874-4023-91f5-6a640f4f3712&limit=2000&offset=0&sort=_id+asc';
 let acquire=args.includes('--acquire-now');
 if(args.includes('--acquire')){
  const now=new Date(),day=new Intl.DateTimeFormat('en-CA',{timeZone:'Australia/Brisbane',year:'numeric',month:'2-digit',day:'2-digit'}).format(now),hour=Number(new Intl.DateTimeFormat('en-GB',{timeZone:'Australia/Brisbane',hour:'2-digit',hourCycle:'h23'}).format(now));
  const state=fs.existsSync(root+'/acquisition-state.json')?JSON.parse(fs.readFileSync(root+'/acquisition-state.json')):{};
  if(hour>=7&&state.day!==day){acquire=true;fs.writeFileSync(root+'/acquisition-state.json',JSON.stringify({day,attemptedAt:now.toISOString()}),{mode:0o600});}
 }
 const prepare=extra=>JSON.parse(execFileSync('.venv/bin/python',['scripts/ppg_bronze_qld.py','--dataset',b.datasetId,'--output',root+'/prepared',...extra],{encoding:'utf8',timeout:180000}));
 if(acquire){
  const prepared=prepare([]),manifest=JSON.parse(fs.readFileSync(prepared.manifest));
  if(manifest.original_pages.length!==1)throw Error('QUALIFIED_SINGLE_RESPONSE_REQUIRED');
  const raw=fs.readFileSync(manifest.original_pages[0].path),hash=sha(raw),capturePath=folder+'/capture-'+hash+'.capture.json',route="GetFileByServerRelativePath(decodedurl='"+quote(capturePath)+"')/$value";
  let existing;try{existing=await c.get(route,{binary:true});}catch(e){if(e.details?.status!==404)throw e;}
  if(!existing){await c.req('POST',"GetFolderByServerRelativePath(decodedurl='"+quote(folder)+"')/Files/AddUsingPath(decodedurl='capture-"+hash+".capture.json',overwrite=false)",raw);existing=await c.get(route,{binary:true});}
  if(sha(existing)!==hash)throw Error('ORIGINAL_READBACK');
  const prior=await c.all(base+'/items?$filter='+encodeURIComponent("SourceKey eq 'capture:"+hash+"'"));if(prior.length>1)throw Error('CAPTURE_IDENTITY_DRIFT');
  if(!prior.length)await c.req('POST',base+'/items',{Title:'Facilities original capture',SourceKey:'capture:'+hash,ObservedAt:new Date().toISOString(),CapturePath:capturePath,CaptureSHA256:hash,RecordCount:prepared.rows,SourceLink:endpoint,ProcessingState:'Acquired'});
  receipt.acquisition={sha256:hash,rows:prepared.rows,created:!prior.length};
 }
 const ready=await c.all(base+'/items?$filter='+encodeURIComponent("ProcessingState eq 'CapturedAwaitingBronzeWorker'")+'&$orderby=ID asc');
 for(const capture of ready){
  const prefix=folder+'/capture-',suffix='.capture.json';if(!capture.CapturePath?.startsWith(prefix)||!capture.CapturePath.endsWith(suffix)||capture.SourceLink!==endpoint)throw Error('CAPTURE_SCOPE_DRIFT');
  const expected=capture.CapturePath.slice(prefix.length,-suffix.length);if(!/^[a-f0-9]{64}$/.test(expected)||capture.CaptureSHA256!==expected)throw Error('CAPTURE_HASH_REQUIRED');
  const raw=await c.get("GetFileByServerRelativePath(decodedurl='"+quote(capture.CapturePath)+"')/$value",{binary:true});if(sha(raw)!==expected)throw Error('CAPTURE_CHECKSUM_DRIFT');
  const local=root+'/recovery-'+expected+'.json';if(fs.existsSync(local)&&sha(fs.readFileSync(local))!==expected)throw Error('LOCAL_CAPTURE_DRIFT');if(!fs.existsSync(local))fs.writeFileSync(local,raw,{flag:'wx',mode:0o600});
  const prepared=prepare(['--capture',local]);if(prepared.rows!==capture.RecordCount)throw Error('CAPTURE_COUNT_DRIFT');
  const result=await deliver(file,prepared.manifest,c),route=base+'/items('+capture.ID+')',pre=await c.get(route,{headers:{Accept:'application/json;odata=verbose'}}),item=pre.d??pre;
  if(item.ProcessingState!=='CapturedAwaitingBronzeWorker'||item.CapturePath!==capture.CapturePath||!item.__metadata?.etag)throw Error('CAPTURE_PREIMAGE_DRIFT');
  await c.req('POST',route,{ProcessingState:'Complete',BatchId:result.batch_id,ParquetPath:folder+'/'+result.batch_id+'.parquet',ManifestPath:folder+'/'+result.batch_id+'.manifest.json',CompletedAt:new Date().toISOString()},{headers:{'X-HTTP-Method':'MERGE','IF-MATCH':item.__metadata.etag}});
  const done=await c.get(route);if(done.ProcessingState!=='Complete'||done.BatchId!==result.batch_id)throw Error('CHECKPOINT_READBACK');receipt.captures.push({...result,capture:capture.ID});
 }
 receipt.consumerView=await publishCompleteView(c,b);
 receipt.complete=true;
 }
}catch(e){receipt.error=e.message;receipt.details=e.details??null;const hold=nativeThrottleHold(e.details);if(hold)fs.writeFileSync(root+'/throttle-state.json',JSON.stringify(hold),{mode:0o600});throw e;}
finally{fs.writeFileSync(root+'/worker-receipt-'+Date.now()+'.json',JSON.stringify(receipt,null,2),{flag:'wx',mode:0o600});fs.closeSync(fd);fs.unlinkSync(lock);}
