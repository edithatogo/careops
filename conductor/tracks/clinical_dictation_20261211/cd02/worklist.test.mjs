// SPDX-License-Identifier: Apache-2.0
// Fictional inputs only; no runtime connections.
import test from 'node:test';
import assert from 'node:assert/strict';
import { randomUUID } from 'node:crypto';
import { WorklistModel } from './worklist.mjs';
import { SubmissionError } from '../cd01/submission.mjs';
const bytes = Buffer.concat([Buffer.from('OggS'), Buffer.alloc(100, 7)]);
const req = (opts = {}) => ({jobKey:randomUUID(),service:'alpha',subjectRef:'SYNTHETIC-A',encounterRef:'VISIT-A',documentType:'letter',priority:'routine',audioJson:JSON.stringify(`data:audio/ogg;base64,${bytes.toString('base64')}`),...opts});
const policy = () => new Map([
  ['author',{submit:['alpha']}],['other-author',{submit:['alpha']}],
  ['reader-a',{receive:['alpha']}],['reader-b',{receive:['alpha']}],
  ['outsider',{receive:['beta']}],['supervisor',{supervise:['alpha']}],
  ['other-supervisor',{supervise:['beta']}],
]);
const setup = (opts) => {const m = new WorklistModel({roles:policy(),maxBytes:1048576}); const q=req(opts); const r=m.submit('author',q); return {m,q,r,k:q.jobKey};};
const cmd = (m,k,action,value) => ({jobKey:k,operationKey:randomUUID(),expectedVersion:m.jobs.get(k).version,action,...(value===undefined?{}:{value})});
const run = (m,k,actor,action,value) => m.work(actor,cmd(m,k,action,value));
const claim = (m,k) => run(m,k,'reader-a','claim');
const denied = (fn,code='denied') => assert.throws(fn,e=>e instanceof SubmissionError && e.code===code);

test('malformed current receiving scope cannot discover or claim work',()=>{
  const {m,k}=setup();m.roles.set('reader-a',{receive:'not-alpha'});
  denied(()=>m.queue('reader-a'));denied(()=>claim(m,k));
  assert.equal(m.jobs.get(k).status,'Submitted');
  assert.equal(m.jobs.get(k).assignee,undefined);
});

test('malformed current supervisor and submitter scopes cannot open worklists',()=>{
  const {m}=setup();m.roles.set('supervisor',{supervise:'not-alpha'});
  m.roles.set('author',{submit:'not-alpha'});
  denied(()=>m.queue('supervisor'));denied(()=>m.ownJobs('author'));
});

