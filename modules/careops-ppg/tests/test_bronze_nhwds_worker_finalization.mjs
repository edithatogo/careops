// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import{randomUUID}from 'node:crypto';import{finishNhwdsAttempt}from '../tools/bronze/nhwds-worker.mjs';
function owned(t){const root=fs.mkdtempSync(path.join(os.tmpdir(),'nhwds-finalize-')),lock=root+'/worker.lock',token={pid:process.pid,token:randomUUID()},fd=fs.openSync(lock,'wx',0o600);fs.writeSync(fd,JSON.stringify(token));t.after(()=>fs.rmSync(root,{recursive:true,force:true}));return{root,lock,token,fd,receipt:{complete:false}};}
test('receipt ENOSPC remains visible and releases only this process lock',t=>{
 const x=owned(t),write=fs.writeFileSync;t.mock.method(fs,'writeFileSync',(p,...args)=>{if(String(p).startsWith(x.root+'/worker-receipt-'))throw Object.assign(Error('no space left on device'),{code:'ENOSPC'});return write(p,...args);});
 assert.throws(()=>finishNhwdsAttempt(x),{code:'ENOSPC'});assert.equal(fs.existsSync(x.lock),false);assert.throws(()=>fs.fstatSync(x.fd),{code:'EBADF'});assert.equal(fs.readdirSync(x.root).length,0);
});
test('normal terminal receipt persists before releasing the matching own lock',t=>{
 const x=owned(t);finishNhwdsAttempt(x);assert.equal(fs.existsSync(x.lock),false);const files=fs.readdirSync(x.root);assert.equal(files.length,1);assert.deepEqual(JSON.parse(fs.readFileSync(x.root+'/'+files[0])),x.receipt);
});
test('changed foreign owner is preserved even if receipt persistence fails',t=>{
 const x=owned(t),foreign={pid:process.pid+1,token:randomUUID()};fs.writeFileSync(x.lock,JSON.stringify(foreign));t.mock.method(fs,'writeFileSync',()=>{throw Object.assign(Error('disk full'),{code:'ENOSPC'});});
 assert.throws(()=>finishNhwdsAttempt(x),/LOCK_OWNER_CHANGED/);assert.deepEqual(JSON.parse(fs.readFileSync(x.lock)),foreign);assert.throws(()=>fs.fstatSync(x.fd),{code:'EBADF'});
});
