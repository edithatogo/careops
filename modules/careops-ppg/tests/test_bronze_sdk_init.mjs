// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';import assert from 'node:assert/strict';
import fs from 'node:fs';import os from 'node:os';import path from 'node:path';
import {spawn} from 'node:child_process';import {once} from 'node:events';
import {withSdkInitialization} from '../tools/bronze/sdk-init-lock.mjs';
test('SDK initialization is serialized and releases its own lock after errors',async()=>{
 const root=fs.mkdtempSync(path.join(os.tmpdir(),'bronze-sdk-')),lockFile=path.join(root,'sdk.lock');let active=0,max=0;
 try{
  await Promise.all(Array.from({length:3},()=>withSdkInitialization(async()=>{active++;max=Math.max(max,active);await new Promise(r=>setTimeout(r,10));active--;},{lockFile,pollMs:2})));
  assert.equal(max,1);assert.ok(!fs.existsSync(lockFile));
  await assert.rejects(withSdkInitialization(async()=>{throw Error('fictional');},{lockFile}),/fictional/);assert.ok(!fs.existsSync(lockFile));
 }finally{fs.rmSync(root,{recursive:true,force:true});}
});
test('an existing owner lock is preserved instead of removed or bypassed',async()=>{
 const root=fs.mkdtempSync(path.join(os.tmpdir(),'bronze-sdk-')),lockFile=path.join(root,'sdk.lock'),owner=JSON.stringify({pid:process.pid,token:'another-owner'});fs.writeFileSync(lockFile,owner);
 try{await assert.rejects(withSdkInitialization(async()=>assert.fail('must not initialize'),{lockFile,waitMs:5,pollMs:2}),/SDK_INITIALIZATION_BUSY/);assert.equal(fs.readFileSync(lockFile,'utf8'),owner);}
 finally{fs.rmSync(root,{recursive:true,force:true});}
});
test('a timed-out constructor releases only its own coordination lock on termination',async()=>{
 const root=fs.mkdtempSync(path.join(os.tmpdir(),'bronze-sdk-signal-')),lockFile=path.join(root,'sdk.lock'),module=new URL('../tools/bronze/sdk-init-lock.mjs',import.meta.url).href;
 try{
  for(const[signal,code]of[['SIGTERM',143],['SIGINT',130]]){
   const source=`import {withSdkInitialization} from ${JSON.stringify(module)};await withSdkInitialization(async()=>{console.log('LOCKED');setInterval(()=>{},1000);await new Promise(()=>{});},{lockFile:${JSON.stringify(lockFile)}});`;
   const child=spawn(process.execPath,['--input-type=module','-e',source],{stdio:['ignore','pipe','pipe']}),timer=setTimeout(()=>child.kill('SIGKILL'),5000);
   try{
    const [data]=await once(child.stdout,'data');assert.match(data.toString(),/LOCKED/);assert.equal(JSON.parse(fs.readFileSync(lockFile)).pid,child.pid);
    const exited=once(child,'exit');child.kill(signal);assert.deepEqual(await exited,[code,null]);assert.ok(!fs.existsSync(lockFile));
   }finally{clearTimeout(timer);if(child.exitCode===null&&child.signalCode===null)child.kill('SIGKILL');}
  }
 }finally{fs.rmSync(root,{recursive:true,force:true});}
});
