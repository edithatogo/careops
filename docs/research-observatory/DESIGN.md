# CHHHS external Research Intelligence Observatory

## Decision and scope — 19 November 2026
The six-tier programme runs from the CareOps source tree. It uses public provider records and explicit cohort decisions. The existing RIMS public bibliometrics implementation and its reusable snapshots reached main through PR #350.

## Architecture
Provider responses -> immutable local receipts -> normalised source assertions -> identifier reconciliation / conflict quarantine -> explicitly selected cohort -> provider/vintage-qualified metrics -> annotated interactive views -> evidence-based release gate.

One work is not one source record. Preserve all provider assertions and conflicts. A reference edge is citing -> cited. Unknown/missing is never zero. Public author affiliation is not employment or institutional approval. Current-year, source lag and identifier collision effects remain visible. Full text has separate rights from metadata.

## Chosen approach
Extend CareOps with `portfolio-scripts/research_observatory`, shared contracts under `portfolio/research-observatory`, and a new Conductor programme linked to the earlier work. Do not enlarge the operational RIMS implementation or make restricted providers mandatory. Standard-library runtime avoids new installation/dependency constraints; JSON Schema is published for independent consumers. Numerical and release semantics have additional executable validators.

Alternative rejected: replacing the old 2,280-work candidate set with a new undocumented census. Alternative deferred: a hosted graph database and BI deployment before a repeatable evidence pipeline exists.

## Six tiers, in dependency order
1. Consolidate: external-source assertions, access registry, typed IDs, exact-key reconciliation, receipts and bounded request runner.
2. Enrich: source-specific influence, coverage, temporal cohorts, graph projections, explicit endpoint gaps, held-out forecasting.
3. Visualise: portable annotated HTML/SVG for source coverage, timeseries, impact and citation network. A registry specifies later dynamic maps and multilayer views; unimplemented views are labelled planned.
4. Expand: typed study/grant/output/policy/patent relationships, ClinicalTrials.gov v2 import, reviewed grant imports. Linking is not causal attribution. Licensed sources disabled unless entitlement is supplied.
5. Connect to health need: comparability-checked need/research shares, no fabricated population data or arbitrary aggregate priority score.
6. Validate: reproducible run manifest, schema/test integrity, review and runtime gates. Archive only after declared scope evidence is complete.

## Environment and claims
Use the repository's pinned Python runtime and protected checks for code changes. A public source match describes provider overlap. Scientific or institutional claims require the appropriate cohort, source rights and review.

## Privacy and presentation
Never publish private registry rows, credentials, access tokens, personal affiliation decisions or health records. Do not make individual-clinician rankings. Defaults use annotated figures with clear cohort, source, vintage, denominator, exclusions and missingness. Use a CHHHS-inspired teal/gold palette; no claim of controlled QHEPS brand currency.
