// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';
import assert from 'node:assert/strict';
import { applyRefresh } from '../selection_sheet/recurring_apply.mjs';

const sourceId = 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa';
const listId = 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb';
const sourceTag = `"{${sourceId}},2"`;
const target = {sourceId, listId, scope: 'DEMO'};
const qualification = {kind: 'conditional-list-update-qualification', status: 'passed', listId, sourceId,
  itemEtagEnforced: true, staleStaffEditRejected: true, currentWriteReadBack: true, permittedByPolicy: true,
  receiptSha256: 'a'.repeat(64)};
const prior = {Title: 'DEMO-A', ApplicationRef: 'DEMO-A', FlowScope: 'DEMO', Unit: 'Example unit',
  SourceStatus: 'Outstanding', SourcePresence: 'Present', SourceVersion: `"{${sourceId}},1"`};
const plan = {kind: 'conditional-refresh-candidates', sourceSha256: 'b'.repeat(64), sourceEtag: sourceTag,
  changes: [{applicationRef: 'DEMO-A', itemId: 7, itemEtag: '"1"', preimage: prior,
    patch: {SourceStatus: 'Received', SourceVersion: sourceTag}, reviewRequired: false}]};

function fixture() {
  let item = {...prior, ID: 7, itemEtag: '"1"', FollowUpStatus: 'In progress', ReceivedDate: null};
  let sends = 0;
  const events = [];
  const effects = {listId, rules: [], receivers: [], subscriptions: [], currentUserId: 1,
    directAssignments: [{id: 1, type: 1}], siteAdminIds: [1], inspectedAlerts: [{userId: 1, complete: true, listIds: []}]};
  const io = {
    source: async () => ({fileId: sourceId, etag: sourceTag}),
    target: async () => ({listId, versioned: true, uniqueReferences: true}),
    effects: async () => effects,
    assertReady: async () => {},
    byId: async () => ({...item}),
    conditionalUpdate: async (_id, etag, patch) => {
      sends++;
      if (item.itemEtag !== etag) return {status: 412};
      item = {...item, ...patch, itemEtag: '"2"'};
      return {status: 204};
    },
  };
  const journal = {unresolved: [], attempted: [], append: async event => events.push(event)};
  return {io, journal, events, effects, getItem: () => ({...item}), getSends: () => sends,
    editItem: changes => { item = {...item, ...changes}; }};
}

test('source update is conditional and leaves staff fields untouched', async () => {
  const f = fixture();
  const result = await applyRefresh(plan, target, qualification, f.io, f.journal);
  assert.equal(result.updated, 1);
  assert.equal(f.getItem().SourceStatus, 'Received');
  assert.equal(f.getItem().FollowUpStatus, 'In progress');
  assert.equal(f.getItem().ReceivedDate, null);
  assert.deepEqual(f.events.map(e => e.phase), ['intent', 'verified']);
  assert.equal(f.getSends(), 1);
});

test('staff edit between read and update produces a held conflict', async () => {
  const f = fixture(), update = f.io.conditionalUpdate;
  f.io.conditionalUpdate = async (...args) => {
    f.editItem({FollowUpStatus: 'Complete', ReceivedDate: '2026-12-09', itemEtag: '"2"'});
    return update(...args);
  };
  const result = await applyRefresh(plan, target, qualification, f.io, f.journal);
  assert.equal(result.updated, 0);
  assert.equal(result.held[0].reason, 'concurrent edit');
  assert.equal(f.getItem().FollowUpStatus, 'Complete');
  assert.equal(f.getItem().ReceivedDate, '2026-12-09');
  assert.equal(f.getItem().SourceStatus, 'Outstanding');
  assert.deepEqual(f.events.map(e => e.phase), ['intent', 'conflict']);
});

test('uncertain sends stop and cannot be resent on replay', async () => {
  const f = fixture(); let sends = 0;
  f.io.conditionalUpdate = async () => { sends++; throw Error('network lost'); };
  await assert.rejects(applyRefresh(plan, target, qualification, f.io, f.journal), /UPDATE_OUTCOME_UNCERTAIN/);
  assert.deepEqual(f.events.map(e => e.phase), ['intent', 'uncertain']);
  f.journal.unresolved.push(f.events[0].operation);
  await assert.rejects(applyRefresh(plan, target, qualification, f.io, f.journal), /UNCERTAIN_NEEDS_RECONCILIATION/);
  assert.equal(sends, 1);
});

