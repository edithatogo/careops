# Execution plan

**Planning prepared; implementation pending.** Checkboxes record this recovery
programme only. Existing suite and module plans retain their own completion
criteria and owners. The work follows [the suite delivery queue](../../suite-delivery.md)
and [portfolio workflow](../../workflow.md).

## P0 — register the plan and evidence

- [x] **REC-001 — establish the public baseline.** Pin main commit/tree and inspect
  the public ancestry, current instructions, module topology and owner PRs.
  Output: [evidence](evidence.md) and [metadata](metadata.json).
- [x] **REC-002 — reconcile recovered input identities.** Retain duplicate
  identities, source/tag distinctions and fresh-versus-prior audit attribution.
  Output: [source manifest](source-manifest.json).
- [x] **REC-003 — compare the currently available source snapshots.** Compare all
  regular files in v0.5 and both updated ZIP variants with the pinned main tree;
  enumerate exceptions and proposed routing. Output: [disposition ledger](source-dispositions.json).
- [x] **REC-004 — prepare this owner-preserving implementation plan.** Add only
  this supporting track, root navigation and exact publication admissions.
- [ ] **REC-005 — publish and accept P0.** Review the changed files, run local
  publication checks, publish a bounded PR and inspect its exact-head required
  checks. Record actual publication/review outcomes; do not mark source imports
  or other owners' PRs complete. Protected merge requires the applicable checks
  and repository review rules.

**P0 acceptance:** the plan and evidence are reviewable from normal Conductor
navigation, new paths exactly match the inventory, and no runtime, native,
security-policy or existing owner status changes are included.

## P1 — complete latest-source reconstruction and admission decisions

Dependency: P0 evidence is available. Work may progress by independent module
slice once that slice has a complete identity and comparison.

- [ ] **REC-010 — rehydrate the retained later inputs.** Retrieve the previously
  audited v0.6/v0.7/v0.7.1 bundles and ZIPs from retained artifacts. Verify known
  hashes; record the three ZIP SHA-256 values not preserved in this manifest.
  If an input cannot be recovered, mark only its dependent slice unresolved and
  continue independent work. Do not convert an old receipt into a fresh result.
- [ ] **REC-011 — reconstruct privately and verify connectivity.** Verify bundle
  prerequisites and annotated tag peeling; reconstruct the complete chain,
  run strict object/connectivity checks and select v0.7.1 explicitly rather than
  the stale `master` tip. Compare ZIPs with release trees, recording known CRLF
  normalization separately from content changes. Do not publish archive refs.
- [ ] **REC-012 — classify the latest delta.** Recompare against the then-current
  main and relevant owner PR heads. The retained audit reported 24 commits after
  the snapshot root and 73 changed paths; verify those totals and assign every
  path a destination, duplicate/no-op, superseded, rejected or deferred outcome.
  Preserve commit-to-capability provenance without manufacturing ancestry.
- [ ] **REC-013 — resolve source admission.** For each proposed import, record
  rights/notice review, public-content review, semantic conflicts, current owner,
  exact source identity, intended destination and required tests. Review
  third-party developer skills separately. Keep rejected/private material out
  of the public source inventory.
- [ ] **REC-014 — preserve working source and modes.** Keep all 373 already
  matching updated-only files. Reconcile the differing N09 plan with its owner.
  Compare Git modes for intended executable source individually; do not copy ZIP
  mode defaults. Review the 20 absent tooling paths on their own merits.

**P1 acceptance:** the latest relevant source is reproducible and each candidate
has an actionable disposition. Intake completeness is not equated with complete
original history, behavioural equivalence or approval to import.

## P2 — standard core and catalogue

