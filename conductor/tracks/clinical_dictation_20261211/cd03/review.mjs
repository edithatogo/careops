// SPDX-License-Identifier: Apache-2.0
// Fictional source-only acceptance oracle. No native clinical record access, storage or writes.
import { SubmissionError, validKey, validRef, isCommitted, hasScopes } from '../cd01/submission.mjs';
import { WorklistModel, validText, summary } from '../cd02/worklist.mjs';
const fail=code=>{throw new SubmissionError(code);};
const identity=['subjectRef','encounterRef'];
const target=[...identity,'destination'];
const fields=new Map([
  ['correct',['text']],['returnForCorrection',['reason']],['reopen',['reason']],
  ['approve',[...identity,'reviewedText','audioReviewed']],
  ['beginTransfer',target],['confirmTransfer',[...target,'handoffKey','recordRef','readBackMatches']],
  ['resolveAbsent',[...target,'handoffKey','evidenceRef','confirmedAbsent']],
]);
const exact=(o,keys)=>o && Object.getPrototypeOf(o)===Object.prototype && Object.keys(o).length===keys.length && keys.every(k=>Object.hasOwn(o,k));
const positive=n=>Number.isSafeInteger(n)&&n>=1;
const finalStage=s=>['Verified','TransferPending','Transferred'].includes(s);
const reviewable=s=>s==='AwaitingReview'||s==='Verified';
function validate(c) {
  if (!exact(c,['jobKey','operationKey','expectedVersion','expectedRevision','action','value'])||!fields.has(c.action)||!validKey(c.jobKey)||!validKey(c.operationKey)||!positive(c.expectedVersion)||!Number.isSafeInteger(c.expectedRevision)||c.expectedRevision<0||!exact(c.value,fields.get(c.action))) fail('invalid');
  for(const k of fields.get(c.action)) {
    const v=c.value[k];
    const ok=['audioReviewed','readBackMatches','confirmedAbsent'].includes(k)?v===true:
      ['text','reviewedText'].includes(k)?validText(v,20000):k==='reason'?validText(v,2000):validRef(v);
    if(!ok) fail('invalid');
  }
}
const validReturned=j=>positive(j.returnedRevision)&&positive(j.draftRevision)&&j.returnedRevision>(j.correctionRequiredAfter??0)&&j.returnedRevision<=j.draftRevision&&!!j.returnedAt;
const currentApproval=j=>validReturned(j)&&positive(j.approvedRevision)&&j.approvedRevision===j.draftRevision&&j.approvedText===j.draftText&&validText(j.approvedText,20000)&&j.approvedBy===j.owner&&!!j.approvedAt&&j.approvedSubjectRef===j.metadata.subjectRef&&j.approvedEncounterRef===j.metadata.encounterRef;
const currentHandoff=j=>j.handoff&&positive(j.handoffAttempt)&&j.handoff.key===`${j.key}.${j.handoffAttempt}`&&j.handoff.revision===j.approvedRevision&&j.handoff.startedBy===j.owner&&j.handoff.subjectRef===j.metadata.subjectRef&&j.handoff.encounterRef===j.metadata.encounterRef&&validRef(j.handoff.destination)&&!!j.handoff.startedAt&&
  (j.status==='Transferred'?validRef(j.handoff.recordRef)&&j.handoff.confirmedBy===j.owner&&!!j.handoff.confirmedAt:!j.handoff.recordRef);
