# AC-09 recovery and acceptance reconciliation — 27 October 2026

> Historical technical evidence: observations, test results, permissions and task-state language below refer to their dated checkpoints. Later owner-only technical results supersede earlier partial-status statements; current delivery status is recorded in the [accreditation plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md). Other-person testing belongs to the roadmap. These records do not establish current clinical authority or production acceptance. Exact original text and operational bindings are preserved in owner-local evidence.

## Result

The native recovery proof is complete for the 533-node May 2021 NSQHS requirement
manifest and the separately selected synthetic workflow case. A 27 October
owner-aware read again reconciled all 533 requirement keys and fields against
the exact native source and recovery lists. This does not complete AC-09 or
AC-16. Restricted-principal behavior, native file-history recovery across the
wider source collection, a deliberate missing-source fault, complete
operational evidence coverage, and human acceptance remain open. The recovery list inherits the
same SharePoint site's access boundary and is not an independent security
boundary.

## Criterion reconciliation

| Acceptance area | Local evidence | Native/runtime evidence | Status and limit |
|---|---|---|---|
| Exact export and reconstruction | The private preimage, bindings, receipts, and versioned source manifest identify expected stable keys, parents, editions, captures, locators, selected evidence versions, mappings, assessments, list bindings, and hashes. | The separate versioned recovery list contains all 533 expected May 2021 nodes. Six-page pagination reached a terminal page; all nodes were forward reachable and 533 reverse capture references were returned. Exact field/key reconciliation found zero missing rows and zero mismatches. | **Complete for the manifest and selected case.** The recovery target shares the site's access boundary. |
| Replay and preservation | Deterministic expected records and prior native receipts are retained under ignored `.local/` paths. | Replaying the 526 candidate rows performed zero writes and found no duplicate stable keys. Seven original rows, seven rows reconciled after an uncertain response, later creates, and 22 prior item versions across the original 14-row baseline were preserved. | **Complete for bounded recovery replay.** No live source register or case was overwritten. |
| Source and evidence bytes | Exact source and evidence identities, version labels, and expected hashes are recorded in the private preimage and recovery receipts. | Selected current source and synthetic evidence versions were downloaded from the isolated library and read back with matching SHA-256 and byte lengths. The historical NSQHS source version 1.0 was separately recovered and hash verified; source versions 1.0 and 2.0 remain distinct identities despite equal bytes. | **Complete for the selected source/evidence versions.** This does not establish complete history for every corpus source or every source file. |
| Interrupted or uncertain writes | Native write-event receipts record an earlier uncertain batch response and exact subsequent reconciliation. | The operation resumed by exact-key reads, reconciled existing items, then continued sequential bounded batches. | **Partial.** Recovery from the observed uncertain response is proven; process termination at every write boundary was not exhaustively fault-injected. |
| Conditional conflict and human edit | Conflict receipt records the stale condition and sentinel value. | A stale `If-Match` update returned HTTP 412; readback preserved the human-edit sentinel and earlier native item version. | **Complete for the exercised conditional conflict.** This does not qualify every competing-edit scenario. |
| Denied access and title/snippet exposure | The local AC-12 fixture checks permission before record lookup; restricted and absent keys return the same generic state with no title, snippet or reverse links. The focused `tests/test_accreditation_improvement.py` suite passes 13 tests on Python 3.15.1. | Anonymous requests to two protected recovery-file URLs returned HTTP 403 with redirects disabled. No response body was read. | **Partial.** Local contract behavior and anonymous denial are proven. An authenticated restricted principal and native shared-view behavior were not tested. |
| Missing source behavior | The local AC-12 contract test verifies that a restricted principal cannot distinguish an absent evidence-version key, while an explicitly authorized missing reference raises a local validation error instead of fabricating a record. | A fresh read-only exact-target SharePoint REST query to `PPG Evidence Versions` for the deliberately absent key `evidence:ac09-missing-source-probe-20261027` returned zero rows. The query selected only item ID and key; the current list inventory paginated to four exact rows, including the existing NSQHS and PPG versions. A fresh 27 October internal-browser read opened the exact `the retained private group / PPG Evidence Versions` page and rendered four rows with no selection or write. Its built-in Filters pane exposed only the Title field, so no absent-key UI query was performed. The rendered Site Pages view contained 29 item rows and no titles matching NSQHS, accreditation, assessment, or evidence; this is not a tenant-wide app inventory. Private receipts: `OWNER_LOCAL_EVIDENCE`, `evidence-version-key-inventory.json`, and `internal-browser-exact-list-read-20261027.json`. | **Partial.** Native list absence and current authenticated browser access are proven. This list view does not support filtering the absent EvidenceVersionKey, and no connected application missing-artifact presentation was available to exercise. Inaccessible-source behavior and authenticated restricted-principal/shared-view behavior remain untested. Do not infer those behaviors from list visibility, absence query, or local fixtures. |
| Forward/reverse navigation, queries, and pagination | Local expected keys and relationships are retained. | Native requirement hierarchy and source/capture links were traversed both ways; indexed queries and page-size-one pagination reached terminal pages for the bounded tests. | **Complete for the 533-node requirement recovery and selected case.** This is not an authenticated restricted-user navigation test. |