test('queue orders urgent before routine then age, excludes staging and cross-service',()=>{
  const {m,k}=setup(); m.jobs.get(k).submittedAt='2026-01-02T00:00:00.000Z';
  const early=req();m.submit('author',early);m.jobs.get(early.jobKey).submittedAt='2026-01-01T00:00:00.000Z';
  const urgent=req({priority:'urgent'});m.submit('author',urgent);m.roles.set('beta-author',{submit:['beta']});m.submit('beta-author',req({service:'beta'}));
  denied(()=>m.submit('author',req(),'afterStage'),'unknown');
  assert.deepEqual(m.queue('reader-a').map(j=>j.jobKey),[urgent.jobKey,early.jobKey,k]);
  assert.equal(m.queue('outsider').length,1);
});
test('queue is minimal and ordinary roles without receive/supervise cannot use it',()=>{const {m,k}=setup();const item=m.queue('reader-a')[0];assert.equal(item.jobKey,k);for(const field of ['subjectRef','encounterRef','draftText','audio','owner','lastCommand','fileName']) assert.ok(!Object.hasOwn(item,field));denied(()=>m.queue('author'));});
test('same observed version: one of two claimants wins, loser receives conflict',()=>{const {m,k}=setup();const a=cmd(m,k,'claim'),b=cmd(m,k,'claim');const winner=m.work('reader-a',a);assert.equal(winner.state,'Transcribing');denied(()=>m.work('reader-b',b),'conflict');assert.equal(m.jobs.get(k).assignee,'reader-a');assert.equal(m.queue('reader-b').length,0);});
test('retry of last committed operation is idempotent after lost response',()=>{const {m,k}=setup();const a=cmd(m,k,'claim');denied(()=>m.work('reader-a',a,'afterCommit'),'unknown');const version=m.jobs.get(k).version;assert.equal(m.work('reader-a',a).version,version);assert.equal(m.jobs.get(k).version,version);assert.equal(m.history.get(k).length,1);});
test('same operation key with changed payload conflicts',()=>{const {m,k}=setup();claim(m,k);const a=cmd(m,k,'saveDraft','Synthetic draft A.');m.work('reader-a',a);denied(()=>m.work('reader-a',{...a,value:'Synthetic draft B.'}),'conflict');assert.equal(m.jobs.get(k).draftText,'Synthetic draft A.');});
test('older exact retry cannot overwrite after subsequent operation',()=>{const {m,k}=setup();claim(m,k);const a=cmd(m,k,'saveDraft','First.');m.work('reader-a',a);run(m,k,'reader-a','saveDraft','Second.');denied(()=>m.work('reader-a',a),'conflict');assert.equal(m.jobs.get(k).draftText,'Second.');});
test('fault before commit leaves state unchanged; same version retry succeeds',()=>{const {m,k}=setup();const a=cmd(m,k,'claim');denied(()=>m.work('reader-a',a,'beforeCommit'),'unknown');assert.equal(m.jobs.get(k).status,'Submitted');assert.equal(m.work('reader-a',a).state,'Transcribing');});
test('unauthorized service and supervisor cannot claim, edit or reassign',()=>{const {m,k}=setup();denied(()=>run(m,k,'outsider','claim'));denied(()=>run(m,k,'supervisor','claim'));claim(m,k);denied(()=>run(m,k,'reader-b','saveDraft','Other draft.'));denied(()=>run(m,k,'other-supervisor','reassign','reader-b'));denied(()=>run(m,k,'reader-a','reassign','reader-b'));});
test('revoked role cannot read, replay or edit',()=>{const {m,k}=setup();const a=cmd(m,k,'claim');m.work('reader-a',a);m.roles.delete('reader-a');denied(()=>m.work('reader-a',a));denied(()=>m.queue('reader-a'));denied(()=>m.detail('reader-a',k));denied(()=>m.playback('reader-a',k));});
test('draft versions survive save and supervisor reassignment',()=>{const {m,k}=setup();claim(m,k);run(m,k,'reader-a','saveDraft','First.');run(m,k,'reader-a','saveDraft','Second.');const r=run(m,k,'supervisor','reassign','reader-b');assert.equal(r.draftRevision,2);denied(()=>run(m,k,'reader-a','saveDraft','Overwrite.'));assert.equal(m.detail('reader-b',k).draftText,'Second.');assert.deepEqual(m.history.get(k).filter(h=>h.action==='saveDraft').map(h=>h.draftText),['First.','Second.']);});
test('reassignment only to eligible recipient, never clears draft',()=>{const {m,k}=setup();claim(m,k);run(m,k,'reader-a','saveDraft','Retain.');denied(()=>run(m,k,'supervisor','reassign','outsider'));denied(()=>run(m,k,'supervisor','reassign','unknown'));assert.equal(m.jobs.get(k).draftText,'Retain.');});
test('clarification preserves assignment and only original clinician can respond',()=>{const {m,k}=setup();claim(m,k);run(m,k,'reader-a','saveDraft','Draft.');run(m,k,'reader-a','requestClarification','Please confirm the intended wording.');assert.equal(m.detail('author',k).clarificationQuestion,'Please confirm the intended wording.');denied(()=>run(m,k,'other-author','respondClarification','Confirmed.'));denied(()=>run(m,k,'reader-a','return'),'not_ready');const r=run(m,k,'author','respondClarification','Confirmed.');assert.equal(r.state,'Transcribing');assert.equal(m.detail('reader-a',k).clarificationAnswer,'Confirmed.');assert.equal(m.detail('reader-a',k).draftText,'Draft.');});
test('supervisor reassigns a pending clarification without closing it',()=>{const {m,k}=setup();claim(m,k);run(m,k,'reader-a','requestClarification','Check wording.');run(m,k,'supervisor','reassign','reader-b');assert.equal(m.detail('reader-b',k).state,'ClarificationRequested');run(m,k,'author','respondClarification','Confirmed.');assert.equal(m.detail('reader-b',k).clarificationAnswer,'Confirmed.');});
test('return needs nonempty saved draft, is not approval, freezes current revision',()=>{const {m,k}=setup();claim(m,k);denied(()=>run(m,k,'reader-a','return'),'not_ready');run(m,k,'reader-a','saveDraft','Fictional clinical correspondence.');const r=run(m,k,'reader-a','return');assert.equal(r.state,'AwaitingReview');assert.equal(r.draftRevision,1);assert.equal(m.detail('author',k).draftText,'Fictional clinical correspondence.');assert.equal(m.detail('author',k).returnedRevision,1);assert.equal(m.queue('reader-a').length,0);denied(()=>run(m,k,'reader-a','saveDraft','New.'),'not_ready');denied(()=>run(m,k,'supervisor','reassign','reader-b'),'not_ready');});
test('clinician sees own committed status but no unreturned draft; non-assignee cannot read detail',()=>{const {m,k}=setup();claim(m,k);run(m,k,'reader-a','saveDraft','Not yet returned.');assert.ok(!Object.hasOwn(m.detail('author',k),'draftText'));denied(()=>m.detail('reader-b',k));denied(()=>m.detail('other-author',k));assert.ok(!Object.hasOwn(m.detail('supervisor',k),'draftText'));assert.deepEqual(m.ownJobs('author').map(j=>j.jobKey),[k]);assert.deepEqual(m.ownJobs('other-author'),[]);});
test('CD-01 submission receipt stays stable through later states; original audio playback remains valid',()=>{const {m,k,q,r}=setup();claim(m,k);run(m,k,'reader-a','saveDraft','Draft.');run(m,k,'reader-a','return');assert.deepEqual(m.submit('author',q),r);assert.deepEqual(m.status('author',k),r);assert.equal(m.jobs.get(k).status,'AwaitingReview');assert.deepEqual(m.playback('reader-a',k),bytes);});
test('integrity failure after claim prevents draft/return/playback and old submission retry',()=>{const {m,k,q}=setup();claim(m,k);const f=m.files.get(`${k}.ogg`);f.bytes[20]^=1;assert.equal(m.status('author',k).outcome,'Hold');assert.equal(m.queue('reader-a')[0].state,'Hold');denied(()=>run(m,k,'reader-a','saveDraft','Draft.'),'integrity');denied(()=>m.playback('reader-a',k),'integrity');denied(()=>m.submit('author',q),'integrity');});
test('staging is not claimable or visible to transcriptionists',()=>{const m=new WorklistModel({roles:policy(),maxBytes:1048576});const q=req();denied(()=>m.submit('author',q,'afterFile'),'unknown');assert.equal(m.queue('reader-a').length,0);denied(()=>run(m,q.jobKey,'reader-a','claim'),'not_ready');denied(()=>m.detail('reader-a',q.jobKey));});
test('malformed commands, unbounded text, invalid expected version and unexpected fields rejected',()=>{const {m,k}=setup();const a=cmd(m,k,'claim');for(const c of [{...a,expectedVersion:-1},{...a,expectedVersion:1.5},{...a,operationKey:'../bad'},{...a,actor:'reader-a'},{...a,value:'unexpected'},{...a,action:'approve'}])denied(()=>m.work('reader-a',c),'invalid');claim(m,k);for(const text of ['   ','x'.repeat(20001),'\u0000bad','\ud800'])denied(()=>run(m,k,'reader-a','saveDraft',text),'invalid');});
test('stale draft save cannot overwrite latest revision',()=>{const {m,k}=setup();claim(m,k);const a=cmd(m,k,'saveDraft','Old.'),b=cmd(m,k,'saveDraft','New.');m.work('reader-a',b);denied(()=>m.work('reader-a',a),'conflict');assert.equal(m.jobs.get(k).draftText,'New.');});
test('no notification is needed to discover new work or clinician return',()=>{const {m,k}=setup();assert.equal(m.queue('reader-a')[0].state,'Submitted');claim(m,k);run(m,k,'reader-a','saveDraft','Draft.');run(m,k,'reader-a','return');assert.equal(m.ownJobs('author')[0].state,'AwaitingReview');});
test('CD-02 playback requires owner or current assigned recipient; former assignee denied',()=>{const {m,k}=setup();assert.deepEqual(m.playback('author',k),bytes);denied(()=>m.playback('reader-a',k));claim(m,k);assert.deepEqual(m.playback('reader-a',k),bytes);denied(()=>m.playback('reader-b',k));run(m,k,'supervisor','reassign','reader-b');denied(()=>m.playback('reader-a',k));assert.deepEqual(m.playback('reader-b',k),bytes);denied(()=>m.playback('supervisor',k));});
