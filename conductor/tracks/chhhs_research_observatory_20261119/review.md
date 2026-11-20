# Whole-programme review — 19 November 2026

## Method
Separate author self-review after implementing the six tiers, followed by adverse-input regression tests and a full package test run. No independent reviewer, native Gemini Conductor, CareOps-qualified runtime or hosted CI ran in this session.

## Important findings fixed
1. Unknown selector fields could be recorded in a receipt: enforce a provider-specific key allowlist before creating any run directory; credentials are environment-only.
2. OpenAlex exact-work and institutional query modes could coexist: reject competing modes rather than silently selecting one.
3. Duplicate iCite IDs could produce misleading completeness: reject repeated PMIDs.
4. Malformed PubMed XML escaped the structured failure result: convert parse failures to explicit invalid-source runs.
5. An explicitly empty cohort permission set fell back to the default: reject it.
6. Equivalent timestamps with different timezone representations could hide contradictory source identities: canonicalise the instant for conflict detection.
7. Nested source collections and metric fields were not strict enough: require object lists and exact metric shape.
8. Provisional-year annotation had no type guard: require integer-year arrays.
9. Multiple network figures reused one SVG marker ID: assign per-figure markers.

Every finding has a regression test that failed before the correction. One existing gated-Dimensions test caught a validation error-type regression; the selector allowlist was corrected without granting access or weakening gates.

10. Unassessed missingness was not representable in the figure contract: permit null and display “not assessed”, with a failing regression followed by a fix.

## Unresolved release gates
Python 3.15.1 qualification; upstream integration and PR conflicts; hosted source/privacy/security tests; complete source/API/rights qualification; independent engineering and scientific review; actual cohort adjudication; operational deployment. No automatic archive or merge.

## Deferred capabilities, not hidden failures
Full provider bulk refresh and incremental resume; OpenAIRE/OpenCitations/Dimensions collectors; validated dynamic topic maps and multilayer explorer; institution geocodes; empirical health-need/translation inputs; causal evaluation. Their contracts and tier positions are retained; they are not labelled implemented where only a contract exists.


## GitHub integration gate (19 November 2026)

Source branch and draft PR #354 now exist. All checked hosted jobs on the first source commit returned failure **without executing steps**, so they provide neither a test failure diagnosis nor a passing qualification receipt. Source-only checks passed locally (150 tests; Python 3.13.5), but exact Python 3.15.1 and independently authorised review are outstanding. See the hosted evidence file. **Track remains unarchived.**
