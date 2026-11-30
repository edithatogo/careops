// Copyright 2026 PPG Workbench contributors
// SPDX-License-Identifier: Apache-2.0
// Pure guards for the selected recovery-link correction. No transport or credentials.

const meta = value => value?.__metadata?.etag;
const link = value => ({ Url: value?.Url, Description: value?.Description });
const stable = value => Array.isArray(value) ? value.map(stable)
  : value && typeof value === 'object'
    ? Object.fromEntries(Object.keys(value).filter(k => k !== '__metadata').sort().map(k => [k, stable(value[k])]))
    : value;
const same = (a, b) => JSON.stringify(stable(a)) === JSON.stringify(stable(b));

export function validateCaptureLinkProposal({plan, source, target, site, captureSha256}) {
  if (!plan || !source || !target || !site || !/^[a-f0-9]{64}$/i.test(captureSha256 || '')) throw Error('PLAN_INPUT');
  if (source.Id !== plan.sourceItemId || target.Id !== plan.targetItemId || source.RequirementKey !== plan.key
      || target.RequirementKey !== plan.key || meta(source) !== plan.sourceEtag || meta(target) !== plan.targetEtag
      || !plan.sourceEtag || !plan.targetEtag || plan.sourceEtag === '*' || plan.targetEtag === '*') throw Error('EXACT_PREIMAGE');
  if (source.CaptureKey !== target.CaptureKey || source.SourceSHA256 !== captureSha256
      || target.SourceSHA256 !== captureSha256 || target.SourceCaptureSHA256 !== captureSha256) throw Error('CAPTURE_IDENTITY');
  if (!same(link(target.SourceCaptureLink), plan.before) || !same(link(source.SourceCaptureLink), plan.before)
      || plan.before.Description !== plan.after.Description) throw Error('LINK_PREIMAGE');
  const origin = new URL(site).origin;
  const before = new URL(plan.before.Url), after = new URL(plan.after.Url), copy = new URL(target.RecoveryCopyURI?.Url);
  if (before.origin !== origin || after.origin !== origin || copy.origin !== origin || copy.hash
      || before.hash !== after.hash || !/^#page=[1-9][0-9]*$/.test(after.hash)
      || after.href !== copy.href + after.hash || before.href === after.href) throw Error('LINK_TARGET');
  return {Url: after.href, Description: plan.before.Description};
}

export function assertOnlyCaptureLinkChanged(before, after, expectedLink) {
  if (!same(link(after.SourceCaptureLink), expectedLink)) throw Error('LINK_READBACK');
  const system = new Set(['__metadata', 'SourceCaptureLink', 'Modified', 'EditorId', 'OData__UIVersionString']);
  const project = row => Object.fromEntries(Object.entries(row).filter(([key]) => !system.has(key)));
  if (!same(project(before), project(after))) throw Error('OTHER_FIELD_CHANGED');
  return true;
}

// Adapters must enforce exact routes, durable exclusive journals and one transport send.
// An ambiguous send is reconciled by readback and then stops; it is never retried here.
export async function executeCaptureLinkPlan({plan, site, adapters}) {
  if (!Array.isArray(plan?.items) || plan.items.length !== 5
      || new Set(plan.items.map(x => x.targetItemId)).size !== 5
      || new Set(plan.items.map(x => x.key)).size !== 5) throw Error('TRANCHE_IDENTITY');
  const results = [];
  for (const item of plan.items) {
    await adapters.qualifyEffects();
    const {source, target} = await adapters.readPair(item);
    const expectedLink = validateCaptureLinkProposal({plan: item, source, target, site, captureSha256: plan.captureSha256});
    const beforeHistory = await adapters.readHistory(item);
    const labels = beforeHistory.map(x => x.VersionLabel);
    if (labels.length !== item.priorVersionLabels.length
        || !item.priorVersionLabels.every(label => labels.includes(label))
        || beforeHistory.filter(x => x.IsCurrentVersion === true).length !== 1
        || beforeHistory.find(x => x.IsCurrentVersion === true)?.VersionLabel !== item.nativeVersion) throw Error('HISTORY_PREIMAGE');
    await adapters.journal(item, 'prepared', {source, target, beforeHistory, expectedLink});
    // The durable sent marker is created before transport; a crash cannot authorize a retry.
    await adapters.journal(item, 'sent', {etag: item.targetEtag, expectedLink});
    let status;
    try {
      status = await adapters.sendOnce(item, expectedLink);
    } catch (error) {
      let observed = null;
      try { observed = await adapters.readTarget(item); } catch { /* retain ambiguous status */ }
      await adapters.journal(item, 'ambiguous', {observed, error: String(error?.message || 'SEND_FAILED')});
      throw Error('AMBIGUOUS_SEND_RECONCILE_WITHOUT_RETRY');
    }
    await adapters.journal(item, 'transport', {status});
    const after = await adapters.readTarget(item);
    if (status !== 204) {
      await adapters.journal(item, 'conflict', {status, observed: after});
      throw Error('NON_SUCCESS_STATUS_RECONCILE_WITHOUT_RETRY');
    }
    assertOnlyCaptureLinkChanged(target, after, expectedLink);
    const afterHistory = await adapters.readHistory(item);
    const historyProof = await adapters.verifyHistory(beforeHistory, afterHistory);
    await adapters.journal(item, 'reconciled', {status, after, historyProof});
    results.push({targetItemId: item.targetItemId, sends: 1, historyProof});
  }
  return results;
}
