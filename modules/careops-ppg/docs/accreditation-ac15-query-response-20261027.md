# AC-15 synthetic query-to-response example — 27 October 2026

> Historical technical evidence: observations, test results, permissions and task-state language below refer to their dated checkpoints. Later owner-only technical results supersede earlier partial-status statements; current delivery status is recorded in the [accreditation plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md). Other-person testing belongs to the roadmap. These records do not establish current clinical authority or production acceptance. Exact original text and operational bindings are preserved in owner-local evidence.

## Scope

This is a technical SharePoint pilot using synthetic, non-personal records in
the existing Cairns Services workbench. It does not represent a real request,
service, person, evidence sufficiency judgement, or accreditation assessment.
The page remains a draft under inherited site/list access. No permissions,
email, alert, or human-owner assignment was changed.

## Native records and relationships

- One expectation, `expectation:nsqhs-tech-pilot-20261025:action-1.01:synthetic-v1`, is linked to the exact NSQHS action requirement. It is explicitly fixture-only and carries no publisher obligation.
- One request, `request:nsqhs-tech-pilot-20261025:action-1.01:response-v1`, links the expectation, requirement, review context, and assessment. It records a technical-pilot owner role, requested/due dates, and an open request state; it assigns no person.
- Two append-history events record assignment and receipt. The receipt event references the exact Proposed mapping and evidence version `evidence:nsqhs-tech-pilot-20261025:version:1.0` and is after the fixture due date.
- The request remains open. The response is receipt metadata only: it has not been human-reviewed, accepted, or closed. Applicability and outcome remain Unknown.

## Reconciliation and preservation

A fresh stable-key readback matched all prepared payload fields and found one
expectation, one request and two events, with zero duplicate keys. Read-only
replay made no writes. The pre-existing assessment rationale/edit sentinel,
mapping rationale and Proposed state, and both evidence file-history versions
1.0 and 2.0 were preserved. The late response did not change the request or
assessment state.

## Page readback and limits

The authenticated internal-browser read visibly rendered the request-event
panel, including the synthetic assignment and late receipt, exact request key,
mapping key, evidence-version key, receipt-only rationale, and explicit
no-review/no-closure/Unknown semantics. The request row itself and access by an
ordinary operator have native CLI readback but no separate role-based access
test. The page is draft version 0.11 with 10 canvas controls. No readiness
score or accreditation decision is inferred.

On 27 October, two formatted panels were added to the draft page:

- **Contacts and accountability** says the synthetic case has only a technical-pilot role reference; no operational contact, person-owner, evidence owner, reviewer, or delegate is assigned.
- **Frozen snapshot status** identifies the local AC-07 export by snapshot kind, freeze date, validation hash, and record counts. It explicitly states `nativeRecoveryQualified=false`.

A fresh exact-site inventory covered 107 SharePoint lists. It found no
dedicated snapshot/manifest list and zero records in `PPG Accreditation
Responsibilities`. The page now discloses local snapshot status but does not
turn that file into a native manifest object or isolated recovery receipt. An
assigned operational contact, restricted-principal behavior, broken or
changed-link behavior, AC-14 denominators/refresh times, and native snapshot
export/recovery remain open.

## Requirement capture-link check

Fresh exact-key reads for requirements `nsqhs-2-2021-1.01` and
`nsqhs-2-2021-1.02` matched the pinned edition and capture key and returned the
same page-10 SharePoint capture URL. The referenced file exists as SharePoint
version 2.0. An authenticated byte read returned 2,794,382 bytes with the
expected capture SHA-256, so the source target resolves and its bytes match the
pin. The internal browser opened the exact PDF URL but showed a blank PDF canvas;
visual rendering of page 10 remains unverified. This check used only the current
authenticated principal and does not prove ordinary-user or restricted
principal access. Private receipt:
`OWNER_LOCAL_EVIDENCE`.

## Recovery delta pack — 27 October 2026

A fresh read through the retained M365 CLI Toolkit SharePoint route rechecked
the exact synthetic context, action 1.01 requirement, assessment, Proposed
mapping, evidence version 1.0, synthetic expectation, open request, and its two
assignment/receipt events. The saved Toolkit client/account/tenant matched the
private binding, and the current user matched the assigned site-admin owner.
The read was read-only and selected no normative requirement prose.

A sanitized recovery delta pack was saved in the existing versioned recovery
artifact library as
`NSQHS-AC15-recovery-delta-1343877b2df32226.json` at
`PRIVATE_SERVER_LOCATION NSQHS Recovery Artifacts 20261025/`
(SharePoint UniqueId `PRIVATE_NATIVE_IDENTIFIER`, file version
1.0, 13,136 bytes). A fresh download matched SHA-256
`1343877b2df32226bcfcb9926992c827c093c6c8048ac09e4f7aa5ee61bf808f`.
The artifact library increased from five to six files and retained versioning
and inherited permissions; no existing native record or permission changed.
The pack preserves stable-key relationships and the exact source capture
reference while keeping the request open, mapping Proposed, and assessment
Unknown.

