// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';import path from 'node:path';import{randomUUID}from 'node:crypto';import{execFileSync}from 'node:child_process';
import{nhwdsScope,canonical}from './nhwds-scope.mjs';import{connect,sha}from './sharepoint-client.mjs';import{stageNhwdsCapture,deliverNhwdsPrepared}from './nhwds-delivery.mjs';import{nativeThrottleHold,throttlePending}from './reconcile.mjs';
export function isSdkInitializationBusy(error){
 const reason='SDK_INITIALIZATION_BUSY_PRESERVE_OWNER_LOCK';
 return error?.message===reason||(error?.status===1&&error?.bronzeStage==='nhwds_flow_preflight'&&/^Error: SDK_INITIALIZATION_BUSY_PRESERVE_OWNER_LOCK$/m.test(String(error.stderr??'')));
}
export function flowPreflight(file,repo){
 try{return JSON.parse(execFileSync(process.execPath,['scripts/ppg_bronze_flow_preflight.mjs',file],{cwd:repo,encoding:'utf8',timeout:180000}));}
 catch(error){error.bronzeStage='nhwds_flow_preflight';throw error;}
}
export function finishNhwdsAttempt({root,fd,lock,token,receipt}){
 try{fs.writeFileSync(root+'/worker-receipt-'+Date.now()+'.json',JSON.stringify(receipt,null,2),{flag:'wx',mode:0o600});}
 finally{
  try{fs.closeSync(fd);}
  finally{const owner=JSON.parse(fs.readFileSync(lock));if(token.pid!==process.pid||owner.pid!==process.pid||owner.token!==token.token)throw Error('NHWDS_WORKER_LOCK_OWNER_CHANGED');fs.unlinkSync(lock);}
 }
}
export async function runNhwds(dataset){
 const args=process.argv.slice(2),i=args.indexOf('--binding');if(i<0||!args[i+1])throw Error('PRIVATE_NHWDS_BINDING_REQUIRED');
 const file=path.resolve(args[i+1]),root=path.dirname(file),b=JSON.parse(fs.readFileSync(file)),s=nhwdsScope(dataset),repo=path.resolve(path.dirname(s.contractFile),'../../..');
 if(b.datasetId!==dataset||b.dataRoot!==s.dataRoot||b.contractSHA256!==sha(fs.readFileSync(s.contractFile))||canonical(b.titles)!==canonical(s.titles)||Object.keys(b.objects??{}).sort().join(',')!=='batches,files'||!b.objects.batches.id||!b.objects.files.id||b.objects.batches.id===b.objects.files.id)throw Error('EXACT_PROVISIONED_NHWDS_BINDING_REQUIRED');
 const token={pid:process.pid,token:randomUUID()},lock=root+'/worker.lock',fd=fs.openSync(lock,'wx',0o600);fs.writeSync(fd,JSON.stringify(token));fs.fsyncSync(fd);
 const receipt={dataset_id:dataset,at:new Date().toISOString(),complete:false,deliveries:[]};
 try{
  const hold=root+'/throttle-state.json';if(fs.existsSync(hold)&&throttlePending(JSON.parse(fs.readFileSync(hold)))){receipt.deferred=true;return;}
  // Preflight can wait 60s for shared SDK initialization and up to 60s per
  // qualified HTTP read; keep its exact checks while allowing that read budget.
  const stageOnly=args.includes('--stage-originals');if(!stageOnly||b.flowId)receipt.flow=flowPreflight(file,repo);
  const native=await connect(b);
  for(const [key,title]of [['batches',s.titles[0]],['files',s.titles[1]]]){const o=b.objects[key],v=await native.get("lists(guid'"+o.id+"')?$select=Id,Title,RootFolder/ServerRelativeUrl&$expand=RootFolder");if(v.Id!==o.id||o.title!==title||v.Title!==title||v.RootFolder.ServerRelativeUrl!==o.path)throw Error('NHWDS_NATIVE_STORE_DRIFT');await native.effects(o.id);}
  if(execFileSync(s.python,['--version'],{encoding:'utf8'}).trim()!=='Python '+fs.readFileSync(repo+'/.python-version','utf8').trim())throw Error('NHWDS_PYTHON_PIN_DRIFT');
  let acquire=args.includes('--acquire-now');
  if(args.includes('--acquire')){const now=new Date(),day=new Intl.DateTimeFormat('en-CA',{timeZone:'Australia/Brisbane',year:'numeric',month:'2-digit',day:'2-digit'}).format(now),hour=Number(new Intl.DateTimeFormat('en-GB',{timeZone:'Australia/Brisbane',hour:'2-digit',hourCycle:'h23'}).format(now)),state=root+'/acquisition-day.json',old=fs.existsSync(state)?JSON.parse(fs.readFileSync(state)):{};if(hour>=7&&old.day!==day){acquire=true;fs.writeFileSync(state,JSON.stringify({day,attemptedAt:now.toISOString()}),{mode:0o600});}}
  const python=extra=>JSON.parse(execFileSync(s.python,['scripts/ppg_bronze_'+dataset+'.py','--output',s.dataRoot,...extra],{cwd:repo,encoding:'utf8',timeout:180000,maxBuffer:4000000}));
  if(acquire)receipt.acquisition=python([]);
  const manifests=[];
  for(const name of fs.readdirSync(s.dataRoot+'/batches').filter(n=>/^[a-f0-9]{64}$/.test(n))){const m=python(['--verify-manifest',s.dataRoot+'/batches/'+name+'/manifest.json']);if(m.dataset_id!==dataset||m.batch_id!==name)throw Error('NHWDS_LOCAL_BATCH_DRIFT');manifests.push(m);}
  if(!manifests.length)throw Error('NHWDS_COMPLETE_SOURCE_BATCHES_REQUIRED');
  const base="lists(guid'"+b.objects.batches.id+"')/items",controls=await native.all(base+'?$orderby=ID'),seen=new Set();
  for(const x of controls){if(seen.has(x.BatchId)||!manifests.some(m=>m.batch_id===x.BatchId))throw Error('NHWDS_UNKNOWN_OR_DUPLICATE_CAPTURE');seen.add(x.BatchId);}
  for(const m of manifests){const capture=await stageNhwdsCapture(native,b,m);if(!stageOnly&&(capture.ProcessingState==='CapturedAwaitingBronzeWorker'||capture.ProcessingState==='Complete'&&args.includes('--verify-all')))receipt.deliveries.push(await deliverNhwdsPrepared(native,b,m,capture,{verifyOnly:capture.ProcessingState==='Complete'}));}
  if(stageOnly){receipt.stagingComplete=true;return;}
  const final=await native.all(base+'?$orderby=ID'),source=JSON.parse(fs.readFileSync(s.dataRoot+'/state/acquisition.json'));
  if(source.dataset_id!==dataset||new Set(final.map(x=>x.BatchId)).size!==final.length||final.some(x=>!manifests.some(m=>m.batch_id===x.BatchId)))throw Error('NHWDS_FINAL_SOURCE_HISTORY_DRIFT');
  receipt.complete=!source.refresh_pending&&manifests.every(m=>final.some(x=>x.BatchId===m.batch_id&&x.ProcessingState==='Complete'));receipt.known_batches=manifests.length;
 }catch(error){if(isSdkInitializationBusy(error)){receipt.deferred=true;receipt.deferral_reason='SDK_INITIALIZATION_BUSY_PRESERVE_OWNER_LOCK';return;}receipt.error=error.message;receipt.details=error.details??null;const hold=nativeThrottleHold(error.details);if(hold)fs.writeFileSync(root+'/throttle-state.json',JSON.stringify(hold),{mode:0o600});throw error;}
 finally{finishNhwdsAttempt({root,fd,lock,token,receipt});}
}
