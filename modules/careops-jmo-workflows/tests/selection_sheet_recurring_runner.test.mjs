// SPDX-License-Identifier: Apache-2.0
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {runScheduled, runCycle, withRunnerLock} from '../selection_sheet/recurring_runner.mjs';
function temp(t) { const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'refresh-runner-')); t.after(() => fs.rmSync(dir, {recursive: true, force: true})); return path.join(dir, 'owner'); }

test('fixed-delay cycles are serial and exclusive across competing runners', async t => {
  const file = temp(t), calls = []; let release;
  const entered = new Promise(resolve => { release = resolve; });
  let start; const started = new Promise(resolve => { start = resolve; });
  const first = runScheduled({lockFile: file, intervalMs: 1000, maxCycles: 2, sleep: async n => calls.push(`sleep ${n}`), execute: async () => { calls.push('run'); if (calls.length === 1) {start(); await entered;} }});
  await started;
  await assert.rejects(runScheduled({lockFile: file, intervalMs: 1000, maxCycles: 1, sleep: async () => {}, execute: async () => {} }), /EEXIST/);
  release(); assert.deepEqual(await first, {completed: 2, stopped: false});
  assert.deepEqual(calls, ['run', 'sleep 1000', 'run']); assert.equal(fs.existsSync(file), false);
});

test('an uncertain execution terminates with no automatic retry', async t => {
  const file = temp(t); let calls = 0, sleeps = 0;
  await assert.rejects(runScheduled({lockFile: file, intervalMs: 1000, maxCycles: 4, sleep: async () => {sleeps++;}, execute: async () => {calls++; throw Error('UPDATE_OUTCOME_UNCERTAIN');}}), /UPDATE_OUTCOME_UNCERTAIN/);
  assert.equal(calls, 1); assert.equal(sleeps, 0); assert.equal(fs.existsSync(file), false);
});

test('unqualified or missing capture cannot be called a sync', async () => {
  await assert.rejects(runCycle({}), /CAPTURE_UNAVAILABLE/);
  await assert.rejects(runCycle({capture: async () => ({kind:'fictional'})}), /INVALID_REFRESH_PLAN/);
});

test('an existing lock is never removed by a competing owner', async t => {
  const file = temp(t); fs.writeFileSync(file, 'prior');
  await assert.rejects(withRunnerLock(file, async () => {}), /EEXIST/);
  assert.equal(fs.readFileSync(file, 'utf8'), 'prior');
});