const clearApproval=j=>Object.assign(j,{approvedRevision:null,approvedText:null,approvedBy:null,approvedAt:null,approvedSubjectRef:null,approvedEncounterRef:null});
const result=j=>({...summary(j),approvedRevision:j.approvedRevision??null,handoffKey:j.handoff?.key??null});
export class ReviewModel extends WorklistModel {
  constructor(options) {
    super(options);
    if(!(options.destinations instanceof Map)) fail('invalid');
    this.destinations=options.destinations; // private approved logical codes, never client URLs
  }
  project(j) {
    const r=super.project(j);
    if(finalStage(j.status)&&(!currentApproval(j)||(j.status==='Verified'?!!j.handoff:!currentHandoff(j)))) r.state='Hold';
    return r;
  }
  playback(actor,key) {
    const j=this.jobs.get(key);
    if(j&&finalStage(j.status)) {
      this.requireOwner(actor,j);
      if(this.project(j).state==='Hold') fail('integrity');
    }
    return super.playback(actor,key);
  }
  detail(actor,key) {
    if(!validKey(key)) fail('invalid');
    const j=this.jobs.get(key);
    if(!j) fail('denied');
    const owner=j.owner===actor&&this.can(actor,'submit',j.metadata.service);
    const supervisor=this.can(actor,'supervise',j.metadata.service);
    const assigned=j.assignee===actor&&this.can(actor,'receive',j.metadata.service);
    if(finalStage(j.status)&&!owner) {
      if(!supervisor) fail('denied');
      return this.project(j); // do not inherit former-assignee narrative access
    }
    const d=super.detail(actor,key);
    if(d.state==='Hold') return d;
    if(owner) return {...d,approvedRevision:j.approvedRevision??null,approvedText:j.approvedText??null,approvedAt:j.approvedAt??null,handoff:j.handoff?{...j.handoff}:null,reviewNote:j.reviewNote??''};
    if(assigned) return {...d,reviewNote:j.reviewNote??''};
    return d;
  }
  review(actor,c,fault='') {
    validate(c);
    const j=this.jobs.get(c.jobKey);
    this.requireOwner(actor,j);
    if(!isCommitted(j.status)) fail('not_ready');
    this.checkFile(j);
    if(this.project(j).state==='Hold') fail('integrity');
    const v=c.value;
    if(Object.hasOwn(v,'subjectRef')&&(v.subjectRef!==j.metadata.subjectRef||v.encounterRef!==j.metadata.encounterRef)) fail('mismatch');
    if(Object.hasOwn(v,'destination')) {
      const allowed=this.destinations.get(j.metadata.service);
      if(!hasScopes(allowed)||!allowed.includes(v.destination)) fail('mismatch');
    }
    const fingerprint=JSON.stringify([actor,c.expectedVersion,c.expectedRevision,c.action,...fields.get(c.action).map(k=>v[k])]);
    if(j.lastCommand?.key===c.operationKey) {
      if(j.lastCommand.fingerprint!==fingerprint) fail('conflict');
      return result(j);
    }
    if(j.version!==c.expectedVersion||(j.draftRevision??0)!==c.expectedRevision||!positive(j.version+1)) fail('conflict');
    const n={...j};
    switch(c.action) {
      case 'correct': case 'reopen':
        if(!reviewable(j.status)||(c.action==='reopen'&&j.status!=='Verified')||!positive(j.draftRevision+1)) fail('not_ready');
        if(c.action==='correct') n.draftText=v.text; else n.reviewNote=v.reason;
        n.draftRevision=j.draftRevision+1;n.status='AwaitingReview';clearApproval(n);break;
      case 'returnForCorrection':
        if(!reviewable(j.status)) fail('not_ready');
        n.reviewNote=v.reason;n.correctionRequiredAfter=j.draftRevision;n.returnedRevision=null;n.returnedAt=null;clearApproval(n);
        if(j.assignee&&this.can(j.assignee,'receive',j.metadata.service)) n.status='Transcribing';
        else {n.status='Submitted';n.assignee=null;}
        break;
      case 'approve':
        if(j.status!=='AwaitingReview'||!validReturned(j)||!validText(j.draftText,20000)) fail('not_ready');
        if(v.reviewedText!==j.draftText) fail('mismatch');
        Object.assign(n,{status:'Verified',approvedRevision:j.draftRevision,approvedText:j.draftText,approvedBy:actor,approvedAt:new Date().toISOString(),approvedSubjectRef:v.subjectRef,approvedEncounterRef:v.encounterRef});break;
      case 'beginTransfer':
        if(j.status!=='Verified'||!currentApproval(j)||j.handoff) fail('not_ready');
        // Server-derived, monotonically new attempt key, independent of reusable client operation IDs.
        n.handoffAttempt=(j.handoffAttempt??0)+1;
        if(!positive(n.handoffAttempt)) fail('conflict');
        n.handoff={key:`${j.key}.${n.handoffAttempt}`,revision:j.approvedRevision,subjectRef:v.subjectRef,encounterRef:v.encounterRef,destination:v.destination,startedBy:actor,startedAt:new Date().toISOString()};
        n.absenceEvidenceRef=null;n.status='TransferPending';break;
      case 'confirmTransfer': case 'resolveAbsent':
        if(j.status!=='TransferPending'||!currentApproval(j)||!currentHandoff(j)) fail('not_ready');
        if(v.handoffKey!==j.handoff.key||v.destination!==j.handoff.destination) fail('mismatch');
        if(c.action==='confirmTransfer') {
          n.handoff={...j.handoff,recordRef:v.recordRef,confirmedBy:actor,confirmedAt:new Date().toISOString()};n.status='Transferred';
        } else {
          n.absenceEvidenceRef=v.evidenceRef;n.handoff=null;n.status='Verified';
        }
        break;
    }
    this.commitChange(actor,c,j,n,fingerprint,fault);
    return result(n);
  }
}
