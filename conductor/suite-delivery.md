## Current suite direction — 8 November 2026

[Workforce recruitment source admission](tracks/workforce_recruitment_20261130/index.md) adds an optional Lists-first Workforce child. The suite integrator retains source admission; Approve owns decisions, Process owns observational events, and the existing Workforce BI source lock remains separate. Source checks do not qualify native deployment.

Use [the standard suite](../docs/standard-suite.md) and [executable migration queue](../docs/source-migration-plan.md). The selected consolidation programme supersedes the dated independent-repository default below. Integrated source stays maintained here; every deployed capability remains optional. Committees (formerly Clinical Hub Core; Clinical Hub is one instance) is a standalone-capable child of Decisions, PPG is policy management, and Catalogue describes datasets/resources. Preserve current native owners and existing premium work as optional profiles. Track source implementation in [standard suite integration](tracks/standard_suite_20261108/index.md).

The optional Sim source pin is now `e013dcbfff4fa5ac2c0e60d03b06d3a11f75afc1`.
The receiving adapter accepted a fresh fictional scenario run produced by that
revision on Rust 1.99.1. The earlier source pins below record their original checkpoints.

### Portfolio MoSCoW summary

| Priority | Scope | Gate / Authority |
| --- | --- | --- |
| Must | Privacy, secrets, public source boundary, OSV, OpenGrep, Security gate | Required PR checks on `main` |
| Must | Core standard-connector modules (`Approve`, `Decisions`, `Clinical Hub`, `PPG`, `Process`, `Incidents`, `Costing`, `Finance`) | `M0-M7` in `native-m365-roadmap.md` + `portfolio_manifest_maturity_20261211` |
| Should | `careops-rims` reconciliation, `careops-legacy-migration` admission, `careops-catalogue`, `workforce-recruitment` | `rims_boundary_reconciliation_20261211`, `legacy_migration_admission_20261211` |
| Could | `careops-interests`, optional AI/Fabric/Power BI adapters, `careops-sim` | `interests_declarations_20261211`, optional feature packs |
| Won't (public repo) | Live tenant bindings, confidential operational data, credentials, unapproved sends | `careops-deployments` & `.careops-security/` |

## Selected implemented-service continuation — 2 November 2026

[Executable portfolio ordering](implemented-service-gap-plan-20261102.md) records the completed bounded RIMS repair/recovery and documentation, pending RMD-05 natural qualification, completed selected PPG PG-01/04/05 and remaining PG-02/03. Clinical Hub CHG-01/02 packaging is closed against retained maker/PAC export evidence; CHG-03/04 remain deferred unless an actual defect is selected. This user-selected planning increment does not reopen accepted fictional software or confer native activation/send authority. Planning ownership and exact worktree/paths/next operation are in that plan; existing integrators and native owners retain their lanes.

## Current privacy continuation — 3 December 2026

The owner confirmed PUBLIC visibility for CareOps, retaining the reviewed source
boundary. [AGENTS.md](../AGENTS.md) and the [destination control](../.careops-security/destination-policy.json)
define the guarded CLI route. All required checks remain
controlling; hosted and installed qualification require separate receipts.
[PVR-00–10](tracks/suite_ci_delivery_20261018/privacy-rollout-20261103.md)
retains the historical private checkpoint, installed hooks and outstanding
exposure/recovery work. Cross-repository assessment remains with its existing
owner; no duplicate scans or native work.

# Modular suite delivery — 18 October 2026

Public source standards and compatibility; private deployment authority retained.

