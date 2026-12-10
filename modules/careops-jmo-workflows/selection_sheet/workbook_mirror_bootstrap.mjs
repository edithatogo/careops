// SPDX-License-Identifier: Apache-2.0
// Offline bootstrap decisions only: no transport, credentials or native writes.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';

const guid = /^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i;

// The caller must durably append the returned event before considering its
// action. Never replay an intent whose outcome has not been reconciled.
export function nextBootstrap(binding, events, observed) {
  const site = new URL(binding.siteUrl);
  assert(site.protocol === 'https:' && site.hostname.endsWith('.sharepoint.com') && !site.username && !site.password && !site.port && !site.search && !site.hash, 'Invalid web');
  assert(guid.test(binding.webId) && guid.test(binding.referenceListId), 'Exact web and reference List IDs required');
  assert(typeof binding.identity === 'string' && binding.identity.length > 0 && typeof binding.title === 'string' && binding.title.length > 0, 'Exact identity and title required');
  assert.match(binding.aclFingerprint ?? '', /^[a-f0-9]{64}$/);
  assert.match(binding.creationMarker ?? '', /^[a-z0-9-]{16,80}$/);
  const fingerprint = createHash('sha256').update(JSON.stringify(binding)).digest('hex');
  assert(Array.isArray(events), 'Complete journal required');
  assert(observed.webId === binding.webId && observed.siteUrl === binding.siteUrl && observed.identity === binding.identity, 'Wrong exact target');
  assert(observed.referenceListId === binding.referenceListId && observed.referenceAclComplete === true && observed.referenceAclFingerprint === binding.aclFingerprint, 'Reference ACL drift or incomplete');
  assert(observed.complete === true, 'Incomplete target readback');
  if (!events.length) {
    assert(observed.target === null, 'Target already exists');
    return { event: { kind: 'bind', fingerprint } };
  }
  assert.deepEqual(events[0], { kind: 'bind', fingerprint }, 'Journal binding differs');
  const allowed = ['intent-create', 'verified-create', 'intent-restrict', 'verified-restrict'];
  assert(events.slice(1).every((event, index) => event.kind === allowed[index]) && events.length <= 5, 'Invalid journal sequence');
  const stage = events.length - 1;
  if (stage === 0) {
    assert(observed.target === null, 'Unexpected target before creation');
    return { event: { kind: 'intent-create' }, action: { kind: 'create-empty-list', title: binding.title, marker: binding.creationMarker } };
  }
  const target = observed.target;
  assert(target && guid.test(target.id) && target.title === binding.title && target.marker === binding.creationMarker && target.itemCount === 0 && target.creationProof === true, 'Uncertain creation requires exact reconciliation');
  if (stage === 1) return { event: { kind: 'verified-create', listId: target.id } };
  assert(events[2].listId === target.id, 'List identity drift');
  if (stage === 2) {
    assert(target.uniquePermissions === false, 'Unexpected target access before restriction');
    return { event: { kind: 'intent-restrict' }, action: { kind: 'restrict-to-reference', listId: target.id, referenceListId: binding.referenceListId, aclFingerprint: binding.aclFingerprint } };
  }
  assert(target.uniquePermissions === true && target.aclComplete === true && target.aclFingerprint === binding.aclFingerprint, 'Uncertain restriction requires exact reconciliation');
  if (stage === 3) return { event: { kind: 'verified-restrict', listId: target.id } };
  assert(events[4].listId === target.id, 'Verified List identity drift');
  return { status: 'offline-sequence-reconciled', listId: target.id };
}

// Separate authorization, qualification and implementation are required before
// native execution. In particular: effective access (including groups and site
// admins), transient inherited exposure during creation, notification/rule and
// event effects, exact ACL readback, partial writes, token/lock identity and
// target-specific create and permission operations remain unqualified.
export async function bootstrapWorkbookMirrorNative() {
  throw new Error('NATIVE_BOOTSTRAP_NOT_QUALIFIED');
}
