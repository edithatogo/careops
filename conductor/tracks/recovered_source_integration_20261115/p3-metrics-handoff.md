# P3 Metrics: source-only reference validation and owner nomination

**Status: bounded P3 technical candidate, not an admitted module.** The recovery track owns only tests/reference preflight. The sole suite coordinator PR334 must nominate an authoritative Metrics owner and obtain acknowledgement before any change in `modules/careops-metrics` or shared catalogue/CI/activation. Incidents, Decisions, Finance and Workforce are consultations, not automatic owners. Existing service-metrics issue #258 concerns service capacity telemetry and has a distinct write boundary; it does not grant this cross-module dictionary ownership.

## Source reconnaissance, not source admission

P1 packet `P3-METRICS` contains exactly seven recovered v0.7.1 paths: `README.md`; `data/metric-dictionary.v1.json`; `data/consumer-bindings.v1.json`; `flows/metrics-drift-check.v1.json`; `tests/test_drift_flow.py`, `tests/test_metrics.py`; `tools/validate_metrics.py`, all under `modules/careops-metrics/`. The original seven Git blob identities, rights evidence R003/R004/R005 and SHA-256 values remain bound in `p1-reconciliation.json` at the accepted P1 snapshot. All seven imports remain **held** for ownership, source rights, privacy, consumer semantics and independent qualification.

The recovered dictionary describes 35 cross-module metrics and five consumer bindings, including incident reporting rate per 1,000 occupied bed-days, Decisions reporting and Workforce variance. The source labels metric owners unassigned and its bed-day denominator contract unresolved. Neither the historical test count nor a string-match in a consumer JSON body establishes current functional correctness or native authority. Never interpret planned workforce observations as actuals.

## New independently authored executable candidate

`tools/metrics_p3_candidate.py` performs pure offline dictionary/binding preflight, refusing duplicate case-insensitive keys, missing or non-finite/ill-typed structures, invalid or traversal source paths, orphan metrics, unknown consumer links and conflation of substring mentions with explicit consumer `metricKeys`. It reports **owner/source/denominator holds separately** from structural errors. It neither reads tenant data nor copies the unadmitted metric dictionary. A pure Decimal `rate_per_1000` reference refuses mixed site/period scopes, non-observed denominators, negative/nonfinite quantities and fractional incident counts. Missing or zero denominator returns **unknown (`None`)**, never an observed zero.

`tests/test_metrics_p3_candidate.py` uses fictional identities/data and establishes positive and negative outcomes. Local development ran RED before the module existed, then GREEN; **23 focused tests passed, zero skipped** under Python 3.13.5, including malformed nested input refusals. The new functions are an owner-reviewable *candidate*, not the final metric authority, SQL query, live ETL, consumer, source-qualification or operational scorecard. Exact Python 3.15.1 execution, independent semantic review, and full suite/hosted security results remain unexecuted.

## Next receiving-owner tasks

1. Coordinator nominates and records the P3-METRICS authority; owner confirms write scope and source rights. Do not claim current `modules/careops-metrics` exists in maintained main.
2. Approve metric identifiers, units, grain and numerator/denominator definitions with the domain source owners. Explicitly define denominator availability, zero denominator, period boundaries, missingness, whether an observation is planned versus observed, and consumer binding/version rules.
3. Adapt or reject the reference code, not blindly copy archived source. Replace advisory source bindings with exact owner-qualified contracts and synthetic fixtures, plus negative cases for duplicate, unknown, stale and unauthorized observations.
4. Require a separate owner review of the exact source, current Python 3.15.1 focused and full integration checks, rights/privacy approval, inventory/lock registration from accepted source, and PR334 protected integration. No native deployment, worker creation or operational release is implied.

**Downstream P3 holds:** Incidents (5 paths), declarations (4), trainee progression (7), worked hours (3), Decisions reporting (3) all require named receiving authorities and accepted Metrics or separate dependent contracts. The original P1 packet record remains immutable historical evidence; do not alter its acceptance flags or owner heads retroactively.
