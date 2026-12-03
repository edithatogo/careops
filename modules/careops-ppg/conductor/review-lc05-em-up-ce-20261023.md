# Review Report: LC-05 / EM-05c/d / UP-04/05 / CE-01/02

## Summary

The local saved-byte candidate and scoped handoff are useful preparation; native
qualification and eligibility requirements prevent full completion or archival.

## Verification Checks

- [x] **Plan Compliance**: Partial — saved-byte finalisation implemented as a
  separate opt-in stopped candidate; native parity/replay/refusal/recovery and
  selected lifecycle adverse execution remain unperformed. Real-family and native
  assistant eligibility remain gated by actual evidence.
- [x] **Style Compliance**: Pass — maintained kernel/builder reused, explicit
  protocol and immutable claims; fictional regression inputs only.
- [x] **New Tests**: Yes — saved-byte assembly/replay/refusal/recovery and candidate
  graph/metadata-drift regressions; independent ZIP CRC/member verification.
- [x] **Test Coverage**: Partial — relevant local contracts exercised. Office Script
  compiler, actual native connector run and whole native recovery are not inferred.
- [x] **Test Results**: Passed — focused Python/Node suites and graph dependencies;
  43 Python tests and seven Node units; actual repo-local Python 3.15.1. Fresh GET-only native readback preserves the
  original failed pair and qualified CLI fallback exactly. Logs remain private.

## Findings and fixes applied

### High — generated preview ZIP and assembly members duplicate response payload

- **File**: `scripts/ppg_cloud_package.ts`, opt-in native response.
- **Context**: A large catalogue-current job could cross the existing 4 MB wire
  limit when the intermediate response returned both ZIP and source members.
- **Fix applied**: The explicit staged protocol returns members and an empty preview
  ZIP; default responses remain unchanged. Finalisation produces the final ZIP;
  existing request/response limits still hold. Actual native job-size qualification
  remains open. Declared the additional response fields in the Office Script type.

### High — saved-body metadata drift and uncertain claim gaps must hold

- **File**: `scripts/ppg_saved_body_flow.py`.
- **Context**: Byte equality alone would miss same-byte native version drift, and
  a saved file without its immutable saved-body claim cannot be adopted silently.
- **Fix applied**: Stable native-pin bracket at acquisition, exact saved-claim replay,
  pin rechecks before receipt and at terminal readback. Require original generated
  claim on reuse. Preserve missing-claim/edited states for explicit reconciliation.
  Add matching regressions. This is not native fault-injection proof.

### High — an expected missing package is a failed connector action

- **File**: `scripts/ppg_saved_body_flow.py`, Read_saved_body_claim.
- **Context**: A normal first-run 404 from the package reader may have Failed action
  status. Succeeded-only dependency would skip the claim reader and its guard.
- **Fix applied**: Observe both Succeeded and Failed reader outcomes; the guard still
  accepts only explicit 200/404 states and refuses unreadable/uncertain results.
  Regression checks retain this dependency.

### Medium — edited test retained an unqualified Python fallback

- **File**: `tests/test_native_cover_request.cjs`.
- **Fix applied**: Select `.venv/bin/python` explicitly for helper subprocesses.
  Current interpreter verified as 3.15.1; unrelated migration work was preserved.

### High — local candidate or retained eligibility evidence could be overclaimed

- **Files**: selected plans, scenario ledger and scoped handoff.
- **Disposition**: Keep all seven task IDs partial; selected adverse cases are
  explicitly prepared/not executed. Do not rerun completed cycles, merge singleton
  families, infer current tenant-wide absence from old capacity checks, substitute
  development CLI for native assistant deployment, or claim full UP handoff before
  native parity. No new completion archive. No native object/profile was modified.

No remaining defect was found in the bounded local source increment. The explicit
native and evidence requirements remain unresolved and are recorded in
[the self-contained handoff](../docs/lc05-em-up-ce-handoff-20261023.md).

Additional local retained-body verification: actual native generated claim/job hash verified, 2,889,178-byte output ZIP, all five manifest members/CRC exact and replay identical. Request/response remain under 4 MB locally. No new native flow invocation or uploaded candidate output. Setup: 4,050 checks pass.

Publication-hook finding resolved: two new/edited named JS fixtures contain the existing reviewed synthetic UUID. Extended only the existing path-and-value-scoped exception to those filenames; no rule/value expansion or bypass. Regression exercises allowed synthetic values and rejects random UUIDs in each named file plus the same synthetic value in an unreviewed path.
