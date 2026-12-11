// SPDX-License-Identifier: Apache-2.0
// Synthetic reference oracle: NOT a deployed service, durable store, or security boundary.
import { SubmissionModel, SubmissionError, validKey, isCommitted, hasScopes } from '../cd01/submission.mjs';
const fail = code => { throw new SubmissionError(code); };
const actionHasValue = new Map([['claim',false],['saveDraft',true],['requestClarification',true],['respondClarification',true],['return',false],['reassign',true]]);
const active = state => state === 'Transcribing' || state === 'ClarificationRequested';
export const validText = (v,max) => typeof v === 'string' && v.length <= max && v.trim().length > 0 && !/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/u.test(v) && v.isWellFormed();
function validate(c) {
  if (!c || Object.getPrototypeOf(c) !== Object.prototype || !actionHasValue.has(c.action)) fail('invalid');
  const fields = ['jobKey','operationKey','expectedVersion','action',...(actionHasValue.get(c.action)?['value']:[])];
  if (Object.keys(c).length !== fields.length || fields.some(k=>!Object.hasOwn(c,k)) || !validKey(c.jobKey) || !validKey(c.operationKey) || !Number.isSafeInteger(c.expectedVersion) || c.expectedVersion < 1) fail('invalid');
  if (actionHasValue.get(c.action) && !validText(c.value,c.action==='saveDraft'?20000:c.action==='reassign'?255:2000)) fail('invalid');
}
export const summary = j => ({jobKey:j.key,service:j.metadata.service,documentType:j.metadata.documentType,priority:j.metadata.priority,submittedAt:j.submittedAt,state:j.status,assignee:j.assignee??null,version:j.version,draftRevision:j.draftRevision??0});
const order = (a,b) => (a.priority==='urgent'?0:1)-(b.priority==='urgent'?0:1) || a.submittedAt.localeCompare(b.submittedAt) || a.jobKey.localeCompare(b.jobKey);

