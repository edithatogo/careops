# Review Report: CE / SV-05 / DV / OA continuation

## Summary

The receipt-import fix and fresh on-demand comparison are verified; native
assistant, scheduling, migration and participant acceptance remain incomplete.

## Verification Checks

- [x] **Plan Compliance**: Partial — actual selected source acquisition/comparison
  and input-format fix delivered; authentication/usefulness/need/target and deferred
  human dependencies remain explicit. No full completion or new archive.
- [x] **Style Compliance**: Pass — maintained capture pipeline/standard library,
  bounded inputs, immutable destination and fictional regression tests.
- [x] **New Tests**: Yes — five importer regressions cover exact bytes/opaque
  headers, genuine header change, corrupted/redirected input and body-free failure.
- [x] **Test Coverage**: Partial — relevant local behavior and real public capture
  verified; native assistant, scheduler and Dataverse operations are not qualified.
- [x] **Test Results**: Focused suite passed — 49 tests on actual repo-local Python
  3.15.1. Setup: 4,054 pass / one pre-existing working-tree context-size failure.
  Raw capture/hash/size, aligned comparison and copied-snapshot recovery pass.

## Findings and fixes

### Medium — inconsistent ETag labelling produces a false version-change signal

- **File**: `scripts/ppg_source_surveillance.py` capture input path.
- **Context**: The initial fresh candidate labelled the same actual header as
  `etag:` instead of the retained `etag: ` convention. Core exact comparison
  correctly exposed different supplied references; the acquisition adapter was
  responsible for their inconsistent representation.
- **Fix applied**: Add bounded offline browser-receipt import with consistent
  prefix and byte-exact opaque ETag value. Validate complete exact source/final URL
  scope, digest/size and body-free failures before destination creation. Preserve
  old candidate/report and produce separate aligned output. Tests prove genuine
  header changes still signal; no comparison-time token/HTML normalization.

### Low — direct test execution could omit appended importer regressions

- **File**: `tests/test_source_surveillance.py`.
- **Fix applied**: Move unittest.main below the newly defined class. Focused module
  run includes all 21 source-surveillance tests; aggregate relevant suite has49.

### Medium — an input fixture is not operational case applicability

- **File**: `docs/source-surveillance.md`, operator inputs.
- **Context**: The fictional case-links fixture belongs to a different source
  family and was correctly refused by the real comparison. No real authoritative
  case mapping was supplied.
- **Fix applied**: Explicit empty real link list leaves cases unassessed. Document
  that fixture links cannot be used as applicability evidence. Retain raw changed
  HTML while separately accounting for the observed generated-ID noise.

### High — native authentication state must not become capacity or deployment proof

- **Files**: CE/DV metadata and current handoff.
- **Disposition**: Fresh PAC discovery failed AADSTS70043; exact existing pilot UI
  reached human Authenticator. Current capacity and native runtime remain unknown.
  Preserve earlier zero/403 receipts as dated results; no bypass, token transfer,
  repeated activation, new trial/environment or speculative native registration.
  Human-help handover remains the actual next authentication step.

### Medium — pre-existing dirty shared context exceeds repository bound

- **Files**: `conductor/index.md`, `conductor/handoff.md` (unrelated existing work).
- **Evidence**: Initial/current hashes match. Committed-parent core context has
  2,651 words; working-tree core has3,107 against limit3,000. Selected source/docs
  changes do not touch those core files.
- **Disposition**: Preserve other writer's work and report the failing check;
  do not edit shared files, exclude them or weaken validation for a green result.

No unresolved defect was found in the bounded receipt-import implementation.
SV-05 still lacks useful real change and scheduled acquisition/recovery proof;
DV lacks demonstrated migration need and exact target; OA human tasks remain
explicitly deferred. These are open requirements, not completed dispositions.
[Self-contained handoff](../docs/ce-sv-dv-oa-handoff-20261023.md).

The actual human authentication handover timed out without control returning. Native work stopped at that boundary; no second request, credential entry, identity switch or inference of clearance occurred.

## Later native recheck after user approval

An authenticated maker session subsequently opened the same existing fictional
pilot. The previous timeout remains a true historical result, while the later
live UI changes the current maker-access finding. Knowledge showed all three
fictional sources Ready and Publish disabled. Review of fresh CE-Q01/03/05
answers found edition 1 retrieval but missing line/hash/version provenance,
failure to retrieve the Ready edition 2 in the comparison, and a wrong-source
citation on the draft-refusal case. No native configuration or business write
occurred. The [bounded recheck](../docs/ce-native-recheck-20261023.md) keeps all
five selected CE tasks incomplete. The outstanding defects are in actual native
retrieval/citation behavior and publication qualification, not the local CLI.