Owners: existing [#304](https://github.com/edithatogo/careops/pull/304) and
[#305](https://github.com/edithatogo/careops/pull/305), supported by the
[Catalogue track](../ckan_catalogue_20261106/index.md). Do not create competing
core/catalogue PRs while those owners are resolving the same files.

- [ ] **REC-020 — reconcile the seven catalogue candidate files.** Compare the
  schema, seed register, maintenance contract, generator, validator, tests and
  README with the existing design and current source migration plan.
- [ ] **REC-021 — qualify the core contract.** Validate schema and stable record
  identities; reject duplicate or dangling references and stale/generated
  source. Test import/update repeatability and missing optional-provider
  behaviour. Verify the 32-entry historical seed count from actual candidate
  bytes; do not treat its presence as native catalogue delivery.
- [ ] **REC-022 — align publication and status.** Integrate accepted catalogue
  source through the existing owner's change. Preserve the two-Lists/one-Library
  SharePoint baseline, native forms/views and standard connector core. Retain
  CKAN's conceptual design attribution without introducing a CKAN runtime.
  Update source status and generated records atomically; native M0–M4 remain
  governed by the existing track.

**P2 acceptance:** the owner accepts a coherent source slice, source checks pass,
and docs agree on what exists. Premium/Copilot and sibling adapters remain
optional; source validation does not close SharePoint deployment gates.

## P3 — independent module source changes

Each row is a separate intended PR or an addition to the existing owner's PR.
The owner selects sequencing under the suite queue. Do not couple all rows into
one mandatory release or block an independent module on another optional slice.

| Task | Candidate and destination | Qualification and exit evidence |
| --- | --- | --- |
| REC-030 | Five Metrics files; proposed metric dictionary/consumer contract | Resolve authoritative metric ownership, stable identifiers, units, denominator/time-window rules, invalid/missing bindings and schema versioning. Derive counts from candidate bytes and fresh tests. |
| REC-031 | Five Incidents safety/scorecard/committee-pack files | Reconcile the current Incidents contract and accepted metric identities; test valid and invalid safety inputs, missing metrics, time windows and deterministic generation. Report source-manifest scope separately from native Power BI acceptance. |
| REC-032 | Four practitioner-register source files | Compare lifecycle and authority semantics with Registration assurance and Decisions before selecting a path. Qualify stale/missing evidence, versioning, unauthorized transition refusal and optional-provider absence. Reuse existing #326/#330 ownership. |
| REC-033 | Trainee progression source from the latest reconstructed bundle | Confirm source identity and scope first; reconcile competency/progression authority and existing training/credentialing contracts. Test invalid progression, missing evidence and review requirements. Historical receipt totals are not acceptance. |
| REC-034 | Three Workforce worked-hours interface/policy/test files | Preserve existing Workforce feed/model authority. Qualify units, timezone/period boundaries, missing or invalid data and optional consumer compatibility. Keep data-owner approval distinct from the generic policy template. |
| REC-035 | Three Decisions semantic-model generator/output/test files | Reconcile the existing Decisions × Clinical Hub reporting plan and #332/#333 boundaries; verify deterministic generation, measure/source identity and missing-provider behaviour. JSON source is not a deployed semantic model or report. |

- [ ] REC-030 — Metrics owner accepts the bounded source slice.
- [ ] REC-031 — Incidents owner accepts safety/scorecard source.
- [ ] REC-032 — Registration/Decisions owners resolve overlap and accept source.
- [ ] REC-033 — Trainee owner accepts the reconstructed source contract.
- [ ] REC-034 — Workforce owner accepts the worked-hours interface.
- [ ] REC-035 — Decisions reporting owner accepts the source generator contract.

**Per-row acceptance:** exact provenance, rights/public admission, meaningful
positive and negative tests under the current runtime, coordinated registry/lock
updates, current-head checks and owner review. Maintain independently usable
modules and explicit native qualification gaps.

## P4 — Medical Job Planning and fatigue

Owners: [Medical Job Planning](../medical_job_planning_20261113/index.md), existing
Workforce/data owners and [#314](https://github.com/edithatogo/careops/pull/314) /
[#330](https://github.com/edithatogo/careops/pull/330) where their scopes apply.

- [ ] **REC-040 — reconcile capabilities, rights and current source.** Use the
  recovered v0.4.1–v0.4.3 progression and later archive changes to identify useful
  capabilities. Preserve current clean-room source, negotiation/version/CAS
  work and independent tests. Resolve MJP-005 original-source rights before
  carrying over legacy implementation. Do not introduce a parallel maintained
  `careops-workforce-app` or equate filename correspondence with a rename.
- [ ] **REC-041 — qualify source independently of native scaffolds.** Rerun the
  accepted source tests on the exact current Python runtime. Treat illustrative
  Canvas YAML, inert flow definitions and historical 89/131/155 test receipts
  according to their actual scope; native Power Platform import/render/runtime
  remains with the existing track.
- [ ] **REC-042 — recheck and repair fatigue activation.** The prior audit found
  missing/empty activation status could satisfy `_activation_met`. Confirm the
  defect in reconstructed source and add negative cases for missing, empty,
  whitespace, unassigned, unknown and unauthorized status. Define the accepted
  activation states explicitly with the existing owner before admission.
- [ ] **REC-043 — prove provenance refusal.** A string labelled synthetic is not
  provenance. Define and validate the evidence binding, identity/version and
  permitted use; test mismatched, absent and forged labels/receipts. Preserve
  fail-closed behaviour where qualification is absent. Keep industrial rules
  and authority decisions separate from technical checks.

**P4 acceptance:** source rights and semantic mapping are resolved for each
accepted capability, current negative tests demonstrate refusal and useful
positive behaviour, and no unsupported fatigue/industrial/native readiness
claim is introduced. Unresolved capabilities remain explicitly deferred.

## P5 — optional adapters, verticals and development tooling

- [ ] **REC-050 — reconcile vertical contracts.** Route the seven operational
  medallion files and supporting expansion/admission records to existing RIMS
  and portfolio owners. Review equipment/assets and consumer-engagement source
  products, quality/schema versions, incomplete-data handling and source rights.
  Do not create a second competing portfolio completion ledger.
- [ ] **REC-051 — retain deferred acquisition explicitly.** Trove/Graph and new
  operational acquisition are not delivered by contract files. Reuse existing
  RIMS/N09 plans, quantify a concrete source gap and qualify an adapter only
  when its own owner selects it. Test independent core behaviour without it.
- [ ] **REC-052 — reconcile gate reporting with engineering work.** Compare any
  recovered `gate.py` / gate-status reporting with #313. Keep reported status
  separate from native enforcement and source execution evidence. Do not add
  an alternate control that bypasses required checks.
- [ ] **REC-053 — review optional developer tools.** Check rights, supported tool
  versions, instructions and bootstrap side effects for the 20 absent tooling
  files. Adopt only useful reviewed source in a separate tooling change; their
  absence does not establish a runtime product gap.

**P5 acceptance:** useful contracts are admitted with their actual source scope,
or an explicit owned deferral is recorded. Optional work does not become a new
MVP closeout gate for the standard core or an already usable module.

## P6 — shared records, qualification and closeout

This phase is applied to **each accepted slice**, then checked once across the
coherent integrated source tree. Existing #334/#313 owners retain shared repair
work; this recovery plan supplies exact additions and conflict information.

- [ ] **REC-060 — reconcile shared records from accepted source.** Update
  `PUBLIC_SOURCE_FILES.json` exactly. Where a slice activates a new source
  component, align `portfolio/repos.json`, `portfolio/delivery-catalog.json`,
  `portfolio/module-catalog.md` and the applicable source provenance/lock in that
  same change. Source and native status must agree. The recovered lock patch is
  historical evidence; regenerate and inspect actual current hashes instead.
- [ ] **REC-061 — validate locally.** Use the exact repository-local Python pin
  and the affected selectors in `portfolio-scripts/run_tests.py`. Validate the
  public source inventory, changed-content privacy and the fail-closed harness.
  Run applicable full integration/release qualification at its actual milestone.
  Record commands, version, candidate identity, result and limitations privately;
  publish only sanitized source summaries.
- [ ] **REC-062 — verify hosted gates at the exact candidate.** Require all
  current protected-branch contexts: `Security gate`, `Public source boundary`,
  `security / Shared source security`, `Privacy and secrets`,
  `Dependency vulnerability review (OSV)` and
  `Source security (Python 3.15 and OpenGrep)`. Re-read branch rules when applying
  this task. Queued, skipped, billing-refused or stale-head results do not prove
  execution. Resolve findings through their owners without weakening sensors.
- [ ] **REC-063 — publish and read back.** Review the exact diff and accepted
  provenance, merge through the protected workflow when authorized and eligible,
  then read back the resulting tree, inventory, locks and source pointers. Keep
  current native configuration and operational acceptance separately recorded.
- [ ] **REC-064 — complete the recovery ledger.** Link accepted commits and
  dispositions; reconcile all declared test/metric counts with fresh evidence.
  Close this supporting track only when every relevant source item is accepted
  or explicitly deferred and the suite coordinator has the handoff.

## Change and rollback rules

For each source slice, branch from an inspected public main/owner head and retain
the preimage. Integrate source, generated records and provenance together. If the
candidate cannot satisfy admission or qualification, keep its current working
counterpart and record the precise unresolved item. If a merged slice must be
withdrawn, use a reviewed revert of that slice and its generated records; verify
the restored source and required checks. Never rewrite public ancestry or roll
back native operational records as a side effect of source recovery.

## Review checkpoints

1. **Before import:** source identities, semantic overlap, rights and ownership.
2. **Before source acceptance:** focused behaviour, inventory/locks, current
   required checks and truthful maturity documentation.
3. **Before native qualification:** the existing module track's own package,
   permission, rendering, replay/recovery and authority criteria.
4. **Before programme closeout:** complete dispositions and merged-source
   readback, with optional deferrals and historical gaps retained.
