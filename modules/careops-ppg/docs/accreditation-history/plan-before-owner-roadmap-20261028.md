# Executable plan — accreditation requirements and reusable evidence

Execution boundary: [CLI first, internal browser fallback, existing permissions,
standard connectors only; no premium licence or Copilot dependency](../../workflow.md#current-execution-constraints--25-october-2026).

Implementation started 25 October: see [foundation evidence](../../../docs/accreditation-foundation-20261025.md). AC-03/04/05 now have scoped source, normative-ledger and native-register completion evidence; the synthetic native workflow, a PPG identity/version extension, and selected-case recovery are also recorded. AC-01/02/06/10–13 and later example/closeout tasks remain incomplete; AC-07 selected-case snapshot and source-version recovery is complete. Execute by the [v3 foundation sequence](reusable-foundation.md), not task number. Follow [workflow](../../workflow.md).
Planning does not establish acquisition, deployed schema or accreditation readiness.

## Phase 1 — Shared contract before population

- [~] Delivery package 1 — shared contract and harness (AC-01–02).
  - [~] Task AC-01: Reconcile shared identities. Inputs: contract and existing native schema; output: field/key mapping and non-destructive migration manifest.
    - [x] Read exact framework, requirement, mapping, crosswalk and document keys, owners, schemas and current versions; reconcile known seeds and summaries. Fresh CLI: 2/162/8/0/19 records; 151 action key/code/edition joins match. Full history recovery remains separate.
    - [x] Map scheme, cycle, scope, evidence/version, assessment and snapshot entities to existing records; identify only missing fields/lists and assigned writers. The map distinguishes the cycle-free core context from optional cycle/award records; authoritative operational scope and reviewer ownership remain unresolved. See [native identity map](../../../docs/accreditation-native-identity-map-20261025.md).
    - [x] Resolve edition/capture/native-history distinctions and legacy mapping aliases without re-keying existing records; validate representative joins. Existing `FrameworkKey`, `DocumentUID`, `DocumentVersion`, `MappingKey` and external `EditionKey`/`CaptureKey` remain distinct; the selected pilot joins were read back.
    - [x] Reconcile the EC-02 minimal identity bridge to accreditation contract v1. The EC-01/02 reconciliation specifies the exact FrameworkKey/PublicationKey/EditionKey/CaptureKey/hash/locator tuple, resolves external Edition membership without a duplicate register or schema field, and records zero catalogue writes. See [contract reconciliation](../ppg_external_publication_catalogue_20261024/contract-reconciliation-20261025.md).
    - [~] Bind FS-02 producer receipts to the shared versioned contract, including exact manifest membership, destination ownership and indexed query paths; publish the compatible minimal slice before broader build. The original 25 October handoff pins contract SHA-256 `0b556b…33494`; the current v1 file is `a65aed…2fef` and explicitly names the same NSQHS `CaptureKey`. A repeat 28 October 23:34Z identity-qualified CLI read returned exactly one row for each of the three NSQHS catalogue keys; payload hashes match and all remain Proposed. The exact native capture file is SharePoint v2.0 with retained v1.0 (ID 512); both versions hash to the source CaptureKey bytes and size. This revalidates selected-slice identity, not source-authority approval or producer acceptance. Owner-confirmed cohort and full acquisition remain open (`fullAcquisitionQualified=false`). Receipts: `.local/accreditation-ec-fs-handoff-20261027/current-identity-reconciliation.json` and `.local/accreditation-ec-fs-handoff-20261027/exact-native-identity-read-v3.json`. See [native identity map](../../../docs/accreditation-native-identity-map-20261025.md) and the [FS-02 contract](../ppg_standards_flow_sourcing_20261024/fs02-contract.md).
    - [x] Reconcile the compatible local v2 configuration while preserving v1 producer pins. The optional catalogue validator checks all source tuple endpoints, record kinds, explicit framework membership and hashes; the 533-node retained NSQHS projection passes against a fresh identity-qualified three-record native catalogue read. The current and retained source file versions both match the pinned bytes. This is local consumer binding plus selected native identity proof, not producer acceptance or a fresh 533-row native register scan. See [AC-01/02 review](../../../docs/accreditation-ac01-ac02-shared-contract-review-20261028.md).
  - [~] Task AC-02: Qualify the shared contract harness. Input: AC-01; output: schema fixtures and focused validator evidence.
    - [x] Correct publisher-code scope and validate versioned vocabulary semantics. Repeated clause/list labels are scoped to their parent; numbered codes stay edition-wide. Vocabulary identity/version pairs preserve historical versions, source/decision authority roles stay distinct, and mapping/rating/acceptance inference is refused. The seven-module focused selection passes 135 tests on repo-local Python 3.15.1; remaining scheme coverage and native vocabulary adoption stay open.
    - [x] Extend existing validators for subclauses, duplicate codes across editions, dangling refs, parent cycles and cross-edition parent refusal. The current v2 harness supports the nine source-node kinds, including nested list items; v1 remains retained with its original eight-kind definition. Focused local fixtures pass; native form enforcement is not claimed.
    - [x] Exercise evidence-to-many-requirements, cycle/scope membership and forbidden automatic acceptance through crosswalks in the local synthetic contract fixtures; the expanded fixtures also reject same-edition links and duplicate crosswalk keys. Native pilot mappings remain Proposed and assessments Unknown; native crosswalk promotion remains open because the draft target has only three unbound placeholders, not source-qualified nodes. See [crosswalk contract check](../../../docs/accreditation-crosswalk-contract-20261025.md).
    - [~] Define versioned scheme labels/rating vocabularies and source authority roles; preserve original semantics rather than universal scoring. The captured Commission Fact Sheet 4 now binds the three NSQHS external action ratings to `scheme:ahssqa`; Commission source authority and external accrediting-agency decision authority remain separate, and no rating is copied into internal outcomes. See [scheme vocabulary evidence](../../../docs/accreditation-scheme-vocabulary-20261025.md) and [versioned configuration](../../../config/accreditation-scheme-vocabularies-v1.json). Other scheme vocabularies and native persistence remain open.
    - [x] Run only affected tests on verified Python 3.15.1; keep native qualification distinct and export a sample portable identity graph. The current targeted run passed 18 tests and 2 subtests under repo-local Python 3.15.1 using offline uv with pytest 9.0.3 and `PYTHONPATH=.`; the bare virtual environment does not contain pytest. Local fictional graph, replay and native receipts remain separately identified.

## Phase 2 — Complete NSQHS sources and granular requirements

- [x] Delivery package 2 — NSQHS source baseline and native register (AC-03–05).
  - [x] Task AC-03: Establish the NSQHS source baseline. Input: EC-01/02 and source-capture receipts; output: dated complete-scope manifest. Source collection accounting completed 25 October; the separate FS-04 on-demand-flow gate remains open.
    - [x] Refresh the official resource-hub snapshot, selected publications and collection boundaries; retain historical/development identities separately.
    - [x] Account for every hub URL occurrence and all 81 previously unresolved collection rows with a scope rationale, exact URL, publication/edition identity and capture status.
    - [x] Reconcile the required 43 publication-page and 65 native-file denominators against source receipts, exact-byte CLI readback and SharePoint file-history labels; held filtered-search routes remain explicit and no required capture failed.
  - [x] Task AC-04: Populate complete normative requirements for the pinned May 2021 second edition. Input: exact retained source capture; output: source-ordered hierarchy and bidirectional source coverage ledger.
    - [x] Independently enumerate criteria, actions, lettered clauses, nested lists, notes, action-table pages and structural headings; distinguish structural from assessable nodes.
    - [x] Preserve publisher codes/order and exact locators. Full source prose remains in the pinned PDF under its CC BY-NC-ND / third-party rights boundary; topic summaries remain separately labelled.
    - [x] Reconcile eight standards, 29 criteria, 151 actions and 336 lettered clauses; explain the historical 148-action comparator and correct the earlier 31-criterion count.
    - [x] Verify every enumerated segment in both directions against the exact capture, resolve the 281-lead extraction omissions and the 8.13 overcapture, and retain source hashes and locators.
  - [x] Task AC-05: Qualify native requirement storage and navigation. Input: AC-04 manifest; output: usable complete NSQHS requirement register. Completed 25 October; source-to-register details and limits are in the linked native population report.
    - [x] Export the exact pre-change state, verify the assigned owner, prepare a conditional diff, apply compatible additive schema and read back the exact fields, choices and indexes.
    - [x] Persist 374 new nodes in bounded batches and conditionally update 159 existing rows; compare every expected key and source field, preserve human edits and prove zero-create replay.
    - [x] Verify forward and reverse SharePoint navigation, exact capture identity, inherited access, indexed query key sets and pagination at 533-node scale. Evidence: [native register population and qualification](../../../docs/nsqhs-native-register-population-20261025.md).

## Phase 3 — Useful accreditation evidence workflow

- [~] Delivery package 3 — bounded evidence workflow and snapshot (AC-06–07).
  - [~] Task AC-06: Deliver scoped cycle/evidence/assessment pilot. Input: AC-05; output: one bounded native technical case.
    - [x] Select the explicitly synthetic, non-personal technical scope and period, pin the May 2021 NSQHS edition through its requirement keys/captures, and preserve applicability as Unknown. The native context says no real service or person is represented and has no CycleKey; this is the bounded cycle-free technical pilot requested by the user, not an operational service assessment. See [native workflow pilot](../../../docs/nsqhs-native-evidence-assessment-pilot-20261025.md).
    - [x] Register one PPG and one non-policy evidence item using authoritative identities and exact versions; preserve access boundaries. The selected synthetic context has two exact PPG file-history versions (same bytes, distinct 1.0/2.0 identities), two Proposed links and two explicit Unknown assessments, alongside its synthetic non-policy evidence. A bounded text/locator screen identifies candidate relevance to parts of actions 6.02 and 6.05 while preserving Proposed/Unknown states. Fresh Catalogue metadata and the 12 October committee-packet register copy report the discharge procedure OVERDUE (review 2025-08); its current approved source remains unresolved. A renewed exact SharePoint query returned only this one matching Catalogue row and the already-known captured archive file; no additional candidate was found in those two targets. This bounded read is not a tenant-wide absence proof and does not resolve current approval/currency. See the updated [discharge procedure screen](../../../docs/accreditation-ac06-discharge-procedure-relevance-screen-20261026.md) and private `.local/accreditation-ac06-20261027/discharge-catalogue-exact-search.json`. The referenced Patient Identification procedure is listed IN DATE (review 2029-07); exact archive bytes, all three byte-identical OneDrive source identities, the SharePoint file-history version, and a text/locator screen for actions 6.05 and 6.06 are verified. The 12 October packet and current master register v1795.0 both record Patient Identification as IN DATE/Published 1 July 2026 with Chair/EDAH role attributions; the current register's Last Reviewed field ends at November 2024. The exact PDF's page-21 approval block has a blank signature, a self-referential supersession value, and no version 5.0 revision-history row. Approval/source authority remains unresolved. A public search located statewide QH-GDL-957 for diagnostic imaging, effective 13 November 2024 and reviewed 12 November 2027; this is separate from local [private local procedure identifier] and does not establish local version-5 approval (see the [Patient Identification procedure review](../../../docs/accreditation-ac06-patient-identification-procedure-review-20261027.md)). An authenticated SharePoint browser search by exact source ID returned no result in the Clinical Leadership site or organization search (search UI displayed a Restricted Search Banner); exact-title results included a historical signed v1.0 candidate on Final Evidence - ACHS Assessment, but opening it returned Access Denied and no content/metadata was read. This is not an absence proof or current v5.0 approval. Receipt: private `.local/accreditation-native-links-v1-20261026/ac06-patid-sharepoint-search-20261027.json`. A fresh Outlook All folders query for `hasattachments:yes "Patient Identification"` returned an empty message list; this is bounded search evidence only, not proof of mailbox-wide absence (see the procedure review). The current master register also repeats Standard 4 as IN DATE with Published blank and package returned for corrected signatures. See the current-register readback in the linked procedure screen and private `.local/accreditation-ac10-search-20261026/master-register-target-rows-20261027.json` receipt. See [the PPG identity extension](../../../docs/accreditation-ac06-ppg-identity-extension-20261026.md), [discharge content locator screen](../../../docs/accreditation-ac06-discharge-procedure-relevance-screen-20261026.md), and private `.local/accreditation-native-links-v1-20261026/` receipts. Restricted-principal and remaining acceptance checks remain open.
    - [x] Link evidence to multiple requirements with separate locator/rationale/scope/period/review states; verify forward/reverse navigation and no duplicate files. The synthetic non-policy evidence has two distinct Proposed mappings with exact evidence locators, separate rationales, scope/period and Unknown assessment states; forward/reverse queries resolve both requirement keys and source locators, page-size-one traversal is complete, unchanged replay creates no duplicate keys, and only one synthetic file was added. See [native workflow pilot](../../../docs/nsqhs-native-evidence-assessment-pilot-20261025.md).
    - [x] Exercise the native assessment narrative and guard against automatic acceptance. The mappings remain Proposed; a fresh assessment-list read returned zero rows before two Unknown assessments were explicitly created. The versioned narrative preserves the human-edit sentinel, and no score or accreditation decision was produced. See [native workflow pilot](../../../docs/nsqhs-native-evidence-assessment-pilot-20261025.md).
    - [~] Add a source-backed substantive finding, action owner/due date and external source outcome only in an authorized case. The current synthetic pilot contains none; the local AC-12 chain does not substitute for native records or an external decision.
    - [x] Bounded synthetic native workflow proof completed 25 October 2026: exact source/evidence versions, period, two non-substantive requirement links, explicit Unknown applicability/outcomes, navigation, versioned narrative-edit preservation and zero-write replay. See [pilot evidence](../../../docs/nsqhs-native-evidence-assessment-pilot-20261025.md). This technical proof does not close AC-06; the scoped PPG/service case and remaining review/finding/action-owner checks remain open.
  - [x] Task AC-07: Qualify change impact and frozen submissions. Input: AC-06; output: review leads and reproducible snapshot.
    - [x] Change a demonstration evidence version; deduplicate affected mapping leads and retain old mappings/assessment history. The synthetic fixture advanced from file version 1.0 to 2.0; native history retains 1.0 and both exact evidence-version rows remain. Two distinct mapping leads were derived, while prior mappings stayed Proposed on v1.0 and Unknown assessments plus the human-edit sentinel remained unchanged. Historical v1 bytes were not freshly downloaded after the write (direct `_vti_history` route returned 401); see [version-change evidence](../../../docs/nsqhs-native-evidence-version-change-20261025.md).
    - [x] Exercise future/draft edition and partial crosswalk; refuse automatic migration of acceptance or silent cycle baseline change. A local partial-crosswalk fixture preserves the selected review-context edition baseline and Unknown assessment, and validation rejects acceptance transfer. Native crosswalk persistence remains unqualified because the live draft edition still has no source-qualified target nodes; see [crosswalk contract check](../../../docs/accreditation-crosswalk-contract-20261025.md).
    - [x] Freeze exact requirement/evidence/mapping/assessment versions into a manifest; verify links and retained bytes after working records change. The selected-case manifest validates post-change native rows and retained evidence-version hashes. After renewed sign-in on 26 October, page-size-one CLI reads of the five exact lists returned 1 context, 2 evidence versions, 2 mappings, 2 assessments and 2 requirements; stable keys and saved snapshot fields all matched, mappings remained Proposed on evidence 1.0, and both assessments remained Unknown. Historical source v1.0 (native version ID [private receipt]) was retrieved through its exact SharePoint REST version endpoint, then copied into the isolated library and byte-verified (HTTP 200, PDF signature, 2,794,382 bytes and pinned SHA-256). Its bytes match the retained v2.0 capture while the native version identities remain distinct. The v1.0 capture-reference row was updated once conditionally; fresh readback confirms its link/hash, preserved item history and page-size-one terminal pagination with no duplicate keys. This completes the selected snapshot/source-history scope. The separate 533-node requirement-corpus recovery is recorded under AC-09; complete native file-history recovery across the wider source library remains open. See [snapshot evidence](../../../docs/nsqhs-native-evidence-snapshot-20261026.md) and [historical version read](../../../docs/nsqhs-ac07-historical-source-version-20261026.md).
    - [x] Evaluate existing pack output route under no-premium/no-Copilot constraint; verify actual output/edit preservation or record the specific unsupported capability. The existing manual attachment assembler and editable draft-prefill route remain available, but neither consumes the AC-07 snapshot or produces an integrated native evidence report. SharePoint structured forms need Copilot, content assembly needs pay-as-you-go/admin setup, and automated Word generation uses a Premium connector. No billing, licence or permission change was made; integration remains deferred. See [pack route assessment](../../../docs/nsqhs-native-evidence-pack-route-20261026.md).

## Phase 4 — PMAQ portability after the Clinical Care Standard and final recovery

- [~] Delivery package 4 — PMAQ design and recovery closeout (AC-08–09).
  - [~] Task AC-08: Prove PMAQ PGY1 design portability. Input: AC-19 accepted Clinical Care Standard example, shared contract and official AMC/PMAQ sources; output: sourced, non-personal PMAQ fixtures and onboarding checklist.
    - [~] Identify current AMC standards and PMAQ guides/forms/conditions; distinguish publisher, accreditor, framework edition and required source role. The 28 October source inventory identifies the AMC training-and-assessment, standards, requirements, and accreditor-assurance components; the MBA registration standard; PMAQ policy/process guides/forms; and the separate publisher/accreditor roles. Twenty-two exact AMC/MBA/PMAQ files are locally captured with hashes, response metadata, page counts or DOCX-container validation and embedded dates. The PMAQ policy approval page, MBA effective date, source-index classifications and guide-version limitation are recorded. The QH-IMP-476 v3.0 standard candidate's internal approval block conflicts with the current QH index's awaiting-approval status, so it remains unusable as operative criteria pending publisher resolution. Per-file approval/currentness and edition review, remaining term/change/conditions tools, and source-to-ledger qualification remain open. See [AC-08 PMAQ source inventory](../../../docs/accreditation-ac08-pmaq-source-inventory-20261028.md).
    - [ ] Model representative program/term scope and requirement hierarchy with original rating/condition vocabulary; retain PGY2 as future scope.
    - [ ] Reuse a fictional common evidence version across NSQHS and PMAQ with distinct mappings and no transferred applicability/acceptance.
    - [ ] Run hierarchy, identity, export/reimport and version-change checks; record differences requiring configuration or a justified core extension before live PMAQ rollout.
  - [~] Task AC-09: Qualify recovery/access and hand over. Input: selected native pilot and full requirement corpus; output: scoped acceptance evidence and next-scheme runbook.
    - [x] Export definitions, records, versions, relationships and capture manifests; reconstruct in a qualified recovery target and reconcile counts/keys/hashes. The complete 533-node May 2021 requirement manifest is now present in the separate, versioned `PPG NSQHS Recovery Requirements 20261025` list. Fresh exact-target readback found 533 unique rows over six pages, zero missing/source/record mismatches, all 533 nodes reachable from standards, 533 reverse capture references, and 526-candidate zero-write replay. A fresh owner-aware full-corpus preflight on 27 October again read all 533 recovery rows and 536 source rows over six pages; it found 533 unique expected keys, zero missing rows, zero source-field mismatches, zero recovery-field mismatches, and no schema incompatibilities. An independent local join against the pinned manifest reproduced the exact key, source-field and recovery-link results. It also re-hashed the exact 2,794,382-byte source capture to the pinned SHA-256. The operation preserved all seven pre-existing recovery rows, the seven rows reconciled after the earlier uncertain response, 519 subsequent create/readbacks, 22 prior item versions across the original 14-row baseline, five byte-verified legacy source links, source edition 2.0/capture hash, and inherited permissions. No schema additions were needed on final replay; the six additive recovery-only fields had already been applied and read back. The target inherits the same site's permissions and is not an independent security boundary; no authenticated restricted principal was tested. See [native access and recovery evidence](../../../docs/nsqhs-native-access-isolated-recovery-20261025.md) and the private preflight/write receipts under `.local/accreditation-native-links-v1-20261026/`.
    - [x] Bounded native access and recovery proof completed for the original synthetic NSQHS pilot on 25 October 2026, then extended on 26 October to recover narrative SharePoint versions 1.0–3.0, one synthetic improvement traceability case, selected NSQHS source capture versions 1.0 and 2.0, and the PPG identity/version extension. The PPG recovery includes exact source file versions 1.0/2.0 and hashes, the Standard 6 → criteria 19/20 → actions 6.02/6.05 source slice, two Proposed mappings and two Unknown assessments. Two optional text fields were added to the recovery requirements list so codes and parent keys could be preserved; the native requirement register was unchanged. Page-size-one traversal, reverse evidence queries, exact byte hashes, zero-write replay and preservation of all pre-existing recovery rows were read back. The earlier stale conditional conflict returned HTTP 412 and preserved the human-edit sentinel. The separate 533-node NSQHS requirement-corpus recovery is qualified in the preceding substep and was freshly reconciled on 27 October. This selected-case extension does not establish complete native file-history recovery across the wider source library. No authenticated restricted-user principal was tested; the recovery target inherits the same site's access boundary. See [native access and isolated recovery evidence](../../../docs/nsqhs-native-access-isolated-recovery-20261025.md), [26 October recovery extension](../../../docs/accreditation-native-workflow-recovery-20261026.md), and [historical version read](../../../docs/nsqhs-ac07-historical-source-version-20261026.md).
    - [x] Refresh the exact SharePoint route using the retained Toolkit client. After the 27 October AADSTS70043 sign-in-frequency expiry, the same-client qualified form_post renewal completed with identity metadata matching the pinned account/app/tenant. The subsequent exact read verified identity and returned Catalogue native item ID [private receipt], source ID [private policy source ID; see .local receipt] (OVERDUE), archive file version 2.0 and prior version 1.0; both file versions have SHA-256 `6e3c6252…dda01d`. This requalifies read access only; it does not establish current approval/currency or restricted-principal access. See private receipts `.local/cloud-observation-20261024/renewal-20261027/status.json` and `.local/accreditation-ac06-20261027/fresh-sharepoint-read-repeat-20261027.json`.
    - [~] Exercise interrupted writes, conditional conflicts, denied evidence access and missing source; verify no restricted-title/snippet leakage in shared views. Native evidence includes reconciliation after an uncertain batch response, a stale `If-Match` HTTP 412 that preserved the human-edit sentinel, anonymous HTTP 403 probes whose bodies were not read, and an exact read-only query of `PPG Evidence Versions` for a deliberately absent stable key. The missing-key query returned zero rows while selecting only item ID and key; the four-row list inventory reconciled with pagination. A fresh internal-browser read of the same list rendered four rows; its built-in filter pane exposes only Title, so no key-level UI query was performed. The rendered Site Pages view contained no NSQHS/accreditation/assessment/evidence title among 29 rows, but this is not a complete app inventory. The repository's 0.1.0.0 solution export has 38 manifest-matched component files in `Other/` and `Workflows/`, with no Canvas App or web-page artifacts. A renewed exact-environment PAC inventory returned 301 Canvas App rows over terminal pagination and 774 model-driven rows; one model-driven app ID is duplicated. Exact native metadata and signed-in maker-portal inspection of the sole NSQHS-labelled app found no configured app pages or app data; the Play attempt failed with `0x80050016` (“You don’t have permissions for these records or something may be wrong with the site map”), which does not distinguish access from site-map cause. A fresh BrowserOS internal-browser read loaded this exact maker editor without sign-in; its Pages canvas remains empty, “In your app” has no data rows, and searching “NSQHS” in “In your environment” returned no matches. This is only app-scoped UI evidence, not an exhaustive environment inventory. The candidate does not demonstrate the connected workflow. Power Pages PAC enumeration is denied by missing `prvReadpowerpagesite`; the signed-in maker portal's All Websites view showed “No websites yet” in the selected environment, but this does not establish environment-wide or tenant-wide absence. Receipts: `.local/accreditation-ac09-20261027/power-pages-maker-portal-ui-readback.json` and `.local/accreditation-ac09-20261027/power-apps-app-editor-ui-readback-20261027.json`. No app, record or permission changed. The local AC-12 view checks access before resolving a key; inaccessible and absent keys produce the same generic result without title/snippet/reverse links. The focused Python 3.15.1 suite passes 13 tests. Authenticated restricted-principal/shared-view behavior, native missing-artifact presentation, authoritative Power Pages inventory, and exhaustive write-interruption boundaries remain open; see [AC-09 reconciliation](../../../docs/accreditation-ac09-acceptance-reconciliation-20261027.md) and private receipts under `.local/accreditation-ac09-20261027/`.
    - [~] Recheck launch from the authenticated maker editor and separate sign-in from app runtime. The exact app editor loaded without a sign-in prompt, but Play returned `0x80050016` with the ambiguous message “You don’t have permissions to these records or something may be wrong with the site map.” The current read confirms the maker session works; it does not distinguish app access from site-map configuration. No retry or write was made. Receipt: `.local/accreditation-ac09-20261027/power-apps-app-play-attempt-20261027T040204Z.json`.
    - [~] Extend recovery for the AC-15 request/response chain. A fresh owner- and identity-qualified read captured the synthetic expectation, open request, and assignment/late-receipt events with stable-key links to the exact requirement, Proposed mapping, evidence version 1.0, and Unknown assessment. A sanitized JSON delta was uploaded create-only to the existing versioned recovery artifact library and downloaded byte-for-byte with SHA-256 `1343877b2df32226bcfcb9926992c827c093c6c8048ac09e4f7aa5ee61bf808f` (13,136 bytes); the library count increased 5→6 with inherited permissions unchanged and no existing native record modified. The structured rows were subsequently restored into additive recovery Lists. On 28 October, `m365 status` confirmed the pinned CLI identity and an exact-target `m365 spo listitem list` read confirmed one expectation (`expectation:nsqhs-tech-pilot-20261025:action-1.01:synthetic-v1`), one open request (`request:nsqhs-tech-pilot-20261025:action-1.01:response-v1`), and two linked events (`event:nsqhs-tech-pilot-20261025:request-assigned-v1`, `event:nsqhs-tech-pilot-20261025:response-received-v1`) in recovery lists `PRIVATE-NATIVE-BINDING-0092`, `PRIVATE-NATIVE-BINDING-0114`, and `PRIVATE-NATIVE-BINDING-0116`, respectively. The latest CLI readback receipt is `.local/accreditation-ac13-native-20261027/ac15-recovery-current-readback-20261028.json`; it records the pinned account and exact list state, and notes that the earlier exact-site owner proof remains the available `IsSiteAdmin` evidence. Existing list-item IDs are local to their respective Lists and are not portable between source and recovery Lists. The recovery remains additive; the request is open, receipt is metadata only, and no human review, acceptance or closure was added. Restricted-principal behavior remains untested. See the [AC-09 reconciliation](../../../docs/accreditation-ac09-acceptance-reconciliation-20261027.md) and [AC-15 structured recovery record](../../../docs/accreditation-ac15-structured-recovery-20261027.md); prior private receipts include `.local/accreditation-ac13-native-20261027/current-case-pack-preflight-20261027.json` and `ac15-pack-upload-receipt-20261027.json`.
    - [x] Reconcile each acceptance criterion to local/native/runtime proof; separately report source completeness, requirement completeness, evidence coverage and human readiness. See [AC-09 acceptance reconciliation](../../../docs/accreditation-ac09-acceptance-reconciliation-20261027.md). Authenticated restricted-principal access, native shared-view/missing-artifact presentation, exhaustive interrupted-write boundaries, and human acceptance remain open.
    - [x] Update track/registry/handoff and document scheme onboarding plus deferred live PMAQ implementation; retain unresolved work without declaring universal abstraction complete. The [next-scheme onboarding runbook](../../../docs/accreditation-next-scheme-onboarding-20261027.md) records entry conditions, source/identity qualification, bounded native population, review/evidence states, and access/recovery gates. The registry remains `in_progress` and points to this plan; the active handoff names the remaining human/access blockers and ordered next work. AC-09 remains partial until the open tests in its preceding item are qualified.

## Refinement tasks — execute by dependencies, not numerical order

Use [M365 delivery and sequencing](m365-delivery.md). AC-10 belongs with Phase 1;
AC-11/12 with the NSQHS pilot; AC-13 follows pilot records; AC-16–19 deliver NSQHS acceptance then one Clinical Care Standard before AC-08 PMAQ. AC-14/15 follow reliable
records and PMAQ design proof. AC-09 is final consolidated closeout.

- [~] Delivery package 5 — native workflow refinements (AC-10–13).
  - [~] Task AC-10: Qualify foundation refinements. Input: AC-01/02; output: compatible schema/fixtures for expectations, currency, accountability and scoped reuse.
    - [x] Map official guidance sources to the 151 May 2021 action identities with exact capture IDs, hashes, page locators, and native requirement/capture lookups. The 2017 workbook contributes 148 pointers and the infection-prevention addendum contributes 19, with 16 overlapping. Edition equivalence is not asserted and examples remain optional. Native SharePoint population and 167-row exact readback, pagination, reverse queries, and unchanged replay are recorded in [locator reconciliation](../../../docs/accreditation-guidance-locator-reconciliation-20261026.md) and [native guidance references](../../../docs/accreditation-native-guidance-references-20261026.md).
    - [~] Find and bind any authorized local accreditation evidence expectation with its accountable operational owner. OneDrive contains an ELC brief marked “For decision” with a blank outcome field. The renewed CLI read found May and June 2026 ELC Operational minutes: ELC supported proposed Standard 4 medication-governance changes; the June item is marked an ELC action, records unsigned/inconsistently governed procedures and unclear ownership, and names the A/Director Clinical Governance as the historical Responsible Officer. This supports a bounded local governance concern and historical accountability, but not an approved evidence set, closure, due date, or current role validity. A fresh read-only review found the Medication Safety Committee ToR's monthly/annual evidence products and Chair role. The ToR's approval fields are blank, and the latest minutes in the exact October folder state that policy/procedure endorsement boundaries will be clarified in a ToR review; current authority therefore remains unresolved. A 27 October exact-folder re-read found no later committee minutes or approved v5 ToR; the packet's current Standard 4 register row gives a Committee-chair custodian, CE authoriser, EDMS hierarchy and blank Published field, with a comment that the package was returned for corrected signatures. The separate current master register at SharePoint version 1795.0, modified 23 October, repeats that Standard 4 row and the returned-signatures comment. The exact Catalogue row and linked archive file history were read; their native IDs are retained in the private version/hash receipts. SharePoint file v1.0/v2.0 and both OneDrive source copies are byte-identical copies of internal policy edition 3.0 effective August 2024/review July 2026. Its approval page has a blank signature cell and no digital signature; the catalogue ID says V3.0-0626/review 2027-06 and the master register says returned for corrected signatures. This does not provide the current approved policy source or resolve the current ToR/owner; see the linked follow-up and private version/hash receipts. It also records Patient Identification as in date/Published 1 July 2026 while Last Reviewed ends at November 2024, and Discharge Summary remains overdue. This newer register readback supplies no separate approval, current ToR decision or owner record; see the linked 27 October follow-up and filtered-row receipt. The September action register's ToR action concerns the separate Drugs and Therapeutics Management Committee and does not close the Medication Safety Committee review. The saved M365 CLI application's Mail.Read denial is scoped to that CLI client; a targeted Outlook search found a later commented ToR attachment supplied for review, but no approval evidence. A fresh read in the already-authenticated internal browser confirmed the same 18 September message's exact attachment; no attachment bytes were downloaded and no mailbox state changed. A 28 October folder-scoped M365 CLI search of the exact OneDrive Downloads folder for “Medication Safety Committee ToR” returned seven indexed hits, all unrelated archive, research, or email-export filenames; none was a direct approved ToR. A second “Medication Safety Committee June 2026” search returned seven items, chiefly unrelated archives and review exports. No file content was downloaded and these indexed search results do not establish absence or current approval. Private metadata-only receipt: `.local/accreditation-ac10-search-20261028/onedrive-downloads-search.json`. Keep AC-10 open and do not create a request until current expectation/owner or an authorized unknown-owner disposition is resolved. A direct, bounded read of the separate ELC Strategic branch covered the May–July 2026 strategic minutes and outstanding-actions workbook; none contained NSQHS, Standard 4, or medication terms. This does not establish absence elsewhere. A complete identity-qualified read of the exact ELC Operational subtree enumerated four month folders and six April–July minutes files, each at version 1.0 with no prior versions; all six current hashes audit clean. A fresh 28 October exact-root CLI read returned the same four immediate folders (April 1 child, May 1, June 3, July 1), each last modified 24 August; no August–October month folder exists under this root. April/May records say ToRs and membership were being updated; 15 June says the Standard 4 Committee convened under revised ToR; 22 July records committee activity but no ToR approval or closure of the September boundary review. The root recheck is bounded metadata evidence, not absence across other locations; no existing minute was reread or changed. This strengthens the local governance timeline but does not establish current approval/authority or an accountable operational owner. See private `.local/accreditation-ac10-search-20261027/elc-operational-folder-inventory/` and `.local/accreditation-ac10-search-20261028/elc-operational-root-refresh-20261028.json`. The official workbook examples remain optional. See [expectation provenance](../../../docs/accreditation-evidence-expectation-provenance-20261025.md) and [26 October source follow-up](../../../docs/accreditation-evidence-expectation-followup-20261026.md), updated 27 October with a fresh exact-folder read and live mailbox recheck; private Outlook recheck: `.local/accreditation-ac10-search-20261027/outlook-live-ui-recheck-20261027.json`.
    - [~] Reconcile SharePoint-discovered ToR candidate. The captured Medication Safety Committee ToR is approved edition 3.0 (version-control date 5 September 2025; approval date 12 September 2025), with retained native file versions 1.0 and 2.0. Identity-qualified M365 CLI reads and downloads establish that version 1.0 (history ID 512) and current version 2.0 are each 339,764 bytes and have identical SHA-256 b3d20f9a54014af349b6824caa30a2b53aaac82a2202488c77d0b1bae36bb724, matching the captured-source hash; no native version changed. Edition/currency/replacement/authority fields are blank; the exact QHEPS URL returns 403. Treat this as an approved historical candidate only; fresh exact ToR-review search returned no results, and the first broad 2026 search page exposed no newer outcome. A focused read of the shared September 2026 action register confirmed its only ToR action is for the separate Drugs and Therapeutics Management Committee and does not resolve this committee's review. Currentness after the boundary review and present evidence-owner role remain unresolved; these bounded searches do not prove absence. See [28 October reconciliation](../../../docs/accreditation-evidence-expectation-followup-20261026.md#28-october-sharepoint-tor-candidate-reconciliation-20261028) and private `.local/accreditation-ac10-search-20261028/sharepoint-tor-ui/observation.json`.
    - [~] Check the authenticated Outlook record for the 8 October Accreditation Committee inaugural meeting. The 1 October update repeats the organisation-level remit for readiness, risks, evidence management and escalation, with a proposed bi-monthly cycle from November. The retained ToR attachment had unresolved approval placeholders on prior preview, and this invitation supplies no minutes or later endorsement. It does not establish current Medication Safety ToR edition or operational ownership. See [28 October invite follow-up](../../../docs/accreditation-evidence-expectation-followup-20261026.md#28-october-inaugural-meeting-invite-follow-up). AC-10 remains open.
    - [x] Reconcile the whole-OneDrive `ELC minutes for CMO.zip` hit before treating it as new source evidence. Exact OneDrive file history contains only version 1.0; its 1,368,803-byte archive passed integrity checks. Four May–July Operational DOCX copies have the same normalized body paragraphs as the exact SharePoint file-version-1.0 copies, despite package-byte differences. Three Strategic minutes contain no relevant Medication Safety Committee/Standard 4 ToR authority; the one ToR reference is for the separate Innovation Advisory Committee. No approved current ToR or current operational owner was found; no upload/native write occurred. See private `.local/accreditation-ac10-search-20261028/elc-minutes-archive/content-reconciliation.json` and [the expectation follow-up](../../../docs/accreditation-evidence-expectation-followup-20261026.md). AC-10 remains open.
    - [x] Define observation period, review-by rules, limitations and scoped sufficiency judgements independently of source/capture dates in the local refinement contract; due review remains a cue and does not change outcome.
    - [x] Bind fictional owner, custodian and delegate records to role identity references and effective periods, and represent unknown ownership with a reason but no identity. The focused fixture test also rejects a fabricated identity; 15 tests passed on repo-local Python 3.15.1 with the offline pytest 9.0.3 overlay. The technical writer's nested Owners-group membership qualifies only the CLI route; operational case accountability and real evidence owner/custodian/delegate remain open.
    - [x] Exercise fictional organisation-wide evidence across two service scopes with applicable, supplementary evidence needed and unknown states; every destination uses an explicit mapping and no inheritance is inferred.
    - [~] Validate the additive/no-rewrite migration invariant and focused fixtures for stale evidence, missing owner, scope/version mismatch and versioned local expectation changes. The local AC-10/01/02 suite passes 33 tests and 2 subtests on Python 3.15.1. Fresh CLI readback now verifies 38 fields across the two additive expectation/responsibility lists, three exact lookups on the new lists plus the additive request-list lookup; all 102 pre-existing request fields are unchanged. Index counts are 7/7/13, all three lists remain empty and inherit permissions, and versioning is enabled. Fresh exact-target readback confirms the pinned CLI account is an owner/member of the linked Microsoft 365 Unified Owners group and can read the expectation list. The SharePoint current-user endpoint now reports `IsSiteAdmin=true`, unlike an earlier route-specific `false`; a direct-user-only Owners-group check omitted the nested group. No ACL changed; retain this as a scoped discrepancy alongside the guarded SDK HTTP 403. AC-10 still needs an approved source-backed local expectation and current operational accountability. See [AC-10 refinement evidence](../../../docs/accreditation-evidence-refinements-20261026.md) and [native schema evidence](../../../docs/accreditation-native-schema-20261026.md).
  - [~] Task AC-11: Deliver narratives and evidence requests. Input: AC-06/10; output: one usable NSQHS request-to-reviewed-evidence case. Local fictional request/response lifecycle, exact-version linkage, owner/delegate view, reassignment history and replay contract are implemented. Native versioned request/event/narrative lists, 50 contract fields and nine native lookup relationships are qualified. One synthetic narrative now has exact lookup readback, reverse query, version history, stale-ETag conflict rejection and unchanged replay. A synthetic request tied to the exact expectation, assessment, requirement and context now has a technical owner role, due date, assignment history and a late response linked to exact evidence version 1.0; replay found no duplicates and preserved Unknown/Proposed states and the human-edit sentinel. It remains receipt-only, open, unreviewed and unaccepted; no operational person is assigned. A read-only alert audit found no legacy SharePoint alert or modern `GetAllRules` result for the exact request list, and no request-list reference in the 37 inspected PPG flow definitions. Power Automate list/detail reads still disagree on failure-alert subscriptions, SharePoint sign-off remains enabled, and the maker Settings pane exposes no account-wide failure-notification preference; separate tenant/admin controls and recipient delivery remain unexamined. Reviewed evidence, reassignment, full alert-path qualification and human role binding remain open. The CLI writer role is confirmed through the nested Owners group. A fresh 27 October exact-target read expanded all populated context/assessment/requirement/expectation lookups on the request, request/mapping/evidence lookups on the events, and links on the narrative/improvement cases; representative reverse queries returned the expected stable keys. Six configured lookup relationships remain without populated values or records and were not simulated. See [request contract](../../../docs/accreditation-evidence-requests-20261026.md), [native schema evidence](../../../docs/accreditation-native-schema-20261026.md), [native narrative pilot](../../../docs/accreditation-native-narrative-pilot-20261026.md), [query/response pilot](../../../docs/accreditation-ac15-query-response-20261027.md), and [request alert-path audit](../../../docs/accreditation-request-alert-audit-20261026.md).
    - [x] Add an editable versioned narrative with exact evidence citations and gaps; verify edit preservation. The technical narrative has version 2.0 superseding 1.0, exact source/evidence citations, explicit gaps and Unknown assessment state. SharePoint history retains 1.0–3.0, the edit sentinel survives replay, stale ETag returns 412, and reverse requirement navigation returns one item. No independent reviewer judgement is implied.
    - [~] Create a request tied to an expectation/assessment, responsible role and due date; expose personal/delegate work views without sending messages. The synthetic native request links its exact expectation/assessment/context/requirement and due date, with only a technical role assigned. Exact-key list views are native; person-specific delegation and operational role binding remain open.
    - [~] Attach response evidence by identity/version and distinguish received, reviewed and accepted; exercise overdue and reassigned cases. A late synthetic receipt links exact evidence file-history version 1.0 and distinguishes received from reviewed/accepted; the request remains open. Native reassignment and human review/acceptance remain unproved.
    - [~] Replay the request/update and prove no duplicates or lost responses; inspect all direct/indirect alert paths before native use. Stable-key reconciliation found exactly one request and two append-history events, zero duplicate rows, and preserved the existing assessment edit sentinel, mapping rationale/state and both evidence versions; read-only replay made no writes. The exact request list, SharePoint alerts and 37 PPG flow definitions had no matching request-specific route. Failure-alert subscription reads disagree, sign-off remains enabled, and tenant-level notification preferences are unexamined; full alert qualification remains open. See the [query/response pilot](../../../docs/accreditation-ac15-query-response-20261027.md) and [request alert-path audit](../../../docs/accreditation-request-alert-audit-20261026.md).
  - [~] Task AC-12: Demonstrate practice-to-improvement traceability. Input: AC-06/11; output: linked non-policy evidence chain. Fictional local chain is implemented and tested. One native synthetic technical traceability case now resolves its context, assessment, requirement, and evidence-version lookups; reverse requirement/evidence queries return the exact row, pagination reaches a terminal empty page, and recovery preserves `EffectivenessOutcome=unknown`. It has no actual practice observation, action owner, baseline/follow-up measurement, or human effectiveness judgement. Operational evidence, restricted-principal readback, and the remaining workflow remain open. See [practice-improvement contract](../../../docs/accreditation-practice-improvement-20261026.md), [native schema evidence](../../../docs/accreditation-native-schema-20261026.md), and [26 October recovery extension](../../../docs/accreditation-native-workflow-recovery-20261026.md).
    - [x] Register fictional audit/observation/interview evidence with method, date, sample, limitations and source access classification. The local fixture records an exact evidence version, observation method/date/sample/limitations and access class; `tests/test_accreditation_improvement.py` covers missing metadata and locator refusal. 11 focused tests passed on Python 3.15.1 with offline pytest 9.0.3.
    - [x] Link a finding to a requirement, improvement action, owner/due date and follow-up measurement using existing action records where possible. The local contract references an existing action by source/type/key/version and retains owner/due fields without creating a duplicate action; the focused suite covers the exact chain.
    - [x] Preserve baseline and follow-up results; record a human effectiveness judgement rather than inferring success from task closure. Local measures retain periods, indicator version, numerator/denominator and limitations; the human judgement is inconclusive and does not alter assessment. The focused suite confirms action completion cannot determine effectiveness automatically.
    - [x] Verify the fictional local contract's reverse navigation, scoped reuse and restricted-view behavior without exposing titles, snippets or reverse links. The contract test confirms a generic restricted state and explicit target mapping; 11 focused tests passed on Python 3.15.1 with offline pytest 9.0.3.
    - [~] Verify native authenticated restricted-principal behavior without exposing protected titles or snippets. The current recovery target inherits the same site boundary; anonymous file requests returned 403, but an authenticated nonmember has not been tested. See [recovery limits](../../../docs/accreditation-native-workflow-recovery-20261026.md).
  - [~] Task AC-13: Track external decisions and changes. Input: AC-06/07; output: source-backed decision/condition/change records distinct from readiness. Fictional local lifecycle passes. Native decision and decision-event schemas and three lookup relationships are qualified, while source-backed record content, decision-issuer authority, conflict handling and recovery remain open. No external decision record has been created. See [decision contract](../../../docs/accreditation-decisions-and-changes-20261026.md) and [native schema evidence](../../../docs/accreditation-native-schema-20261026.md).
    - [x] Model award/decision issuer, exact source, scope, dates and conditions; preserve superseded decisions and original outcome vocabulary in the fictional local fixture. The contract requires exact source version/locator, issuer authority, scope, interval and outcome, and validates retained supersession. 14 focused decision/change tests passed on Python 3.15.1 with offline pytest 9.0.3.
    - [x] Link condition response deadlines/actions/evidence to decision history; completing an internal action must not clear an external condition automatically. The fixture keeps the condition outstanding after the referenced action completes; the focused tests pass.
    - [x] Exercise a fictional proposed service/program/term change with impact review and notification determination, submission reference and external response states. The local change has a human impact/notification determination, remains not submitted and has no external response; the focused tests pass.
    - [x] Verify the local contract cannot infer external submission, approval or accreditation status. It rejects a claimed submission and keeps notifications disabled; the focused tests pass.
    - [~] Extend the chain to AC-08 PMAQ fixtures after AC-19 and qualify native source-backed records, issuer authority, conflict handling and recovery; none is established by this local fixture.
- [~] Delivery package 6 — views and assessment workspace (AC-14–15).
  - [~] Task AC-14: Deliver continuous-readiness views. Input: AC-11–13 reliable pilot and AC-08 shape check; output: reconciled SharePoint views.
    - [x] Define separate denominators for missing evidence, stale evidence, pending mappings, unknown applicability, overdue actions and outstanding conditions. The additive [AC-14 denominator contract](ac14-denominator-contract.md) specifies stable-key numerators, scoped denominators, explicit exclusions, zero-denominator handling, pagination/privacy limits and prohibits a universal readiness score. The contract is design-only; separate owner-read receipts record dated counts without making them automatic or dynamic.
    - [x] Provision indexed filtered Lists views and accessible formatting with source period/refresh time; avoid a universal compliance percentage. Seven additive, paged exact-key List web parts are in the draft and each filter uses an indexed stable key. A full authenticated scroll read confirms all seven views and every selected stable key render; the requirements view links to exact source captures. The static freshness note records the point-in-time source/refresh check and warns that rows may be stale. No readiness percentage is shown. Dynamic stale detection and denominator counts remain under the separate reconciliation subtask. See [AC-14 row reconciliation](../../../docs/accreditation-ac14-view-row-reconciliation-20261027.md) and private readbacks `.local/accreditation-ac13-native-20261027/view-query-row-reconciliation-v4-20261027.json` and `.local/accreditation-ac13-native-20261027/browser-full-page-view-render-20261027.json`.
    - [~] Reconcile page-view row counts against scoped source records, pagination, exclusions and restricted records; show stale refresh explicitly. The 27 October 23:17 AEST continuation refreshed the indexed public-view queries: mappings, assessments, requirements and evidence now cover all four selected context keys; the context, request and event views remain 1, 1 and 2 rows. A fresh 28 October owner-read CLI reconciliation verified all seven views, 20 exact stable-key rows, indexed filters, terminal pagination and inherited permissions. The separate denominator read returned missing-evidence candidate 0/0, stale source currency 2/2 PPG mappings, Proposed mappings 4/4, Unknown applicability 4/4, overdue actions 0/0 and known outstanding conditions 0/0; no score or decision was inferred. The draft was version 0.18 with the six owner-read metrics, all three recovery-list links and the frozen snapshot-file link. At 09:04 AEST, after fresh terminal-paginated reads of all seven views (20 exact stable keys) and all six denominators, a conditional MERGE changed only the static marker; HTTP 204 advanced the draft once to v0.19, ETag 40. Native readback and a fresh internal-browser render confirm all six values, all seven List bindings, recovery links and snapshot link; no list rows, permissions or source versions changed. Restricted-principal behavior and continuous/dynamic refresh remain open; do not claim AC-14 complete. See [AC-14 row reconciliation](../../../docs/accreditation-ac14-view-row-reconciliation-20261027.md), [AC-15 recovery record](../../../docs/accreditation-ac15-structured-recovery-20261027.md), and private receipts under `.local/accreditation-ac13-native-20261028/`.
    - [x] Execute a bounded runtime refresh with exact post-write readback, then restore the flow to Stopped. The first recurrence after one-time activation completed successfully (63/68 actions succeeded, five expected branch skips, zero failures); 12 selected-context reads returned terminal results without continuation links. The conditional MERGE moved Site Pages item PRIVATE-PILOT-PAGE-ROW from v0.21/ETag 42 to v0.22/ETag 43; only the freshness-minute string changed. Later manual runs exposed and fixed an HTML-encoding mismatch in the no-change comparator; after the correction, one same-minute replay executed `No_Change` and skipped the MERGE at v0.26/ETag 47. A stale-ETag conditional request independently returned 412 without changing its page preimage. See [runtime reconciliation](../../../docs/accreditation-ac14-view-row-reconciliation-20261027.md#ac-14-bounded-runtime-readback--28-october-2026) and the private mode-0600 receipts under `.local/accreditation-ac13-native-20261028/`.
    - [x] Prove stale-ETag refusal and unchanged replay. The stale `,42` token against item PRIVATE-PILOT-PAGE-ROW's live `,43` ETag returned HTTP 412 and preserved the page; after fixing `Refresh_Block` to emit SharePoint's encoded time colon, the exact candidate matched the current canvas and a same-minute replay skipped its conditional MERGE. The flow was Stopped after each check. This does not qualify a concurrent-writer race, natural-schedule reliability, isolated recovery, restricted-principal behavior or ordinary-user acceptance. See [the AC-14 reconciliation](../../../docs/accreditation-ac14-view-row-reconciliation-20261027.md#ac-14-unchanged-replay-review-and-correction--28-october-2026).
    - [x] Disposition optional Excel/Power BI/Planner/Teams enhancements. Current decision is to defer all four: no bounded benefit justifies another reporting/access surface, exact audience entitlements and data-access behavior remain unqualified, and actions must not acquire duplicate truth or incidental notifications. SharePoint Lists remain the native source/fallback, with AC-05 query/navigation proof and AC-09 list-render evidence; this does not qualify AC-14 views or restricted-row behavior. See [the optional-capability disposition](ac14-optional-capability-disposition.md). Reopen only for an exact use case and entitlement/access readback.
  - [~] Task AC-15: Qualify assessment workspace. Input: AC-07/14; output: bounded internal assessment page and query-to-response example.
    - [~] Assemble requirement navigation, contacts, evidence index and frozen manifest using existing SharePoint page/list capabilities. The draft `NSQHS-Technical-Pilot.aspx` renders the synthetic context, all four Proposed mappings, four Unknown assessments, all four retained evidence versions, four selected requirements with capture links, and the request/response views. Its panels state that no operational contact/person-owner/reviewer/delegate is assigned and summarize the frozen AC-07 manifest hash and record counts; `nativeRecoveryQualified=false` remains an at-freeze value. The frozen manifest has a byte-identical SharePoint file copy at version 1.0 and is now linked from the unpublished draft. After a separate HTTP 423 conflict, a fresh read confirmed the lock cleared; a new conditional MERGE returned HTTP 204 and advanced the page once from v0.17 to v0.18; a separate 09:04 AEST conditional MERGE updated only the stale static freshness marker, advancing to v0.19 (ETag 40) after fresh view and denominator readback. Native readback and authenticated in-app browser rendering confirm the snapshot link/hash, current six metrics, three recovery-list links, all seven List views, both text controls, and Draft/unpublished state. No list rows, permissions or file versions changed. The first post-write verifier checked metrics in the wrong text control; a corrected read-only verifier passes all six checks. Ordinary-user/restricted access remains untested. See [the AC-15 query/response note](../../../docs/accreditation-ac15-query-response-20261027.md), [structured recovery evidence](../../../docs/accreditation-ac15-structured-recovery-20261027.md), [AC-14 rendered reconciliation](../../../docs/accreditation-ac14-view-row-reconciliation-20261027.md), the [native snapshot evidence](../../../docs/nsqhs-native-evidence-snapshot-20261026.md), and private receipts under `.local/accreditation-ac15-manifest-page-20261028/attempt3/`.
    - [x] Add query owner/due date, exact response evidence versions and closure state; verify replay and late-response handling. One synthetic request now links to the exact requirement, expectation, context and Unknown assessment, names only a technical-pilot owner role, and carries requested/due dates. Assignment and late-response events link the exact Proposed mapping and evidence file-history version 1.0; the request remains open with no human review, acceptance or closure. Fresh stable-key reconciliation found exactly one request, one expectation and two events, zero duplicate rows, and preserved the assessment edit sentinel, mapping rationale, Unknown assessment and both evidence versions. Replay was read-only. The draft UI visibly renders the synthetic assignment/receipt history and explicit open/unknown semantics. See the sanitized [AC-15 query/response record](../../../docs/accreditation-ac15-query-response-20261027.md) and private receipts `.local/accreditation-ac13-native-20261027/query-response-pilot-reconciliation-v2.json` and `pilot-page-readback-20261027T115525Z.json`.
    - [x] Reconcile current frozen-snapshot and request-chain links on the assessment draft. A 28 October 15:53 AEST authenticated browser read confirms the current Draft page renders the versioned snapshot file link and all three selected recovery-list links; this supersedes the earlier observation that the snapshot link was absent. The page's 14:34 AEST marker is static and no linked-object click-through, fresh denominator read, ordinary-user access, restricted-principal access, or publish was performed. Private mode-0600 receipt `.local/accreditation-ac15-observation-20261028/rendered-draft-link-reconciliation-20261028T0553Z.json` (SHA-256 `eb92f0154a3b40a35e2b0846e69c95c61c66428a55cdccfd09db86282b480467`). See [AC-15 current draft-link reconciliation](../../../docs/accreditation-ac15-query-response-20261027.md#current-draft-link-reconciliation--28-october-2026-1553-aest).
    - [x] Follow the three request-chain recovery-list links from the draft. The existing authenticated owner session opened the expectation, request, and event list pages and rendered 1, 1, and 2 synthetic rows respectively. Direct browser navigation to the snapshot file URL returned `net::ERR_ABORTED`; a download handoff is possible but unconfirmed, so this is not treated as a broken-link result. Prior qualified-CLI byte verification remains the file evidence. This owner-session title-level check does not prove restricted-principal access or replace exact-key CLI reads. Private mode-0600 receipt `.local/accreditation-ac15-observation-20261028/recovery-link-target-browser-readback-20261028T0555Z.json` (SHA-256 `eb691469b05d3d3da32a82f838ddc7d1df1351fc5f866f0e2ed0bcd4e5c76b23`).
    - [~] Test operator access, broken/changed links and restricted evidence; any external assessor access remains separately scoped and is not enabled by this task. A fresh exact-key read for actions 1.01 and 1.02 confirms both point to the pinned May 2021 edition, exact capture key, and page-10 URI. The linked SharePoint file exists at version 2.0; an authenticated byte read returned 2,794,382 bytes with the pinned capture SHA-256, proving the current source target resolves and its bytes match. The internal browser reached the exact PDF URL but rendered a blank canvas, so visual page-number rendering is unverified. This is current-owner link-integrity evidence only; it does not test ordinary-user or authenticated restricted-principal access. Receipt: `.local/accreditation-ac13-native-20261027/ac15-source-link-byte-readback-20261027T1204Z.json`.
    - [x] Check anonymous access to the selected recovery surfaces without reading protected content. Unauthenticated bounded GETs to the three exact recovery-list item endpoints and frozen-snapshot JSON URL returned HTTP 403; response bodies were discarded and no protected titles or snippets were read. This is anonymous-denial evidence only and does not qualify an ordinary operator or authenticated restricted principal. Private mode-0600 receipt `.local/accreditation-ac15-observation-20261028/anonymous-boundary-readback-20261028T0555Z.json` (SHA-256 `2108e7cd24a7a3d820a424889157a55a458f1055f1375861e8cf512765b3dc66`).
    - [~] Verify snapshot/pack output, restore the selected request chain and include receipts in AC-09 closeout. The sanitized JSON pack remains byte-verified in the versioned recovery artifact library. Later the same day, three additive versioned Lists were created through the qualified M365 CLI route, their 66 contract/lookup fields were read back, and one expectation, one request and two events were restored with exact stable keys and native lookup IDs. Seven indexed reverse queries and page-size-one pagination returned the expected records; unchanged replay made zero CLI writes and zero conditional lookup updates. On 28 October, the frozen snapshot was added create-only to the same versioned recovery library and downloaded byte-for-byte; the original manifest and all previous library files are intact. After the native lock cleared, the frozen file was linked from the draft with a new conditional update; v0.18 readback and browser rendering passed; the later freshness-only update advanced the same draft to v0.19 and preserved all links and views. The request remains open, the mapping Proposed, and applicability/outcome Unknown; no human review, sign-off, or message was issued. Exact IDs and receipts are in [the AC-15 structured recovery record](../../../docs/accreditation-ac15-structured-recovery-20261027.md) and private `.local/accreditation-ac15-manifest-page-20261028/attempt3/`. AC-15 remains partial because authenticated restricted-principal behavior and other workflow acceptance remain open; AC-09/AC-16 remain open.


## Example-led foundation milestones — before later dashboards

- [~] Delivery package 7 — NSQHS acceptance and Clinical Care Standard example (AC-16–19).
  - [~] Task AC-16: Accept the NSQHS reference implementation. Input: AC-01–07/10–13 and EC/FS receipts; output: bounded end-to-end milestone and compatible core contract.
    - [x] Reconcile complete required NSQHS sources and granular requirement ledger; retain missing required source/text as a failed completeness criterion. AC-03 now accounts for all 103 current resource-hub occurrences and 81 previously unresolved inventory rows; the selected required cohort is 43 publication pages plus 65 native files with byte/hash parity, with two filtered-search routes held explicitly outside publication capture. AC-04 independently reconciles the pinned May 2021 source into 607 source-to-record and 607 record-to-source entries, with zero issue counts and no normative prose copied into the ledger. Missing required captures/text remain a failed criterion; no broader claim over every publisher web page or third-party bibliography item is made. See [source collection reconciliation](../../../docs/nsqhs-source-collection-reconciliation-20261025.md), [AC-04 normative reconciliation](../../../docs/nsqhs-normative-reconciliation-20261025.md), and private `.local/accreditation-normative-audit-20261027-review-v4/normative-source-audit.json`.
    - [~] Verify one scoped evidence-to-judgement workflow with versioned source links, unchanged replay, human-edit preservation and restricted-access readback. The non-personal native pilot preserves exact source/evidence versions, two Proposed mappings, two Unknown assessments, the manual-edit sentinel, stale-ETag conflict rejection and unchanged replay. The isolated recovery graph and forward/reverse queries are read back. A fresh 28 October authenticated internal-browser read of the exact SharePoint assessment view again rendered both rows as Unknown and preserved the human-edit sentinel; this confirms the current account's read path only. The test is technical only: no substantive reviewer judgement or service applicability is present, and authenticated restricted-principal behavior remains untested. See [acceptance reconciliation](../../../docs/nsqhs-acceptance-milestone-20261025.md), [snapshot evidence](../../../docs/nsqhs-native-evidence-snapshot-20261026.md) and [recovery reconciliation](../../../docs/accreditation-ac09-acceptance-reconciliation-20261027.md); private observation `.local/accreditation-ac15-manifest-page-20261028/internal-browser-assessment-readback-20261028T003057Z.json`.
    - [x] Export and reconstruct the selected workflow with exact keys/versions/bytes; record local/native/runtime results separately. The selected AC-07 snapshot preserves the two requirements, context, evidence versions 1.0/2.0, Proposed mappings, Unknown assessments and human-edit sentinel; source v1.0 was recovered with the pinned 2,794,382-byte SHA-256 and retained separately from v2.0. AC-09 readback restored all 533 requirement nodes and the selected workflow graph to isolated versioned targets, reconciled expected keys/fields/links with zero mismatches, reached terminal pagination and proved unchanged replay. Local, native and runtime outcomes remain separate in the reconciliation; isolated targets inherit the same site access boundary. See [snapshot evidence](../../../docs/nsqhs-native-evidence-snapshot-20261026.md), [AC-09 recovery reconciliation](../../../docs/accreditation-ac09-acceptance-reconciliation-20261027.md), [isolated recovery evidence](../../../docs/nsqhs-native-access-isolated-recovery-20261025.md), and [structured request-chain recovery](../../../docs/accreditation-ac15-structured-recovery-20261027.md).
    - [~] Separate reusable standards/evidence contracts from cycle/award-specific fields, preserve existing identities and list bindings, and keep dashboards/operational compliance outside this milestone. Schema v3 and the native identity map keep FrameworkKey/RequirementKey and existing document/mapping identities, source editions/captures, cycle-free ReviewContextKey, exact evidence versions and scoped judgements distinct; the selected workflow requires no fake cycle, award or readiness score. Existing native bindings and inherited access are retained. The qualified schema still lacks an authoritative service-scope/owner and cycle/decision/snapshot binding; AC-01/02 refinements and second-example portability remain open. See [native identity map](../../../docs/accreditation-native-identity-map-20261025.md), [schema contract](../../../config/accreditation-native-schema-v3.json) and [acceptance reconciliation](../../../docs/nsqhs-acceptance-milestone-20261025.md).
  - [~] Task AC-17: Select one Clinical Care Standard and declare differences. Input: AC-16 and current official catalogue; output: one named, edition-pinned example and source manifest. AC-16 remains open, so this is preparatory candidate work and does not authorize AC-18 population. All 107 short DOCX paragraph page locators are reconciled: 96 by unique normalized token position and 11 through rendered-page/context review with capture hashes. Paragraph accounting assigns a match or explicit disposition to all 694 nonempty DOCX paragraphs. The 2025/2026 back-cover copyright difference and invisible PDF text-layer title are classified as known representation differences, not missing normative segments; the PDF and DOCX remain separate capture identities and full representation equivalence is not claimed. The required 2015 and October 2019 PDFs are retained from timestamped Internet Archive captures of exact Commission URLs; CDX and local hashes match, while the current publisher URLs return 404. This is disclosed as unavailable live-origin retrieval, not missing local source bytes. METEOR item-level history/crosswalk remains unresolved, so source completeness remains false. The 49-entry bibliography is accounted for; 42 third-party works remain reference-only and no external publication body is claimed captured. See [selection evidence](../../../docs/clinical-care-standard-selection-20261026.md) and the [source locator and capture ledger](../../../config/accreditation-stroke-source-ledger-v1.json).
    - [x] Check the current official catalogue and select the June 2026 Stroke Clinical Care Standard; record bounded-scope/source-access rationale and edition identity.
    - [~] Identify full text, supporting material and indicator definitions, required captures, versions and exact source locators using EC identity rules. Local source receipts cover the current PDF/DOCX, eight statement locators, 25 current METEOR definitions and support dispositions, plus archived 2015/2019 editions and 17 prior definitions. Public METEOR confirms set-level supersession (2026 set 817660 supersedes 2019 set 719072), but not an item-level crosswalk or sequential revision history. A 27 October standard-page fetch of all 17 retained 2019 item IDs returned HTTP 200, with no Relational Attributes heading or superseded term; the retained ledger labels all 17 Qualified. A fresh standard-page fetch of all 25 current IDs also returned 200 and exposed no Relational Attributes, predecessor, or supersession text; all 25 byte/hash receipts and exact IDs audit clean. METEOR’s API supports last-revision-date search filters, but the official guide says these are last-modified dates, not registration-status dates or revision sequences; the public OpenAPI schema has GET-by-ID/search and no history path. Its Indicator response does expose `versionId` and `links` (`rel`/`entityId`), so a credentialed response could still provide item lineage not visible in HTML. The API is free but requires a natural-person account, registration and approval, then key generation; no account or request was created. Treat current/prior item crosswalk and revision sequences as unresolved until that source is lawfully read or the publisher confirms them; source completeness remains false. The five longer PDF/DOCX paragraph leads now have page locators (PDF pp. 17, 23–24, 36, 47, 62); four reflect hyphenation/line-wrap extraction and one reference-list layout extraction; all five paragraphs’ word tokens are accounted for in source order after normalization. The 27 October exact-link re-fetch returned raw-byte differences for 27 HTML pages, all attributable to response-specific CSP nonces and generated accordion IDs; normalizing only those values produced exact remainder matches. The retained PDF and DOCX binaries remain separate hashed captures. The check confirmed the PDF/DOCX final-page discrepancy: a hidden extracted title plus differing page count/printed page and copyright year (local DOCX render 68 pages/2025; PDF 66 pages/2026). Classify these as two distinct representation captures of one June 2026 edition, not separate editions. A fresh 27 October local audit verified all 78 unique capture paths against their ledger hashes and available sizes with zero errors; the receipt is private at `.local/accreditation-stroke-acquisition-20261026/local-capture-audit-20261027.json`. This proves local byte retention only. Representation parity and source completeness remain unresolved; captures are not native catalogue records.
    - [x] Account for every bibliography reference in the exact current PDF without treating citations as Commission requirements. All 49 entries are present once in order on PDF pages 61–63 (printed pages 57–59); 7 cite Commission-issued material and 42 cite third parties. Citation text remains in the source PDF; the private receipt stores locators, hashes and role classes only. Third-party full texts, rights and currency are not claimed. See `.local/accreditation-stroke-acquisition-20261026/third-party-reference-accounting-20261027.json` and `config/accreditation-stroke-source-ledger-v1.json`. The remaining source-completeness gap is METEOR item-level history/crosswalk evidence.
    - [x] Reconcile the historical/current METEOR set relationship and prevent code-based aliasing. The 2026 set page explicitly supersedes 2019 set 719072; all 17 legacy and 25 current member captures were checked, with no item-level relational attributes on the item pages. Fourteen codes recur, three legacy codes have no same-code current item (5d, 5e, 6b), and eleven codes are new. Repeated code is not identity: legacy 2b concerns endovascular thrombectomy while current 2b is time to IV thrombolysis. This accounts for set membership and historical selection rationale, but does not establish per-item successor links or item revision history; source completeness remains false. See `config/accreditation-stroke-source-ledger-v1.json` and the private `.local/accreditation-stroke-acquisition-20261026/meteor-set-relationship-audit-20261027.json`.
    - [x] Compare all 425 captured legacy/current item pairs using publisher fields, then review candidate links and code collisions without asserting item lineage. The review records likely content continuity, changed measures, false same-code matches, and items with no direct candidate. Automated scores remain triage only; the source-completeness gap is not closed. See [METEOR item content review](../../../docs/accreditation-meteor-item-content-review-20261027.md) and its private hash-only receipt.
    - [x] Compare hierarchy, statements, indicators and quality-improvement purpose against the NSQHS core; prefer scheme configuration/source-node kinds unless AC-18/19 proves a shared-schema gap.
    - [x] Pin non-personal source-structure cohort at 8 quality statements and 25 indicator leads, with zero patient records, no accreditation cycle, and explicit exclusions; do not infer service applicability or compliance.
    - [x] Verify archive-origin and byte integrity for the retained 2015/2019 historical standard PDFs. Recomputed unpadded Base32 SHA-1 digests match their Wayback CDX digests; fresh checks returned HTTP 404 for the two original URLs and one alternate 2019 URL, while another indexed candidate redirected to the confirmed 404 endpoint. No error bodies were retained. The archived files remain SHA-256/byte-count verified; live publisher URL retrieval remains unavailable, but both required historical PDFs have verified archive-origin CDX digests and matching local bytes; historical METEOR item revisions remain unresolved. See the private `.local/accreditation-stroke-acquisition-20261026/wayback-origin-integrity-20261027.json` and `.local/accreditation-stroke-acquisition-20261026/historical-live-origin-recheck-20261027/` receipts and [selection evidence](../../../docs/clinical-care-standard-selection-20261026.md).
    - Candidate and source manifest: [Clinical Care Standard selection](../../../docs/clinical-care-standard-selection-20261026.md), with machine-readable [source locator and capture ledger](../../../config/accreditation-stroke-source-ledger-v1.json). The private byte captures remain in the dated ignored acquisition directory; the ledger records hashes and local paths but is not a durable/native capture or a completeness claim.
  - [~] Task AC-18: Acquire and populate the selected Clinical Care Standard. Input: AC-17 manifest; output: complete source-bound selected hierarchy/indicator definitions.
    - [~] Qualify the exact native target, assigned owner, and supported record shapes before population. The 28 October readback found 536 requirements (533 NSQHS edition 2 and three NSQHS edition 3 draft placeholders), no indicator-definition list, only two framework editions (neither Stroke CCS), and no matching Stroke capture row in the 852-row external catalogue. The evidence-library filename queries found no selected-standard capture name; this is not a content-hash inventory. The existing node-kind field can represent Quality statement, but indicator definitions require an additive cross-scheme entity; do not misclassify them as requirements or invent capture identities. The active local schema/validator now also accepts the native `Nested list item` kind. No native records or fields changed. See [AC-18 native shape preflight](../../../docs/accreditation-ac18-native-shape-preflight-20261028.md) and private `.local/accreditation-ac18-preflight-20261028/native-shape-preflight-v2.json`.
    - [~] Prepare the additive indicator-definition contract before native provisioning. The current candidate [`accreditation-indicator-definitions-v2.json`](../../../config/accreditation-indicator-definitions-v2.json) preserves v1, separates stable indicator identity from a source version keyed by exact catalogue-owned `CaptureKey`, keeps METEOR identifiers/codes distinct, and now includes the observed `IndicatorType` field alongside representation class, data type, unit and format. The repeatable local preflight binds each concise attribute to the exact source element and normalized value hash, while preserving release date/status assertions and leaving definition prose in the source captures. All 25 rows remain unbound: wait for AC-16/17 and the assigned catalogue owner's exact capture-key handoff.
    - [x] Reconfirm the retained CLI auth and exact catalogue target before further reads. `m365 status` returned the saved Toolkit app/account/tenant and browser auth; an exact `m365 spo list get` confirmed the catalogue list identity, 852 rows, and inherited site permissions. No sign-in, native write, or permission change was needed. Private receipt: `.local/accreditation-ac18-preflight-20261028/native-shape-preflight-v3.json`. This metadata read does not prove source capture completeness or replace the prior item projection.
    - [x] Reconcile the existing selected-capture receipt before assigning it to AC-18. The one exact Capture row is bound to `acsqhc:nsqhs` / `edition:nsqhs-2-2021`; it is unrelated to Stroke CCS and remains Proposed without Capture navigation. Preserve it unchanged; do not reuse it for the June 2026 source. Owner-only receipt: `.local/fs10-current-reconcile-20261027-v4/fs10-current-catalogue-capture-proof-v5.json`.
    - [x] Prepare a hash-verified local indicator handoff from the pinned AC-17 source ledger. The new standard-library CLI reconciles all 25 ordered METEOR identities, codes, URLs, publisher assertions, exact capture receipts and bytes, all eight quality-statement source-order/page locators against the exact Standard PDF, and the 817660 set capture. Its private output contains no definition prose or inferred indicator-to-statement links and marks all records ineligible for native population until EC supplies exact catalogue keys. The source-completeness flag remains false. Three focused tests pass under repo-local Python 3.15.1. See [AC-18 preflight](../../../docs/accreditation-ac18-native-shape-preflight-20261028.md), `scripts/ppg_accreditation_indicator_preflight.py`, and private `.local/accreditation-ac18-preflight-20261028/indicator-preflight-20261028-v4.json`.
    - [x] Revalidate the local handoff against the current ledger and pinned capture root with repo-local Python 3.15.1. The repeat confirms 25/25 indicator byte hashes, 8/8 quality-statement locators, the Standard PDF and set capture, while retaining zero catalogue bindings/native-eligible rows, unresolved item history and `sourceCompletenessClaim=false`. This is local selected-slice integrity only. No native data changed. Receipt: `.local/accreditation-ac18-preflight-20261028/indicator-preflight-followup-0955.json`.
    - [x] Correct source-version identity before any native population. The review found the prepared key was derived from the content hash alone, which could conflate identical bytes across edition-bound captures. The candidate now keys `IndicatorVersionKey` by `IndicatorKey` plus the assigned exact `CaptureKey`; the local handoff leaves it null while that catalogue identity is absent. The corrected read-only preflight again verified all 25 captures, eight statement locators, the Standard PDF and set capture; native eligibility remains zero and source completeness false. Python compilation and config JSON parsing succeeded; the test suite was not run. Receipt: `.local/accreditation-ac18-preflight-20261028/indicator-preflight-followup-0957-key-fix.json`.
    - [x] Reconcile the exact catalogue payloads before requiring owner-issued keys. At 10:00 AEST the M365 CLI returned all 852 rows from `PPG External Publications`; 852 unique keys and parseable payloads were checked for all 42 current/historical METEOR identifiers, the selected PDF filename and Stroke edition marker. No match was present. This is list-scoped evidence only and not a search of all libraries. No owner handoff or native change. Receipt: `.local/accreditation-ac18-preflight-20261028/catalogue-content-reconcile-20261028T1000Z.json`.
    - [x] Refresh the exact catalogue edition-key query before relying on the earlier full-list snapshot. At 10:54 AEST, the retained M365 CLI returned zero rows for exact `EditionKey` filters `meteor:stroke-ccs:2026` and `meteor:stroke-ccs:2019` in the same 852-row versioned catalogue list. The pinned account/auth and exact target were re-read; no item or permission changed. This does not search other libraries or provide owner-issued CaptureKeys. Receipt: `.local/accreditation-ac18-preflight-20261028/catalogue-edition-filter-refresh-20261028T0054Z.json`.
    - [x] Reconcile source-level indicator metadata without duplicating definition prose. A bounded Python 3.15.1 extraction verified the exact capture bytes, unique source order and all 14 required identity/definition fields across 25/25 current METEOR pages; it retained five concise structured publisher attributes per indicator with source field IDs and value hashes, and only word-count/byte-count/hash coverage for the definition, computation, numerator and denominator fields. The capture root and rights-qualified source files remain authoritative; this is not an item-history resolution or native record population. Receipt: `.local/accreditation-ac18-preflight-20261028/indicator-source-attribute-reconciliation-20261028T0054Z.json` (mode 0600; SHA-256 `eba29aff47bf7fc9377e20fa6e1541844912e7ebbed5870da08be65e10212296`). `sourceCompletenessClaim=false` and native eligibility remains zero.
    - [x] Make the source-attribute handoff repeatable and regression-tested. The repo-local preflight emits five concise publisher attributes with exact HTML field IDs and normalized hashes, and hashes/lengths for computation-description, computation, numerator and denominator without copying their text. A fresh production run verified 25/25 indicator capture bytes and ordered set membership, 8/8 quality-statement locators, the Standard PDF and current set capture; focused Python 3.15.1 tests pass 5/5, including missing/duplicate field refusal, changed-byte refusal, path-traversal refusal, and contract alignment checks for all five optional Text fields, both preflight-only fields and continued presence of v1. Contract/preflight revisions are v2 and preserve the earlier v1 contract. Native bindings and eligible rows remain zero, item history remains unresolved and `sourceCompletenessClaim=false`. Receipt: `.local/accreditation-ac18-preflight-20261028/indicator-preflight-with-attributes-20261028T0104Z.json` (mode 0600; SHA-256 `aec583d3aee0e71509965b0b2a2c60b5920dea916dec3d6bc8f2d3217fe1bfba`); fresh identical output at `.local/accreditation-ac18-preflight-20261028/indicator-preflight-with-attributes-20261028T0112Z.json`; test command: `./.venv/bin/python -m unittest tests.test_accreditation_indicator_preflight -v`.
    - [x] Require source-edition assertions in the local preflight. It now checks the 25 current indicator rows against the selected METEOR set edition and the eight quality-statement rows against the selected Commission edition, distinct from external catalogue EditionKey values. The corrected local run verified all captures and locators; the catalogue keys remain null, native eligibility is zero, and no native change occurred. Python compilation passed; no test suite was run. Receipt: `.local/accreditation-ac18-preflight-20261028/indicator-preflight-followup-1001-edition-guard.json`.
    - [x] Reconcile indicator IDs to the exact 817660 set capture. The local preflight parses the hash-verified set-page links and requires the 25 current indicator IDs exactly once in ledger source order. It verified all 25 memberships, the eight quality-statement locators and source captures. Item-level succession, exact external catalogue keys and source completeness remain unresolved; no native change. Python compilation passed and no tests ran. Receipt: `.local/accreditation-ac18-preflight-20261028/indicator-preflight-followup-1002-set-membership.json`.
    - [x] Run the focused accreditation regression set after the additive AC-18 changes. Repo-local Python 3.15.1 ran `tests.test_accreditation_register`, `tests.test_accreditation_contract`, `tests.test_accreditation_normative_audit`, `tests.test_accreditation_improvement`, and `tests.test_accreditation_indicator_preflight`: all 56 tests passed. This covers local contract/preflight behavior only; native population, item-level lineage and source completeness remain unresolved. Private output: `.local/accreditation-focused-regression-20261028.log`.
    - [~] Refresh exact native indicator-target existence and assigned-owner evidence before schema qualification. The installed M365 CLI returned “list does not exist” for `PPG Standard Indicator Definitions`; a fresh M365 CLI inventory omitted that title, and the already-authenticated internal-browser Site Contents page rendered 51 List links with no next/previous or load-more controls and also omitted it. The inventory includes `PPG Standard Requirements`, `PPG External Publications` and `PPG NSQHS Recovery Requirements 20261025`, but none is presumed equivalent. The target-role audit read three organisational roles, four appointments and three responsibility assignments; every row is explicitly a fictional fixture, with no real indicator/catalogue owner or appointment established. A follow-up exact site-owner-group expansion is recorded below; membership does not establish the missing artifact owner. This read neither authorizes list creation nor proves absence outside this site. No schema, item, permission or version changed. The UI receipt does not establish owner assignment or permission to create a replacement. Private mode-0600 receipts: `.local/accreditation-ac18-preflight-20261028/native-indicator-target-existence-20261028T0113Z.json` (SHA-256 `1667ca93dd0345d096d3780eccac8158fb27edfa6fd9aaee09ae297864e83c3d`) and `.local/accreditation-ac18-preflight-20261028/indicator-target-role-owner-check-20261028T0244Z.json` (SHA-256 `508ea0cc20044476f9d9d462ceb30f9aae5930fdb60b2daa494b5aba97a40c32`).
    - [~] Expand the SharePoint site's owner-group membership as an additional owner check. The exact CLI reads found the SharePoint Owners group contains the nested `PRIVATE-NATIVE-ENTRA-GROUP-0001` Entra group; that group has nine people, including three Entra Owners and six Members, with the signed-in account among the Owners. This establishes site-group membership only, not an assigned Stroke catalogue owner or permission to provision/populate an indicator list. No native object changed. See [the private owner-group check summary](../../../docs/accreditation-ac18-site-owner-membership-20261028.md); exact membership receipts are mode 0600 under `.local/accreditation-ac18-preflight-20261028/`.
    - [~] Reconcile selected source identities against the native review-evidence library. A fresh exact-target read enumerated all 4,800 `PPG Review Evidence` items in one page with unique IDs and compared its metadata against all 78 unique source hashes, 103 requested/identity/final source URLs and 78 capture filenames. It found zero matches across `PPGCaptureSHA256`, `PPGCaptureSourceURL`, `PPGSourceURLKey`, `PPGOriginalFilename` and `FileLeafRef`. This is metadata-only: file bytes were not downloaded, so blank/stale metadata cannot establish byte absence. No native object changed. See the [AC-18 shape/preflight record](../../../docs/accreditation-ac18-native-shape-preflight-20261028.md#28-october-evidence-library-source-identity-and-capture-hash-inventory); private receipts are mode 0600 under `.local/accreditation-ac18-preflight-20261028/`.
    - [~] Reconcile the selected Stroke source against FS/EC acquisition scope and verify its publisher originals. Fresh `curl` 8.7.1 GETs of the exact June 2026 Stroke Standard PDF and DOCX URLs returned HTTP 200 without redirect. Their 2,195,414/2,244,947 bytes and SHA-256 values match the retained ledger captures byte-for-byte. A recursive audit of the frozen 180-entry FS/EC T1-NSQHS manifest found zero Stroke Standard URL/title matches. That frozen May 2021 cohort was not expanded. The publisher endpoints and local originals are verified, but acquisition through the existing FS/EC flow and native capture persistence remain unqualified. Private mode-0600 receipt: `.local/accreditation-ac18-preflight-20261028/direct-origin-recheck/source-byte-parity-20261028T0241Z.json` (SHA-256 `513bc2a4fcd4cf185c4932c22477cd8519c3b259bac6930a760a086411e08ab5`).
    - [~] Preserve full selected-source statements, order, locators and indicator semantics; reconcile every source segment and required capture against the manifest. A fresh read-only pass verified all 78 unique capture paths in the pinned source ledger by SHA-256 and all available byte counts (one historical set receipt omits an expected byte count); all 8 quality-statement and 25 current-indicator rows remain ordered and each binds to exactly one source capture. The 694 nonempty DOCX paragraph accounting and all 107 short paragraph page locators remain reconciled in the source-selection evidence. This does not resolve item-level METEOR succession/revision history or establish completeness beyond the declared selected source set; `sourceCompletenessClaim=false`. Receipt: `.local/accreditation-ac18-preflight-20261028/full-capture-ledger-audit-20261028.json`.
    - [x] Extend only demonstrated configuration/adapters; run affected NSQHS regression fixtures for identity, hierarchy, source linkage and snapshots. The additive indicator v2 contract preserves v1 and adds only five observed optional Text attributes; the local source adapter binds values to exact source fields and hashes without copying definition prose. Focused Python 3.15.1 runs passed 56 accreditation tests and 13 native-standard/snapshot tests (69 total) covering identity, hierarchy, source linkage, indicator handoff and snapshot behavior. No native schema was installed or populated because target/owner qualification remains unresolved. Private outputs: `.local/accreditation-focused-regression-20261028.log` and `.local/accreditation-native-regression-20261028.log`.
    - [ ] Persist through the existing assigned CLI/native writer; read back all expected records and prove zero-duplicate replay with prior records/human edits preserved.
  - [~] Task AC-19: Prove a quality-improvement workflow without accreditation. Input: AC-18; output: bounded usable second example and portability evidence.
    - [ ] Create a review context for scope/purpose/period with no CycleKey, accreditor or award; verify core schema and web forms support that state.
    - [ ] Map a fictional or authorised non-personal evidence item to a quality statement and separately to an NSQHS requirement; preserve distinct relevance/sufficiency judgements.
    - [ ] Record one indicator observation where applicable, with definition version, denominator/units/source limitations; test missing data and refuse fabricated targets or compliance ratings.
    - [ ] Exercise evidence change, snapshot, access and isolated recovery; reconcile all source/record counts and document shared-core changes before PMAQ work begins.
- [~] Delivery package 8 — consolidate scheme reuse (AC-20).
  - [~] Task AC-20: Consolidate reuse after PMAQ proof. Input: AC-08/19; output: portable onboarding contract and bounded evidence of abstraction.
    - [ ] Compare NSQHS, the selected Clinical Care Standard and PMAQ fixtures for identity, hierarchy, review context, measurements, scope and optional accreditation records.
    - [ ] Export configurations/adapters and versioned references; prove no per-example copied workflow, mandatory fake cycle or unrelated-module change is required.
    - [ ] Document source discovery, compatibility diff, scoped native proof, replay/access/recovery and unresolved-gap steps for the next example.
    - [ ] Feed all new acceptance evidence and remaining limitations into AC-09; leave full live PMAQ rollout and further standards unimplemented unless separately commissioned.

## 25 October implementation boundary

AC-01/02 remain partial. [Contract v1](../../../config/accreditation-contract-v1.json), the [native identity map](../../../docs/accreditation-native-identity-map-20261025.md), and later receipts preserve existing keys, list bindings and EC/FS ownership. AC-03/04/05 are complete for the scoped source collection, May 2021 ledger and native register. The synthetic native workflow is technical only. AC-07 selected snapshot and source-version recovery is complete; AC-06, AC-10–13, AC-16–20 and full-corpus recovery remain open as listed. No human readiness or operational accreditation decision is claimed.

## 25 October source-baseline refresh

[Source baseline and native qualification](../../../docs/nsqhs-source-baseline-and-native-qualification-20261025.md) records the dated official 2021 edition/hash and the earlier read-only state. The subsequent [AC-04 normative reconciliation](../../../docs/nsqhs-normative-reconciliation-20261025.md) corrects the criterion count to 29 and completes source-segment accounting. Those baseline documents are historical snapshots; [AC-03 collection reconciliation](../../../docs/nsqhs-source-collection-reconciliation-20261025.md) and [AC-05 native register population](../../../docs/nsqhs-native-register-population-20261025.md) record the later completed source and register gates.

## 25 October bounded workflow / AC-16 gate

[Bounded workflow and acceptance evidence](../../../docs/nsqhs-acceptance-milestone-20261025.md) records the initial local case and current superseding native evidence. AC-16 remains open: AC-01/02/06/10–13, user-specific access, full-corpus source-history recovery and human acceptance remain. AC-07 selected snapshot/source-version recovery is now complete. AC-03/04/05 source and register gates are complete for their scoped outputs. No milestone acceptance is claimed.

## 25 October AC-04 normative source gate; 27 October coverage correction

[AC-04 normative reconciliation](../../../docs/nsqhs-normative-reconciliation-20261025.md) records the complete source-ordered ledger for the pinned May 2021 capture: 8 standards, 29 criteria, 151 actions, 336 lettered clauses, 9 nested list items and 92 page hashes. All 281 prior extracted leads were checked against source word boxes; 55 omitted opening clauses were added. The earlier 31-criterion count and the 8.13 end-of-file span are corrected. AC-03/04/05 are complete for their scoped source and register gates; AC-16 acceptance remains open.

The 27 October independent review found that v5 counted structural markers but
did not include them or the eight explanatory-notes section spans in both
bidirectional ledgers, and its pass condition omitted those counts and the nine
nested items. The corrected audit now has 607 matching, unique source-node keys
in each ledger: the unchanged 533 requirement nodes plus 66 capture-bound
structural markers and 8 notes-section references. All entries carry the pinned
publication, edition, capture, locator and hash; the audit passes only with exact
marker counts, all nested items, and one-to-one source/record parity. The
reproduction and private manifest hash are in the reconciliation document. This
closes AC-04 for the pinned edition; AC-16 acceptance and the other open track
gates remain separate.

## 25 October AC-03 source collection reconciliation

[Source collection reconciliation](../../../docs/nsqhs-source-collection-reconciliation-20261025.md) supersedes the earlier hub-count snapshot for current collection accounting: all 103 link occurrences/87 unique URLs and all 81 frozen unresolved rows have explicit derived dispositions. Required source captures are verified at 43/43 pages and 65/65 native files/SharePoint file-history labels; two 403 filtered-search endpoints are held nonpublication routes. The frozen manifests and catalogue rows were not rewritten. AC-03 source accounting and AC-05 requirement storage/navigation are complete; FS-04 flow acquisition/replay/recovery and AC-06 evidence workflow remain separate open gates. No end-to-end flow or readiness claim is made.

## 27 October AC-06 discharge-source control-page check

The exact retained Discharge Summary PDF (Catalogue native item ID [private receipt]; native file
versions 1.0/2.0, byte-identical) was rendered and visually checked at PDF
page 9. Its approval block records 18 August 2023 approval/effective dates,
August 2025 review, and the Executive Director Medical Services approving
role, but the signature cell is blank. The revision-history table includes
version 7.0 (August 2023) and named custodian/endorsing/authorising roles.
These are printed source assertions, not independent proof of current
approval or currency. The source remains overdue and no later approved edition
has been verified; a targeted Outlook search for the archived filename stem
returned no match, which is not an absence proof. Existing mappings remain
Proposed and assessments Unknown.
See [the updated discharge procedure screen](../../../docs/accreditation-ac06-discharge-procedure-relevance-screen-20261026.md)
and the private page render under
`.local/accreditation-native-links-v1-20261026/`.

The 27 October fresh SharePoint exact-target read used the pinned M365 CLI
Toolkit client and confirmed the same Catalogue item identity/status and the
same archived file identity, list/file version 2.0, size and SHA-256. Native
history still contains prior file version 1.0 with identical bytes. No new
version or byte change was observed. Receipt:
`.local/accreditation-ac06-20261027/fresh-sharepoint-read.json`. This does not
resolve current approval or source currency; AC-06 remains open.

At 08:27 UTC the same pinned CLI client completed a second fresh, read-only
SharePoint read after its 07:44 UTC same-client renewal. The exact Catalogue
and archive identities were unchanged; Catalogue list version remains 2.0,
archive list/file version remains 2.0, and archived bytes remain 325080 with
SHA-256 `6e3c62522994a04389fa4b058449c9224fa66873eddfc696db21bb5261dda01d`.
The prior native file version 1.0 remains byte-identical. No write or version
change occurred. Private receipt:
`.local/accreditation-ac06-20261027/retry-sharepoint-read-20261027t0826z.json`.
This confirms current CLI access to this exact target; it does not establish
current approval or source currency, and AC-06 remains open.

## 27 October AC-11 event timestamp review

The AC-11 request validator also reduced assignment and response timestamps to
calendar dates before ordering their append-linked histories. It now orders
timezone-qualified event timestamps by normalized UTC instant, while date-only
records retain stable date-level ordering. New regressions prove that reversed
same-day reassignment and response events fail the chain checks. The focused
`tests/test_accreditation_requests.py` suite passes 21 tests under repo-local
Python 3.15.1; compilation and `git diff --check` pass. No native requests or
events changed. Native request handling, alert behavior, role binding and AC-10
source-backed expectations remain open.

Further AC-11 review found that request, completion, assignment and response
dates were not checked against the case `as_of` date. The validator now rejects
future-dated request and history events. The focused request suite passes 22
tests under repo-local Python 3.15.1; compilation and `git diff --check` pass.
No native records changed. This local temporal validation does not close native
request handling, source-backed expectations or alert/role gates.

## 27 October AC-10 refinement-validator review

Review of `scripts/ppg_accreditation_refinements.py` found that nonempty
`Limitations` and `SupplementaryEvidenceKeys` values were accepted without
checking their shape or contents, and a malformed nested official-source value
could raise an unhandled attribute error. The validator now requires nonblank
text entries in those lists, rejects duplicate supplementary keys, and returns
a contract error when a nested record is not an object. The focused
`tests/test_accreditation_refinements.py` suite passes 17 tests under
repo-local Python 3.15.1; compilation and `git diff --check` pass. No native
data changed. These are local contract checks only; current authoritative
expectations, accountable owners, native review and restricted-access behavior
remain open under AC-10/11.

## 27 October AC-17 current-source freshness recheck

The 29 exact URLs for the selected Commission catalogue/landing/resource pages,
current METEOR indicator set 817660, and all 25 linked current indicator
definitions returned HTTP 200. Two responses were byte-identical; 27 differed
only by exact volatile CSP nonce and generated accordion DOM identifiers after
byte-level normalization. No remaining HTML bytes differed, so no current
source-content update was observed. New raw response captures remain alongside
the 26 October captures. AC-17 remains preparatory behind AC-16; historical
METEOR item revisions, archived-origin proof, scope-disposition decisions, and
the existing PDF/DOCX representation difference remain open. The completeness
claim remains false. See [the refreshed source ledger note](../../../docs/clinical-care-standard-selection-20261026.md)
and private `.local/accreditation-stroke-acquisition-20261026/publisher-recheck-20261027.json`
plus its checked `.local/accreditation-stroke-acquisition-20261026/publisher-recheck-audit-20261027.json`.


## 27 October AC-10 mailbox attachment recheck

A read-only Outlook search found the 18 September “CM Edits - revised with
comments” Medication Safety Committee ToR attachment, with the message asking
for further review. Its six-page preview showed the ToR title and a comment marker
on page 1. A second targeted ToR search returned the same draft and no later exact
ToR. This is not proof of mailbox-wide absence or approval; AC-10 remains open.
No attachment was saved and no message or native record changed. See [the AC-10
source follow-up](../../../docs/accreditation-evidence-expectation-followup-20261026.md)
and private `.local/accreditation-ac10-search-20261027/outlook-tor-attachment-search.json`.

## 27 October AC-06 whole-OneDrive source recheck

The already-authenticated internal browser searched `My files` for the exact
Discharge Summary source stem. Two numbered source copies were visible in
Downloads, and the exact unnumbered filename returned no OneDrive search result.
This conflicts with the earlier native capture-origin receipt, which records
three distinct source identities including that unnumbered copy, all at source
file version 1.0 at capture time. Its direct path returned a blank page without
metadata. This is a search/readback discrepancy; it does not establish deletion,
absence, version loss, or a newer approved source. Keep the captured source and
all known versions; reconcile the exact recorded item ID through a qualified
native metadata read before asserting current OneDrive inventory. Private receipt:
`.local/accreditation-ac06-20261027/onedrive-discharge-source-search-20261027.json`.
AC-06 remains open; mappings remain Proposed and assessments Unknown.

After workspace space became available, the qualified native read resolved the
discrepancy. Exact SharePoint CLI reads found all three recorded OneDrive files,
including the unnumbered file omitted by UI search. They are distinct native
identities, each current at version 1.0 with no historical file versions
returned; each is 325,080 bytes and has SHA-256
`6e3c62522994a04389fa4b058449c9224fa66873eddfc696db21bb5261dda01d`, matching
the archived capture. This confirms retained duplicate copies and their current
version histories as of this read, not a later approved edition or currency.
No native record was changed. Mapping states remain Proposed and assessments
Unknown. Full readback and hashes:
`.local/accreditation-ac06-20261027/discharge-onedrive-source-history-read-20261027.json`;
downloaded comparison bytes are under `.local/accreditation-ac06-20261027/onedrive-source-bytes/`.

## 27 October AC-10 SharePoint phrase-search recheck

A fresh identity-pinned, read-only SharePoint Search call returned all 41 rows
for the exact Medication Safety Committee Terms of Reference phrase. The rows
include the previously reviewed CMO-hosted DOCX, signed-range v4 PDF, later
CM-edits message, and older/superseded copies; no approved v5 surfaced. Two
broader searches were capped at 100 results and are discovery only. Search
metadata requested no body or snippet. This reconfirms the known status conflict
without proving tenant-wide absence, approval, or current authority. AC-10 stays
open and AC-11 request creation remains held. See [the updated expectation
follow-up](../../../docs/accreditation-evidence-expectation-followup-20261026.md)
and private receipt `.local/accreditation-ac10-search-20261027/sharepoint-committee-source-search-20261027.json`.

## 27 October AC-10 source-identifier search

A separate paged search for the exact Standard 4 catalogue source identifier
returned 474/474 reported rows across five pages and 474 unique SharePoint
identities. It found the known 2024 PDF, existing committee register workbooks,
and 2026 master register, but no newer PDF or Word source carrying that exact
identifier. Derived records may also match the code; this does not establish
absence of another approved source or resolve accountability. AC-10 remains
open. See the [expectation follow-up](../../../docs/accreditation-evidence-expectation-followup-20261026.md)
and private receipt `.local/accreditation-ac10-search-20261027/sharepoint-standard4-source-id-full-search-20261027.json`.

## 27 October AC-11 failure-alert comparison

A fresh Power Automate CLI list returned 85 flows, 37 within the PPG/accreditation/
evidence/standards name scope. Four stopped flows were listed with failure
alerts enabled; exact detail reads agreed. For the 17 started scoped flows, the
list said alerts were disabled for all, while exact details returned enabled for
nine and disabled for eight. The mismatch persists. No flow was run, changed, or
stopped; no message was sent. The caller identity was not independently attested
in this response, so the read is discovery only pending an identity-qualified
route. See [the AC-11 alert audit](../../../docs/accreditation-request-alert-audit-20261026.md)
and private receipt `.local/accreditation-ac10-search-20261027/ac11-flow-list-detail-reconcile-20261027.json`.

## 27 October AC-11 identity-qualified Flow read

The M365 CLI Toolkit saved connection, app, tenant and account passed exact
binding and token identity checks for SharePoint and the management resource.
The personal-flow collection returned 85, with no team flows; 37 were in the
PPG/accreditation/NSQHS/evidence/standards name scope. Exact GETs verified all 37
flow IDs, environment identities and display names. Eleven flow-alert fields
disagreed with collection values: nine Started and two Stopped details returned
`true` where the list returned `false`; all four list-true Stopped values agreed.
This supersedes the prior discovery-only identity limitation. No flow or alert
state changed and no message was sent. The underlying list/detail conflict is
confirmed, but it does not identify recipients or establish request-specific
notifications. AC-11 remains partial. See [the updated AC-11 alert audit](../../../docs/accreditation-request-alert-audit-20261026.md)
and private receipt `.local/accreditation-ac10-search-20261027/qualified-flow-list-detail-read-20261027.json`.

## 27 October AC-11 identity-qualified definition scan

The same pinned M365 CLI Toolkit client read definitions for all 37 scoped flows.
The responses exposed 37 definition summaries, 5,291 summary actions, and 1,021
top-level definition actions; 16,830 operation signatures were inspected.
No exact request-list ID/title reference or matching email, Teams, approval, or
notification operation appeared. Definition bodies and recipient details were
processed in memory only; the private receipt retains aggregate counts, action
signatures, and response hashes. This closes the request-specific flow-reference
scan only within this 37-flow cohort. Global alert settings and the confirmed
failure-alert list/detail mismatch remain open. See [the AC-11 alert audit](../../../docs/accreditation-request-alert-audit-20261026.md)
and private receipt `.local/accreditation-ac10-search-20261027/qualified-flow-definition-alert-scan-20261027-v2.json`.

## 27 October AC-11 maker Settings pane

The existing signed-in Power Automate maker portal opened in a new BrowserOS
tab. Its account Settings pane showed language, regional format, authoring and
experimental options, with no account-wide flow-failure notification setting.
No setting was changed. This bounded UI observation does not establish tenant
admin controls or actual recipient delivery. The global preference question
remains unresolved if a separate tenant/admin control is meant; the known
identity-qualified flow list/detail discrepancy remains open. AC-11 remains
partial. See the [updated alert-path audit](../../../docs/accreditation-request-alert-audit-20261026.md).

## 27 October AC-17 printable METEOR item-link audit

The public printable route was read for all 17 prior 2019 and 25 current 2026
indicator item IDs; all 42 returned HTTP 200. The 98 internal links resolve to
the two edition set records and ancillary stroke/service/diagnosis metadata;
none links two indicator items. Visible page text has no predecessor,
successor, supersession, revision-history or version-history entry, and no
item-version ID or sequence. This strengthens the bounded public-page
inventory only. API-only/restricted history may still exist, so item lineage
is unresolved and the source-completeness claim remains false. Receipts:
`.local/accreditation-stroke-acquisition-20261026/meteor-item-print-audit-20261027/all-item-print-receipt.json`
and `item-link-classification-20261027.json`.

## 27 October focused implementation and review checkpoint

A fresh repo-local Python 3.15.1 reproduction of the AC-04 source audit emitted
the same manifest SHA-256 as retained ledger-v5, with 8 standards, 29 criteria,
151 actions, 336 lettered clauses, 9 nested-list items, 40 action-table headers,
and zero unresolved audit issues. Its private receipt is
`.local/accreditation-normative-audit-20261027-review-v1/receipt.json`.

Review found the new normative-audit test module had escaped quotes that made it
fail to import. The test source was corrected; 21 focused accreditation audit,
register, and improvement tests now pass on Python 3.15.1. A further 30 AC-17
source-adapter, coverage, handoff, and catalogue-bridge tests passed under the
existing hash-locked `.local/external-catalogue-profile` on Python 3.15.1; its
qualified Beautiful Soup and JSON Schema dependencies and format checkers were
read back before use. Review also removed tenant-scoped native UUIDs,
SharePoint locations, account addresses and internal policy source codes from
the shared summaries/configuration. Exact values remain in ignored `.local`
readback receipts. The guidance-map builder no longer emits native file/list
IDs and its documented invocation selects `.venv/bin/python`.

This is a focused review checkpoint, not the conductor review or track acceptance.
AC-01/02, AC-06, AC-09–20 and the METEOR item-history/source-completeness gate
remain open as listed above. Keep the track in progress and do not archive it.

## 27 October focused rerun and METEOR API boundary

The focused accreditation suite was rerun using the normal `PYTHONPATH=.`
import context and repo-local Python 3.15.1:
`tests.test_accreditation_normative_audit`, `tests.test_accreditation_register`,
`tests.test_accreditation_improvement`, and `tests.test_versioned_publication`;
all 24 tests passed. This confirms the corrected publication test imports do
not depend on the earlier test-only `PYTHONPATH` workaround.

The complementary AC-01/02 and AC-10–13 local contract modules also passed:
`tests.test_accreditation_contract`, `tests.test_accreditation_refinements`,
`tests.test_accreditation_requests`, and `tests.test_accreditation_decisions`
reported 57 passing tests under the same interpreter/import context. These are
local contract/fixture checks; they do not close native owner, source approval,
restricted-principal or human-acceptance gates.

The official METEOR API pages confirm that documentation can be viewed without
registration, but API access requires a natural-person account, approval and a
subscription key. A direct JSON request returned HTTP 403, while the signed-in
BrowserOS session rendered the public Swagger UI and loaded its OpenAPI schema.
The schema lists 41 GET operations; Indicators expose search and GET by
identifier, with revision-date filters on search, but no explicit history or
revision route. The Indicator model contains `versionId` and `links`; each
ResourceLink contains `url`, `method`, `rel` and `entityId`. The schema does not
establish which relations or prior-version links the selected indicator returns.
Those values require an approved API subscription to call the API. No account,
API request or terms acceptance occurred. The lineage gap therefore remains
unresolved and the source-completeness claim remains false. See
[METEOR API terms](https://meteor.aihw.gov.au/content/811652),
[Getting Started](https://meteor.aihw.gov.au/content/811643), and the
[endpoint inventory](https://meteor.aihw.gov.au/content/811645) and
[Swagger UI](https://meteor-api.aihw.gov.au/swagger/index.html).

## Review fixes — 27 October 2026

- [x] Task: Apply the local-output confidentiality fix found during review.
  `scripts/ppg_completed_relationship_assessment.py` now creates review results
  with owner-only `0600` permissions and exclusive-create semantics. A focused
  regression test verifies permissions and that replay cannot overwrite an
  existing artifact. The AC-06 Outlook attachment search result is recorded in
  the Patient Identification review note and a sanitized ignored receipt.
- [x] Verify the changed accreditation/lifecycle slice with the repository
  runner: 114 Python tests passed under repo-local Python 3.15.1. The complete
  Node suite passed 159 tests. After tightening the selected-verification
  builder to accept only the exact `$top=5000` complete-history query, its 20
  affected lifecycle tests passed and full Python discovery passed 1,492 tests
  with four skips under the repository runner's import paths. The all-in-one runner remains
  unavailable because the installed .NET SDK is 11.0.100-rc.1 rather than the
  runner's required 10.0.402. Track review/acceptance remains open; do not archive.

## 27 October AC-14 design and review continuation

Defined the six separate AC-14 numerator/denominator contracts in
[`ac14-denominator-contract.md`](ac14-denominator-contract.md), including stable
key scope, explicit exclusions, zero-denominator reporting, complete-page
reconciliation and restricted-row behavior. A proposed mapping remains a
candidate link only; it is not evidence review, sufficiency or completion.

Recorded the current defer decision for Excel, Power BI, Planner and Teams in
[`ac14-optional-capability-disposition.md`](ac14-optional-capability-disposition.md).
SharePoint Lists remain the source/fallback; exact optional-user entitlements,
restricted-row behavior and AC-14 metric rendering are not qualified. The
existing draft page has seven configured List views, with their rendering and
row reconciliation recorded in the AC-14 note. This continuation created no
additional page, denominator view, workspace, export, or optional-capability
asset.

Review of the AC-12 missing-source mask passed the focused
`tests.test_accreditation_improvement` suite (13 tests) on repo-local Python
3.15.1. The 19-entry native lookup contract reconciles to six source lists and
two explicitly unindexed relationships. A fresh 27 October retained-client
read expanded 13 populated lookup values across requests, events, narratives,
and improvement cases; page-size-one reverse queries returned the expected
keys. Six lookup relationships remain without populated target values or rows
for ethical/scope reasons: three optional improvement links and the three
external-decision/event links. See the schema note and private readbacks. This
partial item-navigation proof does not close AC-14/15, restricted-principal
access, source-backed authority or track acceptance; keep the track in progress.

The AC-17 `Qualified` label was checked against the source ledger schema: it is
METEOR's publisher `registrationStatus` value on the 17 captured historical
items, not a local capture-quality classification and not item-lineage proof.
The ledger and selection note now say this explicitly. The source completeness
claim remains false because item-level links/version history are still
unavailable.

The review continuation then passed 78 tests across the seven focused
accreditation modules on repo-local Python 3.15.1; the normative-audit and
improvement modules also compile, and the source ledger, lookup contract and
track metadata parse as JSON. A scoped confidentiality scan found no native
GUIDs, account addresses, tenant SharePoint locations or internal policy IDs in
the shared accreditation artifacts. `git diff --check` passed. This remains a
focused review checkpoint, not a track-wide acceptance or archive decision.

Review of the action-code-only guidance locator builder found that duplicate
TOC or normative-input code rows were silently collapsed, the normative input
was not pinned to the exact complete source, and an existing output file could
be overwritten. It now checks the May 2021 publication/edition/capture hashes
and completeness flags, all 151 action codes, and forward/reverse key and
segment-hash agreement; it rejects duplicate guidance pointers and creates
output files exclusively. Seven focused tests pass, and the retained normative
audit passes the new checks. The qualified native 167-reference list was not
rewritten. See the [native guidance reference review
note](../../../docs/accreditation-native-guidance-references-20261026.md#build-tool-review-fix--27-october-2026).

AC-11 local request-validator review found date parsing that ignored all input
after the first ten characters. The validator now accepts only an ISO calendar
date or a parseable ISO timestamp; malformed trailing text is rejected. The
focused `tests.test_accreditation_requests` suite passed 18 tests under
repo-local Python 3.15.1 at that checkpoint. Review follow-up also found that
narrative `EditedAt` and `VersionNumber` were not validated; both now require a
parseable date and a positive integer, respectively. The updated focused suite
passes 19 tests. This does not close native request/response handling,
operational identity, alert qualification or the AC-10 expectation gate.

## 27 October AC-13 validator review fixes

Review of `scripts/ppg_accreditation_decisions.py` found date suffix
truncation, duplicate response-event keys, missing retained-decision
qualification for external clearance, and overdue-state checks limited to
`outstanding`. The validator now requires exact ISO dates/timestamps, unique
response-event keys, a resolvable decision reference for external clearance,
and explicit overdue state for past-due outstanding, response-prepared and
disputed conditions. Internal action completion does not clear an external
condition. Response-event dates must not be future-dated or run backwards, and
external-response references must contain non-whitespace text. Malformed
scope collections and supersession keys produce contract errors rather than
raw type errors. A condition-clearance reference must now identify a distinct,
later decision from the same issuer, framework and review context as the
decision that imposed the condition. A same, earlier or unrelated decision
cannot clear it.

`tests/test_accreditation_decisions.py` and `tests/test_change_impact.py` pass
21 tests and 3 subtests with repo-local Python 3.15.1 and offline pytest 9.0.3;
the module/tests compile and `git diff --check` passes. No native decisions,
conditions or changes were written. Source/version linkage, issuer authority,
native readback, conflicts and isolated recovery remain open, so AC-13 and the
track remain partial. The full seven-module focused accreditation slice passes
85 tests and 5 subtests.

An additional chronology review found that response-event timestamps were
truncated to UTC calendar dates before ordering, allowing reversed same-day
instants to pass when their offsets crossed midnight. Timestamp comparisons now
normalize both instants to UTC and preserve exact ordering; date-only records
retain date-level comparison. The targeted decision suite passes 18 tests under
repo-local Python 3.15.1, and the edited module/test compile with a clean
`git diff --check`. No native records changed. This is local validator evidence
only; AC-13 source authority and native conflict/recovery qualification remain
open.

## 27 October AC-13 future event-date review

A follow-up AC-13 date-boundary review found that change proposal dates and
human impact-review dates were parsed but not bounded by the case `as_of` date.
The validator now rejects future `ProposedAt` and `ImpactReviewedAt` values while
allowing legitimate future `EffectiveAt` values. The focused decision suite
passes 20 tests under repo-local Python 3.15.1; module/test compilation and
`git diff --check` pass. No native records changed. Native issuer authority,
readback, conflict handling and isolated recovery remain open.

## 27 October AC-13 decision timestamp ordering review

Review found decision supersession and condition-clearance checks compared issue
dates only, allowing reversed same-day timezone-aware decisions. The validator
now compares exact UTC instants when both issue values include timezones and
falls back to date ordering otherwise. The focused decision suite passes 22 tests and the seven-module accreditation
slice passes 105 tests under repo-local Python 3.15.1; module/test compilation
and `git diff --check` pass. No native records changed. Native issuer authority, readback, conflict
handling and isolated recovery remain open.

## 27 October AC-12 validator review fixes

Review found that the practice-to-improvement validator truncated timestamps to
their first ten characters, accepted Python booleans as integer sample and
measurement counts, and did not require a measurement's action reference to
belong to the same finding. The validator now requires a complete ISO date or
parseable ISO timestamp, exact integer types for counts, and matching
finding/action identity. Regression tests cover each condition. The focused
`tests/test_accreditation_improvement.py` suite passes 16 tests under
repo-local Python 3.15.1. No native record was changed; the local fixture
results do not qualify native missing-source presentation or restricted-user
access. AC-12 and track acceptance remain partial.

Follow-up validator review found that nonempty limitation arrays could still
contain blank or non-text entries. Observation and measurement records now
require every limitation entry to be nonblank text. The focused
`tests/test_accreditation_improvement.py` suite passes 17 tests on repo-local
Python 3.15.1; compilation and `git diff --check` pass. No native records
changed. Native missing-source presentation, human review and restricted-user
access remain open.

Further review found that observation, completion and effectiveness-judgement
dates were parsed but not bounded by the case `as_of` date. The validator now
rejects future observations, completed-action dates and human judgement dates;
timezone-qualified timestamps are normalized to UTC before date comparison. The
focused improvement suite passes 18 tests under repo-local Python 3.15.1, with
compilation and `git diff --check` clean. No native data changed. This closes
local date-boundary validation only; AC-12 native and human-review gates remain
open.

Scope-reuse validation review found that the AC-12 improvement-case validator
checked explicit source/target mappings and disabled automatic inheritance, but
did not enforce the declared rationale field, validate supplementary-evidence
versions for that decision, or require actor/decision/date provenance for a
human reuse decision. It now requires the explicit requirement identity and
rationale, checks supplementary evidence keys against retained evidence
versions, and requires a dated human decision for non-unknown outcomes. The
focused improvement suite passes 21 tests on repo-local Python 3.15.1;
compilation and `git diff --check` pass. No native data changed. This is local
fixture validation only; AC-12 native and human-review gates remain open.

## 27 October AC-12 fail-closed access allow-list review

Review found a malformed string allow-list could pass substring membership and
expose fixture title/snippet details if a caller skipped case validation.
`evidence_view` now fails closed for non-object access maps, non-list allow-lists,
and non-string or blank keys; reverse navigation inherits the generic restricted
response. The focused improvement suite passes 22 tests and the seven-module accreditation
slice passes 106 tests under repo-local Python 3.15.1; module/test compilation
and `git diff --check` pass. No native records
changed. This strengthens local fixture behavior only; authenticated native
restricted-principal access remains untested.

## 27 October AC-11 FlowAgent cross-check

The FlowAgent account/tenant readback matched the saved Queensland Health
identity, and default-environment routing resolved explicitly. A detail read
for one Started PPG flow from the identity-qualified M365 CLI mismatch cohort
returned `flowFailureAlertSubscribed=true`, agreeing with the M365 detail value
and not its collection-list value. This cross-check does not reconcile the
source discrepancy or establish alert recipients/delivery. Private receipt:
`.local/accreditation-ac10-search-20261027/flowagent-alert-crosscheck-20261027.json`.
The same-environment `list_flows` read returned the matching flow ID and state
but omitted the failure-alert property, so it cannot reconcile the discrepancy
either. A full display-name search returned no rows; the shorter `Generate
cover` search returned the exact ID. Private list receipt:
`.local/accreditation-ac10-search-20261027/flowagent-list-crosscheck-20261027.json`.
Installed CLI 12.0.0-beta.f682e10 source inspection confirms list returns raw
collection rows and detail returns the raw entity; neither maps or normalizes
the alert flag. The difference is present in collection versus entity response
data, but the service cause and recipient/delivery behavior remain unknown.
Source hashes are in `.local/accreditation-ac10-search-20261027/m365-flow-cli-source-audit-v2-20261027.json`.
The exact flow permissions read returned two user principals (`Owner` and
`CanEdit`). Microsoft's per-run alert guidance names the owner/co-owners as
recipients for known fixable failures, so these are candidate recipients if
the detail flag is authoritative. Actual enabled state and delivery remain
unqualified; weekly-digest recipients/settings were not inspected. See the
[official guidance](https://learn.microsoft.com/en-us/power-automate/understand-flow-failure-notifications)
and private owner receipt
`.local/accreditation-ac10-search-20261027/qualified-flow-owner-read-20261027.json`.
No flow changed or ran and no email was sent; AC-11 remains partial.

## 27 October iterative review and verification

- [x] Task: Apply AC-13 clearance-reference and confidentiality review fixes (`359a04a`).
- [x] Task: Require condition-clearance decisions to match scope (`dc776c2`).

The AC-13 review tightened clearance linkage: the cited decision must be
distinct, later than the decision that imposed the condition, and match its
issuer, framework, review context and scope. The focused decision/change-impact suites
pass 21 tests and 3 subtests on repo-local Python 3.15.1. Review also found
internal procedure identifiers in three shared notes; those identifiers were
replaced with a pointer to the ignored exact-read receipts.

Full Python unittest discovery passes 1,509 tests with four skips using
`.venv/bin/python` and the repository runner's import paths. The Node selection
used by `scripts/run_portable_tests.py` passes 160 tests. The combined runner's
.NET document build was not repeated: the installed SDK remains 11.0.100-rc.1
instead of pinned 10.0.402. The authenticated internal browser reached the
Queensland Health recovery requirements list without a sign-in prompt; this
confirms current page access only and does not close restricted-principal or
missing-artifact behavior. AC-13, AC-09 and full track acceptance remain open.

## 27 October AC-06 public-guideline disambiguation

The public Queensland Health source screen identified QH-GDL-416, *Criteria
Led Discharge*, version 5.0 effective 1 June 2026, as a current statewide
guideline. It is a distinct publication from the overdue local *Discharge
Summary - Completion & Distribution Procedure* and does not replace that
procedure or prove its approval. The local capture remains marked `OVERDUE`
(review 2025-08); its printed approval signature cell is blank. Keep the
existing NSQHS mappings `Proposed` and assessments `Unknown`. No native record
or source file changed. The bounded official-source disambiguation is recorded
in [the AC-06 content screen](../../../docs/accreditation-ac06-discharge-procedure-relevance-screen-20261026.md#public-statewide-guideline-disambiguation--27-october-2026).
AC-06 source authority and current local approval remain unresolved.

## 27 October AC-06 related-source distinction

A signed-in, site-scoped exact-title SharePoint search surfaced the already
captured *Discharge Planning and Estimated Date of Discharge Determination
Procedure*, internal version 5.0, effective September 2022 and reviewed June
2025. Its supporting-documents section lists a separate discharge-summary
completion-and-distribution procedure. The archived PDF is a related local
publication, not a replacement edition; its capture metadata still says
`Unconfirmed` and contains no authoritative-source or replacement link. Three
distinct OneDrive source copies are retained with identical bytes. Search
results also included Catalogue/recovery rows and generated review materials,
not independent approval evidence. See the [AC-06 content screen](../../../docs/accreditation-ac06-discharge-procedure-relevance-screen-20261026.md#related-local-discharge-planning-source--27-october-2026).
The target completion-and-distribution source remains `OVERDUE`; mappings
remain `Proposed` and assessments `Unknown`. No native data changed.

## 27 October AC-12 access allow-list whitespace review

A follow-up review found that the allow-list guard rejected empty keys but still
accepted whitespace-only strings. `evidence_view` now rejects both before key
membership checks, and a regression test verifies the generic restricted result
contains no title or snippet. `tests.test_accreditation_improvement` passes 23
tests on repo-local Python 3.15.1; the connected eight-module accreditation
slice passes 115 tests. No native records changed. Authenticated
restricted-principal behavior remains untested; this is local fixture proof.

## 27 October AC-13 exact native preflight

A fresh identity-verified read of the exact versioned External Decisions and
Decision Events lists returned zero items in each and confirmed both inherit
site permissions. The versioned Evidence Versions list contains four unique
keys: two synthetic NSQHS pilot versions and two versions of the separate PPG
Discharge Summary source. None is an external decision source. The synthetic
NSQHS evidence file explicitly tests only file identity, mapping and unknown
assessment behavior; it contains no decision, audit or compliance assertion.
No native writes occurred. I did not create decision/event records or attach
unrelated evidence to simulate issuer authority. Private receipt:
`.local/accreditation-ac13-native-20261027/preflight.json`. Native source-backed
decision readback, issuer authority, conflicts and isolated recovery remain open.

The archive preview's Version History pane for this related planning procedure
shows SharePoint file versions 1.0 and 2.0 (both 135 KB, modified one second
apart on 23 October). The pane does not expose either version's bytes or hash,
so byte equality is unproven. These labels are distinct from printed procedure
edition 5.0 and the three OneDrive source-copy labels 1.0. See the AC-06 screen
for scope and receipt. This is archive-history evidence only; it does not
establish local source approval/currency or close AC-06.

## 27 October AC-15 synthetic workspace page

The retained M365 CLI created five additive, non-default views filtered by the
exact indexed context, mapping, assessment, evidence-version, and requirement
keys for the synthetic NSQHS pilot. A draft Article page binds those views and
renders one context, two Proposed mappings, two Unknown assessments, both
retained evidence versions, and two requirement rows with exact page-10 capture
links. Its visible text states that this is a synthetic technical pilot, that
mapping/evidence presence cannot mark a requirement met, and that filters do
not change access. The page remains Draft; native metadata reports major
version 0 and no first-published date. No permissions or list items changed.
The query-to-response example now has one synthetic request with an owner role,
requested/due dates and open state, plus assignment and late-response events
bound to the exact evidence version. Read-only replay found no duplicates and
preserved the existing Unknown assessment, human edit, Proposed mapping and
both file versions. The authenticated internal-browser read displayed the
request-event rows with receipt-only, open and Unknown semantics. Two formatted
headings now make contact/accountability and local snapshot status visible. The
contacts section states that no operational person or role owner is assigned;
the snapshot section identifies the local AC-07 manifest by its validation
hash and counts and says that isolated native recovery is not qualified. A
fresh exact-site inventory of 107 lists found no dedicated snapshot/manifest
list and zero rows in `PPG Accreditation Responsibilities`. The page remains a
draft, and this status disclosure is not a native manifest object or recovery
receipt. Ordinary-user/restricted access tests, an assigned operational
contact, AC-14 denominators/refresh times, and snapshot export/recovery remain
open. AC-15 and AC-14 remain partial. Private readbacks include
`.local/accreditation-ac13-native-20261027/pilot-page-readback-20261027T115525Z.json`
and `.local/accreditation-ac13-native-20261027/pilot-contact-snapshot-panel-readback-20261027T115812Z.json`.

## 27 October METEOR public print-view lineage recheck

The generated Technical PDF representation was fetched for all 25 current and
17 prior Stroke Clinical Care Standard indicator IDs. Each of the 42 requests
returned HTTP 200; extracted text contained no relational-attribute,
supersession, predecessor/successor, replacement or revision/version-history
terms. Per-item response codes, byte counts and hashes are retained in the
private receipt `.local/accreditation-stroke-acquisition-20261027/meteor-item-technical-pdf-probe-recheck-v2.tsv`.
The check adds public print-view coverage but yields no item-level crosswalk.
The official METEOR API guide requires an approved registered account,
subscription and HMAC authentication; the API response's `links` and
`versionId` remain unexamined, and no account or key was created. AC-17 source
completeness remains false. See the [selection record](../../../docs/clinical-care-standard-selection-20261026.md).

## 27 October AC-14 native view and calculation qualification

A fresh read-only SharePoint REST GET through the retained Toolkit client
verified the four exact draft-page views after their 23:17 AEST edits:
context-filtered mappings and assessments, four selected May 2021 requirement
keys, and all four selected evidence-version keys. Their saved view identities
remain additive (non-hidden, non-personal, non-default; row limit 50); no native
records or permissions changed. A complete authenticated browser read verified
the corresponding rendered row sets. The source link opened to the exact PDF
URL and page fragment, but the browser did not expose document text or a rendered
page; byte/hash readback remains separate evidence.

SharePoint's documented List totals summarize items within a view; calculated
columns are limited to same-list/library columns and row-local calculations.
That does not provide AC-14's distinct-key cross-list joins. The six counts are
therefore an owner-read as-of reconciliation, not a dynamic native metric.
Continue by qualifying an existing authorized standard refresh route and
restricted-principal behavior; do not mark AC-14 complete until both are
evidenced. See [the AC-14 reconciliation](../../../docs/accreditation-ac14-view-row-reconciliation-20261027.md)
and private receipts `.local/accreditation-ac13-native-20261027/ac14-view-definitions-v4-20261027.json`
and `ac14-page-full-render-20261027T132353Z.json`.

A fresh identity-validated management read then enumerated 86 unique
account-visible flows in the Default environment and read all 86 exact
definitions. One Started “PPG | On-demand standards and relationship check”
flow references only Standards Mappings and Standard Requirements among the ten
AC-14 lists and includes an Excel Online Business script action. It is not a
qualified six-metric refresh route: workbook entitlement/output and access
behavior are unqualified, and it does not reference the context, assessment,
evidence-version, request, improvement, external-decision, or decision-event
lists needed by the six contracts. The flow was not run or changed. This
inventory covers flows visible to the pinned account, not an admin/tenant-wide
inventory. Private receipts:
`.local/accreditation-ac13-native-20261027/ac14-existing-refresh-flow-inventory-20261027.json`
and `ac14-refresh-flow-candidate-detail-20261027.json`. AC-14 remains partial.

## 27 October AC-14 as-of metrics and conditional draft refresh

The 23:35 AEST retained-Toolkit read repeated all eleven scoped list queries
with page-size-one terminal pagination. It reconfirmed six separate pairs:
missing-evidence candidate 0/0, stale PPG source currency 2/2, Proposed mappings
4/4, applicability Unknown 4/4, overdue actions 0/0 and known outstanding
conditions 0/0. No completeness, readiness or decision state was inferred. The
existing unpublished pilot-page draft was refreshed by conditional SharePoint
REST MERGE using its current ETag; native readback found all six metric values,
the prior seven List/view identities, and Draft/unpublished status at page
version 0.15. A newly loaded authenticated internal-browser tab rendered the
new 23:35 AEST note. The page remains a static owner-read snapshot; continuous
refresh and authenticated restricted-principal behavior remain open. AC-14
stays partial. See [AC-14 reconciliation](../../../docs/accreditation-ac14-view-row-reconciliation-20261027.md)
and its new private receipts.

## 28 October AC-17 METEOR relationship recheck

A fresh public-page read confirms the 2026 METEOR indicator set 817660 formally
supersedes 2019 set 719072 and lists its 25 linked indicators; the 2019 set
shows the reciprocal superseded-by relation and its 17 indicators. Current
indicator 817898 links back to set 817660 with Standard registration date
10 June 2026. This refreshes set identity, counts, and one item-to-set link; it
does not establish item-to-item lineage or the items' complete revision
sequences. No API account/key, local binary capture, or native write was made.
Source completeness remains false. See [the selection record](../../../docs/clinical-care-standard-selection-20261026.md#28-october-direct-meteor-relationship-recheck).

The exact retained item captures were also reconciled by publisher code: all 17
prior codes and 25 current ledger codes parsed and matched their respective
capture/ledger values. Fourteen shared codes yield exact old/current item
ID-and-hash candidate pairs; 11 current codes and three prior codes have no
same-code counterpart in the other set. This is code-based candidate evidence
only, not formal publisher lineage or a crosswalk. Item revision sequences
remain unresolved. The source ledger retains every candidate and disposition;
no item relationships were inferred or written natively.

## 28 October AC-17 same-code item comparison

The public METEOR `Compare items` selector on current item 817898 resolved
prior item 719046 and displayed its metadata. Both records concern code 1a and
ambulance stroke screening, while age/applicable-setting scope, population
wording, numerator detail, and cited Stroke Foundation sources differ. This
documents a same-code content candidate and a material content change; it does
not establish item lineage, equivalence, or a formal crosswalk. The pair and
field-level disposition are retained in
`config/accreditation-stroke-source-ledger-v1.json` under
`itemPairComparison20261028` and in the [selection record](../../../docs/clinical-care-standard-selection-20261026.md#meteor-same-code-item-content-comparison--28-october-2026).
Item revision sequences and full source completeness remain unresolved.

## 28 October AC-14 exact-page refresh-boundary read

The qualified CLI `m365 spo page get` read the exact Clinical Leadership
pilot page as Draft v0.19, ETag 41, modified 09:05 AEST. The six displayed
counts and freshness timestamp remain static text from the 09:04 AEST
owner-read; the page instructs users to reload embedded views and reconcile
before relying on them. No current-at-read metric claim follows from this
page-only GET. This confirms that the native Lists views and static summary
text have different refresh behavior. No page/list write, flow run, schedule
change, notification, or permission change occurred. Continuous calculation,
restricted-principal behavior, and any scheduled-flow activation gate remain
open. See [the AC-14 reconciliation](../../../docs/accreditation-ac14-view-row-reconciliation-20261027.md#exact-modern-page-readback-after-refresh--28-october-2026-0928-aest).

## 28 October AC-17 API route boundary

The official METEOR API guide and subscription page require a registered,
approved account and subscription key/secret. The public endpoint list provides
Indicator-by-ID and search routes, but the inspected API schema has no item
history route. A direct unauthenticated GET for item 817898 returned HTTP 403
from Cloudflare, so it does not reveal whether the API itself allows anonymous
reads or what the authenticated response would contain. No account, key,
subscription, or request was created; no credentials were sent. This bounds the
publicly available evidence but does not prove item lineage is unavailable to
the publisher account. Item history/crosswalk and source completeness remain
unresolved. See the [selection record](../../../docs/clinical-care-standard-selection-20261026.md#meteor-api-route-qualification--28-october-2026).

## 28 October AC-17 advanced public export check

METEOR's public Advanced options generated separate Word exports for current
item 817898 and prior item 719046 with Show more and Include timestamps
selected. Text audit found registration status but no Relational Attributes
section or visible created/modified/revision/version fields. This adds a
bounded public export route to the item-page audit, but it does not establish
what the authenticated API or restricted registry contains. Export hashes,
lengths and exact limitations are in the private `.local` receipt and the
source ledger's `advancedExportAudit20261028` object. No item-history rows or
crosswalk were inferred. Item revision sequences and source completeness
remain unresolved.

## 28 October AC-15 recovery-link readback

A fresh identity-pinned GET at 09:35 AEST confirms the exact pilot page remains
Draft v0.19, its frozen snapshot link is present, the snapshot file remains at
the expected SharePoint file ID/version 1.0/20,278 bytes, and the page is not
locked. The `ListItemAllFields` response reports `__metadata.etag="40"`; the
earlier 09:28 page read recorded ETag 41 through a different command path.
The ETag fields are now reconciled as different resource properties: the
page-file response has `ETag="{PRIVATE-NATIVE-BINDING-0058},41"`, while
the expanded list item has `__metadata.etag="40"`. Both identify item PRIVATE-PILOT-PAGE-ROW, Draft
v0.19, modified 09:05 AEST, with the frozen snapshot link present. The endpoints
also return distinct `CanvasContent1` representations: the file-expanded item
gives 18,320 characters of HTML (SHA-256 `89e3a7fa…760d8f9`); the
`SitePages/Pages(43)` endpoint gives a JSON array of 11 controls, including
seven list-view controls (10,686 characters; SHA-256 `55f4d262…9217f5`). These
are different API/resource representations, not an unexplained same-property
hash or ETag conflict. No native write occurred. Private receipts:
`.local/accreditation-ac15-manifest-page-20261028/endpoint-etag-reconciliation-1793144754874.json`,
`.local/accreditation-ac15-manifest-page-20261028/canvas-endpoint-comparison-1793144772223.json`,
and `.local/accreditation-ac15-manifest-page-20261028/canvas-endpoint-structure-1793144788426.json`.
Read-only receipts are `.local/accreditation-ac15-manifest-page-20261028/fresh-read-1793144158513.json` and `.local/accreditation-ac15-manifest-page-20261028/page-etag-compare-1793144267168.json`.
This confirms the existing snapshot reference, not restricted-principal access,
dynamic metric refresh, or full workflow acceptance. AC-15 and AC-16 remain
partial.

## 28 October AC-10 authenticated All-files search follow-up

The already-authenticated Codex internal browser searched “Medication Safety Committee Terms of Reference.” The
visible results included the previously captured
`b3d20f9a5401-tor-medication-safety.pdf` and
`Attach 1 Terms_of_Reference_DRAFT_FOR_REVIEW.docx` in an accessible shared
personal drive. The latter was opened read-only in Word for the web: its v8.0
content is a draft Terms of Reference for Medicines Advisory Committee –
Cairns and Hinterland (MACCaH), a subcommittee under the CHHHS Medication Safety
Committee. Its approval and version-control tables still contain placeholders.
OneDrive's version-history pane lists all eight versions 1.0–8.0 (4–9 September
2026); none was restored, downloaded or changed. This is not an approved
parent-committee ToR or evidence-owner assignment. Historical bytes/hashes were
not read, and the bounded search does not prove absence elsewhere. No native
item, permission, message, or file was changed. The separate saved M365 CLI
Toolkit route still fails its SDK principal identity validation before issuing
a request; that CLI result does not negate the authenticated browser session.
AC-10 remains open and AC-11 request creation remains held pending an approved
local expectation and current operational accountability. See the [OneDrive
draft review](../../../docs/accreditation-evidence-expectation-followup-20261026.md#28-october-onedrive-tor-draft-content-and-version-review)
and private receipts `.local/accreditation-ac10-search-20261028/internal-browser/all-files-tor-search-followup-20261028.json` and
`.local/accreditation-ac10-search-20261028/onedrive-tor-draft-content-review-20261028T003440Z.json`.

## 28 October AC-14 owner-read and AC-15 static marker refresh

At 09:48 AEST, the owner-qualified read again reconciled all seven indexed
workspace views: 20/20 selected stable keys, no duplicates, complete terminal
pagination and inherited permissions. The six synthetic-context denominators
remain 0/0 missing-evidence candidates, 2/2 stale PPG source-currency mappings,
4/4 Proposed mappings, 4/4 Unknown applicability, 0/0 overdue actions and
0/0 known outstanding conditions. No readiness score or accreditation decision
was inferred. After a fresh page preimage at Draft v0.19/ListItem ETag 40, a
conditional REST MERGE changed only the static freshness marker. It returned
HTTP 204 and advanced the page once to Draft v0.20/ListItem ETag 41. Exact
readback preserved all six metrics, seven view bindings, two text controls,
the three recovery-list links, frozen snapshot link, draft state and inherited
permissions. A new authenticated internal-browser render showed the updated
09:48 AEST marker and metrics. No lists, permissions, source versions, flows,
schedules or notifications changed. Static as-of text is now current to this
owner-read; continuous/dynamic metrics and authenticated restricted-principal
behavior remain open. See [AC-14 reconciliation](../../../docs/accreditation-ac14-view-row-reconciliation-20261027.md)
and private receipts `.local/accreditation-ac13-native-20261028/*followup2*`
and `.local/accreditation-ac15-manifest-page-20261028/refresh-static-freshness-followup2/`.

At 09:53 AEST, the installed CLI for Microsoft 365 successfully read the exact
modern page. It remains Draft v0.20, modified 09:49 AEST; the file endpoint ETag
is `{PRIVATE-NATIVE-BINDING-0058},42`. `CheckOutType=2` means None
(not checked out) per Microsoft's SharePoint enum. The file ETag and ListItem
ETag 41 belong to different resources; the earlier endpoint reconciliation
remains valid. This read required no sign-in and made no change. It confirms the
draft's current identity, not fresh or dynamic metrics. Dynamic calculation and
authenticated restricted-principal behavior remain open.

At 11:01 AEST, fresh exact-context CLI reads reconciled the scoped records again:
one synthetic context, four May 2021 requirement rows with the pinned capture,
four Unknown assessments, four Proposed mappings, two exact evidence versions,
one OVERDUE Catalogue row for the two PPG mappings, one open request, two
request events, one improvement case with no action reference, and zero external
decision or decision-event rows. The recomputed six values match the 09:48 page
snapshot (0/0, 2/2, 4/4, 4/4, 0/0, 0/0); the page was not rewritten because no
metric changed. This is a manual identity-qualified CLI read, not a restricted-principal
test or continuous refresh. Receipt: `.local/accreditation-ac13-native-20261028/ac14-denominator-current-readback-20261028T0101Z.json`.

## 28 October AC-18 source-handoff revalidation

At 09:55 AEST, repo-local Python 3.15.1 reran the local indicator handoff
against the current source ledger and pinned capture root. It byte-verified all
25 current METEOR indicator captures, all eight quality-statement locators, the
Standard PDF and the 817660 set capture. The generated metadata retains zero
catalogue bindings and zero native-eligible records, copies no definition prose,
infers no quality-statement relationship, and keeps item history unresolved and
`sourceCompletenessClaim=false`. No native data changed. This is local selected-
slice integrity only; the assigned catalogue identities, native target owner,
AC-16/17 dependencies and source completeness remain unresolved. Receipt:
`.local/accreditation-ac18-preflight-20261028/indicator-preflight-followup-0955.json`.

## 28 October AC-10 Outlook attachment recheck

In the already-authenticated Outlook Web session, a read-only All folders
search for `hasattachments:yes "Medication Safety Committee"` opened the
18 September CMO-office message in the “Medication Safety Committee Meeting
Minutes - Draft” conversation. The attachment panel lists
`Standard 4 - Medication Safety Committee Terms of Reference — retained revised attachment.docx` (198 KB displayed); the message describes it as
updated for further review. A second query,
`hasattachments:yes "ToR" "Medication Safety" after:2026-09-18`, returned no
results. Neither result establishes approval, currentness or absence elsewhere.
The attachment was not opened or downloaded; mailbox state was unchanged and no
message was sent. AC-10 remains open. See
`docs/accreditation-evidence-expectation-followup-20261026.md`.

## 28 October AC-18 fresh catalogue scan

At 10:10 UTC, the exact `PPG External Publications` list read returned 852
rows; 852 keys were unique and all payloads parsed. A local metadata-only scan
found zero rows matching the 25 current or 17 historical METEOR IDs and no
“Stroke” text. This is scoped to the exact list and does not establish absence
from other SharePoint stores or provide assigned catalogue identities. No
native item or permission changed. Private raw and sanitized receipts:
`.local/accreditation-ac18-preflight-20261028/catalogue-current-read.json` and
`.local/accreditation-ac18-preflight-20261028/catalogue-current-read-audit.json`.

## 28 October AC-14 refresh-flow route recheck

The current FlowAgent `list_environments` read for `Default` timed out, while
the M365 CLI flow-list command returned an environment-access error for that
environment. These failures do not show whether a qualifying refresh flow
exists. No flow, schedule or notification changed. AC-14 remains partial; its
standard refresh route and restricted-principal behavior are unresolved. See
the private receipt `.local/accreditation-ac13-native-20261028/ac14-flow-route-recheck-20261028.json`
and [AC-14 reconciliation](../../../docs/accreditation-ac14-view-row-reconciliation-20261027.md).

## 28 October authenticated Power Automate portal read

After the CLI route failed to enumerate flows, the already-authenticated
internal browser opened the exact Default environment. The account banner
matched the expected Queensland Health user. My flows showed a loading table
and “zero found”; All flows also remained Loading, including after one refresh.
Shared with me reached an empty state, which covers only flows shared with this
account. No terminal environment-wide inventory was returned, so no absence
claim is warranted.
The session required no new sign-in and no flow or other native state changed.
AC-14 remains partial. Private receipt:
`.local/accreditation-ac13-native-20261028/ac14-flow-portal-read-20261028.json`;
see the [authenticated portal read](../../../docs/accreditation-ac14-view-row-reconciliation-20261027.md#28-october-authenticated-portal-flow-list-read).

## 28 October exact-environment FlowAgent recheck

FlowAgent's retained account and tenant matched the browser identity. Supplying
the exact Default environment ID allowed the same client to return a 50-row
first page; the tool has no pagination cursor, so it is not a complete
inventory. Targeted `readiness`, `accreditation`, `denominator`, `metrics`,
`freshness` and `summary` name searches returned no rows. The existing PPG
Workspace quiet-status flow projects unrelated QW3 source/checkpoint state, and
the monthly due/overdue workflow produces a separate report; neither computes
the six AC-14 cross-list denominators. Both definitions were read only and
neither flow was run or changed. Differently named candidates remain possible;
no new client or identity was used. AC-14 remains partial. See the [exact
environment reconciliation](../../../docs/accreditation-ac14-view-row-reconciliation-20261027.md#28-october-exact-environment-flowagent-recheck)
and private mode-0600 receipt
`.local/accreditation-ac13-native-20261028/ac14-flowagent-targeted-inventory-20261028.json`.

## 28 October post-inaugural mailbox search

An authenticated All folders attachment search after 8 October surfaced a
22 October PMAQ Accreditation Committee chair EOI with a PMAQ role description
and PMAQ ToR v4.0; this is a distinct committee and was not opened or saved.
A separate attached-minutes search returned the earlier establishment email
and inaugural invitation, with no post-inaugural CHHHS committee minutes or
approved Medication Safety ToR in the visible results. These bounded search
results do not establish absence outside the result set. AC-10's current ToR
and operational owner remain unresolved. See the [expectation follow-up](../../../docs/accreditation-evidence-expectation-followup-20261026.md#28-october-post-inaugural-attachment-search); no mailbox or native state changed.

## 28 October AC-18 focused regression verification

The focused Python 3.15.1 regression run found the synthetic quality-statement
fixture omitted the exact required `acsqhc:stroke-ccs-2026` edition assertion.
The source-edition guard was correct; the fixture now carries the selected
edition. All 3 focused tests pass (construction, changed-byte refusal, and
path-traversal refusal). A fresh production preflight reproduced the 10:02
receipt byte-for-byte, verifying the selected local capture slice but leaving
native bindings at zero, item history unresolved, and source completeness false.
No native record changed. See the [AC-18 preflight follow-up](../../../docs/accreditation-ac18-native-shape-preflight-20261028.md#28-october-focused-regression-verification).

## 28 October AC-10 meeting-minutes ToR search

Read the authenticated SharePoint preview of
`Medication Safety Committee Minutes 17.09.2026.pdf` and searched its ToR
mentions. The page-6/6 “Committee Work Plan” entry “Terms of Reference (due
July 2027)” is listed under the Clinical Governance Oversight Committee, with
annual timing and Secretary responsibility. It is not evidence of the
Medication Safety Committee's own ToR approval, currency, or operational
ownership. No history or source bytes were inspected and no native state
changed. AC-10 remains open. See the [expectation follow-up](../../../docs/accreditation-evidence-expectation-followup-20261026.md#28-october-medication-safety-committee-minutes-tor-search)
and private receipt
`.local/accreditation-ac10-search-20261028/medication-safety-minutes-tor-search-20261028.json`.

## 28 October AC-14 exact Site Pages list read

At 13:09 AEST, the retained, identity-pinned CLI client made a fresh read-only
SharePoint REST query for the exact `Site Pages` list metadata. It returned
list ID `PRIVATE-NATIVE-BINDING-0028`, entity type
`SP.Data.SitePagesItem`, inherited permissions (`HasUniqueRoleAssignments=false`),
and target page item PRIVATE-PILOT-PAGE-ROW. This resolves the list identity required for a
conditional flow update; it does not qualify the flow action, ETag retrieval,
or runtime. Private mode-0600 receipt:
`.local/accreditation-ac13-native-20261028/site-pages-list-metadata-read-20261028.json`.

At 13:17 AEST, a fresh, read-only CLI reconciliation of the exact synthetic
context returned four unique Proposed mappings, four Unknown assessments, two
linked evidence-version keys, one exact Catalogue row marked OVERDUE, one
improvement case with a null `actionReference`, and zero decisions or decision
events. The two PPG mappings resolve to native file version 2.0 and
`DocumentUID:PRIVATE-NATIVE-BINDING-0060`; the two fixture mappings
resolve to synthetic evidence version 1.0. Every scoped query reached its
terminal page. This supplies exact join identities for the stopped-flow
calculation; it does not qualify connector action execution, flow pagination,
or page mutation. Private mode-0600 receipt:
`.local/accreditation-ac13-native-20261028/ac14-flow-join-inputs-20261028T0312Z.json`.

## 28 October AC-14 stopped-flow candidate and authoring-route check

A 13:20 AEST native schema read confirmed the single `PPG Accreditation
Expectations` item is a `synthetic-fixture` with `PublisherObligation=false`,
the selected improvement case has no `ActionReferenceKey`, and the exact
External Decisions and Decision Events lists have zero items. Decision Events
expose `ConditionKey`, `DueDate`, `EventState`, and internal action references;
the candidate therefore fails closed if any such row appears instead of
claiming a zero condition/action count without evaluating it. The source
identity check also rejects unjoined PPG versions or Catalogue rows. Private
mode-0600 receipts:
`.local/accreditation-ac13-native-20261028/ac14-indicator-schema-crosscheck-20261028T0320Z.json`
and
`.local/accreditation-ac13-native-20261028/ac14-condition-action-state-read-20261028T0324Z.json`.

A local-only, daily, single-concurrency SharePoint candidate now contains
bounded reads, stable-key/pagination and exact-join guards, six separate
counts, a unique freshness-block replacement, conditional ETag MERGE,
unchanged replay, and exact draft-page readback. It uses only the already
connected Standard SharePoint reference, has no notification action, and is
intended to be created Stopped. Its first 49-action preflight was ready; after
adding seven join/edition guards, the FlowAgent environment API timed out
while re-resolving the connection. The v3 definition validates structurally
and a local scan resolves every action dependency and confirms one conditional
page MERGE; the current connection and solution-wrap status for v3 are
unverified. The M365 CLI command search found no flow-authoring command, and
installed PAC 2.13.1 exposes only admin flow/list/action/run inspection commands
under `power-automate`, not flow creation. No flow was created, started, run,
or changed, and the page was not updated. Candidate and check artifacts are
private under `.local/accreditation-ac13-native-20261028/`.

Next: re-resolve the existing SharePoint connection and preflight the guarded
v3 definition after the environment API is reachable; if ready, create the
flow Stopped and verify its saved definition/state/connection. Runtime,
pagination behavior under real action execution, conditional conflict, and
restricted-principal behavior remain unqualified. Do not enable or run it
without explicit activation/run approval.


## 28 October AC-14 current owner-read continuation

At 12:55:56 UTC, the exact synthetic review context was freshly reconciled
through terminal, stable-key queries across the scoped lists. The six manual
counts remain 0/0 missing-evidence candidates, 2/2 stale PPG currency, 4/4
Proposed mappings, 4/4 Unknown applicability, 0/0 overdue actions and 0/0
known conditions. At 12:56:20 UTC, all seven page views reconciled to 20 exact
stable-key rows, with indexed queries, terminal pagination and inherited
permissions. The 12:56:24 UTC exact draft-page read confirms v0.20 and the static
metrics still match, but its displayed freshness sentence remains 09:48 AEST.
No page or list write was made. The current evidence is a stale timestamped
owner snapshot; dynamic refresh and authenticated restricted-principal behavior
remain open. See the [AC-14 reconciliation](../../../docs/accreditation-ac14-view-row-reconciliation-20261027.md#28-october-current-ac-14-owner-read-and-displayed-page-reconciliation--1256-aest)
and private receipts listed there.

At 12:58:55 UTC, after revalidating the exact v0.20 page preimage, assigned
writer and current denominator/view receipts, a conditional MERGE refreshed
only the static freshness marker to 12:56 AEST. SharePoint returned HTTP 204;
exact readback advanced the draft once to v0.21 / ETag 42. All six metrics,
the seven list-view bindings, recovery links, two text controls, draft status,
and inherited permissions were preserved. The authenticated internal-browser
render with a cache-busting query showed the new marker. The update is a static
as-of snapshot: dynamic refresh and restricted-principal behavior remain
unqualified, so AC-14/15 are still partial. Receipt:
`.local/accreditation-ac15-manifest-page-20261028/refresh-static-freshness-1256/readback-receipt.json`.

At 13:03 AEST, the retained FlowAgent SharePoint connection's read-only
`list_tables` operation returned 81 tables for the exact site, including all
11 AC-14 denominator lists with their exact list IDs. This improves target
qualification for a custom SharePoint-only flow but is table-discovery evidence
only: no connector `GetItems` action, pagination, metric computation, page
write, schedule or runtime was exercised. No native state changed. Receipt:
`.local/accreditation-ac13-native-20261028/flowagent-sharepoint-tables-exact-20261028T0303Z.json`.

At 13:05 AEST, FlowAgent preflight accepted a minimal daily single-concurrency
definition using the exact connected SharePoint reference to read the synthetic
review context (`overall=ready`; no solution-wrap risk). An initial preflight
caught an unsupported action-level authentication property and an incomplete
connection-reference status; both were corrected. No flow was created or run.
This does not qualify item-action runtime, full denominator calculations,
pagination, conditional page updates or failure handling. Receipt:
`.local/accreditation-ac13-native-20261028/ac14-flow-action-signature-preflight-20261028T0305Z.json`.

## 28 October AC-14 stopped flow save and native readback

After the earlier v3 status note, the current FlowAgent identity and exact
environment were rechecked. The identity matched the Queensland Health tenant;
the retained Standard SharePoint connection read Connected. Fresh preflight
accepted the corrected v7 definition with 1/1 connected references and no
solution-wrap risk. The first create attempts were rejected without creating
an object: the API rejected a read-only connection status property, then
invalid nested expression syntax, then conditional-action scoping. Those
failures were corrected in the private reproducible v7 candidate.

At 2026-10-28 03:39:07 UTC, FlowAgent created
`PPG | AC-14 Bounded Freshness Refresh`
(`<private-workflow-id>`) in the exact default environment with
state `Stopped`. A fresh full-definition readback confirms the daily Eastern
Australia recurrence, single concurrency, 59 top-level actions; FlowAgent's
exact list readback reports 68 total including nine nested branch actions.
The same readbacks confirm the exact Standard SharePoint connection, 14 GET
actions, and one context-info POST plus one
conditional MERGE to Site Pages item PRIVATE-PILOT-PAGE-ROW. The stored definition matches the
candidate's structure and logic; the service added authentication expressions
and evaluated recurrence metadata. No page/list mutation, enable, or flow run
occurred. This closes native save/readback only; AC-14 runtime, pagination,
conditional conflict, unchanged replay, restricted-principal behavior, and
AC-15 ordinary-user acceptance remain open. Do not enable or run without
explicit approval. See the [AC-14 native flow reconciliation](../../../docs/accreditation-ac14-view-row-reconciliation-20261027.md#ac-14-stopped-refresh-flow-saved-and-read-back-28-october-2026)
and private full native receipt
`.local/accreditation-ac13-native-20261028/ac14-stopped-flow-native-readback-20261028.json`.

## 28 October AC-18 target and owner-register revalidation

At 03:42:53 UTC, the exact-title `m365 spo list get` again confirmed that
`PPG Standard Indicator Definitions` does not exist in the workbench site. A
fresh exact-site FlowAgent `GetTables` result returned 81 lists with no
same-title target. Current reads of the organisational-role, appointment,
and responsibility-assignment registers returned 3, 4, and 3 rows; every
identity and evidence reference is a fictional fixture. These registers
establish no real assigned indicator/catalogue owner. This is not a broader
owner-group or ACL audit, does not prove no owner exists elsewhere, and does
not authorize creating a replacement list. No native state changed. Receipt:
`.local/accreditation-ac18-preflight-20261028/indicator-target-owner-fresh-read-20261028.json`
(SHA-256 `aac5943304ee55c34495ef79398b60bea18a32687f5da689a80197ad1cc924c7`).

## 28 October focused Conductor review fixes

The requested review of the current accreditation implementation found two
local contract-validation defects. The improvement validator now returns a
contract `ValueError` for malformed principal access maps, blank principal
keys, non-string/blank evidence keys, and unknown evidence versions instead of
leaking Python `AttributeError`/`TypeError`; a regression case covers each
shape. The decision, improvement, and request validators now reject
timestamped values without an explicit UTC offset while retaining valid
date-only fields, and normalize qualified instants to UTC before date/order
checks. Focused regression suites on repo-local Python 3.15.1 passed 143 tests
across the accreditation contract/register/source, decision, improvement,
refinement, request, indicator, guidance, native-standard, and snapshot
modules. `git diff --check` passed for the reviewed Python/test files. This
closes only that local review slice; review of the remaining config/docs/native
acceptance is ongoing, the overall track is incomplete, and no commit or
archive was made.

## 28 October AC-18 source-set completeness review fix

The AC-18 preflight's prior METEOR set check discarded links whose IDs were
not already in the expected ledger, so an extra indicator could evade the
count check. The verifier now reads the exact publisher member-relation field,
compares every ordered member ID, and requires each member link to resolve to
that same ID; extra, duplicate, and mismatched-link regressions fail. The
consolidated focused accreditation regression run passes 146 tests on
repo-local Python 3.15.1, and a fresh source-byte recheck still reports 25
current definitions, 8 quality statements, zero catalogue bindings, zero
native-eligible records, and unresolved item history. Source completeness
remains false. No native state changed; the broader review and track remain
open. See [AC-18 preflight review
fix](../../../docs/accreditation-ac18-native-shape-preflight-20261028.md#28-october-indicator-set-completeness-review-fix).

## 28 October AC-14 stopped-flow definition recheck

A fresh exact-name inventory still reports AC-14 flow
`<private-workflow-id>` as Stopped with 68 actions. Its saved
definition uses only the Standard SharePoint connector and one ETag-conditional
MERGE to existing Site Pages item PRIVATE-PILOT-PAGE-ROW; no email action is present. This verifies
save/configuration only. The flow was not activated or run, and runtime,
pagination, conflict/replay, natural-schedule, and restricted-principal checks
remain open. See [AC-14 flow recheck](../../../docs/accreditation-ac14-view-row-reconciliation-20261027.md#stopped-refresh-flow-definition-recheck--28-october-2026).

## 28 October AC-18 publisher-assertion review fix

The source-bound preflight previously verified capture bytes while trusting the
prepared ledger's indicator `PublisherCode`, release date and registration
status. It now reconciles those three assertions against the exact captured
METEOR page fields, records local field IDs and normalized-value hashes, and
rejects mismatches. The exact 25-item source set reconciles all three
assertions. The focused `tests.test_accreditation_indicator_preflight` module
passes 11 tests on repo-local Python 3.15.1; a fresh preflight verifies 25
indicator captures, 8 quality statements and 25 exact current set members.
The output remains mode 0600, has zero catalogue bindings and zero native
eligible records, and leaves `sourceCompletenessClaim=false`. No native state
changed. Item-level lineage, broader source completeness and native population
remain open. See [AC-18 source-assertion reconciliation fix](../../../docs/accreditation-ac18-native-shape-preflight-20261028.md#28-october-source-assertion-reconciliation-fix).

## 28 October AC-14 bounded runtime check

Following the user's instruction to resume native execution checks, the exact
stopped AC-14 flow was enabled once. The daily recurrence has no explicit
start time, and its first recurrence began immediately; no separate manual run
was issued. Run `PRIVATE-NATIVE-RUN-0034` succeeded from
04:19:52.856Z to 04:19:58.097Z with 63 succeeded, five expected skipped, and
zero failed actions. The flow was disabled after that run and fresh inventory
read it `Stopped` at 04:19:59.798Z.

All 12 selected-context list queries completed without continuation links:
1 context, 4 requirements, 4 assessments, 4 mappings, 2 evidence versions,
1 Catalogue row, 1 expectation, 1 request, 2 request events, 1 improvement
case, 0 external decisions, 0 decision events. The results fit the bounded
response pages and are not a whole-site inventory. Metrics read back as 0/0
missing-evidence candidates, 2/2 stale PPG currency, 4/4 Proposed mappings,
4/4 Unknown applicability, 0/0 overdue actions, and 0/0 known conditions.

The conditional SharePoint page MERGE returned HTTP 204. Item PRIVATE-PILOT-PAGE-ROW advanced from
version 0.21 / ETag 42 to version 0.22 / ETag 43. Canvas length remained
18,320 characters; the only string diff is the freshness-minute marker from
`2:56` to `4:19`; title, draft state and publication metadata remained stable.
Private mode-0600 receipt:
`.local/accreditation-ac13-native-20261028/ac14-runtime-execution-receipt-20261028.json`
(SHA-256 `8c1e8bf5e57392700013af8427c65981660e4a4d2b9e0ecd89d845d860d3a390`).

This closes one bounded runtime execution and selected-context query/readback
only. A subsequent single stale-ETag MERGE check returned HTTP 412; exact
readback preserved item PRIVATE-PILOT-PAGE-ROW at v0.22, its ETag, title and canvas hash. A same-
minute repeat then exposed a no-change defect: the candidate used a literal
time colon while SharePoint stored `&#58;`, causing unnecessary MERGE writes.
The saved `Refresh_Block` expression now HTML-escapes that colon. A FlowAgent
preview showed one changed action and 58 unchanged, with trigger and connector
bindings unchanged. A corrected successful refresh followed by a same-minute
manual replay returned `No_Change=Succeeded` and skipped the conditional
MERGE; the candidate exactly matched SharePoint's 18,320-character canvas.
The page remained v0.26 / ETag 47 with SHA-256
`d9f3d095c5974e51c2bb5960b5c5d1d50eac377a976528512701dea2ba9df38d`. The flow
is Stopped. Private AC-14 receipts:
`.local/accreditation-ac13-native-20261028/ac14-stale-etag-conflict-receipt.json`
(SHA-256 `3d61d190f45eaf7d57cfbba53f197b886a211c03c152214c29347208735f04f7`)
and
`.local/accreditation-ac13-native-20261028/ac14-unchanged-replay-receipt-20261028.json`
(SHA-256 `6fd2105a741f8c27c905458f35e9de59f6fc6f55a7b36348c8d62cc26f775588`).
Natural-schedule reliability, isolated native recovery,
restricted-principal and ordinary-user checks remain open. AC-14/15 remain
partial.

## 28 October AC-10 Graph identity renewal and OneDrive root search

The same retained M365 CLI Toolkit client completed its `form_post` Graph
identity renewal in the existing internal-browser session. An exact Graph
drive read returned HTTP 200 for the Queensland Health business OneDrive at
`<private-onedrive-host>`. A root search for “Medication Safety
Committee” returned 100 metadata hits on page one with a continuation link;
none of those first-page filenames included Medication, Committee, Terms of
Reference or ToR. Two more exact-phrase searches each returned 50 first-page
hits with continuation links, again with broad content matches. A full
attachment-filename query returned four differently named files. The searches
downloaded no file content and did not change native state. These results are
not a complete search and do not prove absence; continue using exact missing
document identities and the correct source/folder scope. Private mode-0600
metadata receipts:
`.local/accreditation-ac10-search-20261028/onedrive-root-medication-committee-page1.json`
(SHA-256 `fe51364d6a3614bc1d47776a9b0702799477f33dd0c3af06f26725da88a93633`)
and `.local/accreditation-ac10-search-20261028/onedrive-root-targeted-page1.json`
(SHA-256 `1f2030da3cddd1ab717feb1062283a903f85fcf3aed9d94f2caca92e0d2c33b3`).
This supersedes the earlier same-client identity-guard failure, but AC-10's
current approved ToR/owner and the broader missing-document search remain open.

## 28 October focused review regression checkpoint

The current focused accreditation regression selection was rerun with the
repository-local Python 3.15.1 interpreter. The first invocation omitted the
`tools/lifecycle` and `tests` import roots required by
`test_selected_prepared_verification`; after correcting `PYTHONPATH`, all 181
tests across the accreditation contracts, register/source checks, decision,
improvement, refinement, request, indicator, guidance, cloud observation,
relationship-assessment and prepared-verification modules passed. This is
focused regression evidence, not full repository CI or native acceptance.
Review of configuration, documentation and remaining native gates continues;
the track remains in progress.

## 28 October AC-14 stale-ETag conflict check

The identity-pinned SharePoint adapter freshly read unpublished Site Pages item
PRIVATE-PILOT-PAGE-ROW at version 0.22 and ETag `"PRIVATE-NATIVE-BINDING-0058,43"`. One
MERGE attempt used the stale `,42` ETag and returned HTTP 412. Immediate readback
preserved the version, ETag, title and canvas hash. The private owner-only
receipt is `.local/accreditation-ac13-native-20261028/ac14-stale-etag-conflict-receipt.json`
(SHA-256 `3d61d190f45eaf7d57cfbba53f197b886a211c03c152214c29347208735f04f7`).
The flow remains Stopped. Unchanged flow replay, isolated recovery, restricted
principal, natural schedule and ordinary-user acceptance remain open.

## 28 October AC-14 unchanged replay correction

The saved `Refresh_Block` expression now HTML-escapes the formatter's time
colon to match SharePoint's `CanvasContent1` encoding. FlowAgent surgical
preview qualified one action change (`Refresh_Block`), with 58 actions,
trigger, and connection bindings unchanged. A corrected successful refresh
followed by an unchanged same-minute replay completed with `No_Change` succeeded
and `Conditional_Page_Merge` skipped. The candidate string exactly matched the
current 18,320-character canvas. Page item PRIVATE-PILOT-PAGE-ROW remained v0.26 / ETag 47; the
identity-pinned readback hash was
`d9f3d095c5974e51c2bb5960b5c5d1d50eac377a976528512701dea2ba9df38d`. The
private mode-0600 receipt is
`.local/accreditation-ac13-native-20261028/ac14-unchanged-replay-receipt-20261028.json`
(SHA-256 `6fd2105a741f8c27c905458f35e9de59f6fc6f55a7b36348c8d62cc26f775588`).
Natural recurrence reliability, isolated native recovery, restricted-principal
access and ordinary-user acceptance remain open; the flow is Stopped.

## 28 October METEOR supersession model clarification

The current AIHW METEOR FAQ confirms that older metadata is retained and that
replacements are represented by superseded relationships rather than item
versioning. It describes predecessor/replacement links under Relational
Attributes. This clarifies the publisher's model but does not establish any
Stroke indicator pair: the retained audits found no item-level relationship
for the 17 `Qualified` 2019 items or 25 `Standard` 2026 items. The API's
authenticated `links` remain unexamined. The source ledger and selection note
now preserve this distinction; `sourceCompletenessClaim` remains false.
No native data, account, subscription, or key was created.

## 28 October AC-14 recurrence anomaly and focused contract review

At 04:45 UTC, exact FlowAgent reads showed the AC-14 flow currently `Stopped`
with `flowFailureAlertSubscribed=true`. Its saved recurrence remains daily in
`E. Australia Standard Time`, with no explicit start time. The six-run history
contained five newer successful `Recurrence` runs clustered from 14:31 to
14:34 AEST; sampled trigger details confirm the near-immediate scheduled times
and runs about 12–17 seconds apart. The actor and reason for the recurrence
cluster are unknown. No run, flow, schedule, notification setting, page or list
was changed by this read. An exact CLI for Microsoft 365 read of Site Pages
item PRIVATE-PILOT-PAGE-ROW confirms Draft v0.26, modified 14:34:05 AEST, 18,320-character canvas,
and static freshness marker 14:34 AEST. The refreshed internal-browser render
shows that same marker. This short cluster does not qualify daily recurrence
reliability. Keep the flow stopped until cadence and both per-run/digest
notification controls are reconciled. Private mode-0600 receipt:
`.local/accreditation-ac14-observation-20261028/recurrence-anomaly-readback.json`
(SHA-256 `8c48cb767120d2eef1ec5e598a846aba5bd1c047e7822c7c28219107fbfa7262`).

The ongoing code review found that both scope-reuse validators could treat the
already-mapped evidence version as supplementary; the refinement validator
also accepted nonexistent version keys. Both now require supplementary keys
to resolve to known evidence versions distinct from the mapped version. Added
positive and negative regressions pass in the focused improvement/refinement
modules (46 tests total) on repo-local Python 3.15.1. This closes only that
local validation defect; remaining configuration/documentation review and
native gates are open. No commit or archive was made.

The corrected consolidated accreditation/recovery regression selection then
passed all 196 tests on repo-local Python 3.15.1, including the indicator
preflight, native standards, request, recovery and prepared-verification
modules. The first selector attempt named a nonexistent snapshot module; the
corrected run used `tests.test_native_standards` and the `tests` import root.
This is focused review evidence, not full repository CI or native acceptance.

## 28 October AC-14 explicit recurrence anchor

Microsoft's current troubleshooting guidance says to set the recurrence
Start time to control when a schedule runs. It also lists service-level
at-least-once behavior and active copies in other environments as possible
causes of duplicate firing; neither is established for this flow. A read of
all four FlowAgent-visible environments found the one AC-14 flow in Default
and no same-name or AC-14-title copy in the other three environments. This is
not an inventory of other users' or differently named flows. Microsoft
references: [Power Automate trigger troubleshooting](https://learn.microsoft.com/en-us/troubleshoot/power-platform/power-automate/flow-run-issues/triggers-troubleshoot)
and [scheduled cloud flows](https://learn.microsoft.com/en-us/power-automate/run-scheduled-tasks).

The stopped flow's daily recurrence lacked a start time. A conditional
FlowAgent preview showed only a trigger change, with 59 top-level actions and
the SharePoint connection unchanged. The saved definition now specifies
`startTime=2026-10-29T04:19:00Z` and daily `14:19` in
`E. Australia Standard Time`, anchoring it to the first observed successful
run time. Fresh exact readback confirms the same flow ID, Stopped state,
68 total actions, the same connection and `flowFailureAlertSubscribed=true`.
The run history did not change. The automatic pre-change backup was verified:
`.flowagent/backups/<private-environment-id>/<private-workflow-id>/2026-10-28T04-50-03-503Z.json`
(SHA-256 `612cab6620d15c75e9dd88cc52a2355734a4cbbbde26c1c39a62c309a8eb3da4`).
Private mode-0600 readback receipt:
`.local/accreditation-ac14-observation-20261028/recurrence-correction-readback.json`
(SHA-256 `c9b24cf4ea41d9c5e51e757561d3311e6e7babc33fefe126c9d98e5e8ebc6a35`).
No flow run, page/list write or permission change occurred. Keep the flow
stopped until the earlier clustered firings and per-run/weekly notification
behavior are reconciled; AC-14 natural-schedule reliability remains open.

## 28 October AC-14 recurrence run-action forensics

Using the retained M365 CLI Agents Toolkit connection, the exact Site Pages
item read remains item PRIVATE-PILOT-PAGE-ROW, Draft version 0.26, modified at 04:34:05Z. Its
bounded version-history read confirms versions 0.23–0.26 were created during
the clustered recurrence interval. FlowAgent run details show that each of
the four clustered runs independently recorded `Conditional_Page_Merge` as
Succeeded with HTTP 204 and consecutive ETag counters 44–47. The fifth run
recorded that action as Skipped. Each run's `originHistoryName` and
`clientTrackingId` identify that same run; the diagnostics do not identify
who enabled the flow or explain the second-scale recurrence interval. The
successful responses prove SharePoint updates were issued, but do not establish
that each changed the page content. Private mode-0600 receipt:
`.local/accreditation-ac14-observation-20261028/recurrence-run-action-forensics.json`
(SHA-256 `e7a030623d0c9ffca49e59991594a473207a1fcdade0e95d6030e6a12d209c19`).
No flow was run in this inspection; it remains Stopped. The explicit recurrence
anchor is saved but has not been exercised. Root cause, daily reliability and
per-run/weekly notification suppression remain open.

## 28 October review continuation

The access-safe fictional evidence lookup now treats malformed principal
identities, including unhashable values, like any other restricted lookup. It
returns no title, snippet or navigation details. Added focused regressions for
non-string and blank principals; `tests.test_accreditation_improvement` passes
27 tests on repo-local Python 3.15.1. This local fix does not qualify native
restricted-principal behavior. Remaining configuration, documentation,
native-workflow, recovery and acceptance review is still open; no commit or
archive was made.

## 28 October AC-18 representation-locator review fix

Review found that quality-statement records carried PDF page and DOCX paragraph
locators but bound only the PDF hash. The local indicator preflight now verifies
the exact retained June 2026 DOCX receipt and bytes separately, includes both
PDF and DOCX capture hashes with each statement locator, and checks that the
DOCX paragraph denominator is reconciled, in range, unique, and source-ordered.
Its CLI handoff is created with mode 0600 and refuses overwrite. The focused
`tests.test_accreditation_indicator_preflight` suite passes 14 tests on the
repo-local Python 3.15.1 interpreter. A fresh local run verified 8 quality
statements, 25 indicator captures, and 25 exact METEOR set members while
keeping all native catalogue bindings and eligible records at zero. Private
output `.local/accreditation-ac18-preflight-20261028/indicator-preflight-representation-bound-20261028.json`
has SHA-256 `8bd36908a19ed37aab7e3fe36127cb0e65cd9b2f8f928e68316921ec588c6d40`.
This improves local source-to-representation provenance only; METEOR item
history, source completeness, assigned native target/owner, and native
population remain unresolved.

## 28 October targeted conductor-review continuation

Review of the local accreditation validators found malformed `scopeReuse`
containers or rows could escape as an uncaught attribute error. The improvement
validator now returns a clear contract error for a non-list container or
non-object row, with four malformed-shape regressions. The targeted
improvement/refinement pair passes 48 tests, and the consolidated
accreditation/recovery selector passes 200 tests under repo-local Python
3.15.1. `git diff --check` passes. The separate site-owner-group read found
nine group members, three Owners including the signed-in account, but this
does not establish an assigned Stroke catalogue/list owner or authorize a
native write; exact membership data stays in mode-0600 private receipts. This
is a local review slice, not a complete track review or acceptance: AC-06,
AC-08–20 and other remaining gates documented above are still open, and the
track must not be archived.

## 28 October continuation: AC-14 page render and AC-18 link validation

A newly opened authenticated internal-browser tab for the exact NSQHS
Technical Pilot page at 15:16 AEST displayed the same `14:34 AEST` freshness
marker, about 42 minutes old. The rendered page still describes the case as a
synthetic technical pilot, shows all four mappings Proposed and all four
applicability/outcome values Unknown, and reports both PPG mappings against an
OVERDUE catalogue item. This is a page-render observation, not a cache-busted
list read or fresh recurrence/runtime proof. The displayed stale marker is
additional evidence that AC-14 freshness remains unqualified; no page, list,
flow, permission or version was changed. The flow remains stopped.

AC-18 local review found that the METEOR set-member parser would ignore
insecure or noncanonical content links. It now rejects `http`, other hosts,
credentials, ports, query/fragment variants, and counts an invalid content
link as a mismatch even when a second valid link is present. Canonical relative
content links and HTTPS links to the exact METEOR host remain accepted. Added
regressions exercise these cases; all 16
`tests.test_accreditation_indicator_preflight` tests pass on repo-local Python
3.15.1 and `git diff --check` passes. This local source-validation fix does not
resolve METEOR item history, source completeness, catalogue-owned capture
identities, or native indicator population. Track review and acceptance remain
incomplete; no commit or archive was made.

A fresh production preflight against the pinned AC-17 ledger and capture root
verified 25/25 current item bytes, 8/8 quality-statement locators/captures and
25/25 set members. It reports zero catalogue bindings/native-eligible rows,
unresolved item history and `sourceCompletenessClaim=false`. Mode-0600 receipt:
`.local/accreditation-ac18-preflight-20261028/indicator-preflight-link-validation-20261028T0516Z.json`
(SHA-256 `8bd36908a19ed37aab7e3fe36127cb0e65cd9b2f8f928e68316921ec588c6d40`).

## 28 October AC-17 current-to-historical item-link audit

A hash-bound local scan revalidated the 25 current indicator captures and
compared their content links and explicit lineage labels with the 17 exact
retained 2019 item IDs. Zero current captures linked to a 2019 ID, and none
contained a searched item-lineage label. The scan only describes the captured
rendered HTML and does not rule out authenticated API relationships. Its
mode-0600 receipt is
`.local/accreditation-stroke-acquisition-20261026/item-history-crosslink-audit-20261028T0518Z.json`
(SHA-256 `c689a975fda412849189f2245b1f2c6fd8e0b69e4f6b8f12502377d8e0976497`).
No crosswalk was inferred or written; AC-17 source completeness remains false.

## 28 October AC-09 fresh native pilot-view reconciliation

Fresh authenticated internal-browser tabs rendered the selected native views
for the synthetic open context, four exact requirement actions and pinned May
2021 source locators, four Proposed mappings, four Unknown assessments, and
all four evidence versions. The human-edit sentinel remains present in the
1.01 assessment; the native PPG file versions 1.0 and 2.0 retain distinct
identities with equal byte hashes and unconfirmed publisher edition. Opening
the exact source-capture hyperlink returned its PDF URL but no accessible PDF
body, so visible source-page rendering is unproven. The read used no row
selection or mutation. Private mode-0600 receipt:
`.local/accreditation-ac09-20261027/native-pilot-browser-reconciliation-20261028T0520Z.json`
(SHA-256 `bca0b50a8298ce16872bc8507d3d8bfd56e65eaa526569146ae1f3b0b75fcf28`).
This strengthens current native rendered-view readback but leaves pagination,
restricted-principal/missing-artifact behavior, source rendering and human
acceptance open.

## 28 October AC-09 CLI source capture readback

The exact requirement-linked May 2021 NSQHS PDF was read with CLI for
Microsoft 365. Native metadata returned its exact file identity, current
version 2.0 and 2,794,382-byte size; downloaded bytes matched the pinned source
capture SHA-256. The native file-version inventory separately retained prior
version 1.0 (history ID 512). The page-specific requirement links therefore
resolve to the byte-verified native capture identity. Mode-0600 receipt:
`.local/accreditation-ac09-20261027/native-source-byte-readback-20261028T0523Z.json`
(SHA-256 `a8fe1f9093f69d4d2ce9956887f90142292ddd57ed4459966bdf5bb91cd435b1`).
The CLI result did not expose principal/app identity; this is not inferred from
the separate browser sign-in. Direct historical-byte retrieval attempts
returned 404 and 401, which do not prove absence; existing recovery evidence
continues to support the retained v1.0 bytes. No native state changed.

## 28 October AC-14 notification-control exact-target recheck

Fresh FlowAgent identity, flow-definition and run-history reads confirm the exact
Default-environment flow remains Stopped, with the saved daily 14:19 AEST anchor,
unchanged Standard SharePoint connection, and `flowFailureAlertSubscribed=true`.
The exact Azure CLI and Connectivity identities agree in the expected tenant.
The available FlowAgent surface has no alert-preference operation, and CLI for
Microsoft 365 command discovery returned no failure-alert unsubscribe command.
No run or message was triggered. Per-run suppression is not qualified and the
weekly digest state remains Unknown. Keep the flow stopped pending a read-only
inspection of the native notification setting surface or another qualified
management route. Private receipt:
`.local/accreditation-ac14-observation-20261028/notification-control-recheck-20261028T0526Z.json`.
See the [AC-14 notification-control recheck](../../../docs/accreditation-ac14-view-row-reconciliation-20261027.md#ac-14-notification-control-exact-target-recheck--28-october-2026-1526-aest).

## 28 October AC-14 per-flow failure-alert opt-out

The exact flow's existing Power Automate Details control was used to stop its
owner repair/failure alerts. A fresh exact FlowAgent read confirms
`flowFailureAlertSubscribed=false`, `Stopped`, the same 68 actions and unchanged
last-modified timestamp, daily anchor and Standard SharePoint connection. No
run or email was sent. The distinct weekly cross-environment digest is still
Unknown; retain the flow stopped. Private receipt:
`.local/accreditation-ac14-observation-20261028/flow-alert-opt-out-readback-20261028T0529Z.json`.
See the [AC-14 alert opt-out readback](../../../docs/accreditation-ac14-view-row-reconciliation-20261027.md#ac-14-per-flow-failure-alerts-disabled-and-read-back--28-october-2026-1529-aest).

## 28 October AC-14 weekly failure-digest settings check

The current user-facing Power Automate maker Settings pane exposes language,
regional format, authoring and experimental-feature settings only; it exposes no
per-run or weekly-digest preference. The pane was read-only and not saved.
Microsoft's current failure-notification guidance describes the weekly digest
across environments but gives no opt-out control. This does not establish that
suppression is impossible; it remains Unknown. The distinct Microsoft 365
Message Center digest was not changed. The flow remains Stopped. Private receipt:
`.local/accreditation-ac14-observation-20261028/weekly-digest-settings-check-20261028T0530Z.json`.

## 28 October local review fix — AC-10 fixture marker validation

Review found that AC-10's `fixtureOnly` check relied on truthiness, allowing
malformed values such as the string `false` to be treated as fixture-only and
bypass operational identity verification. The validator now requires an actual
boolean and uses that validated value consistently for author, owner, reviewer,
and reuse-actor checks. Regression coverage rejects string `false`, integer
`1`, and null. The repo-local Python 3.15.1 consolidated accreditation
selection passed 115 tests and the scoped `git diff --check` passed. This is a
local validation fix only; native configuration, documentation review, and
remaining acceptance gates are still open. See `review_checkpoint_20261028_fixture_only_boolean`
in this track's metadata.

## 28 October AC-18 exact target recheck

A fresh CLI for Microsoft 365 `spo list get --withPermissions` query against
`PPG Standard Indicator Definitions` returned the exact-target error that the
list does not exist in `PRIVATE-PILOT-SHAREPOINT-SITE`. No substitute list or records were
created. With neither the target nor an assigned artifact owner established,
AC-18 native population remains held; this site-scoped read does not establish
absence elsewhere. Private mode-0600 receipt:
`.local/accreditation-ac18-preflight-20261028/native-indicator-target-exact-read-20261028T0533Z.json`.

## 28 October local review fix — accreditation graph shape guards

Review found malformed graph collections, source objects, context memberships,
and assessment mapping-key fields could surface incidental Python exceptions
instead of contract rejections. The validator now checks object/list/key shapes
before joins, and regression coverage exercises malformed top-level and nested
values. Repo-local Python 3.15.1 ran the consolidated accreditation selection:
117 tests passed; the scoped `git diff --check` passed. No native state changed.
This local contract fix does not close source, owner, access, runtime, or human
acceptance gates. See `review_checkpoint_20261028_graph_shape_guards` in the
track metadata.

## 28 October AC-17 METEOR API lineage route

AIHW's API guide documents explicit `supersedes` and `superseded by` relation
links and read-only HATEOAS traversal. API use requires a METEOR account,
human-submitted API registration, AIHW-granted subscription, and authenticated
credentials. No account or registration was created and no API request was
made. The exact route and future verification method are recorded in the
[METEOR API lineage route](../../../docs/accreditation-ac17-meteor-api-lineage-route-20261028.md).
Item-level history and source completeness remain unresolved.

## 28 October AC-17 existing browser-session check

The existing Codex internal browser opened AIHW's METEOR API subscription page.
It displays a `Sign In` control and says an account must be logged in to submit
API registration, followed by confirmed registration before subscribing. No
login was attempted, no control was activated, and no account state changed.
This confirms the existing Microsoft 365 browser session is not an authenticated
METEOR API session; source-lineage resolution still requires an authorized
METEOR account and subscription.

## 28 October AC-14 remove unscoped decision-event read

Review of the exact stopped flow found `Read_DecisionEvents` selected every row
from the shared decision-event list without a context filter, then required the
entire list to remain empty. The exact list currently has zero rows and the
selected pilot has zero decision records. A previewed, validated edit removed
that unused read, connected `Read_Page` after the bounded `Read_Decisions`
query, and removed only the decision-event status/pagination/empty-list checks.
The preview reported one action removed, two actions changed, 56 unchanged,
with the trigger and connection references unchanged. Fresh exact readback
confirms the flow remains Stopped, per-flow alerts remain Off, the Standard
SharePoint connection and daily anchor remain unchanged, and no flow run was
triggered. The pre-update definition is retained in the FlowAgent backup. The
weekly failure digest remains Unknown, so the flow stays stopped. Private
mode-0600 receipt:
`.local/accreditation-ac14-observation-20261028/bounded-decision-event-read-removal-20261028T0543Z.json`.

## 28 October local review fix — unique assessment mapping references

The assessment contract now rejects duplicate `MappingKey` entries within one
assessment instead of accepting a repeated relationship. A focused regression
covers the duplicate case. The repo-local Python 3.15.1 consolidated
accreditation selection passed 118 tests; the scoped `git diff --check` passed.
No native state changed. See
`review_checkpoint_20261028_unique_assessment_mapping_references` in metadata.

## 28 October local review fix — malformed AC-12 evidence lookup

The synthetic evidence view now returns the same generic restricted response for
non-text or blank evidence-version lookup keys, before allowlist membership or
graph access. Regression coverage exercises forward and reverse lookup. The
repo-local Python 3.15.1 consolidated accreditation selection passed 119 tests;
the scoped `git diff --check` passed. This is local fixture hardening and does
not qualify native authorization or restricted-principal behavior. See
`review_checkpoint_20261028_improvement_lookup_key` in track metadata.

## 28 October AC-14 mailbox digest inspection

The authenticated internal Outlook search found a Microsoft Power Automate
weekly failure digest dated 26 October. Its footer offers unsubscribe from
“this type of email” through a general `FailingFlows/unsubscribe` route; the
message does not identify AC-14 as the preference scope. The link was not
opened and no notification preference was changed. Digest scope/effect remains
unverified, so AC-14 stays Stopped with per-flow alerts Off. This was a
read-only search in the existing signed-in browser session; no separate login
was needed. A fresh exact FlowAgent read afterward confirms Stopped,
`flowFailureAlertSubscribed=false`, 67 actions, and no run after the 05:43Z
definition update. See the [AC-14 mailbox digest inspection](../../../docs/accreditation-ac14-view-row-reconciliation-20261027.md#ac-14-mailbox-digest-inspection--28-october-2026-1547-aest) and sanitized private receipt `.local/accreditation-ac14-observation-20261028/mailbox-digest-inspection-20261028.json`.

## 28 October AC-14 exact flow/run recheck

Fresh FlowAgent exact-name and exact-ID reads confirm the refresh flow remains
Stopped with 67 actions and last modified at 05:43:18Z. Its six latest listed
runs succeeded, but all ended before that definition update. This is not
post-update runtime or natural-schedule proof; no run was triggered. The
SharePoint 14:34 AEST freshness marker remains stale. Weekly-digest scope and
cadence qualification remain open. Private receipt:
`.local/accreditation-ac14-observation-20261028/flow-current-readback-20261028T0557Z.json`
(SHA-256 `4f213be33a72b5dcb3a122d7b532477e3d61d5e7bbd46364a2a5a2bd84b73e90`).

Microsoft Learn's 4 April 2026 failure-notification article distinguishes
per-run flow alerts from a weekly digest across the user's environments; it
documents the former's flow setting but no digest opt-out control. The observed
type-level unsubscribe route remains unqualified. Do not activate AC-14 until
digest scope/effect and a no-email execution path are established. Source:
https://learn.microsoft.com/en-us/power-automate/understand-flow-failure-notifications.

## 28 October AC-14 fresh manual denominator readback

A fresh CLI read succeeded through the retained Microsoft 365 authentication
binding without another sign-in. It reconciled the exact synthetic NSQHS pilot
scope and all eleven selected SharePoint lists to terminal pages, checking
stable keys, edition, exact evidence versions and the source-currency record.
Results are missing-evidence candidate 0/0, stale evidence 2/2, pending
mappings 4/4, unknown applicability 4/4, overdue actions 0/0 and outstanding
conditions 0/0. The PPG mappings are stale only because their exact current
source row is marked `OVERDUE`; the two fixture mappings have unknown currency
and remain outside that evaluable denominator. No score, readiness or
accreditation outcome is inferred. This is a manual owner-session read, not
dynamic refresh, restricted-principal behavior or post-update runtime proof;
no native writes occurred. See [AC-14 fresh denominator readback](../../../docs/accreditation-ac14-view-row-reconciliation-20261027.md#ac-14-fresh-manual-denominator-readback--28-october-2026-1620-aest) and private receipt `.local/accreditation-ac13-native-20261028/ac14-synthetic-denominators-20261028T0620Z.json` (SHA-256 `aa29519529717b568cd955ed924969f3dfe57a67538d7419ee98679dc29faf14`). AC-14 remains partial; keep its flow stopped until digest scope, restricted access, and post-update runtime/cadence are qualified.

With the six exact manual counts still matching the page, a fresh exact preimage
and one conditional SharePoint MERGE changed only the freshness sentence from
14:34 to 16:20 AEST. List-item ETag 47 advanced to 48; the page is draft 0.27
and remains unpublished. A fresh `m365 spo page get` read confirmed the new
marker and all six preserved metrics. No list, file-version, permission, flow,
schedule or message changed. This proves a conditional static correction only;
restricted-principal and dynamic-refresh gates remain open. See [AC-14
conditional draft correction](../../../docs/accreditation-ac14-view-row-reconciliation-20261027.md#ac-14-conditional-draft-freshness-correction--28-october-2026) and receipt `.local/accreditation-ac14-observation-20261028/page-refresh-readback-20261028T0620Z.json` (SHA-256 `60d6ceff0caece0aa46261971da0c6cc2969c2892f1bb45e2fc1e5317e07e7b0`).

## 28 October AC-10 exact native minutes-byte reconciliation

The authenticated SharePoint search returned two same-name 17 September minute
items in the September and October folders. Exact SharePoint REST reads and
byte downloads show they are the same 326,337-byte PDF (SHA-256
`f0e1f633232ad89c2dc22da2e194586a4f1d4dfd19222def261aa6b4378a5d65`), each
native version 1.0 with no historical versions returned. The minutes say the
Medication Safety Committee's policy/procedure endorsement role will be
clarified through a ToR review and assign an action to review the ToR,
delegations, executive sponsorship and interfaces. The annual ToR entry due
July 2027 is under the Clinical Governance Oversight Committee work plan.
These are evidence that authority review remains in progress; they do not
approve or establish the currency of the Committee's own ToR. No native state
changed. AC-10 remains open. Private mode-0600 receipt:
`.local/accreditation-ac10-search-20261028/sept-minutes-exact-read-20261028.json`
(SHA-256 `a942f464329926bec23d6161059b406f0f0f3ed97c94235c1add1bcb70294381`).

## 28 October AC-10 signed-copy approval evidence recheck

A fresh read-only SharePoint REST read of the exact CMO-folder PDF returned
file UniqueId recorded in the private receipt, native version 1.0,
length 374,597 bytes, no prior native versions, and the same SHA-256 as the
26 October capture (`e7a874705f68ad507b62a7e84adcb344d42504bb937e4c9bf753210940b306c9`).
Rendered printed/PDF page 6 shows a version 4.0 approval block identifying the Chair and Chief Medical Officer, dated 31 July 2026, and a visible
signature. `pdfsig` reports the embedded DocuSign SHA-256 signature bytes as
valid, signed 3 August 2026. This is the strongest approval-bearing ToR copy
located so far; it does not independently validate the signer certificate or
cover the complete current PDF. A later v5 draft and September minutes still
leave currentness/supersession uncertain, and the ToR's Secretariat role has
not been bound to a current person-owner or catalogue identity. AC-10 remains
partial. No native state changed. Private mode-0600 receipt:
`.local/accreditation-ac10-search-20261028/signed-v4-tor-approval-evidence-20261028.json`
(SHA-256 `155e623529537d776e04dcec22c2fe3a01783b65907f0b80da00ab9aef5e95ff`).

## 28 October AC-17 public METEOR advanced-export check

The public Advanced options Word export was tested on representative current
indicator 817898 and historical indicator 719046 with “Show more” and “Include
timestamps” selected. The 75- and 61-paragraph exports expose the usual item
attributes and each item's set relationship, but no item-level successor,
predecessor, revision-history or timestamp field. This provides a public
no-account route check; it does not establish what the approved API account may
return. Account registration/approval/subscription remains the only documented
route for authenticated API metadata. The exact exports and field audit are
private mode-0600 artifacts under
`.local/accreditation-stroke-acquisition-20261026/public-meteor-advanced-exports/`;
the audit receipt SHA-256 is recorded in the AC-17 API lineage route note. No
API account, request, native record or permission was created. AC-17 source
completeness remains false.

## 28 October AC-08 exact publisher captures

Twenty-two bounded publisher files are now preserved locally with exact URL, HTTP
response status/metadata, byte length, SHA-256, page count and embedded PDF
dates in the mode-0600 receipt `.local/accreditation-ac08-pmaq-source-captures-20261028/source-capture-manifest-20261028.json`
(SHA-256 `0fa2a1ccf9b9e7ab0e1bf4bd7cc357ab9741ac70771dedbbc45f505c41be3621`).
They comprise the three separate AMC framework components, the exact MBA
registration standard effective 1 January 2024 retrieved from the official
Ahpra document store, the PMAQ Accreditation Policy QH-POL-476, the PMAQ
process guide, fourteen additional PMAQ guidance PDFs, the listed 2026
reaccreditation application DOCX, and the QH-IMP-476 v3.0 standard candidate
captured as conflicting approval-status evidence. The policy's
rendered approval page identifies v2.0 dated 25 September 2024 and approval by
the Deputy Director-General, Clinical Planning and Service Strategy; the
guide's embedded metadata is 25 July 2025 but no clear edition field was
located on its final page. Document-level version-control fields were extracted
for six process documents (review v4.0, conflict v4.1, unmet conditions v2.0,
monitoring/evaluation v3.0, notification of concern v3.0, notification/change
v5.0), retaining each approval/endorsement wording and final-page locator in
the private manifest. This plus publisher-index listing is not independent
supersession/currentness proof; other guides remain unreconciled. The captured
QH-IMP-476 v3.0 standard's internal approval block conflicts with the current
resource page's “awaiting approval” label. Keep it outside any normative fixture
until the publisher resolves the status. The confidentiality deed is under
review, and term-request and other application/change tools remain uncaptured.
No Workbench upload or
native record was made. AC-08 remains open pending source status and hierarchy
reconciliation, AC-19 sequence, and source-to-ledger qualification.
See the [AC-08 source inventory](../../../docs/accreditation-ac08-pmaq-source-inventory-20261028.md#exact-captures-reconciled--28-october-2026).

## 28 October AC-08 bounded SharePoint status search

The read-only Microsoft 365 CLI confirmed the exact Workbench SharePoint web
and returned zero results for the standard title and `QH-IMP-476` in that web.
This is not a tenant-wide search and does not establish absence elsewhere or
resolve the current QH index/PDF approval conflict. No native object changed.
Private mode-0600 receipt:
`.local/accreditation-ac08-pmaq-source-captures-20261028/sharepoint-workbench-standard-search-20261028.json`
(SHA-256 `834b690bb4d48f0142f6f7474b3a42302f9efa99593052bf91853e32b57b099d`).

## 28 October AC-01/02 shared-contract implementation and review

The opt-in v2 configuration preserves the exact v1 file, source tuple, owner
allocation and native key/list bindings. The existing graph v1 remains supported.
The harness now reconciles supplied EC Publication/Edition/Capture endpoints,
framework membership and source hash, and emits the exact canonical catalogue
digest without asserting byte authentication or source authority. Review fixed
the false rejection of repeated parent-scoped clause/list labels and preserved
multiple vocabulary versions while refusing duplicate identity/version pairs.

A fresh same-client identity-qualified read at 08:34 UTC (18:34 AEST) reconciled
all three selected native catalogue records, column/payload equality, payload
hashes, and both retained source-file version hashes/lengths. The local retained
533-node requirement projection passes the revised harness, source binding and
portable freeze/restore comparison. The seven affected local accreditation
modules pass 135 tests on Python 3.15.1; scoped whitespace checks pass.

AC-01/02 remain partial: the existing FS-02 contract still lacks recorded
catalogue-owner cohort/destination-field confirmation and complete producer
qualification; other scheme coverage and native vocabulary adoption remain
open. No source producer pin, native record, schema, permission, file version,
flow, shared login or message changed. No full-track review/archive is claimed.
See [the scoped review and applied fixes](../../../docs/accreditation-ac01-ac02-shared-contract-review-20261028.md).
Private verification receipt:
`.local/ac0102-shared-contract-20261028-r1/verification-receipt-r2.json`
(SHA-256 `2e7876def93d2de4514ff91b70a405793fe78b980eaedcb8c27763cc30c7a0a7`).

## 28 October AC-01 authorized owner handoff

At 18:44 AEST, after the user explicitly authorized sending the handoff, the
completed AC-01/02 report, compatible v2 configuration, exact native three-record
identity read and 533-node local verification were sent to the existing
`Implement NSQHS publication catalog` chat. The request is limited to confirming
the exact one-capture cohort and existing create-only association-receipt
destination/field boundary under the retained FS-02 contract. Delivery was
accepted; owner confirmation is pending. No native write, flow run, email,
permission change or source-authority approval was requested. This does not
close the producer gate or change either AC-01/02 task status. The earlier
verification receipt predates this one authorized inter-chat message.

## 28 October AC-10 expectations/accountability implementation and review

A fresh identity-qualified read found the stable ExpectationKey and version key
both unique. One serialized exact-preimage-checked, journaled metadata MERGE
changed only ExpectationKey uniqueness to false, retaining its index and the
unique ExpectationVersionKey. Native readback and an independent installed-CLI
field read confirm the correction; the existing synthetic row, all item history,
other schema properties, list settings and permissions are preserved. The field
API provides no ETag; atomic competing-schema conflict refusal remains unqualified.
No expectation/responsibility record was added or edited.

Compatible local v2 preserves separate guidance and normative editions through
an explicit AppliesToFrameworkKey, permits only explicit unknown guidance edition,
validates safe source locators and strict dates, refuses identity metadata on
unknown ownership, and reports effective-date assignment states without actor
authority inference. All v1 files are preserved. The seven affected modules pass
141 tests on Python 3.15.1. AC-10 remains partial for approved local expectation,
current operational accountability and remaining native record/version/replay
qualification. See [review and applied fixes](../../../docs/accreditation-ac10-expectations-accountability-review-20261028.md).
Private receipt: `.local/ac10-expectations-review-20261028-r1/verification-receipt.json` (SHA-256 `9b789cf98eb25482bbfcc26a1f331da0d895c5889bb4c57c9e9dd26b49f2801f`).

## 28 October AC-06/11/12 workflow implementation and review

Applied receipt-first lifecycle, exact review mapping, request/closure chronology,
append-only narrative identity/version and fail-closed actor-view fixes. AC-12
now rejects overlapping measurement periods, premature judgements, unmapped
observation evidence and malformed collections; measurement-only evidence has
reverse navigation. Python 3.15.1 passed 153 focused accreditation tests. Fresh
CLI readback verified the existing synthetic case and links with Unknown
effectiveness and one retained native version; no action or baseline/follow-up
evidence is bound. Zero native writes or messages. Tasks remain partial for the
operational/actor/no-email/access gates. See [review](../../../docs/accreditation-ac06-ac11-ac12-workflow-review-20261028.md).

## 28 October AC-13 implementation and review

Decision supersession/clearance now preserve authority and review context;
changes retain their decision context and cannot be reviewed before proposal.
Condition responses cannot predate the source decision. Explicit invalid
effective ends, malformed collections and unsupported versions fail closed.
29 decision tests and 159 consolidated accreditation tests pass on Python
3.15.1. Fresh CLI readback verified exact decision/event schemas, versioning,
inherited permissions and terminal pagination; both remain empty. Zero native
writes or external messages. AC-13 stays partial pending authorized source
decision/issuer evidence and bounded native replay/conflict/recovery proof.
See [review](../../../docs/accreditation-ac13-decisions-conditions-review-20261028.md).

## 28 October AC-09 access/recovery implementation and review

Applied independent graph-hash pinning for local snapshot restore/CLI and strict
local-only recovery markers with malformed-input regressions. Python 3.15.1
passed 29 contract and 162 consolidated accreditation tests. Fresh qualified
CLI reads verified three isolated recovery list bindings, seven indexed
page-size-one reverse queries and terminal pagination. A GET-only guarded
unchanged replay compared the four existing recovery records and forward links
with zero native writes/duplicates; request remains open and assessment Unknown.
A missing event-key probe returned zero rows without source text. AC-09 remains
partial: authenticated restricted-principal and connected missing-artifact
presentation, wider native file-history recovery and remaining interruption
boundaries are unqualified. No new conflict mutation or permission change.
See [review](../../../docs/accreditation-ac09-access-recovery-review-20261028.md).

## 28 October AC-16 acceptance implementation and review

Reconciled nine acceptance gates against retained source/native reviews and a
fresh exact-target CLI read. Two gates pass only within selected source and
reconstruction scope; six remain partial and human acceptance is unrecorded.
Corrected the stale snapshot page-link blocker using the later save/readback
receipts. Current request is open, mapping Proposed and assessment Unknown; no
substantive reviewer acceptance is inferred. Reused the unchanged 162-test
Python 3.15.1 result. Zero native writes/messages/permission changes. AC-16 is
now explicitly in progress, not accepted; dependent native population remains
gated. See [review](../../../docs/accreditation-ac16-acceptance-review-20261028.md).

## 28 October AC-17/18 Stroke implementation and review

Strengthened the source preflight to bind each captured METEOR item ID/type
to the selected ledger row, retain field/hash provenance and reject boolean/
float orders, wrong statement codes and malformed rows/receipts. All 19 focused
tests pass on Python 3.15.1. The actual retained captures pass: 25 indicator
identities and exact set members, eight quality-statement locators and distinct
PDF/DOCX bytes. Source completeness remains false for unresolved item lineage.
All native bindings remain unassigned and eligible record count zero; AC-16
and assigned catalogue/destination gates remain open. Zero native writes or
messages. See [review](../../../docs/accreditation-ac17-ac18-stroke-review-20261028.md).

## 28 October AC-19 second-example implementation and review

Implemented a CLI-runnable fictional Stroke-shaped quality-improvement example
without cycle, accreditor or award. Reused the shared graph/change/access/
snapshot contracts for distinct mappings and Unknown assessments across two
frameworks. Versioned fictional percent observation retains period, unit,
denominator and limitations; missing data stays explicit, without targets or
ratings. Combined graph/observation snapshot verifies a pinned hash and preserves
human text. Ten new example tests and 74 affected tests pass on Python 3.15.1;
CLI round trip passed. AC-19 remains partial behind actual AC-18 source/identity/
native qualification; forms, restricted-user access and native recovery remain
open. No native writes or messages. See [review](../../../docs/accreditation-ac19-second-example-review-20261028.md).

## 28 October AC-08 PMAQ preparation and review

Added a repeatable read-only capture preflight using existing safe-path/private
output helpers. All 22 retained captures verify by bytes/hash across 17 source
roles. Fixed the stale 21-file checklist denominator. Five new tests and 24
affected tests pass on Python 3.15.1. Conflicted PMAQ standard assertions remain
together and all normative eligibility flags stay false; successful capture
is not approval/currentness. AC-19 acceptance, authoritative source/status
reconciliation and sourced hierarchy/vocabulary precede the full fixture.
Zero native writes/messages; AC-08 stays partial. See [review](../../../docs/accreditation-ac08-pmaq-portability-review-20261028.md).

## 28 October AC-14/15 views/workspace review

Fresh exact-target CLI reads reconcile draft v0.27, seven indexed/paged views
and 20 selected stable-key rows with terminal pagination and zero duplicates.
Six scoped denominators remain 0/0, 2/2, 4/4, 4/4, 0/0 and 0/0, with
explicit unknown-currency/zero-denominator exclusions and no score inference.
The snapshot link remains present. The static 16:20 AEST reconciliation marker
is older than this read and is not relabelled current. Exact flow read confirms
Stopped; no activation/run, page/list write or permission change. Corrected
AC-15/package status to in progress. Ordinary/restricted-user access, dynamic
denominator refresh, notification boundary and remaining workflow acceptance
stay open. See [review](../../../docs/accreditation-ac14-ac15-workspace-review-20261028.md).

## 28 October AC-20 consolidation and closeout review

Prepared the three-scheme comparison, hash-manifested source-only review export
and current onboarding handoff; all 203 accreditation tests pass on Python
3.15.1. Consumed current FS-02 user ratification for the one-Capture receipt-only
contract, removing the obsolete extra sign-off gate only for that scope. Fixed
the index's stale no-runtime statement using retained bounded refresh/replay
receipts. Four tasks remain complete (AC-03/04/05/07); sixteen are in progress.
PMAQ and the second native workflow are not accepted, so AC-20 stays partial
and the track is not archived. No native mutation/message/permission change.
See [closeout review](../../../docs/accreditation-ac20-closeout-review-20261028.md).

## 28 October owner-only scope and replay review

User direction: keep use with the current owner for now. Ordinary/restricted-user
tests are deferred for a later audience expansion and do not block owner-only
implementation/use; existing inherited ACLs are unchanged, so this is not an
exclusive-access claim. Source/record integrity, no-email and substantive human
judgement boundaries remain. Fixed local narrative replay to reject incomplete/
corrupt existing history before reporting unchanged replay or appending; 30
request and 204 consolidated accreditation tests pass on Python 3.15.1. A
fresh GET-only native verifier stopped at SDKPrincipalUnverified before any
SharePoint target call. Preserve shared authentication and pins; use the
existing same-client recovery owner/recipe and exact readback, without resetting
auth or switching clients to bypass the guard. Earlier successful native
receipts retain their dates; this refusal is not a fresh pass or general denial.
No native writes/messages/permission changes. See [review](../../../docs/accreditation-owner-only-continuation-review-20261028.md).
