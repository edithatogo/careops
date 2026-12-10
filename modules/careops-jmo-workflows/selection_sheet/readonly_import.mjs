// SPDX-License-Identifier: Apache-2.0
// Version-bound, create-only bootstrap. Native I/O and durable journals are injected.
import { createHash } from 'node:crypto';

const guid = /^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i;
const hex = /^[a-f0-9]{64}$/i;
const scope = /^[A-Za-z0-9_-]{1,70}$/;
const prefix = /^[A-Z][A-Z0-9-]{0,19}$/;
const ref = /^[A-Z][A-Z0-9-]{0,119}$/;
const sourceFields = ['Title', 'ApplicationRef', 'FlowScope', 'Unit', 'SourceStatus', 'SourcePresence', 'SourceVersion'];
const statuses = new Set(['Received', 'Outstanding', 'Needs review']);
const marker = 'system-managed:8082D436-D8DA-458D-96AD-34C902B73F37';
const receiverClass = 'Microsoft.SharePoint.Webhooks.SPWebhookItemEventReceiver';
const receiverAssembly = 'Microsoft.SharePoint.Core, Version=16.0.0.0, Culture=neutral, PublicKeyToken=71e9bce111e9429c';
const fail = code => { throw new Error(code); };
const same = (a, b) => typeof a === 'string' && typeof b === 'string' && a.toLowerCase() === b.toLowerCase();
const digest = value => createHash('sha256').update(JSON.stringify(value)).digest('hex');

function site(value) {
  let u;
  try { u = new URL(value); } catch { fail('INVALID_PLAN'); }
  if (u.protocol !== 'https:' || !u.hostname.endsWith('.sharepoint.com') || u.username || u.password || u.port || u.search || u.hash || !u.pathname.replaceAll('/', '')) fail('INVALID_PLAN');
  return u;
}

export function validatePlan(plan) {
  if (!plan || plan.schemaVersion !== 1 || plan.kind !== 'version-bound-create-only-bootstrap' || !plan.source || !plan.target) fail('INVALID_PLAN');
  if (site(plan.source.site).hostname !== site(plan.target.site).hostname || !guid.test(plan.source.fileId ?? '') || !guid.test(plan.target.listId ?? '') ||
      !hex.test(plan.source.sha256 ?? '') || !hex.test(plan.mappingSha256 ?? '') || !scope.test(plan.target.scope ?? '') || !prefix.test(plan.target.refPrefix ?? '') ||
      typeof plan.source.etag !== 'string' || !plan.source.etag.toLowerCase().includes(plan.source.fileId.toLowerCase()) || plan.source.etag === '*' ||
      typeof plan.source.version !== 'string' || !plan.source.version || plan.source.table !== 'Table5' ||
      !Number.isSafeInteger(plan.heldRows) || plan.heldRows < 0 || !Array.isArray(plan.records) || plan.records.length !== plan.approvedRows || !plan.records.length) fail('INVALID_PLAN');
  const seen = new Set();
  for (const item of plan.records) {
    if (!item || Object.keys(item).sort().join('|') !== [...sourceFields].sort().join('|') || !ref.test(item.ApplicationRef ?? '') ||
        !item.ApplicationRef.startsWith(plan.target.refPrefix) || item.ApplicationRef.length <= plan.target.refPrefix.length ||
        item.Title !== item.ApplicationRef || item.FlowScope !== plan.target.scope || typeof item.Unit !== 'string' || !item.Unit.trim() ||
        !statuses.has(item.SourceStatus) || item.SourcePresence !== 'Present' || item.SourceVersion !== plan.source.etag || seen.has(item.ApplicationRef)) fail('INVALID_PLAN');
    seen.add(item.ApplicationRef);
  }
  return plan;
}

function activeSubscriptions(rows, now) {
  if (!Array.isArray(rows)) fail('NOTIFICATION_EFFECTS_UNQUALIFIED');
  return rows.filter(x => !x?.expirationDateTime || !Number.isFinite(Date.parse(x.expirationDateTime)) || Date.parse(x.expirationDateTime) >= now - 300000);
}