export class WorklistModel extends SubmissionModel {
  constructor(options) {
    super(options);
    // ponytail: native list version history is the intended durable history; map is a test double only.
    this.history = new Map();
  }
  project(j) {
    const result = summary(j);
    try { this.checkFile(j); } catch (e) {
      if (!(e instanceof SubmissionError) || e.code !== 'integrity') throw e;
      result.state='Hold';
    }
    return result;
  }
  queue(actor) {
    if (!hasScopes(this.roles.get(actor)?.receive) && !hasScopes(this.roles.get(actor)?.supervise)) fail('denied');
    return [...this.jobs.values()].filter(j=>isCommitted(j.status) && (
      this.can(actor,'supervise',j.metadata.service) || (this.can(actor,'receive',j.metadata.service) &&
        (j.status==='Submitted' || (active(j.status) && j.assignee===actor)))
    )).map(j=>this.project(j)).sort(order);
  }
  ownJobs(actor) {
    if (!hasScopes(this.roles.get(actor)?.submit)) fail('denied');
    return [...this.jobs.values()].filter(j=>isCommitted(j.status) && j.owner===actor && this.can(actor,'submit',j.metadata.service)).map(j=>this.project(j)).sort(order);
  }
  playback(actor,key) {
    if (!validKey(key)) fail('invalid');
    const j=this.jobs.get(key);
    if (!j || !((j.owner===actor && this.can(actor,'submit',j.metadata.service)) ||
        (j.assignee===actor && this.can(actor,'receive',j.metadata.service)))) fail('denied');
    return super.playback(actor,key);
  }
  detail(actor,key) {
    if (!validKey(key)) fail('invalid');
    const j=this.jobs.get(key);
    if (!j || !isCommitted(j.status)) fail('denied');
    const owner=j.owner===actor && this.can(actor,'submit',j.metadata.service);
    const assigned=j.assignee===actor && this.can(actor,'receive',j.metadata.service);
    const supervise=this.can(actor,'supervise',j.metadata.service);
    if (!owner && !assigned && !supervise) fail('denied');
    const result=this.project(j);
    if (result.state==='Hold' || (!owner && !assigned)) return result;
    return {...result,subjectRef:j.metadata.subjectRef,encounterRef:j.metadata.encounterRef,
      clarificationQuestion:j.clarificationQuestion??'',clarificationAnswer:j.clarificationAnswer??'',
      ...(assigned || j.status==='AwaitingReview'?{draftText:j.draftText??'',returnedRevision:j.returnedRevision??null}:{}),
    };
  }
  work(actor,c,fault='') {
    validate(c);
    const j=this.jobs.get(c.jobKey);
    if (!j) fail('denied');
    const service=j.metadata.service;
    if (c.action==='reassign') {
      if (!this.can(actor,'supervise',service) || !this.can(c.value,'receive',service)) fail('denied');
    } else if (c.action==='respondClarification') {
      this.requireOwner(actor,j);
    } else if (!this.can(actor,'receive',service) || (c.action!=='claim' && j.assignee!==actor)) fail('denied');
    if (!isCommitted(j.status)) fail('not_ready');
    this.checkFile(j);
    // Compare exact private input; native design uses equivalent fixed-field comparison, not a new hash service.
    const fingerprint=JSON.stringify([actor,c.expectedVersion,c.action,c.value??null]);
    if (j.lastCommand?.key===c.operationKey) {
      if (j.lastCommand.fingerprint!==fingerprint) fail('conflict');
      return summary(j);
    }
    if (j.version!==c.expectedVersion || !Number.isSafeInteger(j.version+1)) fail('conflict');
    const next={...j};
    switch (c.action) {
      case 'claim':
        if (j.status!=='Submitted' || j.assignee) fail('not_ready');
        next.assignee=actor;next.status='Transcribing';break;
      case 'saveDraft':
        if (j.status!=='Transcribing') fail('not_ready');
        next.draftText=c.value;next.draftRevision=(j.draftRevision??0)+1;break;
      case 'requestClarification':
        if (j.status!=='Transcribing') fail('not_ready');
        next.clarificationQuestion=c.value;next.clarificationAnswer='';next.status='ClarificationRequested';break;
      case 'respondClarification':
        if (j.status!=='ClarificationRequested') fail('not_ready');
        next.clarificationAnswer=c.value;next.status='Transcribing';break;
      case 'reassign':
        if (!active(j.status) || !j.assignee || j.assignee===c.value) fail('not_ready');
        next.assignee=c.value;break;
      case 'return':
        if (j.status!=='Transcribing' || !j.draftRevision || j.draftRevision<=(j.correctionRequiredAfter??0) || !validText(j.draftText,20000)) fail('not_ready');
        next.returnedRevision=j.draftRevision;next.status='AwaitingReview';next.returnedAt=new Date().toISOString();break;
    }
    return this.commitChange(actor,c,j,next,fingerprint,fault);
  }
  commitChange(actor,c,j,next,fingerprint,fault) {
    if (fault==='beforeCommit') fail('unknown');
    next.version=j.version+1;
    next.lastCommand={key:c.operationKey,fingerprint};
    // Single-row synchronous CAS analogue, not actual concurrent native HTTP execution.
    this.jobs.set(j.key,next);
    const event={version:next.version,actor,action:c.action,previousState:j.status,state:next.status,assignee:next.assignee,draftRevision:next.draftRevision??0,draftText:next.draftText??'',clarificationQuestion:next.clarificationQuestion??'',clarificationAnswer:next.clarificationAnswer??'',returnedRevision:next.returnedRevision??null,at:new Date().toISOString(),operationKey:c.operationKey,
      ...(next.reviewNote!==undefined?{reviewNote:next.reviewNote}:{}),
      ...(next.correctionRequiredAfter!==undefined?{correctionRequiredAfter:next.correctionRequiredAfter}:{}),
      ...(next.approvedRevision!==undefined?{approvedRevision:next.approvedRevision,approvedText:next.approvedText,approvedBy:next.approvedBy,approvedAt:next.approvedAt,approvedSubjectRef:next.approvedSubjectRef,approvedEncounterRef:next.approvedEncounterRef}:{}),
      ...(next.handoff?{handoff:Object.freeze({...next.handoff})}:{}),
      ...(c.action==='resolveAbsent'?{resolvedHandoffKey:j.handoff.key,absenceEvidenceRef:next.absenceEvidenceRef}:{})};
    this.history.set(j.key,[...(this.history.get(j.key)??[]),Object.freeze(event)]);
    if (fault==='afterCommit') fail('unknown');
    return summary(next);
  }
}
