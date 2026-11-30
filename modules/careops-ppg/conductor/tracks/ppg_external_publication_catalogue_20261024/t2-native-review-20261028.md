# Review Report: T2 Queensland Health directives native metadata

## Summary

The bounded source-observation integration/save/recovery is qualified; full T2 metadata/reference and acquisition acceptance remain open. This is the implementing agent's Conductor review, not an independent reviewer or clinical assessment.

## Verification Checks

- [x] **Plan Compliance**: Partial. The exact source-host blocker is resolved and 47 candidates plus one manifest are native, searchable, replayed and reconstructed. Publication identity, reference scope and acquisition are not falsely completed.
- [x] **Style Compliance**: Pass against the minimal general guide: exact source bounds, existing transport, small offline helpers, source assertions separate from decisions; operational evidence remains private.
- [x] **New Tests**: Yes. Python/Node source guards, direct-script integration, QH refresh reconciliation and partial-batch/preservation fixtures.
- [x] **Test Coverage**: Focused: exact hosts/default TLS ports; unsafe URL normalization; missing/changed/truncated pages; duplicate/out-of-order/unchanged polls; addition/removal/link and same-URL byte changes; uncertain create/replay and simulated edit preservation. No whole-corpus or clinical claim.
- [x] **Test Results**: 40 scoped Python and 17 scoped Node checks pass across the affected selectors and retained private integration tests. Selected tracked source closure separately passes 20 Python/one Node checks without the untracked implementation callers. No whole release or hosted CI claim.
- [x] **Native evidence**: Source 948 business rows; recovery 954 = 948 business + five fictional fixtures + one control. All 48 real T2 Collections recover and replay without duplicate creates. Pre-existing source/recovery rows survive unchanged.
- [x] **Conditional maintenance**: Recovery-only fictional create/exact-ETag update, two versions, stale ETag 412, old-payload refusal and corrected zero-create replay pass. This is simulated edit evidence, not a human decision or production update.
- [x] **Preservation and scope**: The 81 T1 no-retrieval decisions, accepted 69 targets, null/unknown editions, 611 References, 103 Proposed Resolutions and prior mappings remain unchanged. No policy document, email, flow activation or other-user test.

## Findings and applied fixes

### Medium — host integration could break the existing direct-script command

- **Files**: `scripts/ppg_external_source_urls.py` and the minimal `qh-source-boundary-integration.patch` for the existing Python caller.
- **Context**: A package-only import failed when the established command was invoked as `python scripts/ppg_external_catalogue.py --help`.
- **Fix**: Use package-relative import in module mode and the same adjacent helper in direct-script mode. Both paths pass with the actual qualified interpreter. The complete pre-existing untracked caller was not committed wholesale.

### Medium — Python/Node URL parsing must not disagree on normalization

- **Files**: `scripts/ppg_external_source_urls.py`, lines 7–16; `tools/external-catalogue/source-urls.mjs`, lines 2–6.
- **Context**: Host-only admission would retain the earlier Node gaps around nonstandard ports/fragments and could accept space/backslash transformations differently between parsers.
- **Fix**: Bound exact HTTPS hosts and default TLS ports, refuse credentials/fragments/raw controls/spaces/backslashes, and test equivalent safe/unsafe routes in both languages. Commission compatibility tests continue to pass.

### Medium — missing snapshot inputs initially escaped the refresh hold path

- **File**: `scripts/ppg_qh_directive_metadata.py`, lines 120–154.
- **Context**: A missing receipt initially raised an AttributeError before the intended invalid-snapshot result.
- **Fix**: Require bytes and a receipt mapping before parsing; require a complete qualified baseline. The missing/truncated/failure tests now hold the baseline. The real scoped 403 uses this same reconciliation path. Changed bytes/links and apparent removals remain review observations, never accepted status or edition changes.

### Medium — tracked regression tests must not require untracked caller files

- **Files**: `tests/test_external_source_urls.py`, `tests/test_external_source_urls.mjs`; retained private integration tests.
- **Context**: The two existing implementation callers are untracked work. New tracked tests importing them would fail in an isolated checkout even though local integration passes.
- **Fix**: Tracked tests depend only on the new tracked URL helpers. Caller/direct-script/native-writer integration tests are retained and rerun privately against the qualified working implementation. A clean isolated selected-source check passes without those callers. This is not a claim that the pre-existing entire source package is qualified.

### Open evidence gates — metadata observations are not accepted publications or acquisitions

- **Files**: Current T2 delivery report, plan/checklist and metadata `t2_qh_native_metadata`.
- **Context**: The 47 index entries have no selected qualified QH occurrence denominator or accepted publication/representation/rights matrix. The live CLI index refresh returned 403, while ordinary browser verification succeeds.
- **Disposition**: Save source candidates with explicit null identities/editions and unknown rights. Preserve the dated HTTP baseline and current derived browser verification. Keep the full metadata milestone, acquisition and archival open. The exact next inputs are a qualified extracted QH ledger or explicit bounded uninspected reference scope, further publisher identity evidence, then per-item acquisition requirements after Milestone A.

No unresolved demonstrated code defect remains in this slice after the fixes. Complete NSQHS and other QH/Ahpra scope remain commissioned; they were not reduced or silently reclassified. [Delivery, gate matrix and private receipt inventory](../../../docs/external-catalogue-t2-native-metadata-20261028.md).
