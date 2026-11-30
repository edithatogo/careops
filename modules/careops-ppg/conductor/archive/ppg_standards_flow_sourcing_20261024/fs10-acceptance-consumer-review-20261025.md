# FS-10 acceptance trace and consumer review — 25 October 2026

## Outcome

FS-10.2 evidence tracing and FS-10.3 current-pilot Capture/file consumer checks
are complete. The human user ratified the one-Capture contract, and fresh exact
native key/hash readback matches EC-01/02. Relationship functionality and native
human-edit preservation are explicitly deferred by the user.

FS-10.4 and the overall track remain partial. Fresh-transfer provenance, native
sitemap children, integrated signal/version/conflict behavior, native interrupted
new-write recovery and isolated run/replay/operator evidence remain open. The
cancelled run only read an existing claim and skipped creation actions; it does
not qualify recovery from an incomplete new claim set. A new Default-environment
recovery target is created/read back, Stopped, alerts Off and zero runs; the old
Developer target's policy denial is not a universal target block. See the
[current review audit](review-implementation-audit-20261028.md).

Current native execution/blocker disposition: [28 October requirement audit](native-acceptance-blocker-audit-20261028.md). The new Default receipt fixture is prepared, with stage fixtures and run/replay still held. Historical Developer alert observations below do not describe the new Default target.

## Acceptance trace

| Spec criterion | Evidence and current disposition |
|---|---|
| 1. Exact ownership, connections, endpoints, destination, entitlement/DLP, parsing/hash/storage limits | **Partial.** Bounded reads qualify source-owned flow identity/bindings and selected RSS/snapshot operations. Sitemap child URL-copy returned 502; the corrected fresh-transfer qualification also failed at OneDrive `CopyFile` with HTTP 502/inner 500 before page polling. The exact isolated Developer environment is maker-permission denied to the M365 CLI identity, and its SharePoint `HttpRequest` action is separately blocked by DLP. Full integrated endpoint, destination-limit and entitlement/DLP qualification remains incomplete. See [FS-01/FS-06 task record](task-checklist.md), [discovery qualification](../../../docs/nsqhs-discovery-qualification-20261025.md), [FS-03 transfer hold](fs03-fresh-transfer-probe-hold-20261028.md), and [FS-09 review](fs09-native-restore-web-review-20261025.md). |
| 2. Saved graph/bindings equal reviewed implementation; alerts and email off | **Partial.** The source-owned flow's corrected context guards and integrated 153-action association branch were saved and exactly read back; earlier native executions created/read back association receipts and replayed them without catalogue/original-capture/checkpoint writes. The latest isolated transfer attempt failed before downstream persistence. The task's last exact flow-state evidence reads the source flow Stopped with failure alerts Off and its original manual trigger and three Standard references. The isolated Developer restore's current-pin graph matches exact native readback, but its failure-alert subscription reads enabled and it remains Stopped. See [FS-03 status](fs03-producer-status.md), [latest transfer hold](fs03-fresh-transfer-probe-hold-20261028.md), [FS-09 review](fs09-native-restore-web-review-20261025.md), and [association save evidence](../../../.local/fs03-association-save-20261027-v1.json). |
| 3. Real on-demand acquisition of selected NSQHS page and original document, native readback, byte proof, links/provenance | **Not met.** Source-side CLI retrieval and byte reconciliation match the selected page/PDF and retained capture. Earlier native runs transferred and hashed staged bytes, then saved association receipts; later successful replay reused those stage files and skipped PDF upload. The latest corrected fresh-transfer run failed at OneDrive `CopyFile` with HTTP 502 before page polling, PDF acquisition or persistence. Final URL, redirects and authenticated source provenance remain unqualified, so no single current run proves the required integrated acquisition. See [FS-03 producer status](fs03-producer-status.md), [FS-04 invocation status](fs04-web-invocation-status.md), and [28 October transfer hold](fs03-fresh-transfer-probe-hold-20261028.md). |
| 4. RSS, sitemap and selected index retrieval/parse with complete selected-scope accounting | **Partial.** RSS persistence/replay and selected resource/advisory index reconciliation have bounded evidence. Native sitemap index was read, but child retrieval is held after the 502 route failure; HTML pagination is incomplete. See [discovery qualification](../../../docs/nsqhs-discovery-qualification-20261025.md) and [task checklist](task-checklist.md). |
| 5. Replay, concurrency, interruption, feed/index/parser/redirect/error/changed-byte cases | **Partial.** Exact native replay and cancel/resume of complete state are qualified. A fresh bounded CLI read shows all three native creation actions skipped in the cancelled run. Native overlap/conflict and interrupted-new-write recovery remain open; focused component fixtures retain their stated scope. Human-edit preservation is user-deferred. See the [review audit](review-implementation-audit-20261028.md). |
| 6. Selected manifests/native records reconcile; catalogue consumes; relationship route follows exact evidence links | **Met for the ratified pilot scope.** All three selected native records match the saved keys/JSON/hashes; retained native PDF bytes and consumer navigation are qualified. The user deferred relationship navigation and selected zero relationship writes. Broader catalogue population and clinical acceptance remain separate. Fresh acquisition provenance is still open under criterion 3. See [contract](fs02-contract.md) and [review audit](review-implementation-audit-20261028.md). |
| 7. Export/recovery into isolated qualified native target, bounded replay, exercised web instructions | **Partial.** A new Default isolated target holds the exact source graph and three matching Connected Standard bindings, Stopped with alerts Off, zero runs and zero web checker errors. Independent fixture/namespace/lease preparation and bounded run/replay/operator proof remain open. The old Developer denial/DLP remains scoped to that target. See the [FS-09 review](fs09-native-restore-web-review-20261025.md). |
| 8. Separate on-demand state from schedule, full catalogue and human applicability | **Recorded boundary; on-demand acceptance still unmet.** No schedule or email adapter is enabled; whole-catalogue coverage and human applicability are not claimed. This criterion's reporting boundary is respected, but it does not waive criteria 1–7. |

## 27 October 2026 exact CLI interruption and relationship refresh

