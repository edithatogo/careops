// SPDX-License-Identifier: Apache-2.0
// Synthetic, read-only assurance oracle. No native monitoring, persistence, or restoration authority.
import { createHash } from 'node:crypto';
import { ReviewModel } from '../cd03/review.mjs';
import { SubmissionError, isCommitted, validRef, validKey } from '../cd01/submission.mjs';
const fail=code=>{throw new SubmissionError(code);};
const states=['Staging','Submitted','Transcribing','ClarificationRequested','AwaitingReview','Verified','TransferPending','Transferred','Hold'];
const active=s=>s==='Transcribing'||s==='ClarificationRequested';
const time=v=>typeof v==='string'&&/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$/.test(v)&&Number.isFinite(Date.parse(v))&&new Date(v).toISOString()===v?Date.parse(v):NaN;
const elapsed=(start,end)=>Number.isFinite(start)&&Number.isFinite(end)&&end>=start?(end-start)/60000:null;
const dist=a=>{a.sort((x,y)=>x-y);const p=n=>a.length?a[Math.ceil(n*a.length)-1]:null;return {n:a.length,p50:p(.5),p95:p(.95)};};
const digest=x=>createHash('sha256').update(x).digest('hex');
const canonical=x=>JSON.stringify(x,(_,v)=>v&&Object.getPrototypeOf(v)===Object.prototype?Object.fromEntries(Object.keys(v).sort().map(k=>[k,v[k]])):v);
const cap=10000; // ponytail: bounded synthetic telemetry; any overflow explicitly invalidates counts, not a production ledger.

function historyValid(m,j){
 const h=m.history.get(j.key)??[];
 if(!Number.isSafeInteger(j.submittedVersion)||j.submittedVersion<2||!Number.isSafeInteger(j.version)||j.version<j.submittedVersion||!Array.isArray(h)||h.length!==j.version-j.submittedVersion) return false;
 let prior='Submitted';
 for(const [i,e] of h.entries()){
  if(e.version!==j.submittedVersion+i+1||e.previousState!==prior||!isCommitted(e.state))return false;
  prior=e.state;
 }
 if(prior!==j.status)return false;
 const last=h.at(-1);
 if(!last)return (j.draftRevision??0)===0&&!j.assignee&&!j.lastCommand;
 if(last.draftRevision!==(j.draftRevision??0)||last.draftText!==(j.draftText??'')||(last.assignee??null)!==(j.assignee??null)||last.operationKey!==j.lastCommand?.key)return false;
 if(['Verified','TransferPending','Transferred'].includes(j.status)&& (last.approvedRevision!==j.approvedRevision||last.approvedText!==j.approvedText||last.approvedBy!==j.approvedBy||last.approvedAt!==j.approvedAt||last.approvedSubjectRef!==j.approvedSubjectRef||last.approvedEncounterRef!==j.approvedEncounterRef||canonical(last.handoff??null)!==canonical(j.handoff??null)))return false;
 return true;
}