test('active subscriptions prevent all item writes', async () => {
  const f = fixture(); f.effects.subscriptions.push({expirationDateTime: new Date(Date.now() + 600000).toISOString()});
  await assert.rejects(applyRefresh(plan, target, qualification, f.io, f.journal), /NOTIFICATION_EFFECTS_UNQUALIFIED/);
  assert.equal(f.getSends(), 0);
  assert.deepEqual(f.events, []);
});

test('unqualified route and a changed source both prevent writes', async () => {
  const f = fixture();
  await assert.rejects(applyRefresh(plan, target, {...qualification, permittedByPolicy: false}, f.io, f.journal), /UPDATE_ROUTE_UNQUALIFIED/);
  f.io.source = async () => ({fileId: sourceId, etag: `"{${sourceId}},3"`});
  await assert.rejects(applyRefresh(plan, target, qualification, f.io, f.journal), /SOURCE_CHANGED/);
  assert.equal(f.getSends(), 0);
});

test('already attempted and target-version drift are held without sending', async () => {
  const f = fixture();
  f.editItem({itemEtag: '"2"', FollowUpStatus: 'Complete'});
  const result = await applyRefresh(plan, target, qualification, f.io, f.journal);
  assert.equal(result.held[0].reason, 'target changed');
  assert.equal(f.getSends(), 0);
  assert.deepEqual(f.events, []);
});

test('real journal survives a verified fictional run and advances the ledger', async t => {
  const fs = await import('node:fs');
  const os = await import('node:os');
  const path = await import('node:path');
  const {openRefreshJournal, advanceRefreshLedger} = await import('../selection_sheet/recurring_journal.mjs');
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'refresh-engine-'));
  t.after(() => fs.rmSync(dir, {recursive: true, force: true}));
  const file = path.join(dir, 'journal'), binding = {sourceId, listId, planSha256: 'a'.repeat(64)};
  const f = fixture(), journal = openRefreshJournal(file, binding);
  await applyRefresh(plan, target, qualification, f.io, journal);
  journal.close();
  const recovered = openRefreshJournal(file, binding);
  const ledger = {kind: 'verified-refresh-ledger', records: {'DEMO-A': {id: 7, fields: prior}}};
  assert.equal(advanceRefreshLedger(ledger, recovered.events).records['DEMO-A'].fields.SourceStatus, 'Received');
  assert.equal(recovered.unresolved.length, 0);
  assert.equal(recovered.attempted.length, 1);
  recovered.close();
});

test('notification effects are checked again after an update', async () => {
  const f = fixture(); let calls = 0;
  f.io.effects = async () => {
    calls++;
    if (calls === 3) f.effects.rules.push({id: 'fictional-new-rule'});
    return f.effects;
  };
  await assert.rejects(applyRefresh(plan, target, qualification, f.io, f.journal), /NOTIFICATION_EFFECTS_UNQUALIFIED/);
  assert.equal(f.getSends(), 1);
  assert.deepEqual(f.events.map(e => e.phase), ['intent', 'verified']);
});

test('scheduled fictional capture, plan, journal, conditional update and replay compose end to end', async t => {
  const fs = await import('node:fs'), os = await import('node:os'), path = await import('node:path');
  const {openRefreshJournal} = await import('../selection_sheet/recurring_journal.mjs');
  const {runCapturedCycle, runScheduled} = await import('../selection_sheet/recurring_runner.mjs');
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'refresh-complete-'));
  t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
  const f=fixture(), journal=openRefreshJournal(path.join(dir,'journal'),{sourceId,listId,planSha256:'a'.repeat(64)});
  const seed={kind:'verified-refresh-ledger',planSha256:'a'.repeat(64),sourceId,listId,records:{'DEMO-A':{id:7,fields:prior}}};
  let captures=0, sleeps=0;
  const result=await runScheduled({lockFile:path.join(dir,'runner'),intervalMs:1000,maxCycles:2,sleep:async()=>{sleeps++;},
    execute:()=>runCapturedCycle({capture:async()=>{captures++;return {sourceEtag:sourceTag};},
      planCapture:async (capture,ledger)=>{assert.equal(capture.sourceEtag,sourceTag); return {...plan,changes:ledger.records['DEMO-A'].fields.SourceStatus==='Received'?[]:plan.changes};},
      seedLedger:seed,journal,target,qualification,io:f.io})});
  assert.equal(result.completed,2); assert.equal(captures,2); assert.equal(sleeps,1); assert.equal(f.getSends(),1);
  assert.equal(f.getItem().SourceStatus,'Received'); assert.equal(f.getItem().FollowUpStatus,'In progress');
  assert.equal(journal.verified.length,1); journal.close();
});
