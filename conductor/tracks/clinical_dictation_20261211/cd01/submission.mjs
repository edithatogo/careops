// SPDX-License-Identifier: Apache-2.0
// Source-only acceptance oracle: NOT a service, durable store, or production security boundary.
import { createHash } from 'node:crypto';

const KEY = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;
const REF = /^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$/;
const FIELDS = ['jobKey','service','subjectRef','encounterRef','documentType','priority','audioJson'];
const FORMATS = new Map([['audio/ogg','ogg'],['audio/mp4','mp4'],['audio/3gpp','3gp']]);
const DOCUMENTS = ['letter','discharge','note','other'];
const PRIORITIES = ['routine','urgent'];
// CD-02/03 extend the lifecycle without changing the original durable submission receipt.
export const isCommitted = (state) => ['Submitted','Transcribing','ClarificationRequested','AwaitingReview','Verified','TransferPending','Transferred'].includes(state);
const hash = (bytes) => createHash('sha256').update(bytes).digest('hex');
export class SubmissionError extends Error {
  constructor(code) { super(code); this.name = 'SubmissionError'; this.code = code; }
}
const fail = (code) => { throw new SubmissionError(code); };
export const validRef = (v) => typeof v === 'string' && REF.test(v) && !/[\r\n]/.test(v);
export const validKey = (v) => typeof v === 'string' && KEY.test(v) && v.length === 36;
export const hasScopes = (v) => Array.isArray(v) && v.length > 0 && v.every(validRef);
const same = (a,b) => JSON.stringify(a) === JSON.stringify(b);

function validate(request, maxBytes) {
  if (!request || Object.getPrototypeOf(request) !== Object.prototype ||
      Object.keys(request).length !== FIELDS.length || FIELDS.some(k => !Object.hasOwn(request,k))) fail('invalid');
  const {jobKey,service,subjectRef,encounterRef,documentType,priority,audioJson} = request;
  if (!validKey(jobKey) || ![service,subjectRef,encounterRef].every(validRef) ||
      !DOCUMENTS.includes(documentType) || !PRIORITIES.includes(priority) ||
      typeof audioJson !== 'string' || audioJson.length > 4*Math.ceil(maxBytes/3)+128) fail('invalid');
  let uri;
  try { uri = JSON.parse(audioJson); } catch { fail('invalid'); }
  if (typeof uri !== 'string') fail('invalid');
  const match = /^data:([a-z0-9/]+);base64,([A-Za-z0-9+/]+={0,2})$/.exec(uri);
  if (!match || match[0] !== uri || !FORMATS.has(match[1])) fail('invalid');
  const mime = match[1], bytes = Buffer.from(match[2],'base64');
  if (bytes.length < 12 || bytes.length > maxBytes || bytes.toString('base64') !== match[2]) fail('invalid');
  // Container sniff only; no claim of complete audio decoding or actual speech.
  if (mime === 'audio/ogg' ? bytes.subarray(0,4).toString() !== 'OggS' :
      bytes.subarray(4,8).toString() !== 'ftyp') fail('invalid');
  return {jobKey, bytes, metadata:{service,subjectRef,encounterRef,documentType,priority,mime,size:bytes.length},
    fileName:`${jobKey}.${FORMATS.get(mime)}`};
}

export class SubmissionModel {
  // In-memory, synchronous test double for independently committed list and file writes.
  // Do not use these maps as a runtime API. They expose fault injection to tests only.
  constructor({roles,maxBytes}) {
    if (!(roles instanceof Map) || !Number.isSafeInteger(maxBytes) || maxBytes < 12) fail('invalid');
    this.roles = roles; this.maxBytes = maxBytes; this.jobs = new Map(); this.files = new Map();
  }
  can(actor, kind, service) {
    const scopes = this.roles.get(actor)?.[kind];
    return hasScopes(scopes) && scopes.includes(service);
  }
  requireOwner(actor, job) {
    if (!job || job.owner !== actor || !this.can(actor,'submit',job.metadata.service)) fail('denied');
  }
  checkFile(job) {
    const f = this.files.get(job.fileName);
    if (!f || f.bytes.length !== job.metadata.size || f.digest !== hash(f.bytes) ||
        (isCommitted(job.status) && f.digest !== job.digest)) fail('integrity');
    return f;
  }
  receipt(job) { return {jobKey:job.key,outcome:'Submitted',submittedAt:job.submittedAt}; }
  submit(actor, request, fault = '') {
    const p = validate(request,this.maxBytes);
    if (!this.can(actor,'submit',p.metadata.service)) fail('denied');
    let j = this.jobs.get(p.jobKey);
    if (j) {
      this.requireOwner(actor,j);
      if (!same(j.metadata,p.metadata) || j.fileName !== p.fileName) fail('conflict');
      if (isCommitted(j.status)) {
        if (!this.checkFile(j).bytes.equals(p.bytes)) fail('conflict');
        return this.receipt(j);
      }
      if (j.status !== 'Staging') fail('conflict');
    } else {
      j = {key:p.jobKey,owner:actor,metadata:p.metadata,fileName:p.fileName,status:'Staging',version:1,createdAt:new Date().toISOString()};
      this.jobs.set(p.jobKey,j); // unique indexed key in native candidate
    }
    const expectedVersion = j.version;
    if (fault === 'afterStage') fail('unknown');
    // First successful file write binds original audio. Before that, only immutable
    // metadata/format/size have been reserved; UI must retain original recording.
    // Native route must prove atomic create-if-absent, never overwrite on retry.
    if (!this.files.has(j.fileName)) this.files.set(j.fileName,{bytes:Buffer.from(p.bytes),digest:hash(p.bytes)});
    if (fault === 'afterFile') fail('unknown');
    const f = this.checkFile(j);
    if (!f.bytes.equals(p.bytes)) fail('conflict');
    if (fault === 'afterReadback') fail('unknown');
    if (fault === 'staleVersion') j.version += 1;
    // Model exact If-Match and reauthorization. Native CAS/readback is still held.
    this.requireOwner(actor,j);
    if (j.version !== expectedVersion || j.status !== 'Staging') fail('conflict');
    j.status = 'Submitted'; j.version += 1; j.digest = f.digest;
    j.submittedAt = new Date().toISOString(); j.submittedVersion = j.version;
    if (fault === 'afterCommit') fail('unknown');
    return this.status(actor,p.jobKey);
  }
  status(actor,key) {
    if (!validKey(key)) fail('invalid');
    if (!hasScopes(this.roles.get(actor)?.submit)) fail('denied');
    const j = this.jobs.get(key);
    // Public command should map absent/denied to a common outward response.
    if (!j) return {jobKey:key,outcome:'NotFound'};
    this.requireOwner(actor,j);
    if (j.status === 'Staging' && !this.files.has(j.fileName)) return {jobKey:key,outcome:'Pending'};
    try { this.checkFile(j); } catch (e) {
      if (e instanceof SubmissionError && e.code === 'integrity') return {jobKey:key,outcome:'Hold'};
      throw e;
    }
    return j.status === 'Staging' ? {jobKey:key,outcome:'Pending'} : isCommitted(j.status) ? this.receipt(j) : {jobKey:key,outcome:'Hold'};
  }
  playback(actor,key) {
    if (!validKey(key)) fail('invalid');
    const j = this.jobs.get(key);
    if (!j || !((j.owner === actor && this.can(actor,'submit',j.metadata.service)) ||
      this.can(actor,'receive',j.metadata.service))) fail('denied');
    if (!isCommitted(j.status)) fail('not_ready');
    return Buffer.from(this.checkFile(j).bytes);
  }
}
