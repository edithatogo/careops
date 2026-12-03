# Item 464 relationship completion — 28 October 2026

## Result

Item 464 (`MD20 Ministerial and Departmental Liaison Procedure`) is now `Assessed with candidates`, `AssessmentComplete=true`, and `CurrentAuthorityVerified=false`. The completion is based on a full retained-text review and one version-pinned Proposed reference to catalogue item 470 (`Partnering with Consumers, Carers and Community Members (NSQHS Standard 2 Policy)`). The source names “Partnering with Consumers Policy” in its authorising-documents table. The target capture is classified `qualified_edition_variant`: its printed identifier V5-0626 differs from the active catalogue identifier V5-10/27. The source does not specify an intended edition, so the relationship remains Proposed and no authority, clinical applicability, or acceptance is inferred.

The R41 packet is a refreshed review for item 464, which already had earlier retained review evidence; it is not counted as a newly dispatched unique assessment. It covers all 20,383 extracted source characters across seven contiguous sections, all four review dimensions, and zero generated literal leads. Ambiguous Clinical Governance Framework, unlocated Correspondence Guidelines, generic templates, external material, legislation, and role references remain explicitly unresolved or excluded.

## Native evidence and replay

- Source capture 3800: 223,860 bytes, SHA-256 `901f15085cb78ae8a105426baf6e840da1372ff9ff8379fbb90b34433bca9d59`; stable SharePoint metadata and byte parity verified.
- Target capture 3805: 244,555 bytes, SHA-256 `212a495347a9a52f29d07d658f47569339c082d85882074942ccb31ed5bd9386`; stable SharePoint metadata and byte parity verified.
- Native relationship item 54, key `c0777e54228fe8ba0fc27b342c7dbe26278a513580300032a8250b2509027cf7`, links source UID `PRIVATE-NATIVE-BINDING-0102` to target UID `PRIVATE-NATIVE-BINDING-0035` as `references / Proposed`.
- Before the row transition, the exact effects check found one qualified first-party subscription, 11 expected SharePoint receivers, zero list rules, two alerts targeting other lists, 65 accessible flow definitions (32 published), no relevant file triggers, and no assessment-list references. The permission was scoped to the current accessible Default environment. Email remained disallowed.
- Native writes: one relationship create, two endpoint count/manifest refreshes preserving both assessment states, and one conditional completion update. Completion replay returned `replay=true` with zero sends. No schedule or notification was enabled.
- Two full relationship-list reads each returned 54 rows; the proposal appeared once, duplicate key count was zero, and the exact business-field projection and `Modified` value for all 53 prior rows matched.
- Direct native REST reads by item ID resolved catalogue and assessment items 464 and 470 plus relationship item 54. UIDs and relationship endpoints matched; the source assessment is complete and the target remains incomplete.

## Coverage checkpoint

A full native read at 08:39:43Z returned catalogue 987, assessments 987, and relationships 54. Catalogue and assessment UID membership matched exactly; relationship keys were unique; all assessment counts and evidence-manifest membership matched the relationship list. Assessment states: 51 complete (15 with candidates, 36 with no finding), 814 still needing relationship review, 100 needing evidence, and 22 on source or extraction hold. No generated literal lead was added or dispositioned by this case, so the retained 2,164-lead reconciliation remains 11 linked findings, 15 not-a-relationship, one preserved historical conflict, and 2,137 pending.

Private receipts and exact snapshots are under `.local/relationship-case464-central-20261028-r1/`, `.local/relationship-case464-batch-20261028-r1/`, and `.local/relationship-assessment-live-refresh-20261028-r27/`. They include the reviewer packet and receipt, capture readback receipts, virtual compiler preflight, native publication journal, assessment check/save/replay receipts, relationship replay, membership reconciliation, and direct native-navigation readback.

## Remaining gates

This case does not complete the relationship lane. There are 814 remaining reviewable assessments, 2,137 pending retrieval leads, 100 evidence gaps, and 22 source/extraction or edition holds. Existing unresolved mentions in item 464 need later exact evidence or explicit disposition. Current source authority, clinical applicability, clinical acceptance, full-corpus recovery, and operational acceptance remain separate and unverified.
