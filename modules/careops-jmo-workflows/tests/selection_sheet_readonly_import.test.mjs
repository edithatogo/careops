// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { runBatch, verifyEffects } from '../selection_sheet/readonly_import.mjs';
import { guardNativeRequest, openJournal } from '../selection_sheet/readonly_import_native.mjs';

const sourceId = '11111111-1111-4111-8111-111111111111';
const listId = '22222222-2222-4222-8222-222222222222';
const etag = `"{${sourceId}},8"`;

function fixture() {
  const target = { site: 'https://example.sharepoint.com/sites/target', listId, scope: 'Fictional2027', refPrefix: 'DEMO-' };
  const row = (ref, status) => ({
    Title: ref, ApplicationRef: ref, FlowScope: target.scope, Unit: 'Fictional unit',
    SourceStatus: status, SourcePresence: 'Present', SourceVersion: etag,
  });
  const plan = {
    schemaVersion: 1, kind: 'version-bound-create-only-bootstrap',
    source: { site: 'https://example.sharepoint.com/sites/source', fileId: sourceId, etag, sha256: 'a'.repeat(64), version: '1.0', table: 'Table5' },
    target, mappingSha256: 'b'.repeat(64), approvedRows: 2, heldRows: 1,
    records: [row('DEMO-001', 'Received'), row('DEMO-002', 'Needs review')],
  };
  const state = { existing: [], events: [], sends: 0, sourceReads: 0, subscriptionReads: 0, readyReads: 0, activeAt: 0, driftAt: 0, expiredAt: 0, uncertain: false };
  const effects = () => ({
    listId, rules: [], subscriptions: [], receivers: [], currentUserId: 1,
    directAssignments: [{ id: 1, type: 1 }], siteAdminIds: [1, 2],
    inspectedAlerts: [{ userId: 1, complete: true, listIds: [] }, { userId: 2, complete: true, listIds: [] }],
  });
  const io = {
    async source() { state.sourceReads++; return { fileId: sourceId, etag: state.sourceReads === state.driftAt ? '"changed"' : etag }; },
    async target() { return { listId, required: true, indexed: true, unique: true, scopeIndexed: true, versioned: true }; },
    async effects() { return effects(); },
    async subscriptions() { state.subscriptionReads++; return state.subscriptionReads === state.activeAt ? [{ expirationDateTime: '2099-01-01T00:00:00Z' }] : []; },
    async scope() { return { complete: true, rows: state.existing }; },
    async byReference(ref) { return state.existing.filter(x => x.ApplicationRef === ref); },
    async prepareCreate() {},
    async assertReady() { if (++state.readyReads === state.expiredAt) throw new Error('NO_UNEXPIRED_SHAREPOINT_TOKEN'); },
    async create(payload) {
      state.sends++;
      state.existing.push({ ...payload, ID: state.sends, FollowUpStatus: 'Unreviewed', ReceivedDate: null });
      if (state.uncertain) throw new Error('fictional lost response');
      return { ID: state.sends };
    },
  };
  const journal = { async append(e) { state.events.push(e); } };
  return { plan, state, io, journal };
}

test('creates only approved source fields and replay creates nothing', async () => {
  const f = fixture();
  const first = await runBatch(f.plan, f.io, f.journal, { mode: 'apply', limit: 2, now: () => new Date('2026-12-08T00:00:00Z') });
  assert.equal(first.created, 2);
  assert.equal(f.state.sends, 2);
  assert(f.state.existing.every(x => x.FollowUpStatus === 'Unreviewed' && x.ReceivedDate === null));
  f.state.existing[0].FollowUpStatus = 'Received';
  f.state.existing[0].ReceivedDate = '2026-12-08';
  const replay = await runBatch(f.plan, f.io, f.journal, { mode: 'apply', limit: 2 });
  assert.equal(replay.created, 0);
  assert.equal(f.state.sends, 2);
  assert.equal(f.state.existing[0].FollowUpStatus, 'Received');
});

