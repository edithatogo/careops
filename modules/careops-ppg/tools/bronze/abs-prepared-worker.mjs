import{stageAbsCapture}from './abs-capture-stage.mjs';
// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';import path from 'node:path';import{randomUUID}from 'node:crypto';import{execFileSync}from 'node:child_process';
import{absScope,canonical}from './abs-native-scope.mjs';import{connect,sha}from './sharepoint-client.mjs';import{absPayloadRows}from './abs-payload-stream.mjs';import{deliverPreparedAbs}from './abs-prepared-delivery.mjs';
export async function runAbsPrepared(dataset){
 const args=process.argv.slice(2),option=name=>{const i=args.indexOf(name);if(i<0||!args[i+1])throw Error('ABS_WORKER_ARGUMENT_REQUIRED_'+name);return args[i+1];};
 const binding=path.resolve(option('--binding')),manifestPath=path.resolve(option('--manifest')),stageOnly=args.includes('--stage-originals'),id=stageOnly?null:Number(option('--capture-id')),s=absScope(dataset),b=JSON.parse(fs.readFileSync(binding));
 if(!stageOnly&&(!Number.isSafeInteger(id)||id<1)||b.datasetId!==dataset||b.dataRoot!==s.dataRoot||b.artifactRoot!==s.artifactRoot||b.contractSHA256!==sha(fs.readFileSync(s.contractFile))||canonical(b.titles)!==canonical(s.titles)||Object.keys(b.objects??{}).sort().join(',')!=='batches,files,rows'||new Set(Object.values(b.objects).map(x=>x.id)).size!==3)throw Error('EXACT_PROVISIONED_ABS_BINDING_REQUIRED');
 const m=JSON.parse(fs.readFileSync(manifestPath));
 if(m.dataset_id!==dataset||manifestPath!==path.join(s.dataRoot,'batches',m.batch_id,'manifest.json')||m.status!=='prepared_local')throw Error('EXACT_PROMOTED_ABS_MANIFEST_REQUIRED');
 const root=path.dirname(binding),lock=path.join(root,'prepared-worker.lock'),token={pid:process.pid,token:randomUUID()},fd=fs.openSync(lock,'wx',0o600);fs.writeSync(fd,JSON.stringify(token));fs.fsyncSync(fd);
 const receipt={at:new Date().toISOString(),dataset_id:dataset,batch_id:m.batch_id,complete:false};
 try{
  if(!stageOnly||b.flowId)receipt.flow=JSON.parse(execFileSync(process.execPath,['scripts/ppg_bronze_flow_preflight.mjs',binding],{encoding:'utf8',timeout:90000}));
  const native=await connect(b);
  for(const [key,title]of [['rows',s.titles[0]],['batches',s.titles[1]],['files',s.titles[2]]]){
   const object=b.objects[key],found=await native.get("lists(guid'"+object.id+"')?$select=Id,Title,RootFolder/ServerRelativeUrl&$expand=RootFolder");
   if(object.title!==title||found.Id!==object.id||found.Title!==title||found.RootFolder.ServerRelativeUrl!==object.path)throw Error('ABS_NATIVE_OBJECT_DRIFT');await native.effects(object.id);
  }
  if(stageOnly){receipt.stagedCapture=await stageAbsCapture(native,b,s.c,m);receipt.stagingComplete=true;return;}
  const capture=await native.get("lists(guid'"+b.objects.batches.id+"')/items("+id+")"),desired=[];
  // Full batch, never an observation/period sample. Native scale and full-array
  // memory qualification remain commissioning requirements.
  for(const part of m.record_parts)for await(const row of absPayloadRows(dataset,manifestPath,part.name))desired.push(row);
  receipt.result=await deliverPreparedAbs(native,b,s.c,m,capture,desired,{verifyOnly:args.includes('--verify-only')});receipt.complete=true;
 }catch(error){receipt.error=error.message;receipt.details=error.details??null;throw error;}
 finally {
  try {
   fs.writeFileSync(path.join(root,'prepared-worker-receipt-'+Date.now()+'.json'),JSON.stringify(receipt,null,2),{flag:'wx',mode:0o600});
  } finally {
   fs.closeSync(fd);
   const owner=JSON.parse(fs.readFileSync(lock));
   if(owner.pid!==process.pid||owner.token!==token.token)throw Error('ABS_PREPARED_WORKER_LOCK_OWNER_CHANGED');
   fs.unlinkSync(lock);
  }
 }
}