export class AssuranceModel extends ReviewModel {
 constructor(options){super(options);this.attempts=[];this.attemptEvidenceComplete=true;}
 checkFile(j){
  const file=super.checkFile(j);
  if(isCommitted(j.status)&&!historyValid(this,j))fail('integrity');
  return file;
 }
 submit(actor,request,fault=''){
  // Only authorised, syntactically scoped attempts contribute. Never retain payload, actor, key or error narrative.
  const scoped=validRef(request?.service)&&validKey(request?.jobKey)&&this.can(actor,'submit',request.service);
  let outcome='non_success';
  try {const receipt=super.submit(actor,request,fault);outcome='receipt';return receipt;}
  finally {if(scoped){if(this.attempts.length<cap)this.attempts.push(Object.freeze({service:request.service,at:new Date().toISOString(),outcome}));else this.attemptEvidenceComplete=false;}}
 }
 metrics(actor,service,options){
  if(!validRef(service)||!this.can(actor,'supervise',service))fail('denied');
  const {asOf,windowStart,maxUrgentAgeMinutes,maxRoutineAgeMinutes,maxStagingAgeMinutes,maxPendingAgeMinutes}=options??{};
  const now=time(asOf),start=time(windowStart);
  if(!Number.isFinite(now)||!Number.isFinite(start)||start>=now||![maxUrgentAgeMinutes,maxRoutineAgeMinutes,maxStagingAgeMinutes,maxPendingAgeMinutes].every(n=>Number.isFinite(n)&&n>0))fail('invalid');
  const r={asOf,windowStart,totalJobs:0,acceptedJobs:0,backlog:0,states:Object.fromEntries(states.map(s=>[s,0])),stagingWithoutAudio:0,stagingWithAudio:0,overdueUrgent:0,overdueRoutine:0,overdueStaging:0,overduePending:0,ownerAccessLost:0,assigneeAccessLost:0,timingInvalid:0,oldestBacklogMinutes:null,submissionAttempts:null,failedSubmissionAttempts:null,returnMinutes:null,transferMinutes:null,alerts:[]};
  const returned=[],transferred=[];
  for(const j of this.jobs.values()){
   if(j.metadata.service!==service)continue;
   r.totalJobs++;
   let state=j.status, badTiming=false;
   const accepted=isCommitted(state);
   if(accepted)r.acceptedJobs++;
   if(state==='Staging'){
    const exists=this.files.has(j.fileName);r[exists?'stagingWithAudio':'stagingWithoutAudio']++;
    const age=elapsed(time(j.createdAt),now);if(age===null)badTiming=true;else if(age>=maxStagingAgeMinutes)r.overdueStaging++;
    if(exists){try{this.checkFile(j);}catch(e){if(e instanceof SubmissionError&&e.code==='integrity')state='Hold';else throw e;}}
    if(!this.can(j.owner,'submit',service))r.ownerAccessLost++;
   } else if(accepted){
    const submitted=time(j.submittedAt),age=elapsed(submitted,now);
    if(age===null)badTiming=true;
    if(j.status!=='Transferred'){
     r.backlog++;
     if(age!==null){r.oldestBacklogMinutes=Math.max(r.oldestBacklogMinutes??0,age);if(j.metadata.priority==='urgent'&&age>=maxUrgentAgeMinutes)r.overdueUrgent++;if(j.metadata.priority==='routine'&&age>=maxRoutineAgeMinutes)r.overdueRoutine++;}
     if(!this.can(j.owner,'submit',service))r.ownerAccessLost++;
     if((active(j.status)||j.status==='AwaitingReview')&&(!j.assignee||!this.can(j.assignee,'receive',service)))r.assigneeAccessLost++;
    }
    if(j.status==='TransferPending'){
     const pendingAge=elapsed(time(j.handoff?.startedAt),now);if(pendingAge===null||elapsed(submitted,time(j.handoff?.startedAt))===null)badTiming=true;else if(pendingAge>=maxPendingAgeMinutes)r.overduePending++;
    }
    if(this.project(j).state==='Hold')state='Hold';
    const durations=[];
    for(const [raw,values] of [[j.returnedAt,returned],[j.status==='Transferred'?j.handoff?.confirmedAt:undefined,transferred]]){
     if(raw===undefined||raw===null)continue;
     const end=time(raw),mins=elapsed(submitted,end);if(mins===null||end>now)badTiming=true;else if(end>=start)durations.push([values,mins]);
    }
    if(state!=='Hold'&&!badTiming)for(const [values,mins] of durations)values.push(mins);
   } else state='Hold';
   if(badTiming){r.timingInvalid++;state='Hold';}
   r.states[state]++;
  }
  if(this.attemptEvidenceComplete){const a=this.attempts.filter(e=>e.service===service&&time(e.at)>=start&&time(e.at)<=now);r.submissionAttempts=a.length;r.failedSubmissionAttempts=a.filter(e=>e.outcome!=='receipt').length;}
  r.returnMinutes=dist(returned);r.transferMinutes=dist(transferred);
  for(const [condition,code] of [[r.states.Hold,'integrity_hold'],[r.overdueUrgent,'urgent_backlog'],[r.overdueRoutine,'routine_backlog'],[r.overdueStaging,'staging_age'],[r.overduePending,'pending_transfer'],[r.ownerAccessLost+r.assigneeAccessLost,'access_loss'],[r.timingInvalid,'timing_invalid'],[!this.attemptEvidenceComplete,'attempt_evidence_incomplete'],[r.failedSubmissionAttempts,'submission_non_success']])if(condition)r.alerts.push(code);
  return r;
 }
}

// Private custodian-only, quiescent synthetic checkpoint. Do not expose the map or digests to a UI,
// use as a backup, or bless a snapshot taken after suspected loss. No restore operation is provided.
export function checkpoint(model){
 const entries=new Map();
 for(const [key,j] of model.jobs)entries.set(`job:${key}`,digest(canonical(j)));
 for(const [key,f] of model.files)entries.set(`file:${key}`,digest(canonical({storedDigest:f.digest,actualDigest:digest(f.bytes)})));
 for(const [key,h] of model.history)entries.set(`history:${key}`,digest(canonical(h)));
 entries.set('attempt-evidence',digest(canonical([model.attemptEvidenceComplete,model.attempts])));
 return entries;
}
export function reconcile(expected,model){
 if(!(expected instanceof Map)||!expected.has('attempt-evidence'))fail('invalid');
 const actual=checkpoint(model);let missing=0,unexpected=0,changed=0;
 for(const [k,v] of expected){if(!actual.has(k))missing++;else if(actual.get(k)!==v)changed++;}
 for(const k of actual.keys())if(!expected.has(k))unexpected++;
 return {match:missing+unexpected+changed===0,missing,unexpected,changed};
}
