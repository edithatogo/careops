// SPDX-License-Identifier: Apache-2.0
// Calls the repository-local planner without a shell; files remain in private capture storage.
import fs from 'node:fs';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import {createHash, randomUUID} from 'node:crypto';

export function plannerFailure(result) {
  if (result?.error?.code === 'ETIMEDOUT') return 'PLANNER_TIMEOUT';
  if (result?.error) return 'PLANNER_START_FAILED';
  return result?.status === 0 ? null : 'CAPTURE_PLANNING_FAILED';
}

export function createPlanBridge({python, cwd, baseline, mapping, approvedPlan}) {
  const version = spawnSync(python, ['--version'], {encoding:'utf8', timeout:10000});
  if (version.status !== 0 || version.stdout.trim() !== 'Python 3.15.1') throw Error('PYTHON_RUNTIME_UNQUALIFIED');
  const approvedHash = createHash('sha256').update(fs.readFileSync(approvedPlan)).digest('hex');
  return async (capturePath, ledger) => {
    if (ledger?.planSha256 !== approvedHash) throw Error('LEDGER_BINDING_MISMATCH');
    const directory = fs.realpathSync(path.dirname(capturePath));
    const suffix = randomUUID(), ledgerPath = path.join(directory, `ledger-${suffix}.json`), planPath = path.join(directory, `plan-${suffix}.json`);
    const fd = fs.openSync(ledgerPath, 'wx', 0o600);
    try {fs.writeFileSync(fd, JSON.stringify(ledger)+'\n'); fs.fsyncSync(fd);} finally {fs.closeSync(fd);}
    const result = spawnSync(python, ['-m','selection_sheet.recurring_plan_cli',baseline,mapping,approvedPlan,ledgerPath,capturePath,planPath],
      {cwd, encoding:'utf8', timeout:120000, maxBuffer:1024*1024});
    const failure = plannerFailure(result);
    if (failure) throw Error(failure);
    return JSON.parse(fs.readFileSync(planPath,'utf8'));
  };
}
