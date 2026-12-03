# Review Report: AC-09 access and recovery

> Historical technical evidence: observations, test results, permissions and task-state language below refer to their dated checkpoints. Later owner-only technical results supersede earlier partial-status statements; current delivery status is recorded in the [accreditation plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md). Other-person testing belongs to the roadmap. These records do not establish current clinical authority or production acceptance. Exact original text and operational bindings are preserved in owner-local evidence.

## Summary

Local integrity fixes are applied and bounded native recovery remains usable; AC-09 acceptance is partial.

## Verification Checks

- [x] **Plan Compliance**: Partial — selected native restore/replay/navigation verified; restricted-principal and connected missing-artifact gates remain open.
- [x] **Style Compliance**: Pass — existing Python/API, no dependency or service added, private native identities retained outside Git.
- [x] **New Tests**: Yes — independent hash mismatch, rehashed replacement, deep-copy preservation, local/native marker and malformed snapshots.
- [x] **Test Coverage**: Partial — affected contract behavior and retained pilot; no claim of complete native access/recovery coverage.
- [x] **Test Results**: Passed — Python 3.15.1, 29 contract tests and 162 tests across seven accreditation modules; scoped diff checks pass.

## Findings

### Medium — embedded recovery checksum is not an independent provenance pin (fixed)

`restore` previously accepted a rewritten valid graph if its embedded checksum was recomputed. That checksum remains a corruption check. The compatible optional `expected_graph_sha256` argument, exposed as `--expected-graph-sha256`, now lets callers bind the input to a separately retained receipt. A changed/rehashed graph is refused under that pin. A command-level check proved a valid pin succeeds and a mismatched pin fails before creating an output directory. Callers must supply the independent pin when provenance is required; a self-derived pin does not establish authenticity.

### Medium — local snapshot could carry a false native qualification marker (fixed)

Restoration now requires the exact boolean `nativeRecoveryQualified=false`, rejects malformed kind/checksum/graph containers with contract errors, and preserves deep-copy behavior. This does not grant native recovery or source authority. Snapshot format and existing record keys/editions remain unchanged.

## Native verification

The existing retained Microsoft CLI client/account/resource was reused without sign-in renewal. Fresh owner-qualified exact-target reads at 09:06–09:07 UTC verified the three isolated recovery list bindings, versioning, schemas/indexes and seven page-size-one reverse queries. Every query reached a terminal page and matched its exact expected keys with zero duplicates. A deliberately absent event-key query returned zero rows, selecting only ID/key fields.

A fresh unchanged replay ran under an Axios transport interceptor allowing GET only. It compared source and recovery values and native forward relationships for one expectation, one open request and two events. Native CLI writes, conditional updates and created items were zero. The saved mapping remains Proposed, assessment/applicability Unknown, and request unreviewed/unaccepted. The GET-only guard prevents the replay verifier from creating or updating an item if drift appears. This is a fresh comparison of existing restored records, not a new restore.

Native evidence is retained privately in `OWNER_LOCAL_EVIDENCE`. Verification receipt SHA-256: `6f0d5ddc8e417e39b05d12569c6cfd8d23db75f8006027e6a6b11d60af132458`. Earlier isolated stale-ETag conflict, human-edit preservation, file/version-hash and 533-node corpus recovery receipts retain their original scopes; no conflict mutation, file-history restore or permissions change was repeated today.

## Remaining acceptance gates

- An explicitly authorized authenticated restricted principal is needed to verify denied record/file access without exposing protected titles, snippets or reverse links. Current owner access and prior anonymous denial do not substitute for this test. No principal was impersonated and no ACL changed.
- The connected native workflow must demonstrate missing/inaccessible artifact presentation. The saved list query proves absence only. Prior app-shell/runtime findings remain unresolved; no application was provisioned merely to simulate this check.
- Wider source-library/native version-history recovery, full manifest coverage and remaining interrupted-write boundaries remain outside the selected-case proof. Do not overwrite live cases or infer general recovery from this local snapshot.
- Human operational acceptance and remaining AC-06/10–13 workflow evidence stay separate. No readiness score, compliance or accreditation decision is inferred.

## Later CLI correction and owner artifact proof — 29 October 2026

The [current CLI/recovery review](accreditation-ac09-cli-recovery-correction-20261029.md)
qualifies normal CLI missing/changed presentation and corrects the omitted recovery
summary column. All 533 expected requirement keys now reconcile after 159 conditional
summary restorations, preserved history and zero-write replay. Other-user tests in
the dated findings above remain removed from active acceptance by user direction.
The complete selected typed-workflow/file manifest and final references still keep
AC-09 partial; no whole-library or native UI proof is inferred.
