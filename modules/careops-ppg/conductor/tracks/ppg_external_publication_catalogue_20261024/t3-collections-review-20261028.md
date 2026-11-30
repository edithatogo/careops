# Review Report: T3-A Queensland Health collection metadata

## Summary

The first bounded T3 metadata observation set is implemented and natively reconstructed; full T3 metadata, reference/identity, acquisition and archival acceptance remain open. This is the implementing agent's Conductor review, not independent or clinical acceptance.

## Verification Checks

- [x] **Plan Compliance**: Partial at full-family/track level. The plan explicitly permits bounded subtranches. T3-A accounts for every one of 337 observed index rows, selects 191 by literal publisher HHS/HHS-DoH labels and retains 146 held rows. Ten directory observations retain future source-membership work without silently commissioning every navigation link.
- [x] **Style Compliance**: Pass against the minimal general guide. One small offline module and fictional tests, existing native writer and qualified source boundary, private operational evidence, explicit unknowns and no new framework/auth client.
- [x] **New Tests**: Fifteen focused parser/reconciliation tests, with no network or native mutations.
- [x] **Test Coverage**: All-rows/count/filter integrity; field provenance; exact source/hash/heading/timezone; missing/duplicate identifiers; no title deduplication; source-alternative URL uncertainty; failed/truncated/non-object/partial/older observations; unchanged replay; changed links/removal leads and duplicate multiplicity. No publisher-universe, clinical applicability or recurring-monitoring inference.
- [x] **Test Results**: All 15 pass on actual qualified Python 3.15.1, including isolated selected-source execution without untracked catalogue callers. Unchanged T2 transport/source hashes and dated 40-Python/17-Node qualification are reused, not reported as new T3 runs.
- [x] **Native Verification**: 208 real Collections per target; zero-create replay; 948/954 prior source/recovery rows preserved; four representative native views; full 1156-business-record graph matches isolated recovery. Final recovery 1162 includes five prior fictional fixtures and one prior control.
- [x] **Recovery Boundary**: Twenty-two supporting payload members reconstruct locally and replay deterministically; existing restore target is refused. No native supporting-file upload, original-policy capture or fresh T3 conditional-update probe claimed.

## Findings and applied fixes

### Medium — set comparison could hide a duplicate-row count change

- **File**: `scripts/ppg_qh_collection_inventory.py`, lines 128–138.
- **Context**: A set of normalized observations discards multiplicity. Two identical held observations becoming one could incorrectly be labelled unchanged, concealing a denominator change.
- **Fix**: Use Counter-based comparison and counter differences. A focused regression verifies exactly one missing-observation lead without a withdrawal/identity decision. Duplicates remain separate held rows in the source inventory. The real 337-row frozen inventory is unchanged.

### Medium — non-object JSON must use the invalid-evidence path

- **File**: `scripts/ppg_qh_collection_inventory.py`, `evidence` and `reconcile_policy_tables`.
- **Context**: Valid JSON such as an array is not the qualified browser evidence contract and must not escape as an unexpected attribute failure.
- **Fix**: Require an object before reading source/kind/heading fields. Missing/truncated/non-object fixtures hold the baseline. An aggregate historical count also cannot stand in for a qualified row-level baseline.

### Medium — derived browser evidence must not imply HTTP response-byte proof

- **Files**: Current delivery report and native data preparation.
- **Context**: Both exact CLI reads returned 403; browser observation time/hash cannot establish HTTP response status, headers or original body hash. Content/navigation links differing under three matching labels do not establish aliases or redirects.
- **Fix**: Explicit derived-DOM evidence kinds, null HTTP fields and derived-evidence assertion locators; use observation timestamp wording. Preserve both URL forms with alternativeURLIdentityAccepted=false. A pre-save private hosting metadata label was corrected without changing frozen source observations. No guard, identity or capture requirement was relaxed.

### Low — failed-request redirect count was not measured

- **Files**: Private CLI receipt and supporting package, current delivery report.
- **Context**: The initial receipt initializer recorded zero redirects without instrumentation. A 403 alone does not prove the redirect chain.
- **Fix**: Preserve the initial receipt/package historically and issue v2 with redirect count explicitly unknown, no redirect-equivalence claim, and a reverified 22-payload/23-total-member support package. No native record, frozen source observation or retrieval was changed.

### Open gates — retain the full T3 boundary and downstream prerequisites

- **Files**: Current plan/checklist, metadata `t3_qh_collection_metadata`, and delivery gate matrix.
- **Context**: The first 337-row index is not the complete T3 collection selection. Required CSCF/Chief Psychiatrist/clinical-guideline and evidence-supported families, qualified local occurrence scope, publication identity and per-item acquisition requirements remain unfinished.
- **Disposition**: Full metadata milestone, acquisition and archive flags remain false. Directory leads are not automatic new commissioned obligations; DoH-held rows are not silently excluded. Preserve the original 81 no-retrieval decisions, accepted T1 cohort and T2 rows. No other-user test, clinical panel or invented permission gate is introduced.

No unresolved demonstrated implementation defect remains in this bounded slice after the fixes. Missing scope/identity/reference/acquisition evidence is explicit and prevents full acceptance. [Delivery and exact next executable work](../../../docs/external-catalogue-t3-qh-collections-20261028.md).
