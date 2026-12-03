/* Compare selected source and recovery values without changing native records. */
import {createHash} from 'node:crypto';

export function verifyRestoreSnapshotBinding(plan, snapshotBytes) {
  if (!Buffer.isBuffer(snapshotBytes) || !/^[0-9a-f]{64}$/.test(plan?.sourceSnapshotSha256 ?? '') ||
      createHash('sha256').update(snapshotBytes).digest('hex') !== plan.sourceSnapshotSha256) {
    throw Error('RESTORE_SOURCE_SNAPSHOT_CHANGED');
  }
  const snapshot = JSON.parse(snapshotBytes);
  const rows = snapshot?.snapshots?.source?.inventory?.rows;
  if (!Array.isArray(rows) || !Array.isArray(plan.records)) throw Error('RESTORE_SOURCE_COHORT_INVALID');
  const keys = rows.map(row => row.RequirementKey), planned = plan.records.map(row => row.RequirementKey);
  if (keys.some(key => typeof key !== 'string' || !key) || new Set(keys).size !== keys.length ||
      new Set(planned).size !== planned.length || keys.length !== planned.length ||
      planned.some(key => !keys.includes(key))) throw Error('RESTORE_SOURCE_COHORT_INVALID');
  return new Map(rows.map(row => [row.RequirementKey, row]));
}

export function matchesRestoreTarget(actual, expected) {
  return Object.entries(expected).every(([name, value]) => {
    if (name === 'SourceCaptureLink' || name === 'RecoveryCopyURI') {
      return actual[name]?.Url === value?.Url && actual[name]?.Description === value?.Description;
    }
    return JSON.stringify(actual[name]) === JSON.stringify(value);
  });
}

export function matchesRestoreSource(actual, expected, captured, names) {
  if (!actual || !captured || actual.RequirementKey !== captured.RequirementKey ||
      actual.RequirementKey !== expected.RequirementKey) return false;
  if (!names.every(name => name in actual && JSON.stringify(actual[name]) === JSON.stringify(expected[name]))) return false;
  const live = actual.SourceCaptureLink, original = captured.SourceCaptureLink;
  if (!live?.Url || live.Url !== original?.Url || live.Description !== original.Description) return false;
  const fragment = live.Url.split('#')[1];
  return Boolean(fragment) && fragment === expected.SourceCaptureLink?.Url?.split('#')[1];
}
