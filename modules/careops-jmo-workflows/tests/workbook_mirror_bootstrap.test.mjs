import { test } from 'node:test';
import assert from 'node:assert/strict';
import { bootstrapWorkbookMirrorNative, nextBootstrap } from '../selection_sheet/workbook_mirror_bootstrap.mjs';

const binding = { siteUrl: 'https://fictional.sharepoint.com/sites/test', webId: '11111111-1111-1111-1111-111111111111', referenceListId: '22222222-2222-2222-2222-222222222222', identity: 'fictional@example.invalid', title: 'Fictional mirror', aclFingerprint: 'a'.repeat(64), creationMarker: 'fictional-marker-1234' };
function setup() {
  return { webId: binding.webId, siteUrl: binding.siteUrl, identity: binding.identity, referenceListId: binding.referenceListId, referenceAclComplete: true, referenceAclFingerprint: binding.aclFingerprint, complete: true, target: null };
}

test('fictional create and separate permission intents each reconcile once', () => {
  const observed = setup(), journal = [];
  const next = () => { const step = nextBootstrap(binding, journal, observed); if (step.event) journal.push(step.event); return step; };
  next();
  assert.equal(next().action.kind, 'create-empty-list');
  assert.throws(next, /Uncertain creation/);
  observed.target = { id: '33333333-3333-3333-3333-333333333333', title: binding.title, marker: binding.creationMarker, itemCount: 0, creationProof: true, uniquePermissions: false };
  assert.equal(next().event.kind, 'verified-create');
  assert.equal(next().action.kind, 'restrict-to-reference');
  assert.throws(next, /Uncertain restriction/);
  Object.assign(observed.target, { uniquePermissions: true, aclComplete: true, aclFingerprint: binding.aclFingerprint });
  assert.equal(next().event.kind, 'verified-restrict');
  assert.equal(next().status, 'offline-sequence-reconciled');
});

test('drift, nonempty target and forged journal stop; native gate never calls dependencies', async () => {
  const observed = setup(), bind = nextBootstrap(binding, [], observed).event;
  assert.throws(() => nextBootstrap(binding, [bind], { ...observed, referenceAclFingerprint: 'b'.repeat(64) }));
  assert.throws(() => nextBootstrap(binding, [bind, { kind: 'verified-create' }], observed));
  observed.target = { id: '33333333-3333-3333-3333-333333333333', title: binding.title, marker: binding.creationMarker, itemCount: 1, creationProof: true };
  assert.throws(() => nextBootstrap(binding, [bind, { kind: 'intent-create' }], observed), /Uncertain creation/);
  let calls = 0;
  await assert.rejects(bootstrapWorkbookMirrorNative({ transport: () => calls++, lock: () => calls++ }), /NATIVE_BOOTSTRAP_NOT_QUALIFIED/);
  assert.equal(calls, 0);
});