test('stops before an intent when the existing sign-in is expiring', async () => {
  const f = fixture();
  f.state.expiredAt = 2;
  await assert.rejects(runBatch(f.plan, f.io, f.journal, { mode: 'apply', limit: 2 }), /NO_UNEXPIRED_SHAREPOINT_TOKEN/);
  assert.equal(f.state.sends, 1);
  assert.equal(f.state.events.filter(x => x.phase === 'intent').length, 1);
});

test('holds when an active or unknown notification subscription exists', async () => {
  const f = fixture();
  f.io.effects = async () => ({ listId, rules: [], subscriptions: [{}], receivers: [], currentUserId: 1,
    directAssignments: [{ id: 1, type: 1 }], siteAdminIds: [1],
    inspectedAlerts: [{ userId: 1, complete: true, listIds: [] }] });
  const preview = await runBatch(f.plan, f.io, f.journal, { limit: 2 });
  assert.equal(preview.wouldCreate, 2);
  assert.equal(preview.notificationsReady, false);
  assert.equal(preview.notificationSummary.activeOrUnknownSubscriptions, 1);
  await assert.rejects(runBatch(f.plan, f.io, f.journal, { mode: 'apply', limit: 2 }), /NOTIFICATION_EFFECTS/);
  assert.equal(f.state.sends, 0);
});

test('does not hide unexpected errors in preview', async () => {
  const f = fixture();
  f.io.effects = async () => { throw new Error('fictional unexpected failure'); };
  await assert.rejects(runBatch(f.plan, f.io, f.journal), /fictional unexpected failure/);
  assert.equal(f.state.sends, 0);
});

test('requires complete notification checks and a grace period for expired first-party subscriptions', async () => {
  const f = fixture();
  const effects = await f.io.effects();
  const receiverUrl = 'https://fictional.pushnp.svc.ms/notifications?token=fictional';
  effects.subscriptions = [{ resource: listId, clientState: 'system-managed:8082D436-D8DA-458D-96AD-34C902B73F37',
    notificationUrl: receiverUrl, expirationDateTime: '2026-12-08T00:00:00Z' }];
  effects.receivers = Array.from({ length: 11 }, (_, i) => ({
    ReceiverAssembly: 'Microsoft.SharePoint.Core, Version=16.0.0.0, Culture=neutral, PublicKeyToken=71e9bce111e9429c',
    ReceiverClass: 'Microsoft.SharePoint.Webhooks.SPWebhookItemEventReceiver',
    ReceiverName: 'Microsoft.SharePoint.Webhooks.SPWebhookItemEventReceiver',
    Synchronization: 2, SequenceNumber: 10000, EventType: 10001 + i, ReceiverUrl: receiverUrl,
  }));
  assert.throws(() => verifyEffects(effects, listId, Date.parse('2026-12-08T00:04:59Z')), /NOTIFICATION_EFFECTS/);
  assert.doesNotThrow(() => verifyEffects(effects, listId, Date.parse('2026-12-08T00:05:01Z')));
  const withAlert = structuredClone(effects);
  withAlert.inspectedAlerts[1].listIds.push(listId);
  assert.throws(() => verifyEffects(withAlert, listId, Date.parse('2026-12-08T00:05:01Z')), /NOTIFICATION_EFFECTS/);
  const withUnknownReceiver = structuredClone(effects);
  withUnknownReceiver.receivers[0].ReceiverClass = 'Unknown.Handler';
  assert.throws(() => verifyEffects(withUnknownReceiver, listId, Date.parse('2026-12-08T00:05:01Z')), /NOTIFICATION_EFFECTS/);
  const missingAdmin = structuredClone(effects);
  missingAdmin.inspectedAlerts.pop();
  assert.throws(() => verifyEffects(missingAdmin, listId, Date.parse('2026-12-08T00:05:01Z')), /NOTIFICATION_EFFECTS/);
});

test('stops before the next create when source or subscription changes', async () => {
  for (const field of ['driftAt', 'activeAt']) {
    const f = fixture();
    f.state[field] = field === 'driftAt' ? 3 : 2;
    await assert.rejects(runBatch(f.plan, f.io, f.journal, { mode: 'apply', limit: 2 }), /SOURCE_CHANGED|NOTIFICATION_EFFECTS/);
    assert.equal(f.state.sends, 1);
  }
});

