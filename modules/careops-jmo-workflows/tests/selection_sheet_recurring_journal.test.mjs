// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {openRefreshJournal, advanceRefreshLedger} from '../selection_sheet/recurring_journal.mjs';

const binding = {sourceId: 'source', listId: 'list', planSha256: 'a'.repeat(64)};
const intent = {phase: 'intent', operation: 'b'.repeat(64), reference: 'DEMO-A', itemId: 1, expectedEtag: '"1"', patchSha256: 'c'.repeat(64)};
function temp(t) { const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'refresh-journal-')); t.after(() => fs.rmSync(dir, {recursive: true, force: true})); return path.join(dir, 'journal'); }

test('persisted intent blocks replay until resolved, and exclusive lock rejects another writer', async t => {
  const file = temp(t), journal = openRefreshJournal(file, binding);
  assert.throws(() => openRefreshJournal(file, binding), /EEXIST/);
  await journal.append(intent); journal.close();
  const reopened = openRefreshJournal(file, binding);
  assert.deepEqual(reopened.unresolved, [intent.operation]);
  assert.deepEqual(reopened.attempted, [intent.operation]);
  await reopened.append({phase: 'uncertain', operation: intent.operation, reference: intent.reference});
  assert.deepEqual(reopened.unresolved, [intent.operation]);
  await reopened.append({phase: 'verified', operation: intent.operation, reference: intent.reference, itemId: 1, sourceFields: {SourceStatus: 'Received'}});
  assert.deepEqual(reopened.unresolved, []); reopened.close();
  const final = openRefreshJournal(file, binding);
  assert.equal(final.verified.length, 1); final.close();
});

test('truncation, wrong binding and duplicate operations fail closed', async t => {
  const file = temp(t), journal = openRefreshJournal(file, binding);
  await journal.append(intent);
  await assert.rejects(journal.append(intent), /JOURNAL_INVALID/); journal.close();
  assert.throws(() => openRefreshJournal(file, {...binding, listId: 'other'}), /JOURNAL_BINDING_MISMATCH/);
  fs.appendFileSync(file, '{');
  assert.throws(() => openRefreshJournal(file, binding), /JOURNAL_TRUNCATED/);
});

test('ledger advances only on a patch-bound verified event', async () => {
  const {createHash} = await import('node:crypto');
  const prior = {Title: 'DEMO-A', ApplicationRef: 'DEMO-A', FlowScope: 'DEMO', Unit: 'A', SourceStatus: 'Outstanding', SourcePresence: 'Present', SourceVersion: 'v1'};
  const patch = {SourceStatus: 'Received', SourceVersion: 'v2'};
  const verifiedIntent = {...intent, patchSha256: createHash('sha256').update(JSON.stringify(patch)).digest('hex')};
  const done = {phase: 'verified', operation: intent.operation, reference: intent.reference, itemId: 1, sourceFields: {...prior, ...patch}};
  const ledger = {kind: 'verified-refresh-ledger', records: {'DEMO-A': {id: 1, fields: prior}}};
  const advanced = advanceRefreshLedger(ledger, [verifiedIntent, done]);
  assert.equal(advanced.records['DEMO-A'].fields.SourceStatus, 'Received');
  assert.equal(ledger.records['DEMO-A'].fields.SourceStatus, 'Outstanding');
  assert.throws(() => advanceRefreshLedger(ledger, [verifiedIntent, {...done, sourceFields: {...done.sourceFields, Unit: 'B'}}]), /LEDGER_INVALID/);
  assert.throws(() => advanceRefreshLedger(ledger, [verifiedIntent, {...done, sourceFields: {...done.sourceFields, SourceVersion: 'v3'}}]), /LEDGER_INVALID/);
});
