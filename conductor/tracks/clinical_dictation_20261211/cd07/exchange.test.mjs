// SPDX-License-Identifier: Apache-2.0
// Fictional interface contracts only; no EHR, network, patient or native authority.
import test from 'node:test';
import assert from 'node:assert/strict';
import { randomUUID } from 'node:crypto';
import { ExchangeModel, classifyAcknowledgement } from './exchange.mjs';
import { SubmissionError } from '../cd01/submission.mjs';
const refs={subjectRef:'FICTIONAL-SUBJECT',encounterRef:'FICTIONAL-VISIT'};
const text='Fictional correspondence for interface testing.';
const target={...refs,destination:'record-simulation'};
const profile={enabled:true,profileId:'fictional-profile-v1',destination:'record-simulation',documentNamespace:'fictional-documents',documentTypes:['letter']};
const denies=(fn,code)=>assert.throws(fn,e=>e instanceof SubmissionError&&e.code===code);
function setup({enabled=true,returned=true,approved=true}={}) {
 const m=new ExchangeModel({roles:new Map([['author',{submit:['alpha']}],['reader',{receive:['alpha']}],['other',{submit:['alpha']}]]),maxBytes:1000,destinations:new Map([['alpha',['record-simulation']]]),exchangeProfiles:enabled?new Map([['alpha',structuredClone(profile)]]):undefined});
 const key=randomUUID();const bytes=Buffer.concat([Buffer.from('OggS'),Buffer.alloc(100,3)]);
 m.submit('author',{jobKey:key,service:'alpha',...refs,documentType:'letter',priority:'routine',audioJson:JSON.stringify(`data:audio/ogg;base64,${bytes.toString('base64')}`)});
 const work=(action,value)=>m.work('reader',{jobKey:key,operationKey:randomUUID(),expectedVersion:m.jobs.get(key).version,action,...(value===undefined?{}:{value})});
 const command=(action,value)=>({jobKey:key,operationKey:randomUUID(),expectedVersion:m.jobs.get(key).version,expectedRevision:m.jobs.get(key).draftRevision??0,action,value});
 work('claim');work('saveDraft',text);if(returned)work('return');
 if(returned&&approved)m.review('author',command('approve',{...refs,reviewedText:text,audioReviewed:true}));
 const begin=()=>command('beginTransfer',target);
 const prepare=()=>m.prepareExchange('author',begin());
 const receipt=e=>({envelopeDigest:e.envelopeDigest,observation:'accepted',complete:true,matches:1,evidenceRef:'FICTIONAL-READBACK',recordRef:'FICTIONAL-DOCUMENT',recordVersion:'v1',documentNamespace:e.documentNamespace,publicationKey:e.publicationKey,destination:e.destination,subjectRef:e.subjectRef,encounterRef:e.encounterRef,documentType:e.documentType,revision:e.revision,approvedBy:e.approvedBy,approvedAt:e.approvedAt,approvedText:e.approvedText});
 const confirm=(r)=>command('confirmTransfer',{...target,handoffKey:m.jobs.get(key).handoff.key,recordRef:r.recordRef,readBackMatches:true});
 const absent=()=>m.review('author',command('resolveAbsent',{...target,handoffKey:m.jobs.get(key).handoff.key,evidenceRef:'FICTIONAL-COMPLETE-ABSENCE',confirmedAbsent:true}));
 return {m,key,command,begin,prepare,receipt,confirm,absent};
}
test('optional exchange is disabled by default and manual workflow still completes',()=>{
 const {m,key,begin,command}=setup({enabled:false});denies(()=>m.prepareExchange('author',begin()),'disabled');assert.equal(m.jobs.get(key).status,'Verified');
 const pending=m.review('author',begin());m.review('author',command('confirmTransfer',{...target,handoffKey:pending.handoffKey,recordRef:'FICTIONAL-MANUAL',readBackMatches:true}));assert.equal(m.jobs.get(key).status,'Transferred');
});
test('unapproved draft cannot produce an exchange envelope',()=>{const {m,key,prepare}=setup({approved:false});denies(prepare,'not_ready');assert.equal(m.jobs.get(key).status,'AwaitingReview');});
test('non-originator cannot prepare or resume the envelope',()=>{const {m,key,begin,prepare}=setup();denies(()=>m.prepareExchange('other',begin()),'denied');prepare();denies(()=>m.pendingExchange('reader',key),'denied');});
test('prepared envelope binds approval, type, identity and destination without dispatch',()=>{
 const {m,key,prepare}=setup();const e=prepare();assert.equal(e.approvedText,text);assert.equal(e.subjectRef,refs.subjectRef);assert.equal(e.documentType,'letter');assert.equal(e.publicationKey,`${key}.revision-1`);assert.equal(e.authorisesDispatch,false);assert.equal(m.jobs.get(key).status,'TransferPending');assert.ok(Object.isFrozen(e));assert.equal(e.envelopeDigest.length,64);
});
test('preparation uses the existing pending lock and cannot create another lane',()=>{const {m,key,prepare,begin}=setup();prepare();denies(prepare,'not_ready');denies(()=>m.review('author',begin()),'not_ready');assert.equal(m.history.get(key).filter(h=>h.action==='beginTransfer').length,1);});
test('lost begin response reconciles to the same immutable envelope and handoff',()=>{const {m,key,begin}=setup();const c=begin();denies(()=>m.prepareExchange('author',c,'afterCommit'),'unknown');const e=m.pendingExchange('author',key);assert.deepEqual(m.prepareExchange('author',c),e);assert.equal(m.jobs.get(key).handoffAttempt,1);});
test('failed precommit preparation leaves manual start available',()=>{const {m,key,begin}=setup();denies(()=>m.prepareExchange('author',begin(),'beforeCommit'),'unknown');assert.equal(m.jobs.get(key).status,'Verified');assert.equal(m.review('author',begin()).state,'TransferPending');});
test('malformed or wrong target profile fails before creating a lock',()=>{
 for(const change of [{enabled:'true'},{documentTypes:'letter'},{documentTypes:['letter',null]},{profileId:''},{extra:true}]){const {m,key,prepare}=setup();Object.assign(m.exchangeProfiles.get('alpha'),change);denies(prepare,'profile');assert.equal(m.jobs.get(key).status,'Verified');}
});
test('unsupported document type is held before preparation',()=>{const {m,key,prepare}=setup();m.exchangeProfiles.get('alpha').documentTypes=['note'];denies(prepare,'profile');assert.equal(m.jobs.get(key).status,'Verified');});
test('HTTP status alone never authorises a clinical-record confirmation',()=>{
 assert.equal(classifyAcknowledgement(200),'existing_or_technical_ack');assert.equal(classifyAcknowledgement(201),'created_technical_ack');assert.equal(classifyAcknowledgement(202),'pending');assert.equal(classifyAcknowledgement(412),'conflict');assert.equal(classifyAcknowledgement(409),'conflict');assert.equal(classifyAcknowledgement(null),'unknown');assert.equal(classifyAcknowledgement(500),'failed_or_unknown');assert.throws(()=>classifyAcknowledgement('201'),TypeError);
 const {m,key,prepare,confirm}=setup();prepare();denies(()=>m.confirmExchange('author',confirm({recordRef:'FICTIONAL-DOCUMENT'}),{status:201}),'invalid');assert.equal(m.jobs.get(key).status,'TransferPending');
});
test('complete target readback plus explicit owner confirmation completes existing handoff',()=>{const {m,key,prepare,receipt,confirm}=setup();const r=receipt(prepare());const result=m.confirmExchange('author',confirm(r),r);assert.equal(result.state,'Transferred');assert.equal(m.history.get(key).at(-1).action,'confirmTransfer');});
test('pending unknown failed and conflicted observations retain ownership and lock',()=>{
 for(const observation of ['pending','unknown','failed','conflict']){const {m,key,prepare,receipt,confirm}=setup();const r={...receipt(prepare()),observation};denies(()=>m.confirmExchange('author',confirm(r),r),'unconfirmed');assert.equal(m.jobs.get(key).status,'TransferPending');}
});
test('incomplete, zero and multiple readback matches cannot release pending state',()=>{
 for(const change of [{complete:false},{matches:0},{matches:2}]){const {m,key,prepare,receipt,confirm}=setup();const r={...receipt(prepare()),...change};denies(()=>m.confirmExchange('author',confirm(r),r),'unconfirmed');assert.equal(m.jobs.get(key).status,'TransferPending');}
});
test('readback must match every immutable document binding',()=>{
 for(const change of [{subjectRef:'FICTIONAL-OTHER'},{encounterRef:'OTHER-VISIT'},{documentType:'note'},{revision:2},{approvedText:'Different fictional text.'},{approvedBy:'other'},{approvedAt:'2026-12-10T00:00:00.000Z'},{destination:'other'},{documentNamespace:'other'},{publicationKey:'other'},{envelopeDigest:'0'.repeat(64)}]){const {m,key,prepare,receipt,confirm}=setup();const r={...receipt(prepare()),...change};denies(()=>m.confirmExchange('author',confirm(r),r),'mismatch');assert.equal(m.jobs.get(key).status,'TransferPending');}
});
test('readback has bounded exact fields and a real logical record/version/evidence reference',()=>{
 for(const change of [{recordRef:''},{recordVersion:''},{evidenceRef:''},{extra:'unreviewed'},{revision:'1'},{matches:'1'},{complete:'true'}]){const {m,key,prepare,receipt,confirm}=setup();const r={...receipt(prepare()),...change};denies(()=>m.confirmExchange('author',confirm(r),r),'invalid');assert.equal(m.jobs.get(key).status,'TransferPending');}
});
test('readback cannot confirm a different external record reference',()=>{const {m,key,prepare,receipt,confirm}=setup();const r=receipt(prepare()),c=confirm(r);c.value.recordRef='OTHER-DOCUMENT';denies(()=>m.confirmExchange('author',c,r),'mismatch');assert.equal(m.jobs.get(key).status,'TransferPending');});
test('confirmation still needs explicit originating clinician and matching command',()=>{const {m,key,prepare,receipt,confirm}=setup();const r=receipt(prepare()),c=confirm(r);denies(()=>m.confirmExchange('other',c,r),'denied');c.value.readBackMatches=false;denies(()=>m.confirmExchange('author',c,r),'invalid');assert.equal(m.jobs.get(key).status,'TransferPending');});
test('stale command cannot confirm after target readback',()=>{const {m,prepare,receipt,confirm}=setup();const r=receipt(prepare()),c=confirm(r);c.expectedVersion--;denies(()=>m.confirmExchange('author',c,r),'conflict');});
test('lost confirmation response replays without duplicate history or record',()=>{
 const {m,key,prepare,receipt,confirm}=setup();const r=receipt(prepare()),c=confirm(r);denies(()=>m.confirmExchange('author',c,r,'afterCommit'),'unknown');const version=m.jobs.get(key).version;assert.equal(m.confirmExchange('author',c,r).state,'Transferred');assert.equal(m.jobs.get(key).version,version);assert.equal(m.history.get(key).filter(h=>h.action==='confirmTransfer').length,1);
});
test('failed confirmation before commit keeps pending lock and exact retry succeeds',()=>{const {m,key,prepare,receipt,confirm}=setup();const r=receipt(prepare()),c=confirm(r);denies(()=>m.confirmExchange('author',c,r,'beforeCommit'),'unknown');assert.equal(m.jobs.get(key).status,'TransferPending');assert.equal(m.confirmExchange('author',c,r).state,'Transferred');});
test('verified absence changes attempt identity but preserves document publication identity',()=>{
 const {m,prepare,receipt,confirm,absent}=setup();const first=prepare(),old=receipt(first);absent();const next=prepare();assert.equal(next.publicationKey,first.publicationKey);assert.notEqual(next.handoffKey,first.handoffKey);denies(()=>m.confirmExchange('author',confirm(old),old),'mismatch');
});
test('amending after confirmed absence requires new approval and new publication revision',()=>{
 const {m,prepare,command,absent}=setup();const first=prepare();absent();m.review('author',command('correct',{text:'Revised fictional text.'}));denies(prepare,'not_ready');m.review('author',command('approve',{...refs,reviewedText:'Revised fictional text.',audioReviewed:true}));assert.notEqual(prepare().publicationKey,first.publicationKey);
});
test('profile changes invalidate previous envelope readback',()=>{const {m,key,prepare,receipt,confirm}=setup();const r=receipt(prepare());m.exchangeProfiles.get('alpha').profileId='fictional-profile-v2';denies(()=>m.confirmExchange('author',confirm(r),r),'mismatch');assert.equal(m.jobs.get(key).status,'TransferPending');});
test('disabled option leaves pending work for authorised manual reconciliation',()=>{
 const {m,key,prepare,receipt,confirm}=setup();const r=receipt(prepare());m.exchangeProfiles.get('alpha').enabled=false;denies(()=>m.confirmExchange('author',confirm(r),r),'disabled');assert.equal(m.jobs.get(key).status,'TransferPending');assert.equal(m.review('author',confirm(r)).state,'Transferred');
});
test('revoked owner or destination prevents resuming and confirmation',()=>{
 const {m,key,prepare,receipt,confirm}=setup();const r=receipt(prepare()),c=confirm(r);m.roles.delete('author');denies(()=>m.pendingExchange('author',key),'denied');denies(()=>m.confirmExchange('author',c,r),'denied');
 const other=setup();const e=other.prepare();other.m.destinations.set('alpha',[]);denies(()=>other.m.pendingExchange('author',other.key),'mismatch');denies(()=>other.m.confirmExchange('author',other.confirm(other.receipt(e)),other.receipt(e)),'mismatch');
});
test('corrupt approval/history/audio cannot be exported or confirmed',()=>{
 const {m,key,prepare,receipt,confirm}=setup();const e=prepare(),r=receipt(e);m.files.get(`${key}.ogg`).bytes[20]^=1;denies(()=>m.pendingExchange('author',key),'integrity');denies(()=>m.confirmExchange('author',confirm(r),r),'integrity');
});
test('completed transfer cannot be prepared or resumed for dispatch',()=>{const {m,key,prepare,receipt,confirm}=setup();const r=receipt(prepare());m.confirmExchange('author',confirm(r),r);denies(prepare,'not_ready');denies(()=>m.pendingExchange('author',key),'not_ready');});
test('wrong command action cannot start or complete an exchange',()=>{const {m,key,command,prepare,receipt}=setup();denies(()=>m.prepareExchange('author',command('reopen',{reason:'Check.'})),'invalid');const r=receipt(prepare());denies(()=>m.confirmExchange('author',command('resolveAbsent',{}),r),'invalid');assert.equal(m.jobs.get(key).status,'TransferPending');});

