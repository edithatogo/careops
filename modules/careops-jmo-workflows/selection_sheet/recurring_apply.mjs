// SPDX-License-Identifier: Apache-2.0
// Conditional-refresh engine. An independently qualified native adapter and
// durable journal must be injected; this module has no native write route.
import { createHash } from 'node:crypto';
import { verifyEffects } from './readonly_import.mjs';

const same = (a, b) => typeof a === 'string' && typeof b === 'string' && a.toLowerCase() === b.toLowerCase();
const fail = code => { throw Error(code); };
const sourceFields = ['Title', 'ApplicationRef', 'FlowScope', 'Unit', 'SourceStatus', 'SourcePresence', 'SourceVersion'];
const statuses = new Set(['Received', 'Outstanding', 'Needs review']);
const guid = /^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i;
const hash = value => createHash('sha256').update(JSON.stringify(value)).digest('hex');

function checkPlan(plan, target) {
  if (plan?.kind !== 'conditional-refresh-candidates' || !/^[0-9a-f]{64}$/i.test(plan.sourceSha256 ?? '') ||
      typeof plan.sourceEtag !== 'string' || !plan.sourceEtag || plan.sourceEtag === '*' ||
      !guid.test(target?.sourceId ?? '') || !guid.test(target?.listId ?? '') ||
      !plan.sourceEtag.toLowerCase().includes(target.sourceId.toLowerCase()) ||
      typeof target?.scope !== 'string' || !target.scope || !Array.isArray(plan.changes)) fail('INVALID_REFRESH_PLAN');
  const seen = new Set(), ids = new Set();
  for (const entry of plan.changes) {
    const ref = entry?.applicationRef, prior = entry?.preimage, patch = entry?.patch;
    if (typeof ref !== 'string' || !/^[A-Z][A-Z0-9-]{0,119}$/.test(ref) || seen.has(ref) ||
        !Number.isSafeInteger(entry?.itemId) || entry.itemId <= 0 || ids.has(entry.itemId) || typeof entry?.itemEtag !== 'string' ||
        !entry.itemEtag || entry.itemEtag === '*' || !prior || Object.keys(prior).sort().join('|') !== [...sourceFields].sort().join('|') ||
        prior.Title !== ref || prior.ApplicationRef !== ref || prior.FlowScope !== target.scope ||
        typeof prior.Unit !== 'string' || !prior.Unit.trim() || prior.SourcePresence !== 'Present' || !statuses.has(prior.SourceStatus) ||
        !patch || Object.keys(patch).sort().join('|') !== 'SourceStatus|SourceVersion' || !statuses.has(patch.SourceStatus) ||
        patch.SourceStatus === prior.SourceStatus || patch.SourceVersion !== plan.sourceEtag ||
        entry.reviewRequired !== (patch.SourceStatus === 'Needs review')) fail('INVALID_REFRESH_PLAN');
    seen.add(ref); ids.add(entry.itemId);
  }
}

function checkSource(meta, target, plan) {
  if (!same(meta?.fileId, target.sourceId) || meta?.etag !== plan.sourceEtag) fail('SOURCE_CHANGED');
}

function checkQualified(qualification, target) {
  if (qualification?.kind !== 'conditional-list-update-qualification' || qualification.status !== 'passed' ||
      !same(qualification.listId, target.listId) || !same(qualification.sourceId, target.sourceId) ||
      qualification.itemEtagEnforced !== true || qualification.staleStaffEditRejected !== true ||
      qualification.currentWriteReadBack !== true || qualification.permittedByPolicy !== true ||
      !/^[0-9a-f]{64}$/i.test(qualification.receiptSha256 ?? '')) fail('UPDATE_ROUTE_UNQUALIFIED');
}

function sourceEqual(a, b) {
  return sourceFields.every(key => a?.[key] === b?.[key]);
}

/** Apply at most limit independently journaled, conditional source-only changes. */
export async function applyRefresh(plan, target, qualification, io, journal, {limit = 10} = {}) {
  checkPlan(plan, target);
  checkQualified(qualification, target);
  if (!Number.isSafeInteger(limit) || limit < 1 || limit > 25 || !Array.isArray(journal?.unresolved) ||
      !Array.isArray(journal?.attempted) || typeof journal?.append !== 'function') fail('INVALID_REFRESH_RUN');
  if (journal.unresolved.length) fail('UNCERTAIN_NEEDS_RECONCILIATION');
  checkSource(await io.source(), target, plan);
  const list = await io.target();
  if (!same(list?.listId, target.listId) || list.versioned !== true || list.uniqueReferences !== true) fail('TARGET_UNQUALIFIED');
  verifyEffects(await io.effects(), target.listId);
  const attempted = new Set(journal.attempted), result = {updated: 0, held: [], remaining: 0};
  for (const entry of plan.changes) {
    const operation = hash({sourceSha256: plan.sourceSha256, reference: entry.applicationRef});
    if (attempted.has(operation)) { result.held.push({reference: entry.applicationRef, reason: 'already attempted'}); continue; }
    if (result.updated >= limit) { result.remaining++; continue; }
    checkSource(await io.source(), target, plan);
    const before = await io.byId(entry.itemId);
    if (before?.ID !== entry.itemId || before?.itemEtag !== entry.itemEtag || !sourceEqual(before, entry.preimage)) {
      result.held.push({reference: entry.applicationRef, reason: 'target changed'}); continue;
    }
    verifyEffects(await io.effects(), target.listId);
    await io.assertReady();
    await journal.append({phase: 'intent', operation, reference: entry.applicationRef, itemId: entry.itemId,
                          expectedEtag: entry.itemEtag, patchSha256: hash(entry.patch)});
    attempted.add(operation);
    let response;
    try { response = await io.conditionalUpdate(entry.itemId, entry.itemEtag, entry.patch); }
    catch (error) {
      if (error?.status === 412) {
        await journal.append({phase: 'conflict', operation, reference: entry.applicationRef});
        result.held.push({reference: entry.applicationRef, reason: 'concurrent edit'}); continue;
      }
      await journal.append({phase: 'uncertain', operation, reference: entry.applicationRef});
      fail('UPDATE_OUTCOME_UNCERTAIN');
    }
    if (response?.status === 412) {
      await journal.append({phase: 'conflict', operation, reference: entry.applicationRef});
      result.held.push({reference: entry.applicationRef, reason: 'concurrent edit'}); continue;
    }
    if (!Number.isInteger(response?.status) || response.status < 200 || response.status >= 300) {
      await journal.append({phase: 'uncertain', operation, reference: entry.applicationRef});
      fail('UPDATE_OUTCOME_UNCERTAIN');
    }
    const expected = {...entry.preimage, ...entry.patch};
    let after;
    try { after = await io.byId(entry.itemId); }
    catch { await journal.append({phase: 'uncertain', operation, reference: entry.applicationRef}); fail('READBACK_UNCERTAIN'); }
    if (after?.ID !== entry.itemId || !sourceEqual(after, expected)) {
      await journal.append({phase: 'uncertain', operation, reference: entry.applicationRef}); fail('READBACK_UNCERTAIN');
    }
    await journal.append({phase: 'verified', operation, reference: entry.applicationRef, itemId: entry.itemId, sourceFields: expected});
    result.updated++;
  }
  checkSource(await io.source(), target, plan);
  verifyEffects(await io.effects(), target.listId);
  return result;
}
