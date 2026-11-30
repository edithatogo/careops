/* Durable, exclusive one-send journal for the selected AC-07 recovery stages. */
import fs from 'node:fs';

export function createAc07SendJournal({path,stage,targetId,payloadSHA256,expectedUrl}){
 if(typeof path!=='string'||!path.startsWith('/')||!['file','record'].includes(stage)||!/^[a-f0-9-]{36}$/i.test(targetId??'')||!/^[a-f0-9]{64}$/.test(payloadSHA256??'')||typeof expectedUrl!=='string'||!expectedUrl.startsWith('https://'))throw Error('AC07_JOURNAL_IDENTITY_REQUIRED');
 const fd=fs.openSync(path,'wx',0o600);let state={stage,targetId,payloadSHA256,expectedUrl,phase:'prepared',sends:0};
 const persist=()=>{const bytes=Buffer.from(JSON.stringify(state)+'\n');fs.ftruncateSync(fd,0);fs.writeSync(fd,bytes,0,bytes.length,0);fs.fsyncSync(fd);};
 try{persist();}catch(error){fs.closeSync(fd);throw error;}
 return{
  markSent({method,url,actualSHA256,maxRedirects}){
   if(state.phase!=='prepared'||state.sends!==0||method!=='POST'||typeof url!=='string'||url!==expectedUrl||actualSHA256!==payloadSHA256||maxRedirects!==0)throw Error('AC07_ONE_SEND_GUARD');
   state={...state,phase:'sent',sends:1};persist();
  },
  markReconciled({verified,status}){
   if(state.phase!=='sent'||state.sends!==1||verified!==true||!Number.isInteger(status))throw Error('AC07_RECONCILIATION_REQUIRED');
   state={...state,phase:'reconciled',status};persist();
  },
  close(){fs.closeSync(fd);},
 };
}
