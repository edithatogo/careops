import{currentAbsChildReceipt}from './abs-child-receipt.mjs';
// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';import path from 'node:path';import{randomUUID}from 'node:crypto';import{execFileSync}from 'node:child_process';
import{absScope,canonical}from './abs-native-scope.mjs';import{connect,sha}from './sharepoint-client.mjs';import{planAbsIntake}from './abs-intake-plan.mjs';import{stageAbsOriginals}from './abs-originals.mjs';import{absFiles}from './abs-files.mjs';import{nativeThrottleHold,throttlePending}from './reconcile.mjs';
export async function runAbsIntake(dataset){
 const args=process.argv.slice(2),i=args.indexOf('--binding');if(i<0||!args[i+1])throw Error('PRIVATE_ABS_BINDING_REQUIRED');
 const file=path.resolve(args[i+1]),root=path.dirname(file),b=JSON.parse(fs.readFileSync(file)),s=absScope(dataset),repo=path.resolve(path.dirname(s.contractFile),'../..');
 if(b.datasetId!==dataset||b.dataRoot!==s.dataRoot||b.artifactRoot!==s.artifactRoot||b.contractSHA256!==sha(fs.readFileSync(s.contractFile))||canonical(b.titles)!==canonical(s.titles)||Object.keys(b.objects??{}).sort().join(',')!=='batches,files,rows')throw Error('EXACT_PROVISIONED_ABS_INTAKE_REQUIRED');
 const token={pid:process.pid,token:randomUUID()},lock=root+'/intake.lock',fd=fs.openSync(lock,'wx',0o600);fs.writeSync(fd,JSON.stringify(token));fs.fsyncSync(fd);
 const receipt={dataset_id:dataset,at:new Date().toISOString(),complete:false,operations:[]};
 try{
  const holdFile=root+'/throttle-state.json';if(fs.existsSync(holdFile)&&throttlePending(JSON.parse(fs.readFileSync(holdFile)))){receipt.deferred=true;return;}
  receipt.flow=JSON.parse(execFileSync(process.execPath,['scripts/ppg_bronze_flow_preflight.mjs',file],{cwd:repo,encoding:'utf8',timeout:90000}));
  const native=await connect(b);
  for(const [key,title]of [['rows',s.titles[0]],['batches',s.titles[1]],['files',s.titles[2]]]){const o=b.objects[key],v=await native.get("lists(guid'"+o.id+"')?$select=Id,Title,RootFolder/ServerRelativeUrl&$expand=RootFolder");if(v.Id!==o.id||v.Title!==title||o.title!==title||v.RootFolder.ServerRelativeUrl!==o.path)throw Error('ABS_INTAKE_OBJECT_DRIFT');await native.effects(o.id);}
  const python=path.join(repo,'.venv/bin/python');if(execFileSync(python,['--version'],{encoding:'utf8'}).trim()!=='Python '+fs.readFileSync(repo+'/.python-version','utf8').trim())throw Error('ABS_PYTHON_PIN_DRIFT');
  if(args.includes('--acquire')){
   const now=new Date(),day=new Intl.DateTimeFormat('en-CA',{timeZone:'Australia/Brisbane',year:'numeric',month:'2-digit',day:'2-digit'}).format(now),hour=Number(new Intl.DateTimeFormat('en-GB',{timeZone:'Australia/Brisbane',hour:'2-digit',hourCycle:'h23'}).format(now)),stateFile=root+'/acquisition-day.json',prior=fs.existsSync(stateFile)?JSON.parse(fs.readFileSync(stateFile)):{};
   if(hour>=7&&prior.day!==day){fs.writeFileSync(stateFile,JSON.stringify({day,attemptedAt:now.toISOString()}),{mode:0o600});
    for(const extra of [[],['--prepare']])execFileSync(python,['scripts/ppg_bronze_'+dataset+'.py','--output',s.dataRoot,...extra],{cwd:repo,timeout:7200000,stdio:'ignore'});
    receipt.acquired=true;
   }
  }
  const manifests=fs.readdirSync(s.dataRoot+'/batches').filter(n=>/^[a-f0-9]{64}$/.test(n)).map(n=>JSON.parse(fs.readFileSync(s.dataRoot+'/batches/'+n+'/manifest.json')));
  if(manifests.some(m=>m.contract_sha256!==sha(Buffer.from(canonical(s.c)))))throw Error('ABS_UNKNOWN_SOURCE_CONTRACT');
  const control="lists(guid'"+b.objects.batches.id+"')/items",controls=await native.all(control+'?$orderby=ID');receipt.plan=planAbsIntake(dataset,manifests,controls,{verifyAll:args.includes('--verify-all')});
  // Archive every retained successful source capture, including transport-only
  // metadata revisions that share an existing logical observation batch.
  const archiveFile=root+'/capture-archive.json',archive=fs.existsSync(archiveFile)?JSON.parse(fs.readFileSync(archiveFile)):{};
  for(const name of fs.readdirSync(s.dataRoot+'/captures').filter(n=>n.endsWith('.json'))){const bytes=fs.readFileSync(s.dataRoot+'/captures/'+name),key=sha(bytes),capture=JSON.parse(bytes);
   if(capture.dataset_id!==dataset||capture.contract_sha256!==sha(Buffer.from(canonical(s.c)))||capture.status!=='captured_source_only')throw Error('ABS_CAPTURE_ARCHIVE_SCOPE_DRIFT');
   const proof=await stageAbsOriginals(absFiles(native,b.objects.files.path),s.c,capture,s.dataRoot,{allowCreate:!archive[key]});
   if(archive[key]&&canonical(archive[key])!==canonical(proof))throw Error('ABS_CAPTURE_ARCHIVE_DRIFT');archive[key]=proof;fs.writeFileSync(archiveFile,JSON.stringify(archive),{mode:0o600});
  }
  for(const action of receipt.plan){if(['wait-admission','retain-complete'].includes(action.action))continue;
   const extra=action.action==='stage'?['--stage-originals']:['--capture-id',String(action.capture_id),...(action.action==='verify'?['--verify-only']:[])];
   const childStarted=Date.now();
   // A full seed can take days at the qualified 100-row pacing. The
   // transport bounds each request, and the child owns the native worker lock.
   const options = {cwd:repo, stdio:'ignore'};
   if (action.action !== 'deliver') options.timeout = 43200000;
   try {
    execFileSync(process.execPath, [
     '--max-old-space-size=3072',
     'scripts/ppg_bronze_'+dataset+'_worker.mjs',
     '--binding', file,
     '--manifest', s.dataRoot+'/batches/'+action.batch_id+'/manifest.json',
     ...extra,
    ], options);
   }
   catch(error){const entries=fs.readdirSync(root).filter(n=>/^prepared-worker-receipt-\d+\.json$/.test(n)).map(n=>({writtenAt:Number(n.match(/(\d+)\.json$/)[1]),name:n})).filter(e=>e.writtenAt>=childStarted).map(e=>({...e,receipt:JSON.parse(fs.readFileSync(root+'/'+e.name))}));const child=currentAbsChildReceipt(entries,dataset,action.batch_id,childStarted);if(child){const hold=nativeThrottleHold(child.details);if(hold)fs.writeFileSync(holdFile,JSON.stringify(hold),{mode:0o600});}throw error;}
   receipt.operations.push(action);
  }
  const finalControls=await native.all(control+'?$orderby=ID'),finalPlan=planAbsIntake(dataset,manifests,finalControls),source=JSON.parse(fs.readFileSync(s.dataRoot+'/state/acquisition.json'));
  if(source.dataset_id!==dataset)throw Error('ABS_ACQUISITION_STATE_DRIFT');
  const preparation=JSON.parse(fs.readFileSync(s.dataRoot+'/state/preparation.json'));if(preparation.dataset_id!==dataset)throw Error('ABS_PREPARATION_STATE_DRIFT');
  receipt.complete=!preparation.preparation_pending&&!source.refresh_pending&&finalPlan.every(x=>x.action==='retain-complete');receipt.finalPlan=finalPlan;
 }catch(error){receipt.error=error.message;const hold=nativeThrottleHold(error.details);if(hold)fs.writeFileSync(root+'/throttle-state.json',JSON.stringify(hold),{mode:0o600});throw error;}
 finally {
  try {
   fs.writeFileSync(root+'/intake-receipt-'+Date.now()+'.json',JSON.stringify(receipt,null,2),{flag:'wx',mode:0o600});
  } finally {
   fs.closeSync(fd);
   const owner=JSON.parse(fs.readFileSync(lock));
   if(owner.pid!==process.pid||owner.token!==token.token)throw Error('ABS_INTAKE_LOCK_OWNER_CHANGED');
   fs.unlinkSync(lock);
  }
 }
}
