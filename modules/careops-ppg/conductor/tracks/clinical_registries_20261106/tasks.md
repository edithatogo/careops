# Clinical registries — independently executable task cards

Use these cards inside the existing track. “Independent” means each task has a bounded input, output, owner and completion check; actual dependencies remain explicit. No new tracks/chats/agents, automatic native execution or ownership transfer is commissioned. Completed tasks reuse unchanged receipts and are not a request to repeat the work.

## Current task summary

| ID | Task | Status | Dependencies |
| --- | --- | --- | --- |
| [L01](#l01) | Map framework and Attachments 1/2 | complete | None; bounded independent scope |
| [L02](#l02) | Define expected evidence and custody | complete | L01 |
| [L03](#l03) | Finish registry and participation design | complete | L01, L02 |
| [L04](#l04) | Reconcile CareOps, PPG, RIMS and Clinical Hub contracts | complete | L03 |
| [L05](#l05) | Prepare implementation and staging assets | complete | L02, L03, L04 |
| [L06](#l06) | Review and reconcile track execution tasks | complete | L01, L02, L03, L04, L05 |
| [S01](#s01) | Resolve source-faithful B36 import compatibility | complete | L01, L04, L05 |
| [S02](#s02) | Clarify portable versus private native-contract references | optional | L04 |
| [N01](#n01) | Qualify bounded CQR catalogue create operation | complete | None; bounded independent scope |
| [N02](#n02) | Register selected originals and resolve actual source join | complete | N01 |
| [N03](#n03) | Bind the registry domain to exact existing native targets | complete | None; bounded independent scope |
| [N04](#n04) | Persist source-bound requirements and scoped evidence expectations | complete | N02, N03, S01 |
| [N05](#n05) | Implement minimal registry and participation records | complete | N03 |
| [N06](#n06) | Prove scoped navigation, preservation and bounded recovery | complete (fictional, owner-only scope) | N04, N05 |
| [N07](#n07) | Close technical handoff with operational limits explicit | complete (owner-only scope) | Selected N06 evidence |

<a id="l01"></a>

## L01 — Map framework and Attachments 1/2

Status: **complete**. Work type: Local analysis. Dependencies: none. Owner: This isolated clinical-registry planning lane; no native/cache/journal scope.

Inputs: [phase0-results.md](phase0-results.md); [phase2-registration.md](phase2-registration.md).

Concrete deliverables:
- [phase3-attachment-mapping.md](phase3-attachment-mapping.md).
- [attachment-mapping/manifest.json](../../../.local/clinical-registries-20261106/attachment-mapping/manifest.json).

Completion checks:
- 531 typed mapped nodes, including 218 coded rows and 68 workbook practice cells; source hashes/exact locators and coverage dispositions retained.
- Recorded verification and unchanged manifest; commit 7b9fca7b.

Execution/resume prompt:

> For L01 only, consume the retained exact-hash originals and existing source mapping. If no source input changed, reuse the completed pack. If a new edition is explicitly selected, extend its mapping with exact PDF/printed-page or worksheet/cell locators, source conditions and separate local keys; review/fix and update only this task evidence. Do not wait for native registration.

Limits: No atomic legal completeness, applicability, sufficiency or native requirement admission claim.

<a id="l02"></a>

## L02 — Define expected evidence and custody

Status: **complete**. Work type: Local design. Dependencies: L01. Owner: This isolated clinical-registry planning lane; no native/cache/journal scope.

Inputs: [phase3-attachment-mapping.md](phase3-attachment-mapping.md).

Concrete deliverables:
- [phase3-expected-evidence.md](phase3-expected-evidence.md).
- [expected-evidence/manifest.json](../../../.local/clinical-registries-20261106/expected-evidence/manifest.json).

Completion checks:
- Every retained node has operator/participation demonstrations, authoritative home, proposed accountable/custodian functions and unresolved questions.
- 1,062 scoped rows; identities/assignments Unknown; verification retained; commit 4c8afa22.

Execution/resume prompt:

> For L02 only, use the frozen mapping and expected-evidence pack. Reuse unchanged results; update only changed expectations if new input is supplied. Specify demonstration, record home, maintaining/accountable function, review trigger and unverified facts per scope. Do not assign people or request documents.

Limits: Not an operational evidence inventory, actual appointment or sufficiency decision.

<a id="l03"></a>

## L03 — Finish registry and participation design

Status: **complete**. Work type: Local design. Dependencies: L01, L02. Owner: This isolated clinical-registry planning lane; no native/cache/journal scope.

Inputs: [spec.md](spec.md); [phase3-expected-evidence.md](phase3-expected-evidence.md).

Concrete deliverables:
- [register-design.md](register-design.md).
- [register-design/manifest.json](../../../.local/clinical-registries-20261106/register-design/manifest.json).

Completion checks:
- Local/external/shared/unknown operation, independent episodes, ownership/purpose, authority, dataset versions, reporting and review-date rules covered.
- Baseline field dispositions, fictional cases and 25 unexecuted native scenarios checked; commit 790e8fef.

Execution/resume prompt:

> For L03 only, consume the approved specification and completed design. Reuse it unchanged unless a concrete design input changes. Resolve that change across registry/participation scope, authority/dataset/report/review history and readable forms/views; preserve unknowns and exact source evidence.

Limits: No actual operating inventory, legal/ethics decision, role acceptance or installation.

<a id="l04"></a>

## L04 — Reconcile CareOps, PPG, RIMS and Clinical Hub contracts

Status: **complete**. Work type: Source/design reconciliation. Dependencies: L03. Owner: This isolated clinical-registry planning lane; no native/cache/journal scope.

Inputs: [register-design.md](register-design.md); [integration-map.md](integration-map.md).

Concrete deliverables:
- [repository-reconciliation.md](repository-reconciliation.md).
- [repo-reconciliation/manifest.json](../../../.local/clinical-registries-20261106/repo-reconciliation/manifest.json).

Completion checks:
- Pinned hosted and selected local source contracts, source versus native states, namespace/version/scope/ownership differences documented.
- 186 field dispositions and 18 interface pointers checked; no other checkout changed; commit 2be2858a.

Execution/resume prompt:

> For L04 only, use the retained pinned contract snapshots and crosswalk. Reuse unchanged receipts. For an explicitly selected changed contract, inspect the exact affected hosted/local version read-only and update its field/identity/compatibility disposition. Preserve other writers and do not repeat broad orientation or native reads.

Limits: Bounded source comparison, not current deployed parity, producer promotion or runtime acceptance.

<a id="l05"></a>

## L05 — Prepare implementation and staging assets

Status: **complete**. Work type: Offline assets. Dependencies: L02, L03, L04. Owner: This isolated clinical-registry planning lane; no native/cache/journal scope.

Inputs: [register-design.md](register-design.md); [repository-reconciliation.md](repository-reconciliation.md); [phase3-expected-evidence.md](phase3-expected-evidence.md).

Concrete deliverables:
- [implementation-assets.md](implementation-assets.md).
- [implementation-assets/manifest.json](../../../.local/clinical-registries-20261106/implementation-assets/manifest.json).

Completion checks:
- 186 definitions, 19 exact-header templates, 29-record fixture, rules/checker/composer and 14-step native checklist available.
- CSV/JSON round trip and targeted corruption/preservation checks passed; native readiness false; commit 551fc8bb.

Execution/resume prompt:

> For L05 only, use the existing implementation asset pack. Reuse its verification for unchanged files. If a concrete field/contract change is supplied, update affected definitions/templates/examples/rules and verify their exact round trip and preservation cases with the explicit repo-local Python 3.15.1 profile. Do not import natively.

Limits: Staging format only; no actual native payload, qualified field/permission, source registration or deployment.

<a id="l06"></a>

## L06 — Review and reconcile track execution tasks

Status: **complete**. Work type: Track documentation. Dependencies: L01, L02, L03, L04, L05. Owner: This isolated clinical-registry planning lane; no native/cache/journal scope.

Inputs: [plan.md](plan.md); [metadata.json](metadata.json); [index.md](index.md).

Concrete deliverables:
- [tasks.json](tasks.json).
- [tasks.md](tasks.md).
- [task-review.md](task-review.md).
- [plan.md](plan.md).

Completion checks:
- Each selected workstream has a stable task ID, input/dependency, concrete deliverable, proof, owner boundary and self-contained execution prompt.
- Current plan/index/metadata and historical snapshot reconcile without claiming native completion.

Execution/resume prompt:

> For L06 only, reconcile current task status against exact owned deliverables/receipts. Reuse unchanged checks, preserve historical source/native facts, correct stale active summaries, and update this existing track and its owned index entry. Do not create new chats/tracks or commission native work.

Limits: Overall track remains in progress; archived lanes and shared/canonical indices are not reopened.

<a id="s01"></a>

## S01 — Resolve source-faithful B36 import compatibility

Status: **complete**. Work type: Bounded canonical source task. Dependencies: L01, L04, L05. Owner: Current CareOps/PPG source integrator and selected isolated source lane; no native scope.

Inputs: [repository-reconciliation.md](repository-reconciliation.md); [implementation-assets.md](implementation-assets.md).

Concrete deliverables:
- Future source-faithful conversion decision/adapter and affected checks.
- Scoped source commit/handoff plus exact source integration receipt if code changes.

Completion checks:
- Actual duplicate-code source occurrences remain distinct without silent renumbering, code omission, kind relabelling to evade checks or weakened uniqueness.
- Affected checks and ordinary hooks pass; graph/native admission not inferred.

Execution/resume prompt:

> When S01 is selected, verify the current source integrator/worktree, inspect the exact requirement conversion/uniqueness contract and the two retained B36 source occurrences. Implement the smallest source-faithful compatible representation, add only affected preservation/collision checks, run normal hooks and give one scoped source handoff. No native write.

Completion: PR302 merged as 7f7ffa31 under the user-authorised PR-only exception on 8 November. Full protection restored exactly. Hosted required checks UNPERFORMED due billing refusal. See the current S01 admission entry in plan.md. Native execution follows N04.

<a id="s02"></a>

## S02 — Clarify portable versus private native-contract references

Status: **complete for local reference clarification**. The two files missing at the historical source revision and the referenced schema v4 are tracked in the current local CareOps checkout. Current hosted publication and deployed-field parity remain unverified. See [local disposition](repository-reconciliation.md#15-november--local-portable-reference-disposition). Work type: Source portability/documentation. Dependencies: L04. Owner: This chat for the selected local track disposition; retained native owners keep private bindings.

Inputs: [repository-reconciliation.md](repository-reconciliation.md).

Concrete deliverables:
- Local portable-reference disposition, with historical and current-local source states distinguished.
- Private audit of exact local source blobs and the historical revision.

Completion checks:
- Historical missing paths and their current local source references are accurately labelled; current hosted publication remains unverified.
- No private bindings/journals copied; no native field acceptance inferred.

Execution/resume prompt:

> The local reference clarification is complete. Reopen only for a selected hosted-packaging or deployed-parity question; preserve private bindings and avoid inferring native acceptance.

Limits: Optional packaging work; not a prerequisite for bounded native schema inspection or core register reads.

<a id="n01"></a>

## N01 — Qualify bounded CQR catalogue create operation

Status: **complete** for user-reassigned bounded CQR create-only operation; [receipt](native-requirements.md). Work type: Native qualification. Dependencies: none. Owner: This chat for the user-reassigned bounded CQR catalogue operation; shared authentication renewal and unrelated journals unchanged.

Inputs: [phase1-write-qualification-design.md](phase1-write-qualification-design.md); [phase1-qualification.md](phase1-qualification.md).

Concrete deliverables:
- Current selected-owner permission/effects/capability/one-send intent/readback/replay receipt, linked to the original qualification design.

Completion checks:
- Consume exact actual-operation evidence; source hold is not removed by login, source guard changes or local tests.
- Uncertain outcomes reconciled read-only under their exact existing operation journal.

Execution/resume prompt:

> N01 is complete only for the recorded exact create-only CQR operation. Reuse the terminal receipt and do not redispatch its journaled creation. Other operations, capture uploads or changed effects require their own qualification. Preserve client/account/tenant/resource and original journals; no authentication restart.

Limits: The user reassigned bounded CQR scope after the original owner archived. This does not transfer shared authentication renewal, unrelated PPG records, generic formatter/update/delete operations or old journals.

<a id="n02"></a>

## N02 — Register selected originals and resolve actual source join

Status: **complete**. Work type: Native source registration. Dependencies: N01. Owner: This chat for user-reassigned selected CQR source registration; shared authentication/unrelated source scope unchanged.

Inputs: [phase2-registration.md](phase2-registration.md); [implementation-assets.md](implementation-assets.md).

Concrete deliverables:
- Actual Publication/Edition/Capture/Framework identities, retained originals and metadata/version/hash readback.
- Missing-only replay and initiative acquisition evidence receipt.

Completion checks:
- Fresh owner prewrite identity/conflict check, qualified capture-library operation, actual FrameworkKey membership and source rights preserved.
- Exact native rows/original downloads/hash/version and zero-duplicate replay proved.

Execution/resume prompt:

> After N01 and the required library operation are actually qualified, register only missing selected originals/rows from the frozen source packet. Recheck current selected matches, resolve the real framework anchor, preserve conflicts/history and supply exact saved row/file/version/hash/replay receipts. Do not use proposed aliases as admitted native keys.

Limits: Historical 3,278-row UI matching is reusable discovery evidence, not a current prewrite absence or persistence proof.

Completion evidence: [source-registration result](native-requirements.md); private `native-requirements/source-admission-verification.json` and exact original/catalogue/framework/evidence/context receipts. Four source components, 12 source records, four exact originals and four acquisition-evidence versions are linked in the draft delivery context; replay created no duplicates. Publisher workbook edition/date and clinical acceptance remain unverified.

<a id="n03"></a>

## N03 — Bind the registry domain to exact existing native targets

Status: **complete** (read-only missing-layout alternative; see [receipt](native-domain-binding.md)). Work type: Bounded read/binding. Dependencies: none. Owner: Selected domain/native writer must be recorded before any change; original PPG auth/object assignments retained.

Inputs: [register-design.md](register-design.md); [implementation-assets.md](implementation-assets.md); [phase1-bindings.md](phase1-bindings.md).

Concrete deliverables:
- Completed selected native binding worksheet and target-fit decision.
- Exact current schema/access/operation-effect qualification receipts for selected domain writes.

Completion checks:
- Inspect only relevant existing inventory/candidate targets; reuse compatible records or define minimal missing Registry/Participation layout.
- Actual object IDs/field names/types/choices/keys/history/access/effects pinned; no fabricated binding.

Execution/resume prompt:

> For N03 only, coordinate the exact object scope and perform bounded read-only target/schema/effect inspection using the existing qualified route. Fill the selected binding worksheet and propose only missing compatible domain fields/layout. Qualify any intended write separately; do not mutate during discovery or require completed source registration for independent core-domain binding.

Limits: Can be selected independently of N01/N02; this review does not select a writer or authorise a native operation.

<a id="n04"></a>

## N04 — Persist source-bound requirements and scoped evidence expectations

Status: **complete** for the selected assurance packet and delivery evidence. Work type: Native requirements/evidence. Dependencies: N02, N03, S01. Owner: This chat for user-reassigned exact CQR requirement/evidence fields only, with source-integrator receipts consumed.

Inputs: [phase3-attachment-mapping.md](phase3-attachment-mapping.md); [phase3-expected-evidence.md](phase3-expected-evidence.md); [implementation-assets.md](implementation-assets.md).

Concrete deliverables:
- Actual selected requirement/expectation/responsibility/context identities and exact saved source/locator/hierarchy readback.
- Project-delivery evidence-context linkage receipt.

Completion checks:
- Actual source keys, compatible B36 representation, current native shape and exact permitted operation exist.
- Preserve prior records, unknown assignments, source versus local provenance and source-valid scheme; no clinical finding inferred.

Execution/resume prompt:

> After actual source admission, compatible conversion and native-operation binding, persist only the selected source-qualified requirement/expectation/context set. Read back identities/hierarchy/locators/version/scope and explicit Unknown/Not-assessed states. Link project delivery evidence separately; do not clone operational evidence or invent an appointment.

Limits: Does not approve an operational registry or promote a generic/NSQHS outcome vocabulary.

<a id="n05"></a>

## N05 — Implement minimal registry and participation records

Status: **complete** for selected fictional cohort; [receipts](native-domain-implementation.md). Work type: Native domain implementation. Dependencies: N03. Owner: Recorded selected Registry/Participation native-object writer; source/cache/journals remain with existing owners.

Inputs: [register-design.md](register-design.md); [implementation-assets.md](implementation-assets.md).

Concrete deliverables:
- Saved minimal Registry/Participation capability and finite fictional cohort with views.
- Exact owner-access/key/field/history/domain-readback receipt.

Completion checks:
- Two fictional registries/three initial episodes with independent scope; a rejoin episode only within the selected finite plan.
- Preserve pre-existing rows/human fields; qualified conditional writes and actual readback required.

Execution/resume prompt:

> When N05 is selected and exact operations are qualified, implement only missing compatible domain records/forms/views from the design and finite write plan. Save/read back the labelled fictional local/external cohort, separate authority/data/report/review metadata and selected-owner access. Do not wait for optional RIMS/Hub/Catalogue adapters or turn every logical group into a list.

Limits: Core domain work need not wait for source catalogue writes; source-bound assurance/navigation remains incomplete until N04.

<a id="n06"></a>

## N06 — Prove scoped navigation, preservation and bounded recovery

Status: **complete for the selected fictional, owner-only technical scope**. Fictional navigation, shared-evidence version handling, frozen history and isolated recovery were verified and the result catalogued. Two independent proposed mappings have distinct rationales; a later fictional capture has two Received review leads, and both earlier assessments remain unchanged. The user-selected account is a site administrator. The CLI retrieved the exact file by path and through an authenticated file-ID content URL; an earlier request to the ordinary URL returned HTTP 401. An Option-click in the signed-in owner session downloaded the original URL directly, matching the retained bytes. A later personal view verifies an ordinary click directly on the unchanged original URL; the earlier view and its previously recorded behaviour remain unchanged. Restricted-user denial testing is deferred to the [roadmap](roadmap/restricted-user-access.md). [Current evidence](native-delivery-handoff.md). Work type: Native acceptance. Dependencies: N04, N05. Owner: This chat for the selected CQR evidence and assessment scope; shared authentication and unrelated objects remain with their existing owners.

The subsequent [shared navigation follow-up](plan.md#shared-ppg-navigation-follow-up--15-november) added and owner-verified one fictional-pilot link without changing permissions.

Inputs: [implementation-assets.md](implementation-assets.md); [register-design.md](register-design.md).

Concrete deliverables:
- Completed selected 14-step native acceptance receipts and open-step dispositions.
- Frozen evidence/version and duplicate/conflict/isolated recovery proof.

Completion checks:
- Actual forward/reverse source/evidence/context links, per-scope rationale, history/date cues and correct denominators.
- Unchanged replay creates no duplicates; changed/uncertain writes stop; isolated recovery preserves originals.

Execution/resume prompt:

> The selected owner-only fictional acceptance is complete. Reuse its retained native receipts; reopen only for a selected change. Restricted-user testing and real registry population remain deferred.

Limits: The site navigation link is shared with the existing site audience, but no permission was changed and other-user access was not tested. No send/activation, inferred clinical assurance or fabricated native recovery.

<a id="n07"></a>

## N07 — Close technical handoff with operational limits explicit

Status: **complete for owner-only technical use** by the user's 15 November decision. The private operator guide and evidence index are verified. N04 delivery evidence, the interim selected-account observation, the final owner-only N07 handoff, the N06 shared-evidence result, the authenticated CLI direct-file route and the owner original-URL verification and normal-click correction are catalogued and linked in the draft initiative context. The user accepted usability for the fictional workflow and deferred restricted-user testing. Work type: Delivery handoff. Dependency: selected N06 owner-only evidence. Owner: Current source integrator owns canonical/shared promotion; original native owners retain objects.

Inputs: [implementation-assets.md](implementation-assets.md); [spec.md](spec.md).

Concrete deliverables:
- Actual initiative delivery-evidence catalogue and final usable-register guide.
- Scoped source-integrator terminal handoff, user feedback and open operational decisions recorded separately.

Completion checks:
- Owner-only technical receipts and the remaining AC1–AC8 dispositions are catalogued; real-registry census/owner/applicability/clinical approval remain separate.
- Preserve source licensing/history, private captures/bindings/journals and existing shared-index writer.

Execution/resume prompt:

> Owner-only technical handoff completed by user direction. Reopen only for a selected change; preserve the documented N06 and restricted-access limitations and do not claim production or clinical approval.

Limits: No whole-track completion from local assets; no unrequested production adoption, real registry census or new governance panel.

## Named artifact paths for remaining work

These are planned outputs/reference locations, not created files or a claim of native execution. An owner receipt reference points to the original retained receipt; it does not transfer its journal/cache. Track-local relative paths are under this track; `.local/` paths are repository-root private evidence.

| Task | Expected artifact paths |
| --- | --- |
| S01 | `source-conversion-handoff.md` |
| S02 | `portable-contract-reference-handoff.md` |
| N01 | `.local/clinical-registries-20261106/bindings/owner-catalogue-qualification-receipt-reference.json` |
| N02 | `.local/clinical-registries-20261106/phase2-registration/native-registration-readback.json`; `phase2-registration.md` |
| N03 | `.local/clinical-registries-20261106/implementation-assets/native-bindings.qualified.csv` |
| N04 | `.local/clinical-registries-20261106/native-acceptance/requirements-expectations-readback.json` |
| N05 | `.local/clinical-registries-20261106/native-acceptance/domain-cohort-readback.json` |
| N06 | `.local/clinical-registries-20261106/native-acceptance/checklist-results.json` |
| N07 | `native-delivery-handoff.md`; `.local/clinical-registries-20261106/native-acceptance/operator-guide.md` |

## Future population scope

By explicit user direction on 7 November, operational registry-source discovery/collection O01–O05, real registry/participation population and service-wide census and coverage are deferred to the [roadmap](roadmap/operational-registry-population.md). They are excluded from the active task queue and technical completion criteria. No existing technical task gains a dependency on real population. Earlier population references are historical limits, not instructions to collect data.
