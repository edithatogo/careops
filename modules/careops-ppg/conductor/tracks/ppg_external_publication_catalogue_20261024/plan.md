# External standards and policy catalogue — implementation plan

Execution boundary: [CLI first, internal browser fallback, existing permissions,
standard connectors only; no premium licence or Copilot dependency](../../workflow.md#current-execution-constraints--25-october-2026).

**Current bounded T1 decision:** [N16 reconciliation and scope limits](../../../docs/external-catalogue-n16-reconciliation-20261028.md). A/B/on-demand maintenance pass for the accepted delivery; full NSQHS coverage and wider commissioned families remain open. Dated gate notes below preserve their historical context.

Implementation started 24 October 2026; checkbox state and receipts record actual progress. **NSQHS is the first priority (T1).**
Use the [task inputs, outputs and NSQHS checklist](task-checklist.md) and
[initial native implementation report](implementation.md). Follow [workflow](../../workflow.md) and existing writer
assignments. Use focused checks and direct native evidence; no new phase-approval
ceremony. Apply [tranche and maintenance design](tranches-and-maintenance.md).
Run Phase 1 once, then Phases 2–4 per commissioned tranche. Report metadata,
acquisition and maintenance evidence per tranche; do not wait for all-source
metadata before capturing the first tranche. Top-level tasks remain open until
their commissioned tranche scope is complete.

Current gate interpretation: Milestone A v9 in the retained deployment evidence
corrects earlier failure reasons against the unchanged specification. Unknown
editions, searchable unresolved references and separately reported upstream text
gaps are supported states. Reuse the qualified draft example; full capture
recovery belongs after acquisition. No milestone passes from this correction.

Use the [flow-first delivery slices](../../archive/ppg_standards_flow_sourcing_20261024/delivery-order.md).
EC-01/02 supplies the minimal contract; FS-04 supplies the first verified acquisition.
Reuse FS acquisition/replay/maintenance evidence in EC-06/08/11 instead of building
duplicate adapters; this track still verifies full tranche population and coverage.

**27 October execution:** [Five-criterion v9 assessment and N11 register](../../../docs/external-catalogue-v9-execution-20261027.md): Milestone A passes for bounded T1 metadata; N11 remains partial because the per-item acquisition edition/representation matrix is not established. No acquisition or full capture restore began. Parent tasks retain their wider commissioned scope; prior dated statements below are historical.

## Phase 1 — Reuse and bounded source selection

- [~] Task EC-01: Inspect current native registers, source collections and existing writer ownership.
  - [x] Bind all 248 existing source-register rows to the accepted predecessor and preserve the full source inventory, all decisions and both no-retrieval categories; do not equate 248 rows with 180 frozen entries. [EC-01/07 guard and readiness matrix](../../../docs/external-catalogue-ec01-07-scope-20261028.md).
  - [x] Reconcile existing NSQHS framework/action identities, source-surveillance records and relationship targets from dated readbacks; see [EC-01/02 reconciliation](contract-reconciliation-20261025.md).
  - [x] Inventory available local external-reference occurrences and text-extraction gaps; retain the original citation and location.
  - [ ] Define dated official collection boundaries, inclusion/exclusion rules, denominators and priority rationale for the three initial source families.
  - [ ] Create bounded tranche manifests with priority reasons, exact membership, acquisition targets, dependencies, owner, exclusions and completion state; retain wider discovery backlog separately.
- [x] Task EC-02: Reconcile and settle the smallest compatible contract; no new register or native schema field is required for the identity bridge.
  - [x] Map issuer, publication, edition, representation, occurrence and resolution concepts to existing records; specify only missing fields/entities.
  - [x] Define field provenance, ambiguity, reversible alias resolution, future-effective status, human correction and capture-access handling.
  - [x] Verify representative cases and the interface with the companion relationship track; ensure no circular completion dependency or duplicate NSQHS model. Alias-specific validation/promotion remains a later implementation gate.

## Phase 2 — Collect, reconcile and publish metadata

- [~] Task EC-03: Collect selected official-index metadata in bounded resumable batches.
  - [x] Prepare T2 QH directive-index metadata: all 47 captured rows, 235 field assertions and exact provenance; issuer/editions/dates/clinical applicability remain unassigned. Local preflight only. [Evidence](../../../docs/external-catalogue-ec03-06-qh-preflight-20261028.md).
  - [ ] Verify actual source access and collection completeness/pagination; retain source observations and failures privately.
  - [ ] Normalise metadata without inferring dates, editions, applicability or withdrawal; account for each collection entry.
  - [ ] Qualify duplicate/alias/redirect handling and preserve conflicting field assertions.
  - [x] Add field-provenance observations from the official AS18/01, AS18/02 and AS18/04 publisher pages; keep advisory versions distinct from NSQHS editions and leave exact bindings unassigned. See the three-row supplement in the retained deployment evidence.
- [~] Task EC-04: Resolve local reference occurrences against the external catalogue.
  - [ ] Match verified identifiers and aliases; examine candidate titles/issuers and retain ambiguous/unresolved results.
  - [ ] Distinguish publication-level from exact-edition matches and reference evidence from dependency/applicability decisions.
  - [ ] Reconcile reference denominators, extraction gaps and representative match quality before native population.
  - [x] Harden the proposed-Resolution contract so publication, edition and action target types and endpoint keys must agree in both Python validation and the native payload guard; keep action-register existence and all human decisions separate. Focused review and regression results in the retained deployment evidence.
- [~] Task EC-05: Save native metadata and expose usable web views.
  - [ ] Prepare differences against current state; apply through the assigned writer with conditional updates and complete readback.
  - [ ] Expose search/filtering, unknown values, forward/reverse local PPG links and unresolved-reference views through existing navigation.
  - [ ] Verify every manifest record/link and representative native web cases; preserve existing standards mappings and access scope.
  - [x] Verify one many-referrer browser path: 23 Reference rows across 15 referring PPGs lead to the exact publication-filtered view, and a sampled reverse link opens exactly one PPG Catalogue row. N09 remains partial; see N09 v5 in the retained deployment evidence.
  - [x] Verify one publication-only Reference with no EditionKey and its NSQHS group display; confirm the 2017 historical, 2021 and 2026 draft/development rows remain distinct. N09 v7's native candidate audit finds no multi-publication candidate set and shows a sampled `versionConflict=true` row renders Proposed/Unknown without exposing the conflict. This is a display gap, not a completed ambiguity case; future-effective, shared-Board and unavailable-document cases also remain unverified. See N09 v7 audit in the retained deployment evidence, N09 v6 in the retained deployment evidence and Milestone A v9 in the retained deployment evidence.
- [~] Task EC-06: Qualify metadata maintenance and close Milestone A across commissioned tranches.
  - [x] T1 bounded metadata: all five corrected v9 criteria pass; 852 real rows reconstruct and replay without duplicates, with representative browser links and four separate recovery fixtures. [27 October evidence](../../../docs/external-catalogue-v9-execution-20261027.md).
  - [ ] Demonstrate unchanged replay, changed metadata, new edition, URL move, missing listing, retrieval failure, human-edit conflict and uncertain-write recovery.
  - [ ] Export/download and reconstruct metadata, occurrences and links in an isolated target; reconcile all keys and counts.
  - [ ] Record metadata milestone evidence, source/reference coverage separately, unresolved counts and operator instructions; leave whole-track status in progress.
  - [x] Reassess the five Milestone A criteria against N10 v3 and N09 v6/v7; distinguish exact-key route-data validation from click-through, record the no-edition/draft samples, and document unavailable ambiguous-case candidates plus the conflict display gap. The 27 October refresh adds official resource-hub and third-edition engagement-hub observations; v9 corrects unsupported gate requirements; the observations remain supplemental pending source-row reconciliation. See Milestone A v9 in the retained deployment evidence, Milestone A v7 in the retained deployment evidence, N09 v7 audit in the retained deployment evidence, N09 v6 in the retained deployment evidence, N09 v5 in the retained deployment evidence, and N10 v3 in the retained deployment evidence.

## Phase 3 — Acquire selected original documents

- [~] Task EC-07: Define and qualify the acquisition cohort after metadata delivery.
  - [x] Requalify the unchanged accepted 69 targets through the full frozen-source guard, current native/library metadata reads and reused N12 associations. Reconcile every source row to already-delivered, excluded, protected, unlinked or unpromoted status; zero new eligible targets. [Current readiness evidence](../../../docs/external-catalogue-ec01-07-scope-20261028.md).
  - [x] Prepare the retained-evidence N11 v5 matrix: all 248 source rows, 69 representation proposals, explicit rules/provenance/rights/owner/access expectations, 22 own-version selectors and corrected PDF hash reconciliation. [Evidence](../../../docs/external-catalogue-n11-matrix-20261027.md).
  - [x] T1 N11 accepted under the user-approved explicit-unknown-edition policy: unchanged 69-target cohort, 23 evidenced editions and 46 null/unverified with reason/provenance; publication identity, rights, storage/access and the 81 no-retrieval decisions remain protected. [Acceptance](../../../docs/external-catalogue-unknown-edition-policy-20261028.md).
  - [x] T1: Fix 69 explicit publication/representation targets; record exact editions where evidenced and explicit uncertainty otherwise, without reducing source membership.
  - [x] T1: Record official routes, conditional rights/reuse basis, restrictions and expected metadata; N12 must still hold incompatible rights/access without changing permissions.
  - [x] T1: Verify existing library identity/root, versioning, View/Add permissions, stable native sample bytes and all 65 existing metadata associations; full capture runtime proof remains N12.
- [~] Task EC-08: Acquire, verify and retain selected captures.
  - [x] T1 N12 accepted 69-target CLI cohort: all originals saved/reused and fully read back; four new Captures plus an additive provenance Collection/manifest; 879-row zero-create replay and all 874 preimages preserved. Explicit unknown editions and all 81 no-retrieval decisions retained. N15, selected Milestone B and bounded N16 were subsequently accepted; wider-family delivery remains open. Browser download/preview is not claimed. [Completion and limits](../../../docs/external-catalogue-n12-completion-20261028.md).
  - [ ] For remaining commissioned tranches: Save original files/HTML with final URL, timestamp, type, size and hash; verify identity and reject login/challenge/error representations.
  - [ ] For remaining commissioned tranches: Preserve earlier originals and silent replacements separately; bind editions only when evidence supports the assertion.
  - [ ] For remaining commissioned tranches: Produce traceable derived text where needed, record extraction failures and reconcile newly evidenced metadata without losing earlier observations.
  - [ ] For remaining commissioned tranches: Read back every capture and metadata association; provide working web access and references to the companion relationship work.

## Phase 4 — Maintenance, recovery and tranche closeout

- [x] Task EC-11: Qualify source update channels for the current tranche's on-demand scope. Subscription enrolment, mailbox binding and scheduled polling remain separate, deferred operations and are not prerequisites for this qualification. See the [25 October on-demand update and replay evidence](../../../docs/external-catalogue-ec11-on-demand-20261025.md).
  - [x] Inspect selected official RSS, sitemap, news/archive and index routes; record endpoints, coverage, limits, unavailable/unverified API/export paths and the authoritative-reconciliation fallback.
  - [x] Capture the complete Latest News paginator and reconcile additions/changes as review leads; hold the prior observation baseline and suppress removal classification on incomplete retrieval.
  - [x] Normalize/deduplicate observations and keep catalogue/edition/applicability decisions behind authoritative evidence and human review.
  - [x] Test duplicate/out-of-order signals, truncation, outage, late notice, parser change, unchanged source, same-URL changed bytes and repeat behavior; retain checkpoint and reconciliation receipts.
  - [x] Qualify manual/on-demand reconciliation. No recurring cadence was commissioned or needed for this route.
  - Separate, uncommissioned route: incoming-message provenance applies only if a mailbox route is selected later; subscription and mailbox binding are not prerequisites for EC-11's on-demand scope.


- [~] Task EC-09: Verify acquisition repeat/recovery and close Milestone B.
  - [x] T1 Milestone B: all four selected-cohort criteria pass, including failure/coexistence fixtures, complete native byte/access/replay and isolated recovery. Scope is 69 accepted representations; broader required-source/NSQHS and other-family coverage remain open. [N16 decision](../../../docs/external-catalogue-n16-reconciliation-20261028.md).
  - [x] T1 N15: restore the complete accepted 69-target cohort and retained evidence; 99 eligible files plus two final proof files, 879 business rows, four separate fixtures and one recovery-only control. All 879 source rows/73 source-native files and all 878 prior recovery rows preserved; full replay creates zero. Selected Milestone B and bounded N16 were subsequently accepted; wider scope remains open. [Evidence](../../../docs/external-catalogue-n15-recovery-20261028.md).
  - [ ] For remaining commissioned tranches: Exercise unchanged replay, same-URL changed bytes, historical/current coexistence, access failure and extraction failure with proportionate checks.
  - [ ] For remaining commissioned tranches: Reconstruct downloaded captures, metadata and links in an isolated target; verify byte hashes, keys, counts and access behaviour.
  - [ ] For remaining commissioned tranches: Reconcile the entire selected acquisition cohort; leave failed/unperformed required captures open and escalate only genuine missing input or scope decisions.
- [~] Task EC-10: Reconcile both milestones against the specification and hand over.
  - [x] T1 N16 bounded reconciliation: fresh 879/884-row snapshots, unchanged 174 file pins, all 248 source rows and 611 Reference rows reconciled, dated maintenance and access limits reported, every criterion evidenced and whole-track archival refused. [Review](n16-review-20261028.md).
  - [ ] For remaining commissioned scope: Reconcile source/reference changes since baseline, retained history and companion-track identity links.
  - [ ] For remaining commissioned scope: Verify supported web instructions, on-demand refresh and actual native outputs; run broader integration/release checks only where changes warrant them.
  - [x] Report current whole-track metadata/reference/acquisition/recovery/maintenance coverage and wider gaps separately, with an explicit four-family acceptance matrix and existing owner/input register; clinical applicability stays unassessed. This completes the coverage report, not track closure. [Current EC-10 report](../../../docs/external-catalogue-ec10-track-reconciliation-20261028.md).
  - [ ] For remaining commissioned scope: Close the current tranche only after its metadata, required captures, maintenance and recovery criteria pass; select the next ranked eligible tranche without hiding unresolved gaps.
  - [ ] For remaining commissioned scope: Update plan, metadata, registry and handoff together when every commissioned tranche passes; retain deferred backlog, unresolved wider-corpus items and human decisions accurately.

Implementation sequencing and harness requirements: [24 October readiness review](../../implementation-readiness-20261024.md).

Continuation evidence: [fresh population/occurrence audit and bounded native-producer consumption](../../../docs/external-catalogue-resume-20261024.md).
134 native rows reconcile; 180 occurrence dispositions reconcile independently.
Required identity association (44/44) remains distinct from 43 unverified edition
bindings and an undeclared representation denominator. No parent checkbox closes.

The dated installation record and exact selected-row receipts are retained with the deployment evidence. Follow this plan for the reusable contract and task sequence.
