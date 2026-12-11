// SPDX-License-Identifier: Apache-2.0
// Synchronous source oracle, not an EHR adapter, dispatch service or native authority.
import { AssuranceModel } from '../cd04/assurance.mjs';
import { artifactDigest } from '../cd05/pilot.mjs';
import { SubmissionError, validKey, validRef, hasScopes } from '../cd01/submission.mjs';
import { validText } from '../cd02/worklist.mjs';
const fail=code=>{throw new SubmissionError(code);};
const exact=(v,keys)=>v!==null&&typeof v==='object'&&Object.getPrototypeOf(v)===Object.prototype&&Object.keys(v).length===keys.length&&keys.every(k=>Object.hasOwn(v,k));
const positive=n=>Number.isSafeInteger(n)&&n>0;
const hash=v=>typeof v==='string'&&/^[a-f0-9]{64}$/.test(v);
const timestamp=v=>typeof v==='string'&&/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$/.test(v)&&Number.isFinite(Date.parse(v))&&new Date(v).toISOString()===v;
const profileKeys=['enabled','profileId','destination','documentNamespace','documentTypes'];
const bindings=['documentNamespace','publicationKey','destination','subjectRef','encounterRef','documentType','revision','approvedBy','approvedAt','approvedText'];
const receiptKeys=['envelopeDigest','observation','complete','matches','evidenceRef','recordRef','recordVersion',...bindings];

// Diagnostic only. No HTTP status establishes authoritative clinical acceptance.
// A target adapter must separately validate FHIR response bodies/transaction entries if selected.
export function classifyAcknowledgement(status) {
 if(status===null)return 'unknown';
 if(!Number.isInteger(status)||status<100||status>599)throw new TypeError('invalid HTTP status');
 if(status===200)return 'existing_or_technical_ack';
 if(status===201)return 'created_technical_ack';
 if(status===202)return 'pending';
 if(status===409||status===412)return 'conflict';
 return 'failed_or_unknown';
}

export class ExchangeModel extends AssuranceModel {
 constructor(options) {
  super(options);
  this.exchangeProfiles=options.exchangeProfiles??new Map();
  if(!(this.exchangeProfiles instanceof Map))fail('invalid');
  this.exchangeCommit=null;
 }
 profile(job) {
  const p=this.exchangeProfiles.get(job.metadata.service);
  if(p===undefined)fail('disabled');
  if(!exact(p,profileKeys)||typeof p.enabled!=='boolean'||![p.profileId,p.destination,p.documentNamespace].every(validRef)||!hasScopes(p.documentTypes)||new Set(p.documentTypes).size!==p.documentTypes.length)fail('profile');
  if(!p.enabled)fail('disabled');
  if(!p.documentTypes.includes(job.metadata.documentType))fail('profile');
  if(!hasScopes(this.destinations.get(job.metadata.service))||!this.destinations.get(job.metadata.service).includes(p.destination))fail('mismatch');
  return p;
 }
 exchangeJob(actor,key) {
  if(!validKey(key))fail('invalid');
  const job=this.jobs.get(key);this.requireOwner(actor,job);this.checkFile(job);
  if(this.project(job).state==='Hold')fail('integrity');
  return job;
 }
 envelope(actor,key) {
  const job=this.exchangeJob(actor,key),p=this.profile(job);
  if(!['TransferPending','Transferred'].includes(job.status)||!job.handoff?.exchangeProfileDigest)fail('not_ready');
  const profileDigest=artifactDigest(p);
  if(profileDigest!==job.handoff.exchangeProfileDigest||p.destination!==job.handoff.destination)fail('mismatch');
  const value={schemaVersion:'cd07-envelope-1',authorisesDispatch:false,jobKey:key,service:job.metadata.service,profileId:p.profileId,profileDigest,documentNamespace:p.documentNamespace,publicationKey:`${key}.revision-${job.approvedRevision}`,handoffKey:job.handoff.key,destination:job.handoff.destination,subjectRef:job.approvedSubjectRef,encounterRef:job.approvedEncounterRef,documentType:job.metadata.documentType,revision:job.approvedRevision,approvedBy:job.approvedBy,approvedAt:job.approvedAt,approvedText:job.approvedText};
  return Object.freeze({...value,envelopeDigest:artifactDigest(value)});
 }
 prepareExchange(actor,command,fault='') {
  if(command?.action!=='beginTransfer')fail('invalid');
  const job=this.exchangeJob(actor,command.jobKey),p=this.profile(job);
  if(command.value?.destination!==p.destination)fail('profile');
  // Same-row profile binding is committed with the existing CAS handoff; no second queue.
  this.exchangeCommit={command,profileDigest:artifactDigest(p)};
  try {this.review(actor,command,fault);} finally {this.exchangeCommit=null;}
  return this.envelope(actor,command.jobKey);
 }
 pendingExchange(actor,key) {
  const job=this.exchangeJob(actor,key);
  if(job.status!=='TransferPending')fail('not_ready');
  return this.envelope(actor,key);
 }
 confirmExchange(actor,command,receipt,fault='') {
  if(command?.action!=='confirmTransfer')fail('invalid');
  const envelope=this.envelope(actor,command.jobKey);
  if(!exact(receipt,receiptKeys)||!hash(receipt.envelopeDigest)||!['accepted','pending','unknown','failed','conflict'].includes(receipt.observation)||typeof receipt.complete!=='boolean'||!Number.isSafeInteger(receipt.matches)||receipt.matches<0||!positive(receipt.revision)||!['evidenceRef','recordRef','recordVersion','documentNamespace','publicationKey','destination','subjectRef','encounterRef','documentType','approvedBy'].every(k=>validRef(receipt[k]))||!timestamp(receipt.approvedAt)||!validText(receipt.approvedText,20000))fail('invalid');
  if(receipt.observation!=='accepted'||receipt.complete!==true||receipt.matches!==1)fail('unconfirmed');
  if(receipt.envelopeDigest!==envelope.envelopeDigest||bindings.some(k=>receipt[k]!==envelope[k])||command.value?.recordRef!==receipt.recordRef)fail('mismatch');
  const receiptDigest=artifactDigest(receipt),job=this.jobs.get(command.jobKey);
  if(job.status==='Transferred'&&job.handoff.exchangeReceiptDigest!==receiptDigest)fail('conflict');
  // A native adapter must authenticate authoritative readback. Supplied data is only a test contract.
  this.exchangeCommit={command,receiptDigest,recordVersion:receipt.recordVersion,evidenceRef:receipt.evidenceRef};
  try {return this.review(actor,command,fault);} finally {this.exchangeCommit=null;}
 }
 commitChange(actor,command,job,next,fingerprint,fault) {
  const c=this.exchangeCommit;
  if(c?.command===command) {
   if(command.action==='beginTransfer')next.handoff={...next.handoff,exchangeProfileDigest:c.profileDigest};
   if(command.action==='confirmTransfer')next.handoff={...next.handoff,exchangeReceiptDigest:c.receiptDigest,recordVersion:c.recordVersion,readbackEvidenceRef:c.evidenceRef};
  }
  return super.commitChange(actor,command,job,next,fingerprint,fault);
 }
}