export function verifyEffects(effects, listId, now = Date.now()) {
  if (!effects || !same(effects.listId, listId) || !Array.isArray(effects.rules) || effects.rules.length ||
      !Array.isArray(effects.receivers) || !Array.isArray(effects.directAssignments) || !Array.isArray(effects.siteAdminIds) ||
      !Array.isArray(effects.inspectedAlerts) || !Number.isSafeInteger(effects.currentUserId) ||
      effects.directAssignments.length !== 1 || effects.directAssignments[0].id !== effects.currentUserId || effects.directAssignments[0].type !== 1 ||
      activeSubscriptions(effects.subscriptions, now).length) fail('NOTIFICATION_EFFECTS_UNQUALIFIED');
  const eligible = new Set([effects.currentUserId, ...effects.siteAdminIds]);
  if ([...eligible].some(id => !Number.isSafeInteger(id)) || effects.inspectedAlerts.length !== eligible.size) fail('NOTIFICATION_EFFECTS_UNQUALIFIED');
  const inspected = new Set();
  for (const entry of effects.inspectedAlerts) {
    if (!eligible.has(entry?.userId) || inspected.has(entry.userId) || entry.complete !== true || !Array.isArray(entry.listIds) || entry.listIds.some(id => same(id, listId))) fail('NOTIFICATION_EFFECTS_UNQUALIFIED');
    inspected.add(entry.userId);
  }
  if (!effects.subscriptions.length && !effects.receivers.length) return;
  if (!effects.subscriptions.length || effects.receivers.length !== 11) fail('NOTIFICATION_EFFECTS_UNQUALIFIED');
  const destinations = new Set();
  for (const sub of effects.subscriptions) {
    let u;
    try { u = new URL(sub.notificationUrl); } catch { fail('NOTIFICATION_EFFECTS_UNQUALIFIED'); }
    if (!same(sub.resource, listId) || sub.clientState !== marker || u.protocol !== 'https:' || !/^[a-z0-9-]+\.pushnp\.svc\.ms$/i.test(u.hostname) || u.pathname !== '/notifications' || !u.searchParams.get('token') || [...u.searchParams.keys()].join(',') !== 'token') fail('NOTIFICATION_EFFECTS_UNQUALIFIED');
    destinations.add(sub.notificationUrl);
  }
  const events = new Set();
  for (const receiver of effects.receivers) {
    if (receiver.ReceiverAssembly !== receiverAssembly || receiver.ReceiverClass !== receiverClass || receiver.ReceiverName !== receiverClass ||
        receiver.Synchronization !== 2 || receiver.SequenceNumber !== 10000 || !Number.isInteger(receiver.EventType) ||
        receiver.EventType < 10001 || receiver.EventType > 10011 || events.has(receiver.EventType) || !destinations.has(receiver.ReceiverUrl)) fail('NOTIFICATION_EFFECTS_UNQUALIFIED');
    events.add(receiver.EventType);
  }
}

function sourceMatches(plan, meta) {
  return same(meta?.fileId, plan.source.fileId) && meta?.etag === plan.source.etag;
}

function sameSourceFields(actual, expected) {
  return sourceFields.every(key => (actual?.[key] ?? '') === expected[key]);
}