## Completeness and acceptance measures

| Measure | Reconciled result | What it does not mean |
|---|---|---|
| NSQHS source baseline | The pinned May 2021 capture has a source-verified normative ledger for eight standards, 29 criteria, 151 actions, 336 lettered clauses, and nine nested items; all 281 prior subclause leads were inspected and all 92 page hashes are accounted for. | It does not establish that every other scheme or every external source collection is complete. The separate June 2026 Stroke CCS source ledger still has unresolved completeness gaps and its claim remains false. |
| NSQHS requirement records | 533 stable May 2021 nodes were read back with expected keys, kinds, parents, edition/capture associations, source locators, and links. | 533 recovered requirement records do not mean every requirement has evidence or an assessment. |
| Evidence coverage | The technical pilot contains one fictional scope, selected evidence versions, proposed mappings, and explicit Unknown assessments. | No organisation-wide denominator, evidence sufficiency rate, applicability rate, or readiness score is established. |
| Human readiness | Not assessed. | No readiness, accreditation, clinical applicability, or compliance decision is inferred. |

## Local application-source inventory — 27 October 2026

The repository's exported `CHHHSPPGWorkbench` solution source is version
0.1.0.0. Its release manifest lists 38 component files (18 workflows and
three connection references), and the component-file inventory exactly matches
the manifest. The only component directories are `Other/` and `Workflows/`;
there are no Canvas App or web-page components in this local export. The
private inventory receipt is
`OWNER_LOCAL_EVIDENCE`.

The saved Queensland Health PAC profile was renewed and `org who` matched the
exact environment. The read-only Canvas App inventory paged to 301 rows with
301 unique IDs and a terminal page. The model-driven inventory returned 774
rows, including one repeated app ID, so there are 773 unique IDs. Name screening
found one NSQHS-labelled model-driven app; its purpose and relation to this
workflow were then checked by exact app ID and native definition. The app is
published and active, but its descriptor contains no app elements or data-entity
components; its only component is a site map with one empty area and no
navigation groups or subareas. This is an empty app shell and does not demonstrate
the connected NSQHS workflow. No PPG-, policy-, evidence- or workbench-named app
was found in the checked Canvas/model-driven lists. PAC Power Pages enumeration
failed because this principal lacks `prvReadpowerpagesite`; no role or
permission was changed. The signed-in maker portal's All Websites view showed
“No websites yet” for the selected environment. This UI result does not
establish environment-wide or tenant-wide absence; its receipt is
`OWNER_LOCAL_EVIDENCE`.
Exact receipts are private under
`OWNER_LOCAL_EVIDENCE`, summarized in
`power-apps-native-inventory-summary-v2.json`; exact app and site-map readback is
in `nsqhs-model-app-detail-readback.json`. A fresh signed-in Power Apps maker
readback in the same exact environment searched All apps by the exact title and
returned this one model-driven app. Its editor showed no configured page entries
or app data, with Save and Save and Publish disabled. Clicking Play opened a
runtime error (`0x80050016`): “You don’t have permissions for these records or
something may be wrong with the site map.” Runtime therefore failed; the error
does not distinguish permission from site-map cause. No app, record, or
permission was changed.

These reads cover the saved environment and the app types the current principal
could enumerate. They do not establish tenant-wide application absence or an
authoritative Power Pages inventory; the maker-portal Websites page returned an
empty state while the qualified PAC operation remains denied. The candidate app was opened in the maker
editor and Play was attempted, but no usable workflow or missing-source flow was
present; the runtime error remains ambiguous. The connected-application
missing-artifact presentation is unverified, so AC-09 stays partial.

## Recovery limits and handover

The original source's earlier version was recovered for the selected NSQHS
capture, and the complete 533-node requirement corpus was independently
reconciled in its same-site recovery list. Complete native file-history
recovery across the wider source library remains unqualified.
The same-site recovery list is separate from the live register and selected case
data, but it inherits the site's permissions. No permissions were changed.
Native receipts and limitations are detailed in [the recovery gate evidence](nsqhs-native-access-isolated-recovery-20261025.md)
and [the 26 October recovery extension](accreditation-native-workflow-recovery-20261026.md).

Next work is to obtain an explicitly authorized authenticated restricted
principal for the access test, exercise a bounded missing-source case without
changing the live case, complete the remaining AC-06/10–13 workflow gates, and
retain separate local/native/runtime receipts. AC-16 remains open until those
technical gaps and human acceptance requirements are resolved. PMAQ remains a
design/onboarding task; no live PMAQ implementation is accepted here. The
[next-scheme onboarding runbook](accreditation-next-scheme-onboarding-20261027.md)
records prerequisites and verification steps while preserving the AC-19-before-AC-08
dependency.

## 27 October AC-15 recovery delta

