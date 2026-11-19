# Review Report: native expectation versioning and isolated recovery

## Summary

Implemented and qualified one bounded synthetic expectation-version workflow through the retained CLI client, including native replay, conditional conflict and isolated typed recovery. Full track acceptance remains incomplete.

## Verification Checks

- [x] **Plan Compliance**: Partial track / completed bounded versioning proof — two logical versions, preserved existing records, native history, exact-key replay, conflict refusal and isolated reconstruction.
- [x] **Style Compliance**: Pass — existing lists, client, native owners and permissions retained; pure planning helper, no new runtime/service or premium dependency.
- [x] **New Tests**: Yes — eight bounded versioning/history tests, including malformed/duplicate history and foreign navigation refusal.
- [x] **Test Coverage**: Partial — exact synthetic source/restore case and affected effects/library contracts; no operational approval, generic migration or whole-library recovery claim.
- [x] **Test Results**: Passed — 24 affected Node tests and 27 Python 3.15.1 refinement tests; exact native and independent raw CLI readbacks passed.

## Delivered native behavior

The existing synthetic expectation's stable key now resolves to two distinct version rows in the live list and two in its isolated recovery list. The original row, all its fields, ETag and native version history remain unchanged. The new version keeps the original requirement, scope and source identity, explicitly synthetic nature, false publisher-obligation flag and synthetic approval state. No service expectation, real reviewer/owner decision, adoption or clinical judgement is inferred.

| Logical record | Live native history | Isolated native history |
|---|---|---|
| Existing synthetic v1 | 1.0, unchanged | Existing 1.0, unchanged |
| New synthetic v2 | 1.0 and 2.0 | Reconstructed 1.0 and 2.0 |

The first zero-write replay matched the newly created v2. A conditional edit then saved a clearly labelled synthetic preservation sentinel as native version 2.0 (HTTP 204). A second one-send request used the real pre-edit ETag and returned HTTP 412, preserving the winning text, current ETag and both native history entries. The old proposal now refuses the edited record; the current expected proposal returns unchanged replay. This is a technical competing-edit fixture, not an assertion that a human performed a substantive review.

Recovery reconstructs the new row's two contract states in the existing isolated list. Requirement lookup IDs are remapped by exact stable RequirementKey, pinned edition and capture; source-list item IDs are not treated as portable. All version-contract fields match source history, forward lookup resolution passes and indexed page-size-one reverse navigation returns both logical versions. Unchanged native recovery replay made zero mutation sends. Existing recovery rows/history and the live source were preserved throughout.

SharePoint-created platform timestamps/IDs are new in the recovery target. Original platform provenance remains in the exact export; it is not impersonated or claimed recreated. Source logical versions, native item history and publisher editions remain separate identity axes.

## Migration and transport safeguards

The isolated recovery list still had the old unique stable-key rule. After fresh exact schema/list/row/history and owner/ManageLists checks, one metadata MERGE changed only the projected `ExpectationKey.EnforceUniqueValues` constraint to false. Indexed stable lookup and unique/indexed version key remain intact. Readback preserved the pre-existing row/history and list permissions. This aligns recovery with the already-qualified live v2 contract.

No field ETag was exposed. The schema change used serialized exact-preimage checks and an exclusive one-send journal; atomic competing-schema conflict remains **unqualified**. Restoring uniqueness is conditional on compatible retained data. Never delete version rows or histories just to roll back that constraint. Older v1 schema/verifier receipts remain historical; new version-row operations use the v2 contract.

Every approved item mutation used an operation-specific target, original ETag where applicable, no-redirect/no-retry transport and an exclusive send journal. Counts for this increment: four successful item changes (live create/edit, recovery create/edit), one isolated schema property change, and one refused stale item request. No source document/file, request, mapping, assessment or original narrative was changed. No ACL, flow activation or message-send operation occurred.

The exact expectation and recovery effects surfaces were separately qualified: first-party realtime subscription/receivers, no rules/target alerts and no relevant active SharePoint event trigger among the 93 accessible Default flow definitions. This scope is not a tenant-wide notification guarantee and grants no email allowance.

## Review fixes and reconciliation

1. REST lookup payload names end in `Id`, while schema InternalName is the lookup name. The pure helper now permits that alias only for a proven native Lookup field; fresh target-list/show-field/index comparisons preserve the exact binding.
2. OData version responses contain volatile metadata and three unexpanded navigation placeholders. A raw history hash initially refused the post-create result even though the original row/ETag was unchanged. Writes stopped; the create was not retried. Reconciliation against the independent retained pre-change history confirmed all 91 stored original-version fields unchanged. The explicit history projection now excludes response metadata and validates then excludes only those three exact-target unexpanded placeholders; stored version IDs/labels, Author/Editor values, content, URLs and all stored fields remain compared. Empty/duplicate/malformed history refuses qualification.
3. The ordinary list-item command-output route differed in newline representation. Those outputs are retained, but fidelity checks use the installed CLI's raw `request --filePath` response bytes with the selected API representation, without blanket string unescaping or newline rewriting. Independent raw live/recovery values match exactly.

## Evidence and remaining work

Private live evidence: `.local/accreditation-cli-versions-20261028-r1/`. Private recovery/export evidence: `.local/accreditation-recovery-versions-20261028-r1/`. The selected export SHA-256 is `42e3dcb6a183247285398a02af499f13536fbf955383e48802bb3ac4abcf6259`. Journals, preimages, original history comparison, stale conflict, raw independent CLI responses, typed recovery/replay and test results are retained there.

A fresh exact original-case read confirms its request still points to v1 and remains open; mapping stays Proposed and applicability/outcome Unknown. The new version was not silently promoted into that frozen case. The 533-node recovery register remains present; its count is not new complete-corpus field verification.

Remaining: owner-scoped request/narrative lifecycle and accountability proof, remaining selected-case checks, actual source-qualified Stroke/PMAQ work. This synthetic version proof does not resolve publisher approval/lineage or business authority. The recurring flow remains Stopped; notification/digest automation and optional reporting require their own selected scope and qualification. The full goal stays active.
