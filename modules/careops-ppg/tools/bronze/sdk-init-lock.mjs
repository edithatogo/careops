// SPDX-License-Identifier: Apache-2.0
// Serialize our SDK constructors; do not replace or inspect MSAL's own locks/cache.
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import {randomUUID} from 'node:crypto';
const defaultLock=path.join(os.homedir(),'.local/state/ppg-bronze/sdk-initialization.lock');
export async function withSdkInitialization(callback,{lockFile=defaultLock,waitMs=60000,pollMs=200}={}){
 fs.mkdirSync(path.dirname(lockFile),{recursive:true,mode:0o700});
 const token=randomUUID(),deadline=Date.now()+waitMs;let fd;
 while(fd===undefined){
  try{fd=fs.openSync(lockFile,'wx',0o600);}
  catch(error){
   if(error.code!=='EEXIST')throw error;
   if(Date.now()>=deadline)throw Error('SDK_INITIALIZATION_BUSY_PRESERVE_OWNER_LOCK');
   await new Promise(resolve=>setTimeout(resolve,pollMs));
  }
 }
 let released=false;
 function release(){
  if(released)return;
  const owner=JSON.parse(fs.readFileSync(lockFile));
  if(owner.pid!==process.pid||owner.token!==token)throw Error('SDK_INITIALIZATION_LOCK_OWNER_DRIFT');
  fs.closeSync(fd);fs.unlinkSync(lockFile);released=true;
 }
 // execFileSync's timeout sends SIGTERM. Without an owner-side handler Node
 // exits without finally, stranding this coordination lock for every worker.
 // Never inspect/remove an MSAL lock or release another PID/token's file.
 const onTerm=()=>{try{release();}finally{process.exit(143);}},onInt=()=>{try{release();}finally{process.exit(130);}};
 try{
  fs.writeSync(fd,JSON.stringify({pid:process.pid,token,at:new Date().toISOString()}));fs.fsyncSync(fd);
  process.once('SIGTERM',onTerm);process.once('SIGINT',onInt);
  return await callback();
 }finally{
  process.removeListener('SIGTERM',onTerm);process.removeListener('SIGINT',onInt);
  release();
 }
}