test('profile destination must be currently approved',()=>{const {m,key,prepare}=setup();m.exchangeProfiles.get('alpha').destination='other';denies(prepare,'mismatch');assert.equal(m.jobs.get(key).status,'Verified');});
test('pending exchange pins profile identity and rejects changed namespace on resume or replay',()=>{const {m,key,begin}=setup();const c=begin();m.prepareExchange('author',c);m.exchangeProfiles.get('alpha').documentNamespace='other-namespace';denies(()=>m.pendingExchange('author',key),'mismatch');denies(()=>m.prepareExchange('author',c),'mismatch');assert.equal(m.jobs.get(key).status,'TransferPending');});
test('manual pending handoff cannot silently become an electronic dispatch lane',()=>{const {m,key,begin}=setup();m.review('author',begin());denies(()=>m.pendingExchange('author',key),'not_ready');});
test('readback version and evidence are preserved in the same transition history',()=>{const {m,key,prepare,receipt,confirm}=setup();const r=receipt(prepare());m.confirmExchange('author',confirm(r),r);const h=m.history.get(key).at(-1).handoff;assert.equal(h.recordVersion,r.recordVersion);assert.equal(h.readbackEvidenceRef,r.evidenceRef);assert.equal(h.exchangeReceiptDigest.length,64);});
test('a changed readback cannot masquerade as an exact completed retry',()=>{const {m,prepare,receipt,confirm}=setup();const r=receipt(prepare()),c=confirm(r);m.confirmExchange('author',c,r);denies(()=>m.confirmExchange('author',c,{...r,recordVersion:'v2'}),'conflict');});
