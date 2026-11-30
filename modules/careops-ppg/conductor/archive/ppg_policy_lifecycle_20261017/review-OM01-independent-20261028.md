# Review Report: OM-01 — Controlled edition

## Summary

OM-01's separate proposed controlled edition is implemented and independently
verified at the preparation revision. This does not close OM-02–04 or establish
organisational issuance. The existing lifecycle archive remains partial until its
commissioned follow-on scope is reconciled by its active owner.

## Verification checks

- [x] Plan compliance: release 1.10.0 is pinned separately from native file version
  1.0, with persistent document, occurrence and request identities, exact ETag and
  content hash. Historical release 1.2.0 was not substituted.
- [x] Source preservation: independent native GETs at 2026-10-28T11:37:23Z matched
  the retained source (58,845 bytes) and proposed draft (73,185 bytes). The source
  ETag and native version still matched the preparation pin. Read-only audit;
  no native writes or original guide replacement.
- [x] Content preservation: independently reconstructed every relative link and
  compared the complete retained guide section byte-for-byte after the declared
  link resolution. All original text remains; non-image immutable Git targets
  exist in the pinned commit. This checks retained targets, not public access or
  a current rendering of every link.
- [x] Edition control: owner-1-draft-r2 has an explicit change summary and
  proposed-only predecessor assertion. Preparation records scope as
  owner-approved-workbench, officialCurrent=false, userAcceptance=null and
  effectiveDate=null. These describe that preparation revision, not a later
  separately authorised owner decision.
- [x] Findings applied: r1's 34 absent Git diagram targets were corrected in r2
  to retained native assets. All 34 saved download-parity receipts match the
  actual frozen release files and their release manifest hashes; every target
  occurs in the candidate. r1 and the source remain retained.
- [x] Recovery evidence: retained r2 recovery created one missing preparation
  receipt and preserved the request/draft; replay created zero and preserved all
  three native identities, versions and hashes. Independent current draft
  download matched that replay hash.
- [x] Style/security: project source/proposal separation and plain draft states
  retained; private native bindings and raw receipts stay outside tracked Git.
- [x] Focused tests: actual repo-local Python 3.15.1; 10 owner-master tests and
  three Node filing tests passed on 28 October. These cover source/candidate
  drift, immutable replay, changed-input refusal, receipt binding and bounded
  filing recovery. They do not prove general production or another-user access.

## Evidence and ownership

Private readback: `.local/OM01-independent-review-20261028/audit.json`,
`source-native.json`, `draft-native.json`, and read-only `readback.mjs`.
Producer evidence: `.local/owner-master-20261028/` job-r2,
preparation-r2-from-native, candidate-r2, source-binding, asset-plan,
assets-*-verified, r2-files-recover-result and r2-files-replay-result.

No additional unresolved finding was identified within OM-01's preparation
scope. The active owner retains implementation files, native target, shared
plan/metadata and later acceptance records. This independent reviewer has not
staged or committed that owner's in-flight changes. OM-01's technical audit can
be used in its final plan reconciliation; broader archive eligibility and
implementation delivery must be established from the owner's terminal evidence.

## Stronger independent completion readback

A subsequent read-only pass independently downloaded all 34 native diagrams by
retained native identity and compared their actual bytes to the frozen local
release. It also downloaded the native preparation receipt, verified the replay
receipt's byte hash and compared its parsed content to the reviewed preparation.
All checks passed, with zero native writes. The source guide additionally matches
both `git show <pinned commit>:docs/workflows/v1.10.0/operator-guide.md` and the
frozen release manifest. Evidence: private `assets-audit.json` and
`check-assets.mjs` beside the initial independent audit.

At this completion checkpoint the source implementation remains staged under the
parallel owner's control and OM-01 remains marked in progress. Consequently the
technical preparation is verified, but this reviewer does not claim final
implementation delivery, shared-plan reconciliation or broader track closure.
