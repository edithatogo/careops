// Copyright 2026 PPG Workbench contributors
// SPDX-License-Identifier: Apache-2.0
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { validateCaptureLinkProposal, assertOnlyCaptureLinkChanged, executeCaptureLinkPlan } from '../tools/accreditation/capture-link-correction.mjs';

const sha = 'a'.repeat(64);
const site = 'https://example.test/site';
function fixture() {
  const before = {Url: 'https://example.test/source.pdf#page=3', Description: 'Source page'};
  const after = {Url: 'https://example.test/copy.pdf#page=3', Description: 'Source page'};
  const source = {Id: 1, RequirementKey: 'r', CaptureKey: 'cap', SourceSHA256: sha,
                  SourceCaptureLink: before, __metadata: {etag: 'source-etag'}};
  const target = {Id: 2, RequirementKey: 'r', CaptureKey: 'cap', SourceSHA256: sha,
                  SourceCaptureSHA256: sha, SourceCaptureLink: before,
                  RecoveryCopyURI: {Url: 'https://example.test/copy.pdf'}, __metadata: {etag: 'target-etag'},
                  RequirementText: 'human text', Modified: 'before'};
  return {source, target, site, captureSha256: sha,
          plan: {key: 'r', sourceItemId: 1, targetItemId: 2, sourceEtag: 'source-etag', targetEtag: 'target-etag', before, after}};
}
test('accepts only the exact URL-only proposal and preserves text', () => {
  const f = fixture(), wanted = validateCaptureLinkProposal(f);
  assert.deepEqual(wanted, f.plan.after);
  assert.equal(assertOnlyCaptureLinkChanged(f.target, {...f.target, SourceCaptureLink: wanted, Modified: 'after'}, wanted), true);
  assert.throws(() => assertOnlyCaptureLinkChanged(f.target, {...f.target, SourceCaptureLink: wanted, RequirementText: 'changed'}, wanted));
});
test('rejects stale etags, wrong page and altered description', () => {
  for (const edit of [f => f.target.__metadata.etag = 'new', f => f.plan.after.Url += '0', f => f.plan.after.Description = 'changed']) {
    const f = fixture(); edit(f); assert.throws(() => validateCaptureLinkProposal(f));
  }
});

function tranche() {
  const rows = Array.from({length: 5}, (_, i) => {
    const f = fixture();
    f.plan = {...f.plan, key: 'r' + i, sourceItemId: i + 1, targetItemId: i + 11,
              nativeVersion: '1.0', priorVersionLabels: ['1.0']};
    f.source = {...f.source, Id: i + 1, RequirementKey: f.plan.key};
    f.target = {...f.target, Id: i + 11, RequirementKey: f.plan.key};
    return f;
  });
  return {rows, plan: {captureSha256: sha, items: rows.map(f => f.plan)}};
}

test('rechecks each item, journals before one send and verifies history', async () => {
  const {rows, plan} = tranche(), events = [], written = new Set();
  const byId = item => rows.find(x => x.plan.targetItemId === item.targetItemId);
  const adapters = {
    qualifyEffects: async () => events.push('effects'),
    readPair: async item => ({source: byId(item).source, target: byId(item).target}),
    readHistory: async item => [{VersionLabel: written.has(item.targetItemId) ? '2.0' : '1.0', IsCurrentVersion: true}],
    journal: async (item, phase) => events.push(item.targetItemId + ':' + phase),
    sendOnce: async item => { events.push(item.targetItemId + ':send'); written.add(item.targetItemId); return 204; },
    readTarget: async item => ({...byId(item).target, SourceCaptureLink: item.after, Modified: 'after'}),
    verifyHistory: async () => ({originalNativeVersionsPreserved: 1})
  };
  const result = await executeCaptureLinkPlan({plan, site, adapters});
  assert.equal(result.length, 5);
  assert.ok(events.indexOf('11:sent') < events.indexOf('11:send'));
  assert.equal(events.filter(x => x.endsWith(':send')).length, 5);
});

test('ambiguous send is read back once and never retried or continued', async () => {
  const {rows, plan} = tranche(), events = [];
  const adapters = {
    qualifyEffects: async () => {}, readPair: async () => ({source: rows[0].source, target: rows[0].target}),
    readHistory: async () => [{VersionLabel: '1.0', IsCurrentVersion: true}],
    journal: async (_, phase) => events.push(phase),
    sendOnce: async () => { events.push('send'); throw Error('timeout'); },
    readTarget: async () => { events.push('readback'); return rows[0].target; }
  };
  await assert.rejects(executeCaptureLinkPlan({plan, site, adapters}), /AMBIGUOUS_SEND/);
  assert.deepEqual(events, ['prepared', 'sent', 'send', 'readback', 'ambiguous']);
});
