/* One-send orchestration; the caller supplies exact native qualification and readback. */
import {createHash} from 'node:crypto';
import {createAc07SendJournal} from './ac07-send-journal.mjs';

export async function executeAc07RecoveryStage({stage,targetId,url,body,journalPath,preflight,send,readback}){
 if(!['file','record'].includes(stage)||!Buffer.isBuffer(body)||body.length===0||typeof preflight!=='function'||typeof send!=='function'||typeof readback!=='function')throw Error('AC07_EXECUTION_INPUT_REQUIRED');
 const payloadSHA256=createHash('sha256').update(body).digest('hex'),plan=await preflight({stage,targetId,url,payloadSHA256});
 if(!plan||!['create','unchanged'].includes(plan.action)||plan.qualified!==true)throw Error('AC07_PREFLIGHT_UNQUALIFIED');
 if(plan.action==='unchanged'){const result=await readback({stage,targetId,payloadSHA256});if(result?.verified!==true)throw Error('AC07_REPLAY_READBACK_FAILED');return{action:'unchanged',sends:0,verified:true};}
 const journal=createAc07SendJournal({path:journalPath,stage,targetId,payloadSHA256,expectedUrl:url});
 try{
  journal.markSent({method:'POST',url,actualSHA256:createHash('sha256').update(body).digest('hex'),maxRedirects:0});
  let response;try{response=await send({method:'POST',url,body,maxRedirects:0});}catch{throw Error('AC07_SEND_OUTCOME_UNKNOWN_RECONCILE');}
  const result=await readback({stage,targetId,payloadSHA256});
  if(result?.verified!==true||!Number.isInteger(response?.status)||response.status<200||response.status>=300)throw Error('AC07_SEND_RECONCILIATION_REQUIRED');
  journal.markReconciled({verified:true,status:response.status});return{action:'created',sends:1,status:response.status,verified:true};
 }finally{journal.close();}
}