export async function runBatch(plan, io, journal, { mode = 'preview', limit = 1, now = () => new Date(), uncertainRefs = [] } = {}) {
  validatePlan(plan);
  if (!['preview', 'apply'].includes(mode) || !Number.isSafeInteger(limit) || limit < 1 || limit > 25 || !Array.isArray(uncertainRefs)) fail('INVALID_BATCH');
  if (!sourceMatches(plan, await io.source())) fail('SOURCE_CHANGED');
  const target = await io.target();
  if (!same(target?.listId, plan.target.listId) || target.required !== true || target.indexed !== true || target.unique !== true || target.scopeIndexed !== true || target.versioned !== true) fail('TARGET_UNQUALIFIED');
  const effects = await io.effects();
  let notificationsReady = true;
  const effectTime = now().getTime();
  try { verifyEffects(effects, plan.target.listId, effectTime); }
  catch (e) { if (mode === 'apply' || e?.message !== 'NOTIFICATION_EFFECTS_UNQUALIFIED') throw e; notificationsReady = false; }
  const current = await io.scope(plan.target.scope);
  if (current?.complete !== true || !Array.isArray(current.rows)) fail('TARGET_READ_INCOMPLETE');
  const planned = new Map(plan.records.map(x => [x.ApplicationRef, x]));
  const existing = new Map();
  for (const item of current.rows) {
    if (item.FlowScope !== plan.target.scope || !planned.has(item.ApplicationRef) || existing.has(item.ApplicationRef)) fail('TARGET_SCOPE_CONFLICT');
    existing.set(item.ApplicationRef, item);
  }
  const uncertain = new Set(uncertainRefs);
  const result = {
    mode, notificationsReady,
    notificationSummary: {
      rules: Array.isArray(effects?.rules) ? effects.rules.length : null,
      subscriptions: Array.isArray(effects?.subscriptions) ? effects.subscriptions.length : null,
      activeOrUnknownSubscriptions: Array.isArray(effects?.subscriptions) ? activeSubscriptions(effects.subscriptions, effectTime).length : null,
      latestSubscriptionExpiry: Array.isArray(effects?.subscriptions) && effects.subscriptions.length ?
        effects.subscriptions.map(x => x.expirationDateTime ?? '').sort().at(-1) : null,
      receivers: Array.isArray(effects?.receivers) ? effects.receivers.length : null,
      inspectedPrincipals: Array.isArray(effects?.inspectedAlerts) ? effects.inspectedAlerts.length : null,
    },
    wouldCreate: 0, created: 0, unchanged: 0, heldChanged: 0, remaining: 0,
  };
  for (const record of plan.records) {
    const prior = existing.get(record.ApplicationRef);
    if (prior) {
      if (uncertain.has(record.ApplicationRef)) {
        if (!sameSourceFields(prior, record) || !Number.isSafeInteger(prior.ID)) fail('UNCERTAIN_NEEDS_RECONCILIATION');
        if (mode === 'apply') await journal.append({ phase: 'verified', reference: record.ApplicationRef, id: prior.ID, reconciled: true });
        uncertain.delete(record.ApplicationRef);
      }
      if (sameSourceFields(prior, record)) result.unchanged++;
      else result.heldChanged++;
      continue;
    }
    if (uncertain.has(record.ApplicationRef)) fail('UNCERTAIN_NEEDS_RECONCILIATION');
    if (mode === 'preview') { result.wouldCreate++; continue; }
    if (result.created >= limit) { result.remaining++; continue; }
    if (!sourceMatches(plan, await io.source())) fail('SOURCE_CHANGED');
    const matches = await io.byReference(record.ApplicationRef);
    if (!Array.isArray(matches) || matches.length) fail('REFERENCE_COLLISION_OR_UNCERTAIN');
    await io.prepareCreate();
    if (activeSubscriptions(await io.subscriptions(), now().getTime()).length) fail('NOTIFICATION_EFFECTS_UNQUALIFIED');
    await io.assertReady();
    const payload = { ...record, SourceCheckedAt: now().toISOString() };
    await journal.append({ phase: 'intent', reference: record.ApplicationRef, payloadSha256: digest(payload) });
    let resultItem;
    try { resultItem = await io.create(payload); }
    catch (e) {
      const reason = /^HTTP_[1-5][0-9]{2}$/.test(e?.message ?? '') ? e.message : 'request-or-response-failed';
      await journal.append({ phase: 'uncertain', reference: record.ApplicationRef, reason });
      fail('CREATE_OUTCOME_UNCERTAIN');
    }
    try {
      const readback = await io.byReference(record.ApplicationRef);
      const returnedId = resultItem?.ID ?? resultItem?.Id;
      if (!Array.isArray(readback) || readback.length !== 1 || !sameSourceFields(readback[0], record) || !Number.isSafeInteger(readback[0].ID) ||
          returnedId && returnedId !== readback[0].ID) fail('READBACK_MISMATCH');
      await journal.append({ phase: 'verified', reference: record.ApplicationRef, id: readback[0].ID });
    } catch { await journal.append({ phase: 'uncertain', reference: record.ApplicationRef }); fail('READBACK_UNCERTAIN'); }
    result.created++;
  }
  if (!sourceMatches(plan, await io.source())) { await journal.append({ phase: 'source-changed-after-batch' }); fail('SOURCE_CHANGED'); }
  return result;
}