An exact M365 CLI read at 13:27Z proves a bounded integrated durable-claim
interruption and recovery. Run `PRIVATE-NATIVE-RUN-0013` was cancelled
after claim read and guard succeeded; observation, occurrence and commit actions
were skipped. Explicit resume `PRIVATE-NATIVE-RUN-0014` succeeded,
reused the existing observation, verified the existing association commit, and
recorded no catalogue writes, original captures or checkpoint advance. Exact
reads of catalogue items PRIVATE-SOURCING-PILOT-ROWS (three items) matched all three bound RecordJSON preimages and
all rows remain Proposed. This updates criterion 5's interruption subcase only;
native human-edit preservation and the full overlap/conflict matrix remain open.
Private receipt: `.local/fs04-interrupted-claim-20261027-v1/native-interruption-recovery-cli-readback.json`.

A separate 13:26Z exact M365 CLI relationship-list read returned 48 unique rows,
all Proposed, with no changed rows from the prior projection, no selected Capture
hash literal match and no owner-approved mapping. It reconfirmed one Proposed
`references` edge touching one of five Proposed edition-resolution candidates;
this is not a capture-exact approved navigation route. Private readback:
`.local/fs10-relationship-current-20261027-v5/native-relationships-cli-readback.json`.

The flow remains Stopped with alerts Off. Criteria 1–4, 6 and 7 retain the
limitations above; authenticated source provenance, exact owner mappings and
field boundary, native human-edit preservation, isolated Developer publish/run,
and the other named native acquisition gates remain unresolved. No schedule,
email, catalogue promotion, relationship write or checkpoint advancement was
performed.

## 27 October 2026, 13:38 UTC exact catalogue export refresh

The existing `tools/external-catalogue/native.mjs export` route used its saved
M365 SDK binding, verified the exact list identity, and read all 852 rows without
native writes. The selected Capture appears once at item PRIVATE-SELECTED-CAPTURE-ROW, remains Proposed,
has `ReferringDocumentUID=null`, and its RecordJSON SHA-256 matches both the
bound preimage and native PayloadSHA256. This confirms exact catalogue
consumption state only; it does not establish owner acceptance or relationship
navigation. Private sanitized receipt:
`.local/fs10-current-reconcile-20261027-v4/fs10-current-catalogue-capture-proof-v5.json`.

The exact relationship list was also re-read through M365 CLI at 13:40Z. It
contains 48 unique relationship rows, all Proposed, with no changed row in the
core projection from the preceding snapshot and zero selected-Capture hash
matches. One Proposed `references` edge touches one of five Proposed edition
candidates; no approved capture mapping exists. Private receipt:
`.local/fs10-current-reconcile-20261027-v4/fs10-current-relationship-readback-v6.json`.

## Consumer readback evidence

The earlier private EC-07/08 verification receipt at
`.local/ec07-08-acquisition-20261025-v1/ec07-08-verification-receipt.json`
records a four-capture cohort and zero native writes. Its `selected-cohort.json`
contains exactly one row matching the retained FS handoff's publication,
edition and capture keys. A fresh 07:53:59Z export through the retained exact catalogue CLI binding read
all 852 current native rows and found exactly one row with the selected capture
key. Its canonical RecordJSON digest and `PayloadSHA256` match the selected
binding; its review state remains `Proposed`. The last exact stable SharePoint
file readback matches the expected 2,794,382-byte PDF and SHA-256. Fresh row
receipt: `.local/fs10-current-reconcile-20261027-v1/fs10-current-catalogue-capture-proof-v2.json`;
file metadata receipt: `.local/external-catalogue-review-20261027-v1/fs10-current-catalogue-capture-proof.json`.
This verifies current consumption of an existing capture without native writes;
it does not prove owner acceptance of FS-02, a new flow acquisition or clinical
applicability.

The selected relationship production handoff is explicitly read-only, with
zero native writes and no prepared production transition. The fresh
`.local/relationship-current-native-reconciliation-20261027-r1/` exact SharePoint
snapshot contains no direct selected capture or edition key, URL or hash in its
catalogue, assessment or relationship rows. Thus the relationship route's exact
evidence-link navigation remains unverified. Existing Proposed relationship
counts or fictional/versioning tests do not substitute for this exact handoff.

One retained relationship-flow context output does contain the framework's
official edition page URL. A targeted read found no selected PDF source URL,
native filename or capture key in that output. This is historical
framework-level context, not an exact source-cohort handoff or current owner
readback; it does not close relationship evidence navigation.

## Native page-integration and acceptance update — 27 October 2026

This update supersedes the earlier statements in this report that the bound
producer had not been extended or had no native page acquisition attempt. The
existing source flow now stores the page acquisition branch and its exact
candidate projection was verified by fresh native readback. The focused page
guard/integration suite passes 12 tests, and FlowAgent validation returned
`valid: true`. The saved flow retains its existing manual trigger and three
connection references; after one manual run it was returned to Stopped with
owner failure alerts Off.