Apply the [shared development and delivery policy](https://github.com/edithatogo/careops/blob/main/docs/development-and-delivery.md) and
[optional standalone-module contract](https://github.com/edithatogo/careops/blob/main/docs/standalone-module-contract.md). Existing native-object/file
owners, current task selection and operational records retain precedence for
execution. This source profile does not establish target access or deployment.
The public source replacement is complete; enterprise and native deployments are unchanged.

## Source composition execution plan — 25 October 2026

User-selected scope: compose reviewed module source in CareOps. This plan uses
the existing module tracks for execution and evidence. The dated carryover and
native-platform notes below retain their historical context; use this section
for the current source composition sequence.

### Outcome and baseline

CareOps must identify each selected source revision, provide a supported way to
obtain it, and validate its composition without requiring sibling modules.
Retain independent repositories by default. The user's 25 October 2026
instruction explicitly selects full absorption of `careops-process` work and
eventual archival of its original repository, while retaining its source as an
optional submodule. This is a Process-specific override; other repositories
remain independent unless separately selected.

The inspected parent baseline is `2dd1abc9f079e955c70408d48fa367bb694bd87e`.
Incidents and Clinical Hub Core are ordinary tracked source. Approve, Process,
Finance, Costing, Decisions, PPG and RIMS have optional gitlinks with explicit
selection (`update = none`). Sim has a plan but no composed source reference.
This describes the inspected checkout; refresh exact refs and active ownership
at execution time before selecting any new revision.

### Phase 1: Reconcile existing composition evidence

- [x] SC1.1 Parent maintainer: compare tracked source/gitlinks, `.gitmodules`,
  `portfolio/repos.json`, `PUBLIC_SOURCE_FILES.json` and applicable consumer/CI
  declarations. Record exact source commits, canonical public URLs, source form,
  licence/notice provenance and existing module owner in the module tracks.
- [x] SC1.2 Read the completed receipts before interpreting old checkboxes.
  Process already records PR131/main, nine fictional consumer cases, a clean
  parent, selective initialization and reversal of the actual squash commit.
  Reconcile those receipts with its later selected pin; reuse unchanged evidence.
  Finance, Costing, Decisions, RIMS and PPG composition commits are present in
  parent history, but their plans still request merge/main verification. Read
  the actual required checks and main runs before closing those items.
- [x] SC1.3 Reconcile task markers, status text, metadata and the registry in the
  existing records. Preserve dated assertions and receipts. Mark superseded
  source-selection steps explicitly; keep optional interface/native tasks
  outside the source composition completion decision.
- [x] SC1.4 Checkpoint: identify each source gap as already proved, awaiting
  evidence reconciliation, requiring a changed-source check, or blocked by a
  specific source/rights/access issue. Apply the portfolio harness to the
  reconciled source change; planning alone closes no implementation task.

### Phase 2: Close existing references in priority order

Finish the first eligible bounded source task in this order. A blocked module
keeps its recorded blocker while other independent source tasks can proceed.

| Order | Existing track | Source work and completion focus |
| --- | --- | --- |
| Retain | [Incidents](tracks/suite_incidents_migration_20261018/) and [Clinical Hub Core](tracks/suite_clinical_hub_migration_20261018/) | Reuse completed direct-source migration, provenance and recovery evidence. Check only changed parent composition behavior. |
| Complete | [Process](tracks/suite_process_migration_20261018/) | Ordinary maintained source at modules/careops-process; work/backlog absorbed; legacy private and archived. Formal signed-release qualification remains blocked. |
| 2 | [Finance](tracks/suite_finance_migration_20261018/) | Close parent merge/main evidence against the clean public successor; preserve separate private history and reuse exact qualified source/package checks. |
| 3 | [Costing](tracks/suite_costing_migration_20261018/) | Close parent merge/main evidence; verify selected source, Apache licence/notice and package references agree. Calculation integration is a later selected capability. |
| 4 | [Decisions](tracks/suite_decisions_migration_20261018/) | Close parent merge/main evidence; retain the documented source ownership boundary with Clinical Hub and independent source selection. |
| 5 | [PPG](tracks/suite_ppg_migration_20261018/) | Close parent merge/main evidence; retain reviewed source/package attribution and reuse the recorded clean-parent, selective-checkout and reversal proof. |
| 6 | [RIMS](tracks/suite_rims_migration_20261018/) | Close parent merge/main evidence; reuse selected reference/report-input checks and verify source dependencies remain explicit in the child. |
| Complete | [Approve](tracks/suite_approve_migration_20261018/) | Ordinary maintained source at careops-approve; issues transferred; legacy private and archived. Formal signed-release qualification remains blocked. |

- [x] SC2.1 In each existing track, close source requirements only against exact
  unchanged evidence or newly qualified changes. Preserve the original receipt
  revision when a later pin is selected and document the changed range.
- [x] SC2.2 For any changed reference, update all actual paired declarations in
  one review unit. Use the existing drift guards; do not add a second manifest
  or integration service solely for this plan.
- [x] SC2.3 Checkpoint: record qualified source scope and any remaining source
  blocker in the module plan. Optional business adapters, native installation,
  structured document generation and operational rollout are separate work and
  do not prevent this source composition checkpoint.

### Phase 3: Compose Sim

- [x] SC3.1 Use the [existing Sim track](tracks/suite_sim_migration_20261018/)
  to identify the canonical repository and a stable completed revision with its
  current owner. Preserve active Kairos/Rust work. Inspect licence, attribution,
  source publication boundary, source dependencies and supported build commands.
- [x] SC3.2 Record the smallest independently useful source scope and exact
  commit. Add an optional gitlink, canonical URL, catalog and public inventory
  together using the existing composition pattern, with explicit selection and
  an appropriate existing pin-drift guard.
- [x] SC3.3 Verify a clean parent without optional modules, selective exact Sim
  initialization without siblings, its selected source/build checks and source
  reversal in a disposable clone. Retain Rust/Cargo selectors and locks; Python
  helpers, if used, require the verified repo-local Python 3.15.1 interpreter.
- [x] SC3.4 Checkpoint: qualify all required checks for the proposed parent
  commit, merge through the protected route, verify main and record the final
  composition/recovery evidence. A versioned scenario/result adapter is optional
  future work unless the selected source itself requires it to build or run.

### Phase 4: Verify and hand over the composed source

- [x] SC4.1 Run the affected portfolio/publication/pin checks during edits;
  reuse unchanged module evidence and use exact focused test selectors. At the
  final integration milestone, run the required parent integration, security and
  source-package gates. Use exact pins/hash locks and the actual selected
  repo-local Python 3.15.1; keep other module runtimes and locks independent.
- [x] SC4.2 Verify a fresh public parent clone with no optional children, then
  selective initialization of each newly composed or changed module. Verify the
  documented commands, intended source-package contents, attribution and absence
  of private bindings/history or an accidental sibling dependency.
- [x] SC4.3 Retain the parent preimage and actual source reversal proof. If
  source composition changes after a receipt, qualify that changed range before
  reuse. Complete normal protected review, all required checks for the current
  commit, and merged-main readback; a billing refusal means not executed.
- [x] SC4.4 Reconcile the existing module plans, registry and module profile.
  Deliver the selected source revisions, supported checkout/build commands,
  linked validation/recovery evidence and explicit unresolved source blockers.

Source composition is complete when every selected module has consistent reviewed
source declarations, preserved source rights/provenance, qualified standalone
source checks, supported selective checkout, recoverable parent changes and
verified required parent checks/main. No shared runtime, common database,
cross-module business adapter, tenant access, native acceptance or repository
archival is required for that source-composition result. Process full absorption
and archival are a separate user-selected extension recorded in the [Process
track](tracks/suite_process_migration_20261018/plan.md). Existing file/object
owners retain their assignments; this plan creates no new chat, track or
permission workflow beyond that existing track.

### Source composition closeout — 25 October 2026

The preimage was `2dd1abc9f079e955c70408d48fa367bb694bd87e`.
[PR141](https://github.com/edithatogo/careops/pull/141) merged the reviewed
candidate head `e81518db5f031654be68400b3823837484e2c2f0` as protected-main
commit `f8ba732185926b8552fae89a343bbf5868b942e3`. The candidate and
merged-main trees are identical. All 15 executed candidate checks succeeded;
the conditional source-contract compatibility job was skipped. All 12 executed
main checks succeeded; dependency review and conditional compatibility were
skipped by their main-event rules. The required Security gate, Public source
boundary, CodeQL and shared source security passed on the current candidate
head before merge. Main's public-source, portfolio, domain and security jobs
also passed after merge.

The selected Sim source is `6ffd51392303cb08d249f71fbfdd8025771fcb55`.
Use `git submodule update --init --checkout modules/careops-sim` only when Sim
source is needed; a fresh parent clone leaves it and all other optional modules
uninitialized. The [Sim plan](tracks/suite_sim_migration_20261018/plan.md)
records child checks, parent tests, public clone and exact tracked-tree reversal.
The standalone source release remains the Incidents package; Sim remains an
independently pinned Rust source module. The module plans retain exact selected
pins and prior receipts for Process, Finance, Costing, Decisions, PPG and RIMS.
Versioned Sim scenario/result adapters, native deployment and operational
acceptance remain outside this source composition checkpoint.

### Parent source-pin reconciliation — 25 October 2026

The post-promotion parent readback is CareOps main
`85f98f026a709ba50b70a7ac7759f118dfa915f5`, merged via PR158. All seven actual
main workflows passed on that exact revision: Validate portfolio
(`40161031668`), Public source boundary (`40161031671`), Clinical Hub checks
(`40161031687`), No-admin pilot profile safety (`40161031694`), Harness gate
(`40161031713`), Native Microsoft roadmap integrity (`40161031721`) and Security
and fuzzing (`40161031734`). PR158 records Decisions PR157's nine passing
post-merge checks and closes its source-only checkpoint.

| Module | Current parent pin | Reconciled source evidence | Remaining source boundary |
| --- | --- | --- | --- |
| Finance | `433d76943190be092c217f368fd5ccc56a211716` | Public PR14 and parent PR154; current parent declarations and source inventory agree. | Rendered period/model report proof and a selected live provider remain outside source composition. |
| Costing | `40ab620d990fa40b1d5e88e696d6cd5d72011a7e` | Public PR19 adds the fictional calculation package; parent PR155 advances the pin and PR156 records all seven exact-main checks. | Real provider/native binding and package deployment remain unqualified. |
| Decisions | `7ef95012fbd7cc2e76ea4c7abb339dad5026fdcb` | Public PR16 adds the fictional meeting-packet contract; parent PR157 advances the pin and PR158 records parent readback. | Clinical Hub adapter, native app, persistence and operational acceptance remain open. |
| PPG | `6a98821538696f1a47d96b1ed91fff789eefbdda` | Existing parent PR140 source/package proof remains valid. Public child `main` now has exact passing source/package runs at `2e02816`; open draft PR59 at `b11537a` also has passing current-head package/security checks. | Child acquisition changes are not adopted; the parent retains its selected pin pending an explicit promotion need and a merged source revision. |
| RIMS | `aac5c340528b55b0ee9b7dabb1c768a3df52f1f8` | Parent PR137 source composition remains selected; the child `main` remains at this exact commit with source checks `40089490038` and package run `40089489818` passing. | Native report/model/flow rendering, external binding and operational acceptance remain separate. |

The Decisions and Costing source-contract slices are fictional, immutable
references; their provider, authority, persistence and native gates remain
separate. Parent source composition stays optional and independently pinned.
No new module, runtime, shared business record or deployment binding is created
by this reconciliation.

### Source-contract and main-readback follow-up — 25 October 2026

CareOps PR160 selected the fictional Incidents count-packet reference as the
non-credentialing generic contract required by `.careops/module.json`. The
merged source is at `1c06670d32d3ab871be955ed7b05c56ddfa7369c`. Nine focused
Python 3.15.1 tests and the integrated qualification exercise standalone use,
optional-provider absence, unsupported versions, stale/missing sources,
duplicate IDs, digest integrity, minimum-cell suppression and deterministic
retry. The source is included in the public inventory and source provenance.
All ten post-merge parent workflows passed on the merge commit; the exact runs
are recorded in the [Incidents track](tracks/suite_incidents_migration_20261018/plan.md).
Source reversal restored the exact `7933640d86015a0521037de0a99a77133f1d1189`
preimage tree in a fresh clone with optional modules uninitialized.

This closes the selected generic source-contract checkpoint. The packet is not
wired into Power BI; it does not prove native runtime privacy suppression,
live provider behavior or operational acceptance.

## Next useful improvements

The ordered cross-repository queue is in [the module profile](../.careops/module.json).
Take its first eligible task after preserving the current in-flight operation.
A completed MVP is not reopened by this queue: optional improvements follow the
selected slice and remain optional. Keep detailed progress in the existing track.
Use the registered module carryover/maintenance tracks below; do not create extra alignment chats or duplicate status ledgers.

1. **portfolio** — Reconcile the catalog against source and deployment ownership; add the active meeting, PPG and publications source modules without materialising extra submodules.
   Done when: Each entry distinguishes reusable source, private implementation and native qualification.
2. **delivery** — Validate the shared development preset and one representative managed build; apply the successful pattern incrementally.
   Done when: Exact pins, artifact provenance and recovery are recorded without a new runtime.
3. **contracts** — Exercise the existing Approve/Decisions packet and result contracts with optional Process events absent.
   Done when: Standalone and incompatible-version cases remain explicit; no authoritative record is duplicated.

## Dependency and delivery defaults

Prefer the newest useful development version, resolve an exact version/commit,
and qualify affected behaviour before promotion. Retain the working version and
recovery path. Inspect actual package engines/targets; use separate Node/Python/
.NET profiles where needed. A preview tag can be older than the current release.
The portfolio baseline is dated discovery, not this repo's installed/runtime state.
Use existing CI; exact action pins and managed downstream artifacts improve
reproducibility without provisioning new identities or tenant services.

SharePoint structured document generation is the first route to evaluate for
structured outputs. Preserve source truth, human edits and issued history;
qualify actual output and recovery before replacing a working route. Generation
is not content review, approval, circulation or a change of status.

Keep one writer per object and one owner per shared authentication repair. Tools
are preferences, not exclusive leases. Send a completed deliverable or changed
blocker once; no acknowledgement polling. Reuse passed evidence and run only
checks affected by the change, with broad checks at an integration milestone.

## Module carryover order — 18 October 2026

User-selected priorities are **Incidents first, Process second**. Process is
currently being worked on: select a stable completed revision with its existing
owner before pinning; do not interrupt or snapshot an unfinished working branch.
Source discovery for another module need not wait for an entire MVP to finish.

| Priority | Track | First useful operation |
| --- | --- | --- |
| 1 | [Incidents](tracks/suite_incidents_migration_20261018/) | Direct dashboard/model/staging source integrated; original verified private and archived; native/privacy/adapter qualification remains separate |
| Complete | [Process](tracks/suite_process_migration_20261018/) | Ordinary maintained source at modules/careops-process; work/backlog absorbed; legacy private and archived. Formal signed-release qualification remains blocked. |
| 3 | [Finance](tracks/suite_finance_migration_20261018/) | Review private reporting source/bindings and selected-revision CI |
| 4 | [Costing](tracks/suite_costing_migration_20261018/) | Resolve reusable calculation boundary, licence and pending genericisation |
| 5 | [Decisions](tracks/suite_decisions_migration_20261018/) | Map generic governance ownership and overlap with Clinical Hub; exclude credentialing migration |
| 6 | [Clinical Hub Core](tracks/suite_clinical_hub_migration_20261018/) | User-selected full source consolidation into CareOps; verify synchronization before old-remote archive |
| 7 | [PPG](tracks/suite_ppg_migration_20261018/) | Preserve active work; reconcile selected source checks and licence boundary |
| 8 | [RIMS](tracks/suite_rims_migration_20261018/) | Preserve active work; select a publications-only report/model/flow slice |
| 9 | [Sim](tracks/suite_sim_migration_20261018/) | Preserve Rust/Kairos work; select versioned synthetic scenario/result interfaces |
| Complete | [Approve](tracks/suite_approve_migration_20261018/) | Ordinary maintained source at careops-approve; issues transferred; legacy private and archived. Formal signed-release qualification remains blocked. |

This replaces the earlier Clinical-Hub-first order. Incidents has a bounded private source composition; later runtime/adapter tasks
remain open. Later ordering is a planning default; preserve current operations
and take the next eligible bounded step. Approve maintenance is independent.

First carryover means optional exact source composition and standalone source
checks. It does not install a native application, transfer operational records,
force a common database or qualify a document route. Public parent visibility
does not make private child contents accessible or safe to publish. Keep public
CI independent of private child checkouts unless explicitly configured.

Preserve independent repositories by default, licences, source/native ownership and working
runtimes. Revert only the parent source-reference/catalog/CI change for source
recovery; any native change requires its own preimage and recovery procedure.

**CGov is separate:** no mapping, credentialing-domain migration, legacy source
replacement, N11 cutover, related contracts or native schemas are changed by
this queue. These modules may share generic standards without adopting that work.


## Selective SharePoint library columns — 19 October 2026

User selected incorporation and implementation through existing owners. Use library
metadata for document identity, provenance, filtering and routing, independently
of whether a Word body can be generated. Keep the preferred structured-document
route; the Clinical trial stored updated properties while visible Word text stayed
stale, so automatic body refresh/repeating content remains unqualified.

| Module | Next eligible operation | Existing ownership / timing |
| --- | --- | --- |
| PPG | Review-package identity/revisions; monthly report month/snapshot/freshness; responsibility-projection as-of/source identity | Workbench for packages/monthly; current projection owner for projections; after current transaction |
| RIMS | Period, accepted generation, query/template version, count, revision and reconciliation on linked report artifacts | Flow integration owns reports; Archive owns later selective retained-paper metadata |
| Clinical Hub | F06 agenda/pack, F07 paper links, F08 manual-minutes identity/provenance | Existing Native owner; Platform supplies template/schema; Support reconciles roadmap; no parallel trial |
| Approve / Decisions | Authoritative request/meeting/decision references and exact reviewed artifact revision | Next selected evidence/meeting-pack output; source approval/Dataverse remains authoritative |
| Finance / Costing / Incidents | Period/scenario, source snapshot, model/calculation version and output revision | Only when a retained SharePoint document is selected; no dashboard/calculation replacement |
| Process / Sim | Optional human-readable published report metadata only | No migration of event/run manifests, machine-readable results, SBOMs or CI provenance |

Reuse actual existing columns/content types and consistent meanings, not a new
framework or second register. Keep calculations, selection, identities and decisions
in authoritative layers. Inspect exact internal names/types before writes; update
only changed values, prevent modification-trigger loops and duplicate retries,
preserve preimages, human edits and issued history. Bind approvals to exact reviewed
revisions; metadata never grants approval, circulation or content status. Avoid
private/internal-only properties that could travel with downloaded Office files.

Verify saved metadata and file identity independently of visible document text,
links, repeating/optional content, editing and regeneration. Retain working outputs
on a specific gap. Use one result in existing records and current roadmap/task
queues; no duplicate trial, readiness pack, chat, licence/consent/permission change,
new notification or new approval workflow. Source guidance is not native delivery.

Reference: https://learn.microsoft.com/sharepoint/dev/business-apps/power-automate/sharepoint-connector-actions-triggers


### Adoption progress — 19 October 2026

Portable guidance is now carried into active public-module source: Process82
merged2ca77bb, RIMS8 merged8d710a2, PPG10 merged32d604e and Clinical Hub Core10
merged1904685, each after all applicable current-head checks and review-thread
readback. Approve79 also passed all applicable checks and merged4902381; no bypass. Historical
private Clinical remains archived; its local guidance is not a remote merge.

Private Finance14, Costing14 and Decisions52 include the committed guidance at
ad13da1/c84a836/43ad5e0. Fresh run annotations show every failed job refused for
billing before any step executed; proposals remain unmerged. Earlier source
qualification evidence keeps its own identity. No payment settings were changed.

RIMS terminal acceptance receipt confirms standard-only HTML generation with14
complete publications, exact source bytes, rendered output and unchanged replay
with save actions skipped; final flow Stopped. Later edited-output and metadata cases also passed; automatic DOCX is unavailable. Clinical is saving and
opening its fictional agenda/minutes; PPG is verifying projection properties and
existing package flow behaviour. PPG/Clinical observations are progress, not terminal runtime acceptance. Do not start competing trials.


## Canonical Power Platform solution reconciliation — 19 October 2026

User commissioned actual platform membership, obsolete-version cleanup and matching
GitHub source, not merely a packed ZIP. Existing native/file owners retain their
objects. Work after each active transaction, preserving stable IDs, bindings and
activation states. No new solution/environment is implied where none is identified.

| Module | Observed source / current task | Owner / next operation |
| --- | --- | --- |
| Clinical Hub | Managed solution exists in the directly qualified developer target; older source export/settings precede recent F12/F06 changes | Native membership/graph/ref/value/layer readback, current export; Platform prepares/sanitises source; Support reconciles existing plans |
| RIMS | Canonical platform solution has 33 flows and 6 connection references; the historical R20b release retains 32 flows | Report admission/export complete; the documentation owner reconciles current status; other native owners retain their objects |
| PPG | Native package/receipt changes are being qualified; exact solution admission still needs inventory | Workbench after active transaction: reconcile canonical flows/apps/refs/variables and export, retaining projection/kernel owners |
| Approve | Checked-in CareOpsApprove is a component-free source foundation | Locate actual canonical development deployment before harvest/admission; do not label scaffold as deployed runtime |
| Decisions | decisionsworkspace source includes Dataverse entities | Matching NSW profile and actual live inventory/layers required before component cleanup |
| Costing | workforcecosting_release bootstrap has4root entities; separate solution source has6draft entity definitions but no root entries | Compare actual live component/field/relationship closure before removal: the extra award/phase drafts are not proven duplicates |
| Process | careops_process source has2entities; historical harvest explicitly lacked its Outlook flow | Reconcile intended target/current presence and actual flow/ref before deployment claim; no blind schema import |
| Finance / Incidents | Analytics/source scope is not proof of a Dataverse solution deployment | Identify eligible native components and keep external report/model dependencies explicit; no invented empty solution |

Required sequence: exact environment/account/solution identity → saved component
and dependency/layer inventory → recoverable preimage/export → add canonical
existing components and required eligible dependencies → verify consumers and
recovery before obsolete membership removal or actual object deletion → fresh
export/unpack/component-set comparison → sanitised owned source commit and green
current-head PR merge. Display-name similarity, duplicate list rows, age and
multiple solution memberships do not establish duplicate native objects. Do not
remove shared connection references, data, issued history or rollback artifacts.
Managed layer upgrades/removals require their actual supported lifecycle.

SharePoint libraries/records, Word templates, Office Scripts and external models
that cannot be embedded remain versioned deployment-manifest dependencies with
identity/hash/reference and recovery; never claim they are solution components.
Keep tenant bindings and raw exports private, public source neutral. Repo CI, local
packing and component admission do not by themselves establish native operation.

Routing findings: installed direct PAC2.13.1 honours explicit environment and
reached the developer target. The exposed MCP solution-list wrapper returned the
default target despite the requested developer flag; do not use that result as
target proof. Active Queensland credentials correctly refused the NSW target as
not a member. Use the existing matching NSW profile only after the Queensland
owners reach a safe PAC transaction boundary, then restore the prior selection;
no token copying, cache reset, new login/consent or denial bypass.

Reference: https://learn.microsoft.com/en-us/power-platform/alm/check-solution-dependencies


### Verified solution increment and remaining access — 19 October 2026

RIMS canonical solution now has33workflows/6connectionreferences: current report
admitted under original flowID, finalStopped. Independent before/after archive
SHA256/CRC and32priorworkflowJSON comparisons pass; all38priorcomponents retained,
only1workflow added. Supportedunpack and publicbuilder/native/export equality
pass. Public report sourcePR9/a40bbf7 was already merged with mainCI/package green;
private shared source summaries committedac75eab5. R20b32flowrelease/history and
pointers remain unchanged; no obsolete native component was proven or deleted.
Affected nativeOAguide/Loop update now has bounded existing-lane ownership.

After explicit QH PACsafe-boundary handoff, existingNSWprofile was selected for
one exactinventory attempt. CorrectNSWaccount failedAADSTS700082: refresh token
inactive90days, requiring renewed sign-in. This supersedes the earlier
wrong-account membership refusal as the current NSW blocker. The original QH profile was restored and verified immediately. A subsequent
generic device-code sign-in attempt was stopped after the user corrected the
method; it did not establish a renewed session. The existing QH account and
environment were then verified through the VS Code extension PAC executable.
No new consent or credential transfer occurred. Use the previously qualified
VS Code extension route without forcing device-code mode or substituting a
client. Verify each module target before renewal; older NSW configuration does
not authorise migration to QH.
Costing/Decisions/Approve liveinventory cannot be claimed complete. Source root
component keys have no duplicates; Costing additionaldraftdefinitions remain
unresolved rather than deleted as if redundant.

ClinicalF06standardMarkdown generation and edited-output refusal/R2 preservation
passed at boundedfictionalscope, finalOff; current canonical export/admission and
new destination-library parameter adoption remain with Native/Platform. PPG
finishes its active publication/replay transaction before solutioninventory and
admission. No source receipt or this portfolio record establishes suite-wide
platform cleanup or deployment completion.


Clinical metadata follow-up: the shared-use lock released normally. Exact
conditional R3update and no-op replay passed, retaining prior versions and
byte-identical saved body, narrative and hyperlink parts. Native core metadata
and storage bookkeeping changed as expected; this is not whole-DOCX byte
identity or automatic visible-body refresh (bound R1 text remains). Current
F06configuration is Stopped. Destination-library parameter adoption and fresh
canonical export remain the next Native/Platform operation.


Clinical export progress: fresh managed and unmanaged source exports succeeded
and include the standard Markdown writer and current F12 transport. Platform is
comparing graphs, references and settings. Native target inspection confirmed one
managed flow and one layer; Platform separately found no existing comeet_
connection references or environment-variable definitions in that environment.
Target mappings and deployment remain open. Any final export claiming the new
F06 library setting must follow its actual adoption. The existing owners retain
these operations; passed metadata tests need no repeat.

### Paired source declarations

Follow the shared development policy when a source has both a gitlink and an
installer-manifest digest: update them as one review unit, isolate updater-engine
replacement tests, and retain checkout-versus-manifest validation. Apply the
pattern only where both declarations exist; do not add manifests or extra update
services to modules that do not need them. Parent composition pins remain a
separate qualified promotion decision.

### Verified PPU capability adoption — 22 October 2026

Apply the [Power BI PPU qualification boundary](../docs/development-and-delivery.md#power-bi-premium-per-user-current-qualification-boundary)
through existing reporting/platform owners. Reassess exact-workspace XMLA and
Power BI deployment pipelines where useful; preserve completed evidence and
separate licence, role, settings, capacity and runtime facts. PPG/Clinical document
entitlement blockers and Power Platform solution-pipeline prerequisites remain
separate. No new dashboard, workspace migration or shared-content licence change
is an MVP requirement. Existing module profiles already reference this shared
policy; no native configuration or selected source pin changes in this adoption.


## Consolidation planning ownership — 29 October 2026

Writing chat: `01a181cf-cdb6-7493-88cd-5e426375420d`. App-managed worktree handle: `careops-consolidation-plan/careops`; branch `codex/consolidation-private-archives-20261029`. The actual private filesystem path and complete owned-path list are retained in the ignored local `.local/consolidation-plan/ownership.json` receipt in that worktree.

Scope: separate staged source-consolidation plans for Finance, Costing, Process, Approve, PPG and RIMS, plus private Decisions predecessor retirement only. Owned publication paths are the new track folders, the track registry/index, this delivery handoff and the existing public-source inventory. Existing policy-review exact-source batches and all native-object/authentication/journal owners retain their assignments. Earlier assignments and receipts above remain history.

Native scope: none. No source migration, shared hook replacement, dependency/runtime promotion, pin change, PR merge, repository visibility/archive mutation, communication or native activation occurs during planning. Sim is excluded. The user approved all seven specifications and phased plans for registration. This new checkout is enrolled in the existing unchanged privacy-hook dispatcher. Next operation: commit the registered planning artifacts with ordinary hooks enabled and retain the terminal integration handoff; implementation remains pending.

### Sequential local branch integration — 29 October 2026

The same writing chat now owns branch `codex/local-branch-integration-20261029` in the same isolated worktree. The approved seven-track planning commit was fast-forwarded first. The frozen correspondence recovery source `bc2439927f6c5edd340358abbb637a875c4b2496` is integrated second, preserving both registry additions. Its source worktree, native bindings, journals and operations remain with the existing owner. Verification: 363 affected offline tests passed on checkout-local Python 3.15.1, reviewed public-source inventory/privacy validation passed, and the portfolio harness passed. These are local source results, not native acceptance.

Local branch review found 161 exact-head merged PR matches and seven superseded dependency/source-pin candidates; retain those branches without restoring obsolete candidates. Sim remains excluded. Exact private branch dispositions, frozen inputs and integration receipts are in `.local/consolidation-plan/branch-integration/`. The shared main checkout has overlapping uncommitted work; its files/index remain untouched. Main integration requires that owner’s terminal handoff and a refreshed exact-packet preflight; no remote merge or archive is implied.

### Protected source integration and pruning — 29 October 2026

The writing chat remains `01a181cf-cdb6-7493-88cd-5e426375420d`, in the isolated app-managed `careops-consolidation-plan/careops` worktree, now on `codex/local-branch-integration-20261029`. The ignored ownership receipt retains its actual machine path, scoped source files and next operation. Native/authentication/journal owners retain their scopes.

The user authorised sequential source/CI fixes, protected merges and pruning, then explicitly authorised restoring the parent repository to public. The cutover review covered six advertised parent heads, no tags, 212 reachable commits and 1,431 unique path/blob pairs; no privacy-pattern findings were found. Secret-scan fixture labels were reviewed, and local pre-push now shares CI’s exact historical fingerprint treatment while rejecting inline exemptions. This is bounded parent source evidence, not a blanket privacy guarantee or a new submodule-history audit. Encryption remains outside scope.

Parent PRs 219 (privacy), 218 (verified uv checksum), 179 (Approve source lifecycle evidence), 215 (paired PPG pin), 220 (paired Approve privacy pin), 221 (paired Costing privacy pin) and 222 (paired Decisions privacy pin) passed all applicable current-head checks, merged through protected main, and passed post-merge main checks before topic-branch pruning. Exact heads, main checks and pruning receipts are retained privately in `.local/consolidation-plan/branch-integration/`. The documentation and sample-label privacy redactions in Decisions are upstream source-only changes; no native seed import occurred. A separate batch of 154 exact-head, already-merged local branches was pruned individually after green historical checks and main ancestry verification; their remote branches were already absent.

This local integration packet carries the seven user-approved planning tracks and reviewed source-only correspondence/forum recovery. All new migration-track tasks remain pending. Module pins retain independent source repositories; consolidation, private predecessor PR merges and repository archival have not started. H2 source tests do not remove the retained native readiness holds. No tenant/workflow operation, authentication renewal, email, deployment or source migration occurred in this integration lane. Sim is excluded. The shared main checkout’s overlapping uncommitted work and all other worktrees/private evidence remain preserved.

## Authoring-assurance verification — 30 October 2026

CareOps portfolio: 123 tests passed. Clinical Hub: full suite 1,017 tests and 18
subtests passed, followed by 24 focused package/profile tests and five subtests
covering the final additions. Existing public inventories explicitly include the
new source, pinned profile and conformance fixtures. No optional module pin moved.

The fictional worker pilot reuses the retained agenda/minutes native-commit and
source-package receipts: nativeCommit true, source/flow writes, invocations and
communications false. The existing document-cases/headless-worker record retains
six fictional 0/1/12 cases and recovery evidence. This lane changed no worker,
template, binding or native object, and makes no fresh native-read claim. The
shared checkout's newer uncommitted worker work remains with its existing owner;
it was not copied into this isolated source baseline.

The existing portfolio ALM register now distinguishes selected source candidates
from coverage-only modules. Committed validator presence is always unverified
execution coverage. No new platform, hosted runtime or premium feature is needed.
Exact frozen receipt hashes and ownership remain in the ignored authoring-assurance
receipt directory. Integration and any native continuation retain existing owners.

### Source integration checkpoint

The initial normal commit hook refused this unregistered checkout. Under the
user's explicit integration instruction, additive registration enrolled only this
owned checkout in the existing privacy-hook registry. The dispatcher, hook
configuration, other checkout entries, existing lock and staged index were
preserved. Exact preimage and readback hashes remain private. The ordinary hook
now passes with zero privacy findings and no detected leaks. Integration uses
isolated source branches; native ownership and all activation/run/send gates
remain unchanged. Source qualification does not establish deployment readiness.

### Canonical integration qualification

The isolated assurance branch reconciles current canonical main, preserving newer
correspondence/forum source, portfolio pins and prior ownership records. The
combined Clinical Hub suite passes 1,370 tests and 47 subtests; public-source
inventory and delivery-profile validation pass. These results supersede the
smaller baseline suite for this combined source tree. Native gates remain intact.

### Authoring-assurance source integration complete

The same assurance lane integrated RIMS through research-publications PRs 85/86,
portable PPG through careops-ppg PR 73, and Clinical Hub/portfolio through parent
PR 227. The current ALM register records exact merged revisions, scoped checks
and the distinction between upstream implementation and optional module pins.
The older RIMS private-authoring baseline failures remain historical; canonical
RIMS now passes its full required gates and clean source-package extraction.

All scoped PR checks passed before their merges. Review corrections cover
interpolation literal boundaries, trigger parameters and sealed external source
files outside hydrated solution members. Ordinary hooks remained enabled. The
new CareOps checkout registration was additive; the portable PPG hook received
only its already-reviewed exact-blob control-source exception while retaining
local fallback handling and rejection of changed bytes/other paths.

No module gitlink, private binding, native object, authentication session, send,
activation or schedule changed. Existing shared dirty checkouts and qualified
private-authoring commits remain preserved. PPG connected import/recovery stays
with its native owner; retained E09 and fictional document receipts keep their
original scope. Source integration does not establish deployment readiness.

### Assurance module-pin continuation

Chat `01a188d4-a0fc-79e2-83d3-39eb38459056` owns the isolated
`codex/assurance-module-pins` lane in the existing assurance worktree; exact path
and evidence remain in its private receipt. Native scope: none. PPG selects the
qualified portable PR 73 source. RIMS retains its pin: the mapped careops-rims
repository does not yet contain the assurance implementation merged separately
in research-publications. No URL substitution or unrelated history merge is valid.
Next operation: parent pin checks and protected promotion; then a bounded reusable
RIMS source port and its own module qualification. Other owners retain all scope.

RIMS mapping readback: the three descendant careops-rims commits contain privacy
protection and source cleanup only. Exact-head public checks, privacy and package
workflows pass. Select that module revision separately from the missing assurance
port; never substitute research-publications identity or claim its coverage.

### RIMS assurance port and pin

The existing assurance chat owns `codex/rims-assurance-pin` in the isolated
assurance worktree (exact identity/path in private receipts). Mapped module PR39
ports reusable validation, CLI/comparator integration, profile and fixtures.
Private E09 generator/contracts remain outside the public edition; missing
external declarations remain explicitly unverified. Public suite: 695 tests,
eight existing skips; clean package: 15 validator tests. Upstream gates pass.
Next operation: parent composition and protected pin promotion. Native scope none;
all earlier native/object/auth owners and activation/run/send gates remain intact.

## Process and Approve direct-source cutover — 6 November 2026

The user's instruction supersedes the earlier Process submodule exception and
Approve independent-maintenance wording. Both modules move to ordinary source,
with all later main commits included. CareOps owns future source, issues and
releases. Existing private native owners, denied operations and email gates
retain their scope. See the two existing module migration plans for current
qualification and archival status. Earlier composition receipts remain history.


## Workforce dashboard source migration

CareOps is the canonical home for the Workforce Power BI report, model and ALM
binder under modules/careops-workforce. The standalone repository is private.
The integrated source has blank environment parameters and all 66 feed
contracts. Isolated deployment, source promotion and rollback passed with
synthetic inputs. Deployment feeds, bindings and receipts stay in the private
deployment lane.

For deployment recovery, select the prior reviewed source and feed hashes,
bind with the ALM helper and verify terminal refresh, binding and readback.

## Optional Decisions/Clinical Hub analytical reporting — 11 November 2026

[New reporting Conductor programme](tracks/decisions_clinical_hub_reporting_20261111/index.md) is planning/contracts-only and depends on a qualified versioned source mapping to Decisions and reproducible Clinical Hub forums. The existing Dataverse reporting MVP remains intact; a SharePoint Standard adapter is the intended non-premium source route, with Power BI PBIP/TMDL + PBIR dashboard + RDL paginated pack **optional** and separately licensed. Use one source-neutral measure registry, preserve effective state/provenance, avoid double-counted actions and missing-data zeros, and prove dashboard/RDL parity and export/RLS safety. No source or operational service activation follows from this entry.

## RIMS publication-to-organisation/grant relationship assurance — 11 November 2026

[Selected relationship assurance Conductor programme](tracks/rims_relationship_assurance_20261111/index.md) adds a post-ingestion, relationship-specific verification contract above existing automated RIMS enrichment. It reuses the author registry, organisation enrichment, clinical attribution and grants G06 relationships; reconciles with open PR #309 rather than duplicating its source and medallion/data utilisation programme. Exact publication/author/organisation/award/project keys, independent original evidence, provenance, review queue and targeted re-verification are required before a link becomes a definitive published attribution. Keyword/name/topic similarity is candidate evidence, not proof of formal partnership, CHHHS leadership, employment or funded award. Existing RIMS operational source/model owners remain controlling; no native action, email or module source change follows from this parent plan. Module write access was rejected and must be restored or work handed to the existing RIMS owner before implementation.

## Reusable meeting system (selected 10 November 2026)

Use [the source-and-native executable track](tracks/reusable_meeting_system_20261110/index.md). Clinical Hub is a standalone capable meeting workspace and optional logical Decisions submodule. Reuse existing H2 profile/occurrence resolver, one authoritative decision/action register and standard Microsoft 365 connectors. No Copilot or premium core. Deterministic preflight, carry-forward and calendar reconciliation precede optional AI. Source-only multi-forum blueprints do not qualify native deployment. Existing correspondence commissioning and H2 native blockers remain unchanged.

## Archive source reconciliation — 16 November 2026

Writing chat `01a1e417-4dc8-7a61-95c5-a1af2cb7bfd3` reconciled
`codex/careops-archive-reconciliation-20261116` in a dedicated managed worktree;
its exact path is recorded in the ignored private ownership receipt. The source
scope was `.github/CODEOWNERS`, `careops-approve/conductor/tech-stack.md`,
`conductor/tracks.md` and this handoff. The corrections and restored
improvement-register track link were committed through the registered primary
checkout, and the temporary branch was pruned. The app retained the clean,
detached worktree as the task's primary checkout.

On the user's subsequent direction, GitHub reported the repository private after
the visibility change; main branch protection was still reported. The five named
local directories were consolidated into matching, private, restore-verified
archives on two local volumes and their originals were pruned. Exact paths,
checksums, branch dispositions and recovery instructions remain in the private
receipt. The clean-history candidate and its 16 child histories remain separate
from CareOps main. Its restored repositories and child pins passed connectivity
and identity checks; external interpreter links and pre-existing broken optional
links are recorded. The older source snapshot's 107-path staged index is also
preserved: 94 paths match current main and 13 differ. No later source was replaced
with those older versions, and legacy private history was not imported. Native
scope was the requested GitHub visibility change only; no email, deployment,
flow run or push occurred. Existing native owners retain their assignments.

### Staged source reconciliation

The same writing chat reviewed all 13 differing staged paths against their
captured base and current main; exact path dispositions remain in the private
receipt. The later Improvement Register analytics changes, onboarding entries
and source inventory additions were retained. The missing bounded XML parser,
Git executable resolution and Improvement Register catalog entry were restored;
the dependency inventory was regenerated from current tracked declarations.
Focused checks passed for XML parsing, source release, runtime qualification,
the generated inventory and the public-source boundary. A broader 184-test parent
run found one existing Workforce delivery-catalog omission; that entry was
reconciled with the source registry, and the affected topology and delivery
tests passed on rerun. Existing RIMS catalog edits remain with their worktree
owner. These source checks do not establish native runtime or protected-merge
acceptance. The earlier detached archive-reconciliation worktree was later
released and archived through the app; its recovery record remains private.

## Remote reconciliation and privacy scan — 16 November 2026

Writing chat `01a1e417-4dc8-7a61-95c5-a1af2cb7bfd3` owns the source integration
in `codex/careops-remote-privacy-reconcile-20261116`; the actual managed
worktree and private receipts are recorded in the existing ownership record.
The candidate combines local source with remote main at `11f5b224`, preserving
the existing exact privacy reviews, source inventory, module contracts and
native owners. Existing RIMS worktree catalog edits remain with their owner.

The privacy change scans every selected outgoing text identity in bounded
batches under the existing batch limits. Synthetic tests and the pinned offline
model qualified the fail-closed behavior. The managed chain and its exact legacy
Gitleaks reviews were installed with hash readback and rollback checks; a test
with the proposed ref was refused for unreviewed Presidio detections. The
partial outgoing audit and source-security results remain private. Source
security and the six hosted checks are not yet green, and remote main's linear
history requirement remains in force. Next operation: individually review or
correct outstanding findings, repeat the actual managed pre-push gate, then
qualify a protected linear integration on the current remote head. The ABS
structure intake now rejects DTDs with focused tests. Native scope is GitHub
source delivery only; no tenant deployment, flow activation or email is
authorised by this entry.

An imported AC-14 operational record contained native account and tenant
details. Its exact original is preserved in private recovery and the current
source file now contains a boundary-safe summary. Earlier candidate commits
still contain the original: they are not approved for upload. Further source
boundary review and a verified linear delivery candidate are required.

The remote RIMS gitlink was replaced by integrated source in the candidate.
An exact comparison with the private archived upstream pin found 444 identical
files, 209 changed files requiring semantic review, and 116 excluded
organisation-specific Power BI files. The complete pinned upstream tree and
comparison are retained in private recovery; the exclusions do not establish
redistribution rights or completion of the changed-file review.

## Linear source candidate — 17 November 2026

Writing chat `01a1e417-4dc8-7a61-95c5-a1af2cb7bfd3` owns
`codex/careops-linear-20261117` in the managed reconciliation worktree. Its
staged source is based on the verified remote main; the prior reconciled branch
and original evidence remain in private recovery. The RIMS owner's separate
checkout and native objects retain their assignments. Next: finish exact privacy
and source-security review, reconcile the remaining RIMS differences, then run
the installed hooks and current-head checks before any private push.

The offline diagnostic selected 5,199 staged files and reported 23,975 alerts
on its frozen input; 359 exact diagram-geometry findings have since been
reviewed. The complete candidate and updated controls require another actual
managed-hook evaluation. Staged Gitleaks and the legacy privacy check also
reported findings; historical commit fingerprints do not approve staged paths.
No directory or blanket exception is authorized.

The RIMS source restores portable pinned validation and adds fail-closed
validation, absence and readback dependencies to the manual commit builder.
Archive folders and qualification counts now come from a matching private
profile. Exact-key and selected-field registry reconciliation were also restored
from the preserved pin without replacing the newer source-freshness checks.
The legacy artifact downloader now validates Fabric destinations and output
paths, refuses redirects and preserves existing revisions. Ninety-six focused
synthetic source tests pass; native deployment, execution and exact target
acceptance remain separate. Conflicting archived PPG variants and the original
RIMS native handoffs are preserved privately for their owners.

The first source-security run also exposed conflict markers that were already
committed in the PPG RSS recovery generator and its test. The compatible
workbook-binding correction and its fictional regression were retained, and
the focused recovery/persistence tests passed. This source repair does not
establish native flow deployment or runtime qualification.
