# External Research Intelligence Observatory — Conductor programme

**19 November 2026 · source-first implementation; not operational release.**

This is the durable, external-only successor programme. It is independent of the private RIMS publication register and is not scoped to a symposium. Prior tracks 00–19 in PR #319 remain historical and unmodified. Their reusable algorithms and public snapshots are reference material, not automatic dataset authority.

[Design](../../../docs/research-observatory/DESIGN.md) · [Implementation plan](plan.md) · [Ledger](ledger.md) · [Review](review.md)

| Tier | Scope | Source implementation | Operational gate |
|---|---|---|---|
| 1 | [Consolidate external evidence](01_consolidate/index.md) | Implemented, sandbox-tested | Open; not archived |
| 2 | [Enrich scientific indicators](02_enrich/index.md) | Implemented, sandbox-tested | Open; not archived |
| 3 | [Annotated research views](03_visualise/index.md) | Implemented, sandbox-tested | Open; not archived |
| 4 | [Funding, studies and translation](04_expand/index.md) | Implemented, sandbox-tested | Open; not archived |
| 5 | [Population and service need alignment](05_need_alignment/index.md) | Implemented, sandbox-tested | Open; not archived |
| 6 | [Validation, reconciliation and release](06_validate/index.md) | Implemented, sandbox-tested | Open; not archived |

## Contracts and registries
- Normalised observations, cohort decisions, harvest receipts, annotated figures, typed research relationships and aggregate need/research datasets: `portfolio/research-observatory/contracts/`.
- Twenty-nine provider/access entries: `portfolio/research-observatory/config/source-registry.json`.
- Nineteen visualisation specifications: `portfolio/research-observatory/config/visualisation-registry.json`.
- Historical institutional discovery and conservative decision rules: `portfolio/research-observatory/config/cohort-policy.json`.

## Dependencies and workflow
1 → 2 → 3; 1/2 → 4; 2/4 → 5; all → 6. Validation is exercised at each tier, not deferred until the end. Tier progression means reuse of tested interfaces, not pretending unavailable empirical or licensed inputs exist.

The existing pinned Gemini Conductor remains authoritative. Implement/review criteria were applied manually; native host skill invocation was not available. `archive_eligible` is false for this whole programme and its tiers until the evidence gates pass.

## Integration
The delivered installer adds this programme to the existing Conductor index and registry and updates the explicit public-source inventory. Dry-run is default. It refuses dirty worktrees, main/master, changed HEAD, mismatched runtime, differing existing source files or symlink paths. It never commits, pushes or merges.

**19 November continuation:** source implementations expanded for recovery, concordance, alluvial/fan rendering, Dimensions Metrics, ANZCTR and aggregate crosswalks; six tiers remain unarchived pending external acceptance.


## Current source integration, not acceptance

The programme was applied on a new CareOps feature branch and is under **draft [PR #354](https://github.com/edithatogo/careops/pull/354)**. Full exact-runtime CI did not start; the existing source/clinical/security gates remain mandatory. An eight-test PubMed–OpenAlex archived-snapshot concordance auditor and pinned public-only summary are included. All six tiers remain unarchived, with their original acceptance prerequisites retained.
