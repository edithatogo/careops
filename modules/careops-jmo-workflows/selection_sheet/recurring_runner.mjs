// SPDX-License-Identifier: Apache-2.0
// Scheduler primitives only. No live adapter, service registration or activation.
import fs from 'node:fs';
import {applyRefresh} from './recurring_apply.mjs';

/** One local owner; a crash leaves a lock for explicit recovery, never automatic removal. */
export async function withRunnerLock(file, task) {
  const fd = fs.openSync(file, 'wx', 0o600);
  const original = fs.fstatSync(fd);
  try {
    fs.writeFileSync(fd, JSON.stringify({pid: process.pid, started: new Date().toISOString()}) + '\n');
    fs.fsyncSync(fd);
    return await task();
  } finally {
    fs.closeSync(fd);
    try {
      const current = fs.lstatSync(file);
      if (current.isFile() && current.dev === original.dev && current.ino === original.ino) fs.unlinkSync(file);
    } catch (e) { if (e?.code !== 'ENOENT') throw e; }
  }
}

/** One complete sync attempt. Capture and adapters must be supplied by a qualified caller. */
export async function runCycle({capture, target, qualification, io, journal, limit = 10}) {
  if (typeof capture !== 'function') throw Error('CAPTURE_UNAVAILABLE');
  const plan = await capture();
  return applyRefresh(plan, target, qualification, io, journal, {limit});
}

/** Serial fixed-delay cycles; errors terminate the job and no mutation is retried. */
export async function runScheduled({lockFile, execute, sleep, intervalMs, maxCycles = Infinity, signal}) {
  if (typeof lockFile !== 'string' || !lockFile || typeof execute !== 'function' || typeof sleep !== 'function' ||
      !Number.isSafeInteger(intervalMs) || intervalMs < 1000 ||
      !(maxCycles === Infinity || Number.isSafeInteger(maxCycles) && maxCycles > 0)) throw Error('INVALID_SCHEDULE');
  return withRunnerLock(lockFile, async () => {
    let completed = 0;
    while (!signal?.aborted && completed < maxCycles) {
      await execute();
      completed++;
      if (!signal?.aborted && completed < maxCycles) await sleep(intervalMs, signal);
    }
    return {completed, stopped: signal?.aborted === true};
  });
}

/** Rebuild the ledger from the durable journal, plan from a private capture, then apply. */
export async function runCapturedCycle({capture, planCapture, seedLedger, journal, target, qualification, io, limit = 10}) {
  const {advanceRefreshLedger} = await import('./recurring_journal.mjs');
  if (typeof capture !== 'function' || typeof planCapture !== 'function' || !journal || !Array.isArray(journal.events) ||
      !Array.isArray(journal.unresolved) || journal.unresolved.length) throw Error('CAPTURE_OR_JOURNAL_UNAVAILABLE');
  const ledger = advanceRefreshLedger(seedLedger, journal.events);
  if (ledger.listId?.toLowerCase() !== target.listId?.toLowerCase() || ledger.sourceId?.toLowerCase() !== target.sourceId?.toLowerCase()) throw Error('LEDGER_BINDING_MISMATCH');
  const captured = await capture();
  const plan = await planCapture(captured, ledger);
  return applyRefresh(plan, target, qualification, io, journal, {limit});
}
