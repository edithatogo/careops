// SPDX-License-Identifier: Apache-2.0
// Guarded foreground scheduler. Installing or activating a service is separate.
import fs from 'node:fs';
import path from 'node:path';
import {spawn} from 'node:child_process';
import {randomUUID} from 'node:crypto';
import {pathToFileURL} from 'node:url';
import {runScheduled} from './recurring_runner.mjs';

function child(script,args,cwd) {
  return new Promise((resolve,reject)=>{
    const processChild=spawn(process.execPath,[script,...args],{cwd,stdio:['ignore','pipe','pipe']});
    let output='';
    processChild.stdout.on('data',data=>{output+=data.toString();if(output.length>10000)processChild.kill();});
    processChild.stderr.on('data',()=>{});
    processChild.on('error',()=>reject(Error('CYCLE_PROCESS_FAILED')));
    processChild.on('close',code=>{if(code!==0)return reject(Error('CYCLE_PROCESS_FAILED'));try{resolve(JSON.parse(output.trim()));}catch{reject(Error('CYCLE_RECEIPT_INVALID'));}});
  });
}
export async function scheduledNative(config, {cycles=1, intervalMs=1000}={}) {
  if(!config || !path.isAbsolute(config.cwd ?? '') || !path.isAbsolute(config.privateDir ?? '')) throw Error('CONFIG_INVALID');
  const cwd=fs.realpathSync(config.cwd), directory=fs.realpathSync(config.privateDir);
  const keys=['binding','seed','journal','qualification','qualificationJournal'];
  if(keys.some(k=>!path.isAbsolute(config[k]??'')||fs.realpathSync(path.dirname(config[k]))!==directory) ||
     ['baseline','mapping'].some(k=>!path.isAbsolute(config[k]??''))) throw Error('CONFIG_INVALID');
  const lockFile=path.join(directory,'recurring-scheduler.lock');
  return runScheduled({lockFile,intervalMs,maxCycles:cycles,sleep:ms=>new Promise(resolve=>setTimeout(resolve,ms)),execute:async()=>{
    const run=randomUUID(), capture=path.join(directory,`capture-${run}.json`), receipt=path.join(directory,`cycle-${run}.json`);
    const read=await child(path.join(cwd,'selection_sheet/recurring_read_native.mjs'),[config.binding,capture,'--capture'],cwd);
    if(read.result!=='passed') throw Error('CAPTURE_FAILED');
    const applied=await child(path.join(cwd,'selection_sheet/recurring_apply_native.mjs'),[config.binding,receipt,capture,config.seed,config.journal,config.qualification,config.qualificationJournal,config.baseline,config.mapping],cwd);
    if(applied.result!=='completed') throw Error('SYNC_FAILED');
    console.log(JSON.stringify({cycle:'completed',updated:applied.updated,held:applied.held,remaining:applied.remaining,unchanged:applied.unchanged}));
  }});
}
async function main(){
  const [file, count, delay]=process.argv.slice(2);
  if(!file||!['1','2'].includes(count)||!/^\d+$/.test(delay??''))throw Error('USAGE');
  const config=JSON.parse(fs.readFileSync(file,'utf8'));
  if(fs.realpathSync(path.dirname(file))!==fs.realpathSync(config.privateDir))throw Error('CONFIG_INVALID');
  const result=await scheduledNative(config,{cycles:Number(count),intervalMs:Number(delay)});
  console.log(JSON.stringify(result));
}
if(process.argv[1]&&pathToFileURL(path.resolve(process.argv[1])).href===import.meta.url)main().catch(e=>{console.error(JSON.stringify({result:'stopped',code:/^[A-Z_]+$/.test(e?.message??'')?e.message:'CYCLE_FAILED'}));process.exitCode=1;});
