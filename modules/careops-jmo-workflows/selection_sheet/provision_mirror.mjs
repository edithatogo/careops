// Offline orchestration contract: no SharePoint transport or authentication is supplied.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { isDeepStrictEqual } from 'node:util';
import { mirrorWorklist } from './mirror_worklist.mjs';

// The adapter must return complete, consistently normalised saved definitions and
// exclude only native system fields/views. The caller must hold exclusive ownership,
// and append must be durable before returning. No native adapter is qualified here.
export async function provisionMirror(adapter, binding, headers) {
  const guid = /^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i;
  assert(binding && guid.test(binding.webId) && guid.test(binding.listId), 'Exact web and List IDs required');
  const site = new URL(binding.siteUrl);
  assert(site.protocol === 'https:' && site.hostname.endsWith('.sharepoint.com') && !site.username && !site.password && !site.port && !site.search && !site.hash, 'Exact SharePoint web URL required');
  assert(typeof binding.identity === 'string' && binding.identity.trim() === binding.identity && binding.identity.length > 0, 'Exact identity required');
  const target = { siteUrl: site.href.replace(/\/$/, ''), webId: binding.webId.toLowerCase(), listId: binding.listId.toLowerCase(), identity: binding.identity };
  const definition = mirrorWorklist(headers);
  const fingerprint = createHash('sha256').update(JSON.stringify({ target, definition })).digest('hex');
  const entries = await adapter.journal.read();
  assert(Array.isArray(entries), 'Complete journal required');
  if (!entries.length) await adapter.journal.append({ kind: 'binding', fingerprint });
  else assert(entries[0].kind === 'binding' && entries[0].fingerprint === fingerprint, 'Journal binding differs');
  const pending = new Set();
  const completed = new Set();
  for (const entry of entries.slice(1)) {
    assert(['intent', 'verified'].includes(entry.kind) && typeof entry.key === 'string', 'Invalid journal');
    if (entry.kind === 'intent') {
      assert(!pending.has(entry.key) && !completed.has(entry.key), 'Repeated mutation intent');
      pending.add(entry.key);
    } else {
      assert(pending.delete(entry.key), 'Verification without intent');
      completed.add(entry.key);
    }
  }
  const expected = [...definition.fields.map(value => ({ key: `field:${value.name}`, kind: 'field', value })),
    ...definition.views.map(value => ({ key: `view:${value.Title}`, kind: 'view', value }))];
  const uniqueKey = 'unique:SourceOrdinal';
  const operationKeys = new Set([...expected.map(item => item.key), uniqueKey]);
  const expectedKeys = new Set(expected.map(item => item.key));
  assert([...pending, ...completed].every(key => operationKeys.has(key)), 'Unknown journal operation');
  const ordinal = expected.find(item => item.key === 'field:SourceOrdinal').value;
  const indexedOrdinal = { ...ordinal, xml: ordinal.xml.replace(' EnforceUniqueValues="TRUE"', '') };

  function operationPresent(key, actual) {
    return key === uniqueKey ? isDeepStrictEqual(actual.get('field:SourceOrdinal'), ordinal) : actual.has(key);
  }

  async function inspect() {
    const state = await adapter.inspect(target);
    assert(isDeepStrictEqual(state.target, target), 'Wrong web, List or identity');
    assert.equal(state.itemCount, 0, 'List must be empty');
    assert(isDeepStrictEqual(state.list, definition.list), 'Incompatible List properties');
    assert(Array.isArray(state.fields) && Array.isArray(state.views), 'Incomplete schema readback');
    const actual = new Map();
    for (const [kind, values, name] of [['field', state.fields, 'name'], ['view', state.views, 'Title']]) {
      for (const value of values) {
        const key = `${kind}:${value[name]}`;
        assert(!actual.has(key), `Duplicate ${key}`);
        assert(expectedKeys.has(key), `Unexpected ${key}`);
        actual.set(key, value);
      }
    }
    for (const item of expected) {
      if (actual.has(item.key)) assert(isDeepStrictEqual(actual.get(item.key), item.value) ||
        (item.key === 'field:SourceOrdinal' && isDeepStrictEqual(actual.get(item.key), indexedOrdinal)), `Schema drift: ${item.key}`);
    }
    for (const key of completed) assert(operationPresent(key, actual), `Missing verified ${key}`);
    return actual;
  }

  // Resolve every previous uncertain operation before allowing any new send.
  const initial = await inspect();
  for (const key of pending) {
    assert(operationPresent(key, initial), `Uncertain send requires manual reconciliation: ${key}`);
    await adapter.journal.append({ kind: 'verified', key });
    pending.delete(key); completed.add(key);
  }
  for (const item of expected) {
    const actual = await inspect();
    if (!actual.has(item.key)) {
      await adapter.journal.append({ kind: 'intent', key: item.key });
      pending.add(item.key);
      // A thrown send remains pending; never resend it without reconciliation.
      await adapter.create(item.kind, item.key === 'field:SourceOrdinal' ? indexedOrdinal : item.value, target);
      const saved = await inspect();
      assert(saved.has(item.key), `Uncertain send requires manual reconciliation: ${item.key}`);
      await adapter.journal.append({ kind: 'verified', key: item.key });
      pending.delete(item.key); completed.add(item.key);
    }
  }
  const beforeUnique = await inspect();
  if (!operationPresent(uniqueKey, beforeUnique)) {
    await adapter.journal.append({ kind: 'intent', key: uniqueKey });
    pending.add(uniqueKey);
    await adapter.setUnique('SourceOrdinal', target);
    const saved = await inspect();
    assert(operationPresent(uniqueKey, saved), `Uncertain send requires manual reconciliation: ${uniqueKey}`);
    await adapter.journal.append({ kind: 'verified', key: uniqueKey });
    pending.delete(uniqueKey); completed.add(uniqueKey);
  }
  const final = await inspect();
  assert.equal(final.size, expected.length, 'Incomplete saved schema');
  assert(operationPresent(uniqueKey, final), 'SourceOrdinal uniqueness missing');
  return { fingerprint, fieldCount: definition.fields.length, viewCount: definition.views.length };
}