The new synthetic request/expectation and two append-history events were
re-read through the retained Toolkit client after identity and assigned-owner
checks. A sanitized create-only JSON delta was stored in the existing isolated
recovery artifact library at `PRIVATE_SERVER_LOCATION NSQHS Recovery
Artifacts 20261025/NSQHS-AC15-recovery-delta-1343877b2df32226.json` (UniqueId
`PRIVATE_NATIVE_IDENTIFIER`). Its SharePoint v1.0 bytes were downloaded and matched
the frozen local pack hash; the library moved from five to six files while
versioning and inherited permissions remained unchanged. The pack keeps the
request open, the mapping Proposed, the assessment Unknown, and source links
bound by stable keys. It contains no normative requirement text.

At the time of this pack upload, this extended the recoverable artifacts but
not the native list graph: the pack's live-list item IDs are explicitly
nonportable references. A later same-day write restored the expectation,
request and two events to separate versioned recovery Lists. See the [structured
AC-15 recovery record](accreditation-ac15-structured-recovery-20261027.md) for
exact object IDs, field readback, relationships, stable-key reconciliation,
reverse navigation and unchanged replay evidence. The exact pack preflight and
upload/readback receipt remain privately retained at
`OWNER_LOCAL_EVIDENCE`
and `ac15-pack-upload-receipt-20261027.json`.

## 28 October recovery-link readback

The existing unpublished NSQHS Technical Pilot page now links to the three
selected same-site recovery Lists. A conditional SharePoint REST MERGE used the
current full page ETag and produced page version 0.16; a fresh native readback
confirmed the three links, all seven existing list/view bindings, the six
snapshot metrics, and the explicit `nativeRecoveryQualified=false` limitation.
A new authenticated internal-browser tab rendered each link as a native anchor.
The page remains Draft and unpublished. The link update changed no recovery
rows, permissions or source-file versions. Private journal and readback receipts
are `OWNER_LOCAL_EVIDENCE`
and `ac15-recovery-links-readback-20261027.json`. This removes the earlier
missing-page-link limitation only. A restricted-principal access test and
recovery of the broader AC-07 manifest remain incomplete, so AC-09 and AC-15
remain partial.

## 28 October exact-view browser reconciliation

Fresh read-only tabs in the authenticated internal browser opened the saved
NSQHS Technical Pilot views for Review Contexts, Standard Requirements,
Standards Mappings, Requirement Assessments, and Evidence Versions. The views
rendered one open synthetic non-operational context for 1–2 October 2026; the
four pilot actions (1.01, 1.02, 6.02, 6.05) with exact May 2021 edition and
capture keys/page locators; four Proposed mappings; four assessments with
Applicability and Outcome `Unknown`; and all four evidence-version records.
The synthetic source versions 1.0 and 2.0 have distinct hashes. The linked PPG
native file versions 1.0 and 2.0 have the same SHA-256 but remain distinct
version identities, and its publisher edition remains unconfirmed. The
1.01 assessment still renders the human-edit preservation sentinel as a
workflow marker, with outcome and applicability `Unknown`.

Opening the requirement row's page-60 source link returned the exact SharePoint
PDF URL in a new browser tab, but the tab's accessibility tree exposed no PDF
body. This does not prove that the source page visibly rendered. Each list view
showed zero selected rows and no native write occurred. Receipt:
`OWNER_LOCAL_EVIDENCE`
(mode 0600; SHA-256 `bca0b50a8298ce16872bc8507d3d8bfd56e65eaa526569146ae1f3b0b75fcf28`).
This is a fresh rendered-view reconciliation, not a complete pagination/export
audit. Authenticated restricted-principal behavior, inaccessible-source UI,
and human acceptance remain open; no readiness score or accreditation decision
is inferred.

## 28 October SharePoint CLI source-capture byte verification

The exact `PPG Review Evidence` file targeted by the requirement rows was
read through CLI for Microsoft 365 and returned `Exists=true`, native file
version `2.0`, 2,794,382 bytes, and the expected UniqueId/server-relative path.
The downloaded bytes match the pinned May 2021 NSQHS capture exactly, including
its SHA-256. A separate exact `spo file version list` read returned prior
native version `1.0` with history ID 512. Thus the current linked capture and
its historical version both remain present; the link's page fragment is a
locator in the registered requirement row. Private receipt:
`OWNER_LOCAL_EVIDENCE`
(mode 0600; SHA-256 `a8fe1f9093f69d4d2ce9956887f90142292ddd57ed4459966bdf5bb91cd435b1`).
The command result did not expose CLI principal/app identity; the logged-in
browser identity is kept separate. Two attempts to retrieve version-1.0 bytes
using direct download paths returned 404 and 401, which do not establish
absence; the previously qualified recovery evidence remains authoritative for
the retained historical bytes. No native state changed.

## 28 October local integrity and fresh native replay review

The [AC-09 review](accreditation-ac09-access-recovery-review-20261028.md) records
independent local snapshot hash pinning, strict local/native marker handling,
162 passing tests, and fresh GET-only replay of the four retained recovery
request-chain records. Seven indexed reverse queries reached terminal pages;
forward links and Unknown/open states remain exact. No native writes occurred.
Authenticated restricted-user and connected missing-artifact behavior remain
unqualified; this does not broaden the earlier restore's scope.
