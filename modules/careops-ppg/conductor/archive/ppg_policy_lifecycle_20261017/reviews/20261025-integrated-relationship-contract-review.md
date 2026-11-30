# Review Report: Integrated edition relationship contracts

> Historical technical record: state, permissions, test counts and next-step language refer to the dated checkpoints below. Later scoped records and current track plans supersede earlier partial-status statements. This retained report is not a new native qualification; other-person testing is roadmap work. Exact originals are preserved privately.

## Summary
The local replacement proposal and after-effect contracts are internally well-bound for their stated fictional consistency scope; the principal missing evidence is native orchestration, authentic graph inputs and guarded mutation/recovery qualification.

## Verification Checks
- [x] **Plan Compliance**: Partial — replacement-specific composition only; no withdrawal generalisation, native prewrite or writer qualification inferred.
- [x] **Style Compliance**: Pass — pure script-context guards, existing validators, fictional fixtures and explicit zero-writer/authority outputs.
- [x] **New Tests**: Yes — retained local composition, proposal, graph and transition suites documented as 42 affected tests.
- [x] **Test Coverage**: Partial — broad local evidence-splicing, stale/malformed, purpose, graph refusal and proposal/effect separation; no native orchestration/recovery execution.
- [x] **Test Results**: Pass in retained evidence — 42 affected local tests documented; no tests rerun because source and test files are unchanged.

## Findings

### High: No authentic native graph-to-writer qualification

**File:** `docs/edition-relationship-bundle-20261024.md`

The bundle composes snapshots supplied to it. It cannot establish their authenticity,
completeness or linkage to a live native inventory. The eight successful native
engine cases used declared graph inputs and correctly keep writer/authority flags
false. Read-only native input work covers selected folders/collections only; the
older copies have no matching exact issued receipts. The newly prepared A/B drafts
now have preparation receipts, but they are not fictional *issued publication*
receipts. No general relationship mutation was executed.

**Smallest next step:** after A/B consultation, readiness and fictional publication
receipts are recorded, acquire one stable complete graph/context read containing
both exact issued pins; compose the proposal against that read and run first/replay
on an isolated conditional-writer copy only after the prewrite guard is natively
read back. Then prove stale/self/cycle/unknown/archive-only refusal and one bounded
recovery, preserving all prior issued history. Keep the existing graph engine and
legacy fixed receipt route unchanged.

### Medium: Native withdrawal remains a separate, unqualified integrated route

The composed relationship bundle intentionally supports replacement only. The
standalone transition guard includes fictional withdrawal consistency cases, but
there is no composed before-write withdrawal contract or native withdrawal
qualification. Do not infer withdrawal authority from the replacement proof.

**Smallest next step:** decide within the existing declared scope whether withdrawal
must be integrated now. If so, define a separate proposal envelope that binds exact
subject, purpose, route and complete graph before proposing any native effect, then
qualify its refusal/replay/recovery independently. Do not broaden the replacement
contract implicitly.

### Low: Add boundary regression cases before any future writer integration

Current composition tests cover key-order independence, malformed envelopes,
record/snapshot splicing, graph refusals, adverse conditions, stale ETags and
proposal/effect separation. Two worthwhile uncovered local cases are:

- A valid but distinct transition route versus the replacement publication route,
  confirming whether separate operation routes are permitted or must bind. The
  current implementation checks each route's shape and binds the complete
  `replacementPublication` snapshot, but does not directly assert a relationship
  between `transition.route` and `publication.route`. Write this test only after
  the contract owner decides that relationship; both routes can legitimately
  describe different operations.
- Deep/large relationship arrays to demonstrate that cycle/refusal evaluation
  remains bounded. The native graph builder has bounded iterations, and the
  bundle snapshot comparator caps pair traversal; the older publication-edge
  validator still uses recursive cycle traversal. Keep this as local robustness
  coverage and do not present it as a native-safety substitute.

No confirmed correctness defect was found in the reviewed composition contract.
No shared builder, native flow, source, case or relationship record was changed.

## Evidence and boundary

Reused review and test evidence:
`reviews/20261024-relationship-bundle.md` and
`docs/edition-relationship-bundle-20261024.md` (42 affected tests; no native writes).
Native limits and selected input proofs are in
`OWNER_LOCAL_EVIDENCE` and
`OWNER_LOCAL_EVIDENCE`. The latter now includes source-bound
preparation first/replay for both cases, as independently reviewed in
`reviews/20261025-preparation-run-review.md`; it does not contain issued publication
receipts or relationship-writer qualification.

Recommendation: retain the contract implementation as a read-only consistency
check. Keep LC-A09 partial until authentic complete graph/issued evidence and
separately guarded native proposal, mutation, replay, refusal and recovery proof
are complete. No permission or authority is inferred.
