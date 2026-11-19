# Review Report: Policy lifecycle continuation

## Summary

The long-history guard defect is fixed and 39 focused checks pass; the existing partial archive remains in progress because full native lifecycle acceptance is incomplete.

## Verification Checks

- [x] **Plan Compliance**: Partial — LC-03/04/05 and LC-RV07 remain open. The user's earlier direction is to review the existing Workbench implementation here while its owner continues implementation.
- [x] **Style Compliance**: Pass for this bounded increment — existing evidence contract, zero-write behavior, native ownership and private evidence are preserved.
- [x] **New Tests**: Yes — valid 12,000-edge history, deep cycle refusal, input preservation and zero writes.
- [x] **Test Coverage**: Partial — publication guard, relationship guard, bundle and transition suites; no full native acceptance claim.
- [x] **Test Results**: Passed — all 39 selected Node checks; repo-local interpreter independently reports Python 3.15.1. No Python code changed.

## Findings

### Medium — Recursive replacement traversal exhausted the call stack (fixed)

- **File**: `tools/policy-editions/evidence-guard.js` (Lines L39-L50).
- **Context**: A valid 12,000-edge replacement chain raised RangeError instead of returning a consistency result. Retained histories must not depend on call-stack depth.
- **Suggestion**: Applied iterative topological traversal, retaining cycle refusal and the existing return contract. The regression accepts the valid chain, rejects a tail-to-start cycle and verifies zero writes. The valid input remains unchanged.

```diff
- recursively visit replacement successors
+ traverse indegrees iteratively; refuse if not all nodes are consumed
```

### High — Full native lifecycle evidence remains incomplete (open)

- **File**: `templates/lifecycle/native-acceptance-scenarios.json`, LC-A01–LC-A12; owning `plan.md`, LC-03/04/05 and LC-RV07.
- **Context**: All 12 final scenario nativeReceipt values remain null, qualificationState is partially-executed-not-accepted, and fullCycleAccepted remains false. Existing configured cycles and bounded receipts retain their recorded value, but do not substitute for final integrated scenario evidence.
- **Suggestion**: Preserve the owner's native writer and in-flight files. Requalify distinct prepared revisions after the observed whole-file draft/template drift; re-establish the exact-version consultation/readiness and purpose chain, then qualify issued-copy first/replay with independent byte proof, authentic complete graph/context, conditional relationship mutation/refusal/recovery and remaining adverse scenarios. Do not overwrite earlier editions or reuse an unchanged native version label as byte identity.

## Verification evidence

Command: `node --test tests/test_policy_evidence_guard.cjs tests/test_edition_relationships.cjs tests/test_edition_relationship_bundle.cjs tests/test_edition_transition_guard.cjs`.

Private local evidence: `.local/policy-lifecycle-review-20261027/deep-graph-before.json` records the pre-fix RangeError; `guard-tests.log` records 39 passes, zero failures/skips. These are local fictional checks, not native guard execution or graph authenticity proof.

## Archive and ownership disposition

Retain `conductor/archive/ppg_policy_lifecycle_20261017/` as a **partial archive with continuation**, metadata in_progress and full_track_acceptance_achieved=false. No completion flag or scenario receipt is promoted. The master register remains 10 completed, 17 partial, zero not started; policy-lifecycle remains partial rank 1.

The owning plan, continuation journal, scenario ledger, native builders and integration checkpoint are dirty with another implementation lane's work. This review records its fix here and in the clean track index; it does not rewrite their plan or shared handoff/registry files. The existing continuation reference remains in place. No native mutation, native run, email or external message was submitted.

## Fresh exact-target readback — 27 October

Twelve successful GETs bracketed the reserved flow and three exact file identities.
The flow is Stopped, owner failure alerts are Off, definition matches the prior
reserved preimage, connections are preserved, and the returned run inventory has
no nonterminal runs or continuation link. These statements concern this isolated
flow only. A/B prepared drafts and the shared template retain their expected
native version labels but all three whole-file SHA-256 values differ from the
prepared receipts. Metadata was stable before/after each download. The earlier
prepared receipts cannot qualify the current bytes. No native writes occurred.
Detailed private pins and summary are in
`.local/policy-lifecycle-review-20261027/native-exact/`. Initial audit attempts
stopped on an absent retained B replay output filename; the final audit used the
actually retained B coordinator first-run prepared receipt. No native operation
was repeated or submitted by these read-only audits.