This is an archived, byte-verified JSON recovery artifact, not restored native
expectation/request/event rows in separate recovery lists. It therefore does
not complete AC-15's structured snapshot/recovery subtask or AC-09's complete
reconstruction criterion as of the time this pack was created. Later on 27
October, the selected expectation, request and events were restored in three
separate native recovery Lists. See the [later structured recovery record](accreditation-ac15-structured-recovery-20261027.md)
for exact list identities, schema readback, relationships and replay proof. A
restricted authenticated principal has not been tested. The private
exact-target preflight and pack upload/readback receipt are under
`OWNER_LOCAL_EVIDENCE`.

On 28 October, after the SharePoint edit lock cleared, the frozen AC-07 snapshot
file link was added to the existing draft page through a new conditional
update. Version 0.18 readback retains the request/recovery links and all seven
List views; the page remains unpublished. The link does not close the request
or alter its receipt-only status. Restricted-principal access remains untested.
See the [structured recovery follow-up](accreditation-ac15-structured-recovery-20261027.md).

## Frozen snapshot native file copy — 28 October 2026

The local frozen AC-07 manifest is now preserved as a byte-identical version
1.0 file in `PPG NSQHS Recovery Artifacts 20261025`. The 20,278-byte download
matches the local export; its embedded manifest digest was independently
recomputed. This is a versioned SharePoint file artifact, not a structured
snapshot List row. The unpublished page still links to the three request-chain
recovery Lists but does not link to this new snapshot file: a conditional page
update attempt was reconciled to the unchanged pre-send ETag, version, and
canvas hash. No page change was observed, and its send journal must not be
replayed. See [the snapshot evidence](nsqhs-native-evidence-snapshot-20261026.md)
and private readback/reconciliation receipts under
`OWNER_LOCAL_EVIDENCE`.

Private exact readbacks and the write/reconciliation receipts are retained in
`OWNER_LOCAL_EVIDENCE`.

## Current draft-link reconciliation — 28 October 2026, 15:53 AEST

A fresh accessibility-tree read of the already-open authenticated internal
SharePoint page shows the current Draft `NSQHS Technical Pilot` renders both the
versioned frozen-snapshot file link and all three selected request-chain
recovery-list links. This supersedes the earlier statement above that the
snapshot link was absent after the first conditional-update attempt. The page
continues to label the frozen export's embedded `nativeRecoveryQualified=false`
as its at-freeze status and says the selected request chain was recovered
separately; the broader snapshot is not presented as a native recovery receipt.

The same rendered page still carries a static freshness marker of 14:34 AEST,
so this observation proves current page rendering and link presence, not fresh
denominator/list data, click-through access to every linked object, an ordinary-
user or restricted-principal experience, or publication. The SharePoint command
bar still says Draft and exposes a Publish action. No publish, list edit,
permission change, or other native write was made during this read. AC-15 and
AC-09 remain partial.
Private mode-0600 receipt: `OWNER_LOCAL_EVIDENCE`
(SHA-256 `eb92f0154a3b40a35e2b0846e69c95c61c66428a55cdccfd09db86282b480467`).

Following the three rendered recovery-list links in separate hidden internal-
browser tabs succeeded under the existing signed-in owner session. The
expectations list rendered one synthetic expectation, the requests list one
synthetic open request, and the events list two synthetic history rows. The
snapshot JSON link returned `net::ERR_ABORTED` during direct browser navigation;
a download handoff is possible but was not confirmed, and no status or content
is inferred. This is not treated as a broken-link result. Its byte-identical file and hash have separate
qualified-CLI evidence in the snapshot record. This was a title-level browser
read, not a substitute for exact stable-key/field reads or a restricted-user
test. Private mode-0600 receipt:
`OWNER_LOCAL_EVIDENCE`
(SHA-256 `eb691469b05d3d3da32a82f838ddc7d1df1351fc5f866f0e2ed0bcd4e5c76b23`).

## Anonymous access boundary — 28 October 2026

Unauthenticated GETs to the exact three recovery-list item endpoints (bounded
to `$top=1`) and the frozen-snapshot JSON URL each returned HTTP 403. Requests
sent no credentials, cookies or authorization header; response bodies were
discarded, redirects were not followed, and no protected titles or snippets
were read. This establishes anonymous denial for those endpoints only. An
ordinary operator and an authenticated restricted principal have not been
tested, so AC-15/AC-09 access qualification remains partial. No permissions
changed. Private mode-0600 receipt:
`OWNER_LOCAL_EVIDENCE`
(SHA-256 `2108e7cd24a7a3d820a424889157a55a458f1055f1375861e8cf512765b3dc66`).
