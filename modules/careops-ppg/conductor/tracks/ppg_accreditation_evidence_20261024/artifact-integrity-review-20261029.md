# Review Report: accreditation evidence artifact integrity

## Summary

The selected read-only integrity workflow is usable and reviewed; whole-track acceptance and archive remain blocked by the documented native/source gates.

## Verification Checks

- [x] **Plan Compliance**: Partial — fresh 533-node native recovery comparison, existing selected workflow reconciliation, two exact artifact checks and safe manual fault display; no connected-page or whole-source recovery claim.
- [x] **Style Compliance**: Pass — existing qualified CLI reader reused unchanged; private bindings and records outside Git; no new service, auth stack or dependency.
- [x] **New Tests**: Yes — selected historical/current mismatch, exact hashes, missing/denied/error redaction, interrupted-read metadata drift, manifest duplicates/types/unsafe keys, malformed native byte counts, embedded graph/file hash distinction, repeat behavior and escaped owner output.
- [x] **Test Coverage**: Partial — 217 Python accreditation checks and 18 Node checks; five-file isolated source closure passes. No hosted CI, connected SharePoint-page presentation or full native history recovery is inferred.
- [x] **Test Results**: Passed — actual repo-local Python 3.15.1 unittest suite, focused Node suites, native GET-only comparisons and unchanged artifact replay.

## Findings

### Medium — snapshot graph hash and file-byte hash were conflated in the first new input (fixed)

The earlier page receipt records the embedded graph checksum, not the complete snapshot file checksum. The new checker correctly held that input. The superseding manifest uses the separately retained original snapshot file bytes, and native readback/replay now pass. Both digests and failed v2 input remain preserved. A regression refuses an embedded graph checksum presented as a file checksum. No native file was repaired or changed, and the older receipt was not rewritten.

### Medium — permissive native numeric conversion could accept a missing size for an empty artifact (fixed)

`tools/accreditation/artifact-status.mjs` now accepts only nonnegative safe-integer native sizes or decimal integer strings. Null, Boolean, missing, exponent and empty-string values hold the artifact. Historical metadata must match the exact selected version ID/label and independently pinned size; current version labels and metadata are validated before bytes are accepted. Focused regressions pass.

### Low — stale task accounting at the time of review

At this review the active summary said five complete/fifteen pending while that task snapshot showed ten complete/ten pending. The owner later reopened AC-14 after mapping-view drift; its current worktree plan records nine complete and eleven in progress. Full-track and native acceptance flags remain false.

## Source and operational boundaries

The direct reader is the existing unchanged SDK adapter and its existing five tests, adopted as the artifact checker's required source closure. The identity validator is unchanged. Source/native/app identities, prior source versions, all 81 no-retrieval decisions and human edits remain preserved. No original policy retrieval/review, native mutation, message, flow run, authentication reset, privilege change or accreditation judgement occurred. The two live fault probes alter only local expected inputs and are explicitly fictional; native evidence is not claimed missing or corrupt.

Remaining work and exact sequencing are in [the delivery report](../../../docs/accreditation-artifact-integrity-20261029.md). The native workspace still needs its connected missing/changed-artifact proof. Source lineage, producer-binding and PMAQ status gaps remain unresolved; fixtures do not settle them. Item-level lineage is a disclosed limitation, not an AC-17 completion prerequisite under the current plan. No extra reviewer/participant is a completion gate. **Do not archive** while those technical criteria remain open.