test('does not retry or continue after an uncertain create', async () => {
  const f = fixture();
  f.state.uncertain = true;
  await assert.rejects(runBatch(f.plan, f.io, f.journal, { mode: 'apply', limit: 2 }), /CREATE_OUTCOME_UNCERTAIN/);
  assert.equal(f.state.sends, 1);
  assert.equal(f.state.events.filter(x => x.phase === 'intent').length, 1);
  assert.equal(f.state.events.at(-1).phase, 'uncertain');
  f.state.uncertain = false;
  const resumed = await runBatch(f.plan, f.io, f.journal, { mode: 'apply', limit: 1, uncertainRefs: ['DEMO-001'] });
  assert.equal(resumed.unchanged, 1);
  assert.equal(resumed.created, 1);
  assert.equal(f.state.sends, 2);
  assert(f.state.events.some(x => x.phase === 'verified' && x.reference === 'DEMO-001' && x.reconciled));
});

test('does not resend a prior uncertain reference that is still absent', async () => {
  const f = fixture();
  await assert.rejects(runBatch(f.plan, f.io, f.journal, { mode: 'apply', limit: 2, uncertainRefs: ['DEMO-001'] }), /UNCERTAIN_NEEDS_RECONCILIATION/);
  assert.equal(f.state.sends, 0);
});

test('does not overwrite a changed existing case or accept an unsafe target', async () => {
  const f = fixture();
  f.state.existing.push({ ...f.plan.records[0], ID: 9, Unit: 'Human-edited unit' });
  f.io.target = async () => ({ listId, required: true, indexed: true, unique: false, scopeIndexed: true, versioned: true });
  await assert.rejects(runBatch(f.plan, f.io, f.journal, { mode: 'apply', limit: 2 }), /TARGET_UNQUALIFIED/);
  assert.equal(f.state.sends, 0);
  f.io.target = async () => ({ listId, required: true, indexed: true, unique: true, scopeIndexed: true, versioned: true });
  const result = await runBatch(f.plan, f.io, f.journal, { mode: 'apply', limit: 2 });
  assert.equal(result.heldChanged, 1);
  assert.equal(f.state.existing[0].Unit, 'Human-edited unit');
  assert.equal(f.state.sends, 1);
});

test('guards the exact native request and forbids a repeat', () => {
  const expected = { method: 'POST', url: 'https://example.invalid/list/items', body: '{"fictional":true}' };
  const config = { method: 'post', url: expected.url, data: expected.body };
  const state = { attempts: 0 };
  assert.equal(guardNativeRequest(config, expected, state).maxRedirects, 0);
  assert.equal(config.timeout, 30000);
  assert.throws(() => guardNativeRequest({ ...config }, expected, state), /Repeated native request/);
  for (const change of [{ method: 'GET' }, { url: expected.url + '/other' }, { data: '{}' }]) {
    assert.throws(() => guardNativeRequest({ ...config, ...change }, expected, { attempts: 0 }));
  }
});

test('durable journal retains unresolved sends and rejects another binding', async () => {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'jmo-fictional-'));
  const file = path.join(directory, 'journal.ndjson');
  const binding = { listId, sourceId };
  try {
    let journal = openJournal(file, binding, 'a'.repeat(64));
    await journal.append({ phase: 'intent', reference: 'DEMO-001', payloadSha256: 'b'.repeat(64) });
    await journal.append({ phase: 'uncertain', reference: 'DEMO-001' });
    journal.close();
    journal = openJournal(file, binding, 'a'.repeat(64));
    assert.deepEqual(journal.unresolved, ['DEMO-001']);
    await journal.append({ phase: 'verified', reference: 'DEMO-001', id: 1, reconciled: true });
    journal.close();
    journal = openJournal(file, binding, 'a'.repeat(64));
    assert.deepEqual(journal.unresolved, []);
    journal.close();
    assert.throws(() => openJournal(file, binding, 'c'.repeat(64)), /JOURNAL_BINDING_MISMATCH/);
  } finally {
    fs.rmSync(directory, { recursive: true });
  }
});
