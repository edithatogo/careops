// SPDX-License-Identifier: Apache-2.0
// Private, exclusive append-only journal for the conditional refresh engine.
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import { constants } from 'node:fs';
import path from 'node:path';

const fail = code => { throw Error(code); };
const hex = value => typeof value === 'string' && /^[0-9a-f]{64}$/.test(value);

function replay(events, binding) {
  if (!events.length || JSON.stringify(events[0]) !== JSON.stringify({phase: 'bound', ...binding})) fail('JOURNAL_BINDING_MISMATCH');
  const pending = new Map(), attempted = new Set(), verified = [];
  for (const event of events.slice(1)) {
    if (!hex(event?.operation) || typeof event.reference !== 'string' || !event.reference) fail('JOURNAL_INVALID');
    if (event.phase === 'intent') {
      if (attempted.has(event.operation) || !Number.isSafeInteger(event.itemId) || event.itemId <= 0 ||
          typeof event.expectedEtag !== 'string' || !event.expectedEtag || event.expectedEtag === '*' || !hex(event.patchSha256)) fail('JOURNAL_INVALID');
      attempted.add(event.operation); pending.set(event.operation, event);
    } else {
      const intent = pending.get(event.operation);
      if (!intent || intent.reference !== event.reference || !['verified', 'conflict', 'uncertain'].includes(event.phase)) fail('JOURNAL_INVALID');
      if (event.phase === 'verified' && (event.itemId !== intent.itemId || !event.sourceFields || typeof event.sourceFields !== 'object' || Array.isArray(event.sourceFields))) fail('JOURNAL_INVALID');
      if (event.phase === 'uncertain') continue;
      pending.delete(event.operation);
      if (event.phase === 'verified') verified.push(event);
    }
  }
  return {attempted: [...attempted], unresolved: [...pending.keys()], verified};
}

/** Caller must close; existing lock or incomplete/corrupt data always stops. */
export function openRefreshJournal(file, binding) {
  if (!binding || typeof binding.sourceId !== 'string' || typeof binding.listId !== 'string' || !hex(binding.planSha256)) fail('JOURNAL_BINDING_INVALID');
  const lock = `${file}.lock`;
  const lockFd = fs.openSync(lock, 'wx', 0o600);
  let fd;
  try {
    fs.writeFileSync(lockFd, `${process.pid}\n`); fs.fsyncSync(lockFd);
    const flags = constants.O_RDWR | constants.O_CREAT | constants.O_APPEND | (constants.O_NOFOLLOW ?? 0);
    fd = fs.openSync(file, flags, 0o600);
    const stat = fs.fstatSync(fd);
    if (!stat.isFile() || (stat.mode & 0o077) !== 0) fail('JOURNAL_PERMISSIONS_INVALID');
    let raw = fs.readFileSync(fd, 'utf8');
    if (!raw) {
      fs.writeFileSync(fd, JSON.stringify({phase: 'bound', ...binding}) + '\n'); fs.fsyncSync(fd);
      const directory = fs.openSync(path.dirname(file), 'r');
      try { fs.fsyncSync(directory); } finally { fs.closeSync(directory); }
      raw = JSON.stringify({phase: 'bound', ...binding}) + '\n';
    }
    if (!raw.endsWith('\n')) fail('JOURNAL_TRUNCATED');
    let events;
    try { events = raw.slice(0, -1).split('\n').map(line => JSON.parse(line)); } catch { fail('JOURNAL_INVALID'); }
    let state = replay(events, binding);
    return {
      get attempted() { return state.attempted; },
      get unresolved() { return state.unresolved; },
      get verified() { return structuredClone(state.verified); },
      get events() { return structuredClone(events.slice(1)); },
      async append(event) {
        const next = replay([...events, event], binding);
        fs.writeFileSync(fd, JSON.stringify(event) + '\n'); fs.fsyncSync(fd);
        events.push(event); state = next;
      },
      close() { if (fd === undefined) return; fs.closeSync(fd); fd = undefined; fs.closeSync(lockFd); fs.unlinkSync(lock); },
    };
  } catch (e) {
    if (fd !== undefined) fs.closeSync(fd);
    fs.closeSync(lockFd); fs.unlinkSync(lock); throw e;
  }
}

/** Advance only the source-owned ledger fields proven by completed sends. */
export function advanceRefreshLedger(ledger, events) {
  if (ledger?.kind !== 'verified-refresh-ledger' || !ledger.records || !Array.isArray(events)) fail('LEDGER_INVALID');
  const result = structuredClone(ledger), intents = new Map();
  const fields = ['Title', 'ApplicationRef', 'FlowScope', 'Unit', 'SourceStatus', 'SourcePresence', 'SourceVersion'];
  const statuses = new Set(['Received', 'Outstanding', 'Needs review']);
  for (const event of events) {
    if (event.phase === 'intent') { intents.set(event.operation, event); continue; }
    if (event.phase !== 'verified') continue;
    const intent = intents.get(event.operation), record = result.records[event.reference], next = event.sourceFields;
    if (!intent || intent.reference !== event.reference || !record || record.id !== event.itemId || intent.itemId !== event.itemId ||
        !next || Object.keys(next).sort().join('|') !== [...fields].sort().join('|') ||
        fields.filter(k => k !== 'SourceStatus' && k !== 'SourceVersion').some(k => record.fields?.[k] !== next[k]) ||
        !statuses.has(next.SourceStatus) || next.SourceStatus === record.fields?.SourceStatus ||
        typeof next.SourceVersion !== 'string' || !next.SourceVersion || next.SourceVersion === '*') fail('LEDGER_INVALID');
    const patch = {SourceStatus: next.SourceStatus, SourceVersion: next.SourceVersion};
    if (createHash('sha256').update(JSON.stringify(patch)).digest('hex') !== intent.patchSha256) fail('LEDGER_INVALID');
    record.fields = {...next}; intents.delete(event.operation);
  }
  return result;
}
