// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';import path from 'node:path';import{spawn,execFileSync}from 'node:child_process';import{createInterface}from 'node:readline';
import{absScope}from './abs-native-scope.mjs';
export async function* absPayloadRows(dataset,manifest,part){
 const s=absScope(dataset),repo=path.resolve(path.dirname(s.contractFile),'../..'),python=path.join(repo,'.venv/bin/python');
 if(execFileSync(python,['--version'],{encoding:'utf8'}).trim()!=='Python '+fs.readFileSync(path.join(repo,'.python-version'),'utf8').trim())throw Error('ABS_PYTHON_PIN_DRIFT');
 const m=JSON.parse(fs.readFileSync(manifest)),selected=m.record_parts.filter(p=>p.name===part);
 if(selected.length!==1||m.dataset_id!==dataset||path.resolve(manifest)!==path.join(s.dataRoot,'batches',m.batch_id,'manifest.json'))throw Error('ABS_EXACT_PAYLOAD_PART_REQUIRED');
 const child=spawn(python,['scripts/ppg_bronze_abs_list_payload.py','--dataset',dataset,'--manifest',path.resolve(manifest),'--part',part],{cwd:repo,stdio:['ignore','pipe','pipe']});
 let terminal=false,spawnError=null;
 child.stderr.resume();
 const completed=new Promise(resolve=>{child.once('error',e=>{spawnError=e;});child.once('close',(code,signal)=>{terminal=true;resolve({code,signal});});});
 const lines=createInterface({input:child.stdout,crlfDelay:Infinity});let count=0;
 try{
  for await(const line of lines){const row=JSON.parse(line);if(row.BronzeDatasetId!==dataset||row.BatchId!==m.batch_id||Object.hasOwn(row,'Notes')||Object.hasOwn(row,'ID'))throw Error('ABS_STREAM_ROW_SCOPE_DRIFT');count++;if(count>selected[0].rows)throw Error('ABS_STREAM_ROW_OVERFLOW');yield row;}
  const exit=await completed;if(spawnError||exit.code!==0||exit.signal||count!==selected[0].rows)throw Error('ABS_PAYLOAD_PROCESS_OR_COUNT_FAILED');
 }finally{lines.close();if(!terminal){child.kill('SIGTERM');await completed;}}
}