The run copied the selected page through standard OneDrive `CopyFile`, received
HTTP 200, read 324,072 bytes and computed the retained page SHA-256 exactly.
Stable file metadata was checked around content/hash reads. The run then failed
closed at the exact link/request comparison because the official page href and
the fixed request differ by a slash in `/additional//` versus `/additional/`.
The linked PDF transport and all association/catalogue/relationship writes were
not reached. This moves criterion 3 from **Not met** to **Partial**: native page
acquisition is proven, while selected-document acquisition, provenance, URL
agreement and durable handoff remain open. Retained direct page/PDF content and
selected-capture byte identity are corroborated in the [FS-07 content review](fs07-merge-recovery-review-20261025.md#official-page-document-content-reconciliation--27-october-2026); this does not change the native PDF/association status. Criterion 2 remains **Partial**:
the source-owned graph now includes its staged-file version preflight and full
create-only association claim/occurrence/commit branch, and the isolated copy
matches the exact definition and target references. The new version/association
actions have not run, and the exact URL/owner gate still blocks PDF acquisition
and runtime qualification.
Criterion 7 remains **Not met**: an isolated Stopped restore is now read-back
qualified, but no bounded run/replay or browser operator proof exists.

The [operator guide](operator-guide.md) now records the qualified page-only
manual route, exact hold, safe resume gate and tested invocation boundary. It is
an interim technical guide; browser operation, complete replay/recovery,
owner-confirmed acquisition, exact relationship evidence navigation and FS-10
technical closeout remain open. Current native run and readback receipts are
under `.local/fs03-page-native-20261027/`. The catalogue remains read-only in
this increment, and the relationship snapshot still contains no selected
capture/edition evidence links; broader catalogue coverage and human
applicability remain with their existing owners.

## Saved source-version preflight update — 27 October 2026

After the page-only native run, the existing source-owned flow was updated with
a read-only SharePoint version/identity guard before page acquisition. FlowAgent
preflight returned `ready` with all three existing references Connected; the
preview added two actions and rewired one initializer, preserving the trigger
and references. Exact native readback matched the candidate projection after
normalizing only the Flow API-injected action authentication and its known
`connectionReferenceName` omission. The flow remains Stopped with alerts Off.

Raw post-save `validate_flow` reports `extra-authentication` for the
Flow-API-injected action property; existing native SharePoint HTTP actions have
the same injected value. The builder's native projection test accounts for this
known readback difference, but the raw diagnostic is retained rather than
described as a clean native validator pass. The new version guard has not been
invoked, and the previous page run predates it. The owner-confirmed URL/replay
decision remains a no-run gate. Criterion 2 is still Partial because the final
association/checkpoint graph and URL-confirmed PDF acquisition are absent.
Private receipts:
`.local/fs03-source-version-preflight-20261027-v1/native-readback.json` and
`.local/fs03-source-version-preflight-20261027-v1/readback-validation-review.json`.

The exact relationship readback was refreshed again at 07:51:09Z. It now
contains 44 unique Proposed rows; a direct literal search across 987 current
catalogue rows, 987 assessments and all relationships found no selected source
identity, URL, digest or native filename. The exact evidence-navigation gap
remains open; details are in the [FS-07 refresh](fs07-merge-recovery-review-20261025.md#fresh-exact-relationship-evidence-recheck--27-october-2026).

## Integrated association-graph save — 27 October 2026

The producer was extended with deterministic replay/occurrence hashes, exact
claim readback, create-only occurrence and commit writes, preimage conflict
checks, native content/pin readback, a 1 MiB occurrence bound, exact current
source and selected-record checks, final association reconciliation, and an
explicit non-advanced checkpoint. Focused producer/page tests passed 24/24;
FlowAgent validation passed and preflight returned ready with 3/3 existing
Standard references Connected. The exact preview-token update saved the
existing flow; fresh native path reads confirm the 153-action branch matches
its candidate after the two documented Flow API readback normalizations. The
trigger/references are unchanged; the flow remains Stopped with alerts Off.

No run was submitted because the exact page-linked/requested URL and owner
decision remain unresolved. This advances FS-03 definition work but does not
change criterion 3 runtime status, establish association replay, or close the
on-demand acceptance. Private evidence is at
`.local/fs03-association-save-20261027-v1.json`.

## Review findings and disposition

1. **High — consumer evidence could be overclaimed.** The catalogue receipt is
   an existing four-capture readback, not a confirmed FS-02 cohort acceptance.
   The report and task status now state that distinction explicitly.
2. **High — relationship handoff lacked exact evidence navigation.** No direct
   selected source key is present in the retained relationship receipts. This
   remains open; no relationship writer or native data was changed.
3. **Medium — technical closeout wording could imply acceptance.** The plan and
   registry mark FS-10.2 trace complete, FS-10.3 partial, and the FS-10.4
   task-level partial-status reconciliation complete. Parent FS-10 acceptance
   and final accepted-operation guide closeout remain open pending the integrated
   producer, native recovery and consumer handoffs.

## Remaining task gates

- FS-02.2: obtain catalogue-owner confirmation of the selected pilot's
  representation/identity denominator and destination/field boundary. The
  user's one-Capture selection sets lane scope but does not replace this owner
  contract.
- FS-01.3 / FS-03.3 / FS-04.3 / FS-06.3: the bounded route inventory and
  FS-01.4 specific CopyFile hold are recorded. Fresh page/PDF transfer, hash,
  resubmission persistence and replay are evidenced across runs, but
  `finalSourceURL`/redirect/source provenance remain unqualified and the later
  unique-stage CopyFile attempt failed 502. A materially qualified Standard
  route and fresh unique-stage evidence are required; native sitemap child
  acquisition remains dependent on such a route.
- FS-04.4 / FS-07.5 / FS-10.3: current-lane dispositions are complete. The user
  deferred native human-edit preservation and selected no relationship writes
  in this lane, with extended relationships moved to the roadmap. Replay/recovery
  and existing Capture/file consumer evidence are recorded. These dispositions
  do not qualify native edit preservation or approve a CR relationship; future
  relationship work requires its owner mapping before any write.
- FS-07.2–7.4: integrated changed-byte/new-edition before/after evidence and
  native overlapping-claim conflict behavior remain open; the local fixtures
  and durable-claim interruption/resume do not cover those native cases.
- FS-09.3–9.4: isolated Developer run/replay and web operator proof remain held
  by exact-target maker denial and the previously recorded Advanced Connector
  Policy 403. No alternate client, permission or policy change was attempted.
- Parent FS-10 acceptance and final operator-guide closeout: close after the
  acquisition/provenance and isolated-target acceptance gates are resolved. The
  FS-10.4 task-level reconciliation is complete. Keep schedules, broader
  catalogue coverage and applicability as separate states.

At the time of the initial review, no native catalogue/relationship/flow writes,
email, schedule, or owner messages had been made. The later FS-09 restore is
documented in the dated task update above.


### 07:51Z relationship refresh superseding the 06:10Z snapshot

The latest exact read contains 44 unique Proposed relationship rows (rather than
43) and 987 rows each in the catalogue and assessment lists. The seven exact
selected-source literals still have zero matches across all lists. See
`.local/fs10-relationship-current-20261027-v2/summary.json` and
`.local/fs10-relationship-current-20261027-v2/fs07-selected-evidence-search-v3.json`.
FS-10.3 remains partial because exact relationship navigation and owner-confirmed
cohort/flow acquisition remain unproven.

## Current acceptance reconciliation — 27 October 2026, 11:29 UTC

The user-selected single-capture URL/replay contract has now been exercised on
the existing source flow. Native creation and replay reports plus stable file
and record readbacks verify one observation, deterministic claim, occurrence
and commit; the in-app browser Run form and refreshed run history verify a
successful web replay. The source flow is Stopped with failure alerts Off.
These are replay/persistence results against already staged page/PDF files; the
producer explicitly reports `fullAcquisitionQualified=false`,
`checkpointAdvanced=false` and `clinicalApplicabilityAccepted=false`.

FS-10.3 remains partial. The exact selected Capture still appears once among
the 852-row catalogue export in `Proposed` state, with matching record and
payload hashes. The exact-source relationship search still found no selected
key, URL, hash or native filename among the 44 Proposed relationships and
987 catalogue/assessment rows. No catalogue, relationship or original-capture
write occurred. Exact relationship evidence navigation and the catalogue
owner's destination/field-boundary confirmation remain open.

FS-10.4 now reconciles the plan, task checklist, metadata, registry, index,
operator guide and handoff to the verified partial state. This documentation
fix does not close technical acceptance. The isolated Developer restore has
the current-pin graph but publish was refused by its Advanced Connector Policy
(403 blocks SharePoint `HttpRequest`); it remains Stopped, has no run history,
and its failure-alert subscription reads enabled. Do not bypass that policy.

Private current receipts:
`.local/fs03-selected-url-20261027-r1/web-replay-readback-20261027.json` and
`.local/fs09-native-restore-20261027-v1/update-and-policy-hold-20261027.json`.

## Current producer and restore reconciliation — 27 October 2026, 11:54 UTC

No-resume source run `PRIVATE-NATIVE-RUN-0008` completed Succeeded
and confirmed the exact requested PDF URL equals the link on the selected page.
It reused the existing page stage, skipped PDF upload, created a run-specific
observation, verified the existing association commit, and made zero catalogue
or original-capture changes with no checkpoint advancement. The source flow is
Stopped with alerts Off. Fresh acquisition and authenticated provenance remain
unqualified. Separately, the isolated current-pin definition has now been fully
read back against the candidate with zero mismatches, completing FS-09.2;
FS-09.3 remains held by Developer DLP. FS-10.3 remains partial because exact
relationship navigation and catalogue-owner field-boundary confirmation are
still absent. The track remains in progress. Private no-resume receipt:
`.local/fs03-selected-url-20261027-r1/no-resume-run-readback-20261027.json`.

## Current catalogue and relationship consumer refresh — 27 October 2026, 12:00–12:02 UTC

The retained CLI SDK binding freshly read 987 catalogue rows, 987 assessments
and 48 unique relationship rows, all `Proposed`. Exact literal searches for the
selected publication, edition, capture, digest, page/PDF URLs and filename found
zero matches in all three lists. A distinct export through the existing external
catalogue binding read 852 rows and found the selected Capture once (item PRIVATE-SELECTED-CAPTURE-ROW,
`Proposed`); its RecordJSON digest and PayloadSHA256 match the prior binding.
Both reads were read-only. They confirm current row state and the open navigation
gap; they do not supply cohort-owner confirmation, a relationship handoff,
acquisition, promotion or applicability. Updated private receipts are
`.local/fs10-relationship-current-20261027-v3/fs07-selected-evidence-search-v4.json`
and `.local/fs10-current-reconcile-20261027-v2/fs10-current-catalogue-capture-proof-v3.json`.

### Current source-flow operator-state refresh — 27 October 2026, 12:07 UTC

The exact source flow was re-read in the existing in-app Power Automate tab and
through bounded FlowAgent state/history calls. The UI showed Off with Run
disabled, the native read returned Stopped, and both showed the 11:53Z
no-resume run as newest; the earlier 11:24Z browser replay remains visibly
Succeeded. This confirms safe stopped state and existing FS-04.5 replay evidence
only. It does not satisfy fresh native document acquisition, human-edit or
interrupted-claim recovery, catalogue-owner acceptance, relationship navigation,
or FS-10.3/10.4 closeout. The private sanitized readback is
`.local/fs04-ui-current-20261027-v1/source-flow-current-ui-readback.json`.


### Relationship consumer identity crosswalk — 27 October 2026, 12:07 UTC

The current selected external-catalogue Capture has `ReferringDocumentUID=null`;
its RecordJSON has no DocumentUID field. The relationship list's edge identity
uses `FromDocumentUID` and `ToDocumentUID`, and the 48 current rows contain no
selected Capture key/URL/hash/filename literal. The external export has five
`Proposed` edition-resolution rows for the exact edition, each pointing to a PPG
`DocumentUID`; one `Proposed` relationship edge touches one candidate UID. These
are useful navigation candidates, but they neither identify a unique capture
edge nor establish owner approval. The owner must select/approve the intended
DocumentUID/edge or provide a capture-exact mapping and confirm destination and
fields. FS-07.5 and FS-10.3 remain partial. Private receipts:
`.local/fs10-relationship-crosswalk-20261027-v1/crosswalk-readback.json` and
`.local/fs10-relationship-crosswalk-20261027-v1/candidate-navigation-readback.json`.


## Current relationship/capture owner-map refresh — 27 October 2026, 12:18 UTC

A fresh retained-CLI SharePoint read at `2026-10-27T12:18:06.753Z` again returned
987 catalogue rows, 987 assessments and 48 unique relationship rows, all
`Proposed`. The selected publication/edition/capture keys, hash, source page/PDF
URLs, native filename and external EvidenceURL had zero literal row matches in
all three relationship-consumer lists. One assessment row changed after the
12:00Z read; it does not match the selected source literals. The external
catalogue was freshly exported at `2026-10-27T12:18:25.797Z`: 852 rows, one exact
selected Capture (item PRIVATE-SELECTED-CAPTURE-ROW, `Proposed`), `ReferringDocumentUID=null`; the RecordJSON
and payload digests still match. Five separate `Proposed` edition-resolution
rows point to five local PPG `DocumentUID`s; one `Proposed` relationship edge
touches a candidate UID. No exact Capture-level Reference/Resolution row or
approved unique edge exists. All 368 rows in the NSQHS external-publication group
remain Proposed, with zero owner-approved mappings. This is a candidate navigation path for the existing
owner to decide, not an accepted link. No native writes or owner message occurred.

The bounded owner-decision candidates from the exact-edition crosswalk are:

| External resolution | Candidate PPG `DocumentUID` | Local title | State |
| --- | --- | --- | --- |
| PRIVATE-EXTERNAL-RESOLUTION-A | `PRIVATE-NATIVE-BINDING-0073` | Recall and nonconformance - reusable medical devices (RMDs) | Proposed |
| PRIVATE-EXTERNAL-RESOLUTION-B | `PRIVATE-NATIVE-BINDING-0030` | Microbiological surveillance requirements for Central Sterilising Department (CSD) and Endoscopy Units | Proposed |
| PRIVATE-EXTERNAL-RESOLUTION-C | `PRIVATE-NATIVE-BINDING-0095` | Storage and Safe Handling of RMDs | Proposed |
| PRIVATE-EXTERNAL-RESOLUTION-D | `PRIVATE-NATIVE-BINDING-0115` | Transportation of Reusable Medical Devices (RMDs) | Proposed |
| PRIVATE-EXTERNAL-RESOLUTION-E | `PRIVATE-NATIVE-BINDING-0016` | Cleaning, Reprocessing, Maintenance and Repair of Flexible Endoscopes within the Central Sterilising Department | Proposed |

Resolution PRIVATE-EXTERNAL-RESOLUTION-A is the only candidate with a currently observed touching edge:
relationship ID PRIVATE-TOUCHING-RELATIONSHIP-ROW, `references`, from `PRIVATE-NATIVE-BINDING-0073`
to `PRIVATE-NATIVE-BINDING-0140`, also Proposed. This edge is not
evidence that the selected Capture is linked to either document; the Capture's
`ReferringDocumentUID` remains null. The owner must identify the intended
DocumentUID, edge direction and version fields, and the applicable Capture
reference field boundary before the exact-Capture navigation task can pass.
Receipts:
`.local/fs10-relationship-current-20261027-v4/fs07-selected-evidence-search-v5.json`,
`.local/fs10-current-reconcile-20261027-v3/fs10-current-catalogue-capture-proof-v4.json`,
and `.local/fs10-relationship-crosswalk-20261027-v1/candidate-navigation-readback-v2.json`.

## Source-flow CLI transfer/replay evidence — 27 October 2026, 12:32–12:58 UTC

The qualified M365 CLI found failed source run
`PRIVATE-NATIVE-RUN-0004`, which was absent from the earlier
FlowAgent history. Its page and PDF `CopyFile` actions both succeeded and the
native supplied-byte hashes matched the selected pins. The run then held before
association persistence because a guard compared the newly created OneDrive
stage ID/ETag with the prior stage object and the separate SharePoint source
occurrence ETag. The SharePoint source version remains independently guarded.

The source-owned flow received a seven-expression stage-identity correction.
M365 CLI readback matched the updated expressions and confirmed the exact flow
remains Owner-controlled, manual-only, on its existing three connection
references, Stopped with failure alerts Off. CLI resubmission
`PRIVATE-NATIVE-RUN-0009` and same-input replay
`PRIVATE-NATIVE-RUN-0010` both succeeded. Their per-run observation
and occurrence/commit receipts use the same replay key but distinct run-specific
occurrence keys. Exact post-run CLI reads show the selected Publication, Edition
and Capture row preimages unchanged and Proposed. No catalogue row was changed,
no original capture was created and no checkpoint advanced.

This adds native transfer, hash, association persistence and replay evidence to
FS-10.2's source-side trace. It does not change the FS-10.3 or FS-10.4 outcome:
the run reports retain `finalSourceURL=null`, `redirectsVerified=false`,
`sourceProvenanceAuthenticated=false`, `nativeAcquisitionQualified=false` and
`fullAcquisitionQualified=false`. Per-run association receipts are not accepted
PPG relationship edges; the selected Capture still has no
`ReferringDocumentUID`, the existing relationship owner has not approved an
exact DocumentUID/direction/version/field mapping, and no canonical relationship
was written. Human-edit preservation, interruption after a durable claim and
the isolated Developer runtime also remain unqualified. The flow is Stopped;
no schedule, email, catalogue promotion or checkpoint advancement occurred.

Private exact CLI receipt:
`.local/fs03-fresh-transfer-20261027-v1/native-acquisition-cli-readback-20261027.json`.

## Post-resume exact CLI consumer readback — 27 October 2026

M365 CLI run `PRIVATE-NATIVE-RUN-0011` resumed the observation from
`PRIVATE-NATIVE-RUN-0010` and replayed the existing association
commit. Its branch reports zero catalogue-row changes, zero original captures
and no checkpoint advancement. After the run, exact M365 CLI reads of list items
1–3 recomputed the selected Publication, Edition and Capture RecordJSON
SHA-256 values; all three match both their saved binding preimages and native
PayloadSHA256 values. All remain Proposed. The selected Capture still has no
owner-approved `ReferringDocumentUID` or exact relationship mapping: per-run
association receipts remain separate from canonical catalogue edges.

This strengthens duplicate-free consumer preimage evidence only. The transport
report still says `finalSourceURL=null`, redirects unverified, provenance
unauthenticated, and native/full acquisition unqualified. The 12:18Z relationship
snapshot remains the latest exact relationship-source read and shows no selected
key/URL/hash/filename/EvidenceURL in existing catalogue, assessment or
relationship records. Owner mapping, human-edit preservation, interruption
recovery and isolated target runtime remain open. Private CLI receipt:
`.local/fs04-cli-resume-replay-20261027-v1/native-run-replay-cli-readback.json.


## Exact relationship and selected Capture recheck — 28 October 2026, 22:48Z

M365 CLI exact read of PPG Document Relationships returned 48 unique rows, all Proposed. One `references` edge touches one candidate edition UID and remains Proposed; no selected Capture hash match or owner-approved mapping exists. Exact selected Capture item PRIVATE-SELECTED-CAPTURE-ROW remains Proposed, its RecordJSON SHA-256 equals PayloadSHA256 `983eb0f6a8c228f9d6fb042b3b32d5ee96f26b6d8b91fb9e006fffc7bc5745dc`, and `ReferringDocumentUID` is null. No catalogue/relationship write occurred. This refresh does not close FS-10.3; the existing owner must provide the approved DocumentUID, edge direction/version and Capture navigation field. Private receipts: `.local/fs10-owner-map-refresh-20261028-v1/relationship-readback-summary.json` and `capture-readback-summary.json`.

## Relationship list current read — 28 October 2026, 22:53Z

A new read through the qualified M365 CLI command against the exact existing
Document Relationships list returned 48 rows; every `ReviewState` is `Proposed`.
The candidate-touching `references` edge remains Proposed, and the projection
contains no selected Capture hash literal. No owner decision or relationship
write was produced by this read. FS-10.3 remains partial. Command and exact
list identity are recorded in the [FS-07 review](fs07-merge-recovery-review-20261025.md#fresh-m365-cli-relationship-projection--28-october-2026-2253z).

The exact Capture row was then reread with `m365 spo listitem get` at 22:55Z.
The RecordKey remains the selected capture key; its RecordJSON SHA-256 matches
PayloadSHA256 (`983eb0f6...5745dc`), ReviewState remains Proposed and
`ReferringDocumentUID` remains null. No native writes occurred. The exact
sanitized readback is `.local/fs10-owner-map-refresh-20261028-v2/capture-readback-summary.json`; the relationship projection summary is alongside it.

## Manual retained-stage run reconciliation — 28 October 2026

Exact M365 CLI `flow run get` read confirms `PRIVATE-NATIVE-RUN-0012` was a manual invocation and Succeeded. The evidence is bounded to reuse of already retained page/PDF bytes in an isolated stage, observation/association persistence, exact byte/catalogue readback and a same-key replay with zero writes. It does not prove fresh source acquisition, final URL/redirect provenance, human-edit preservation, owner-approved cohort/relationship mapping or isolated Developer runtime. The independent fresh-transfer attempt failed with OneDrive `CopyFile` HTTP 502/inner 500 and remains held. FS-10.2 source-runtime evidence is updated; FS-10.3 and full technical closeout remain partial. See [task-level run evidence](fs03-stage-reuse-replay-result-20261028.md), [task checklist](task-checklist.md), and [current relationship/Capture readback](#relationship-list-current-read--28-october-2026-2253z).

## Exact owner-map refresh and decision clarification — 28 October 2026, 23:06Z

Fresh exact CLI reads confirm the selected Capture is still Proposed, its
RecordJSON SHA-256 equals `PayloadSHA256`, and `ReferringDocumentUID` is null.
The exact relationships list has 48 unique rows, all Proposed, with no selected
Capture hash match. The one edge touching an edition candidate is also Proposed.
The user has said they do not know what “mapping” means; the handoff is now
clarified in plain language: the catalogue owner confirms the bounded Capture
identity/field boundary, while the relationship owner decides whether an
edition-level or Capture-level link applies, its direction/version/destination
field, or a no-link/hold rationale. These are owner decisions; no mapping should
be inferred from candidate titles, URL or run history. No native writes or owner
contact occurred. Exact sanitized receipt: `.local/fs10-owner-map-refresh-20261028-v3/native-readback-summary.json`.

## Selected source direct-read evidence — 28 October 2026, 23:10Z

The current selected Capture's exact page/PDF URLs returned HTTP 200 with no
redirects through a read-only CLI HTTP route. Both byte counts and SHA-256
values match the retained page assertion and selected Capture key. This adds
current source-availability evidence to FS-10.2, but does not satisfy the
native producer acquisition or provenance criterion: the flow's OneDrive
`CopyFile` attempt separately failed with HTTP 502/inner 500 and no fresh flow
transfer occurred. No files were saved/uploaded and no catalogue state changed.
The track remains partial. See private [direct-source receipt](../../../.local/fs03-direct-source-read-20261028-v1/summary.json).


## Exact CLI source and consumer refresh — 28 October 2026, 09:16 AEST (27 October 2026, 23:16Z)

A compact fresh read through the qualified M365 CLI confirms the source flow `PRIVATE-NATIVE-BINDING-0081` remains Stopped with failure alerts Off. Capture item PRIVATE-SELECTED-CAPTURE-ROW remains Proposed; its RecordJSON digest matches PayloadSHA256, `ReferringDocumentUID` remains null, and its selected Capture key/source URL/hash are unchanged. The exact Document Relationships list still has 48 unique rows, all Proposed. No native writes occurred. This refresh confirms the current consumer preimage and open relationship handoff; it does not complete cohort-owner confirmation, native acquisition, exact evidence navigation or FS-10.3. Private raw and summarized receipts: `../../../.local/fs10-cli-recheck-20261028-v1/`.


## Catalogue-owner source-to-native navigation evidence — 28 October 2026

The existing external-catalogue owner track now documents one exact NSQHS second-edition sample: bounded CLI fetch, 2,794,382-byte/SHA-256 parity with the existing native Capture file, exact Publication/Edition/Capture rows still Proposed, a filtered related-records view rendering the cohort, and the retained PDF link opening. See the source-owner [implementation record](../../tracks/ppg_external_publication_catalogue_20261024/implementation.md#one-exact-nsqhs-source-to-native-capture-sample--28-october-2026). This strengthens the catalogue-consumer and PDF-link navigation component. It does not prove that the sourcing flow freshly acquired those bytes; the successful flow run reused staged bytes. It also does not create or approve a CR-owned local PPG relationship: current Capture `ReferringDocumentUID` is null and all 48 relationship rows remain Proposed. Criterion 6, FS-02.2, FS-07.5 and FS-10.3 therefore remain partial.


## Exact native Capture file hash and consumer reconciliation — 28 October 2026, 23:21Z

M365 CLI `spo file get --asFile` downloaded the exact existing Capture file to a private local receipt. Before/after metadata reads retained the same UniqueId, ETag, version 2.0, 2,794,382-byte length and server-relative URL; the downloaded SHA-256 matches both the selected Capture key and RecordJSON source digest. A same-window exact list-item read confirms the Capture remains Proposed with `ReferringDocumentUID=null`; the Document Relationships list remains 48 unique Proposed rows with zero selected-Capture hash matches. The source flow is Stopped with failure alerts Off. This independently verifies catalogue file identity/content and exact consumer preimage, while the CR-owned local PPG relationship and fresh flow acquisition remain partial. No SharePoint write occurred. Private consolidated receipt: `../../../.local/fs10-capture-file-recheck-20261028-v1/consolidated-summary.json`.

## Exact CLI consumer refresh — 28 October 2026, 23:30Z

A fresh exact M365 CLI read confirms the source-owned flow is still Stopped, Capture item PRIVATE-SELECTED-CAPTURE-ROW is still Proposed with null `ReferringDocumentUID`, and its RecordJSON/PayloadSHA256 values are unchanged from the preceding native read. The exact Document Relationships list remains 48 rows with 48 unique keys, all Proposed, and zero selected-Capture hash edges. This read adds no new acceptance evidence: catalogue file parity and PDF-link navigation remain proven by the catalogue owner's bounded sample, while fresh flow acquisition and CR-approved local PPG relationship navigation remain unproven. No native writes occurred. Private [summary receipt](../../../.local/fs10-cli-readback-20261028-v2/summary.json).

## Later exact CLI refresh — 28 October 2026, 23:37Z

The latest completed source-flow `flow get` read still reports Stopped and the same last-modified time. The exact selected Capture remains Proposed/unlinked and the relationship list remains 48/48 unique, all Proposed, with zero selected-Capture edges. A subsequent compact source-flow read timed out at 23:38Z without a response; no retry was made. The timed-out request changes no acceptance status. Fresh native acquisition, owner-approved relationship navigation and isolated runtime/replay remain unproven. Private [latest read summary](../../../.local/fs10-cli-readback-20261028-v3/summary.json).

## Current exact M365 CLI refresh — 28 October 2026, 02:55–02:56Z

The same authenticated M365 CLI route now completes a fresh exact source-flow
`flow get`; it reports Stopped, failure alerts Off, and the unchanged
`2026-10-27T22:54:41.9838239Z` last-modified time. Exact Capture item PRIVATE-SELECTED-CAPTURE-ROW read
returns the selected key and payload digest, with state Proposed and
`ReferringDocumentUID=null`. The exact relationship-list projection returns
48 rows / 48 unique keys, all Proposed, with zero selected-Capture hash matches.
This confirms the prior 23:38Z network timeout was transient for the source-flow
read. The exact isolated Developer `flow get` is still denied for that specific
environment; no admin flag or alternate client was used. Native writes: zero.
FS-02.2, fresh FS-03/04 acquisition, FS-07.5, isolated FS-09 runtime/replay and
FS-10.3/full closeout remain partial. See the private [CLI refresh receipt](../../../.local/fs10-cli-refresh-20261028-v1/summary.json).

## Current relationship evidence-field read — 28 October 2026, 03:03Z

The exact M365 CLI schema/readback identifies `Rationale` and `EvidenceRef` as
the relationship evidence fields; `RecordJSON` is not a column on this list.
All 48 relationship rows remain Proposed and have both fields populated, but
none of those fields refers to the selected Capture key, its SHA-256 or its
exact source URL. Four rows contain generic NSQHS mentions; none matches the selected Capture key, hash or exact source URL. This clarifies the native navigation gap but does not replace the
relationship owner's decision on endpoint, direction/version or Capture field.
FS-07.5 and FS-10.3 remain partial; no native writes occurred. See the private
[relationship schema and readback](../../../.local/fs10-cli-refresh-20261028-v2/relationship-evidence-summary.json).

## Exact consumer and flow-state refresh — 28 October 2026, 03:08–03:09Z

Current filtered M365 CLI reads return Capture item PRIVATE-SELECTED-CAPTURE-ROW Proposed with `ReferringDocumentUID=null` and 48 relationship rows, all Proposed. The source flow remains Stopped; its latest listed run is the retained-stage Succeeded run, with no later run. The isolated Developer target read is denied. This preserves the existing boundary: catalogue file/PDF navigation evidence does not prove fresh Power Automate acquisition or owner-approved local relationship navigation, and a source flow run does not qualify the isolated restore. No native writes. FS-02.2, fresh FS-03/04 acquisition, FS-07.5, isolated FS-09 runtime and FS-10.3/full closeout remain partial. See private [current exact CLI receipt](../../../.local/fs10-cli-refresh-20261028-v3/summary.json).

## Exact acceptance consumer refresh — 28 October 2026, 03:23–03:24Z

Current M365 CLI reads show Capture item PRIVATE-SELECTED-CAPTURE-ROW remains Proposed/unlinked and the relationship list has 48 unique Proposed rows, with no selected-Capture key, hash or exact URL in its evidence fields. The existing catalogue owner's retained source/native byte and PDF-navigation sample remains bounded catalogue-consumption evidence; it does not establish a CR-approved local PPG edge or fresh Power Automate acquisition. Source flow is Stopped with no newer run, and the isolated Developer runtime remains held. No native writes; FS-02.2, FS-03/04 fresh acquisition/human-edit, FS-07.5, FS-09 runtime and FS-10.3 remain partial. Private [current exact readback](../../../.local/fs10-cli-refresh-20261028-v4/summary.json).

## Latest focused verification and exact flow read — 28 October 2026, 03:36Z

The task-local fixture rerun passed six default-profile Python 3.15.1 selectors,
two locked-profile Python 3.15.1 selectors, and all 29 tests in the two focused
Node suites. The existing bootstrap passed eight focused checks. These are
component/harness results only. A current exact M365 CLI `flow get` returned the
source flow as Stopped. Fresh Capture-item and relationship-list reads timed
out twice per target; the last complete SharePoint read remains the 03:23–03:24Z
receipt cited above. No state change is inferred from a timeout. No native
writes occurred; owner approval, fresh acquisition, human-edit preservation,
isolated runtime and full FS-10 acceptance remain partial. See the [latest
task-level receipt](../../../.local/fs02-fixture-recheck-20261028-v2/summary.json).

## Exact owner and consumer read — 28 October 2026, 03:42Z

The source flow remains Stopped; the top five exact M365 CLI runs show no run
newer than retained-stage success `PRIVATE-NATIVE-RUN-0012`. The
Capture is still Proposed/unlinked, and all 48 relationship rows remain
Proposed with no selected-Capture key/hash in evidence fields. Site-path-
constrained indexed searches did not locate a cohort/destination or Capture
mapping decision. This does not prove absence outside the bounded queries.
FS-02.2, FS-07.5 and FS-10.3 remain partial. No native writes. See the private
[owner/native search receipt](../../../.local/fs10-owner-native-search-20261028-v1/summary.json).
## Bounded owner/native recheck — 28 October 2026, 03:49Z

The current exact Capture read still returns `ReviewState=Proposed` and a null
`ReferringDocumentUID`. The last successful exact relationship-list read has 48
unique Proposed rows and zero selected-Capture key/hash matches in the evidence
fields; a later list read timed out. Both explicit site-path indexed searches
for cohort/destination and `ReferringDocumentUID` returned zero. These bounded
search results do not prove that no decision exists elsewhere. The latest run
list contains no run newer than retained-stage success, and later exact flow
read attempts timed out; no state change is inferred. Per-environment FlowAgent
connector discovery failed at DNS, so it adds no negative connection evidence.
No native writes. FS-02.2, FS-07.5 and FS-10.3 remain partial. See the [current
bounded receipt](../../../.local/fs10-owner-native-search-20261028-v2/summary.json).
## Exact current CLI and owner-search refresh — 28 October 2026, 04:00–04:04Z

A successful exact M365 CLI read returned the source flow Stopped and its unchanged
definition timestamp; run history remains unchanged with no run newer than the
retained-stage success. Exact Capture and relationship reads reconfirm Proposed/
unlinked and 48/48 unique Proposed rows, with no selected-Capture key/hash evidence
match. Both site-Path-constrained searches again returned zero. A later source/run
retry timed out; no changed state is inferred. At this snapshot the FlowAgent
source-environment metadata calls were pending; their terminal 04:06Z result is
recorded below and supersedes that interim status. The current repository search found
no new owner-approved cohort/destination or Capture-to-PPG edge decision. No native
writes. See the [current exact receipt](../../../.local/fs10-owner-native-search-20261028-v3/summary.json).
## Exact environment discovery result — 28 October 2026, 04:06Z

The current exact-environment FlowAgent connection listing timed out after
300 seconds; two targeted operation searches returned `OperationDiscoveryUnavailable`
because the per-environment PPAPI endpoint was unavailable. M365 CLI help
shows its connector-list command is limited to custom connectors and its
connection-list command lists identities. The metadata failure is scoped to
this discovery route and does not prove there is no connection or operation.
The last completed candidate inventory remains the targeted earlier route
receipt. No native write or new transfer qualification occurred. See private
[exact discovery result](../../../.local/fs10-owner-native-search-20261028-v4/summary.json).
## Cross-track cohort/relationship contract reconciliation — 28 October 2026, 04:08Z

The external-catalogue contract confirms role boundaries but not the FS-02
owner's bounded cohort/destination-field approval or the CR owner's
Capture-to-PPG endpoint/direction/version mapping. Its separate `native_cohort_qualified`
flag covers an 874-record metadata/reconstruction cohort and 22 editions while
explicitly excluding Capture rebinding and acquisition/recovery. The current
native Capture remains Proposed/unlinked and the relationship list remains 48/48
Proposed. Do not treat the separate cohort status as FS-10.3 consumer acceptance.
See private [current reconciliation](../../../.local/fs10-owner-native-search-20261028-v5/summary.json).
## Exact native read refresh — 28 October 2026, 04:11Z

Exact M365 CLI reads reconfirm source flow Stopped and unchanged, Capture item PRIVATE-SELECTED-CAPTURE-ROW
Proposed/unlinked, and 48 unique relationship rows all Proposed with no
selected-Capture key/hash evidence matches. Four rows contain generic NSQHS
mentions, which do not identify this Capture. Both exact-site owner searches
returned zero. No new run, owner decision or consumer link is evidenced. No native
write. See the [current read receipt](../../../.local/fs10-owner-native-search-20261028-v6/summary.json).

## Exact CLI reconciliation — 28 October 2026, 08:30Z

The source-owned flow remains Stopped with failure alerts Off. The fresh-copy/hash
run `PRIVATE-NATIVE-RUN-0004`, successful persistence resubmission
`PRIVATE-NATIVE-RUN-0009`, and replay `PRIVATE-NATIVE-RUN-0010`
form a recovered multi-run sequence. It does not qualify final URL/redirect
provenance or set `fullAcquisitionQualified=true`; a later unique-stage attempt
failed at OneDrive `CopyFile` with 502/inner 500. Exact Capture item PRIVATE-SELECTED-CAPTURE-ROW remains
Proposed/unlinked, with RecordJSON SHA-256 equal to PayloadSHA256. The current
relationship list returns 53 unique Proposed rows, zero selected-Capture
key/hash matches, and one candidate-touching Proposed `references` edge. The
22:53Z projection had 48 rows; no cause is inferred. The isolated Developer
`flow get` remains denied. No native write/run/publish occurred in this check.
The user's relationship no-write direction and human-edit-preservation deferral
are recorded as scope choices; they do not create owner approval or native proof.
See the task-level [checklist](task-checklist.md) and private [exact CLI
receipt](../../../.local/fs-final-recheck-20261028-v2/summary.json).
