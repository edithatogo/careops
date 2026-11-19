# AC-10 local expectation and accountability follow-up — 26 October 2026

This read-only follow-up evaluates a current local governance source that was
found while resolving the AC-10 expectation/owner boundary. It does not create
an expectation, policy mapping, evidence request or assessment, and it does not
confirm operational approval or a current individual owner.

## Exact sources inspected

### Medication Safety Committee Terms of Reference

- SharePoint site: `MedicationSafetycommitteeMeeting`.
- File: `Shared Documents/General/Terms of Reference/Standard 4 - Medication Safety Committee Terms of Reference v.4.pdf`.
- SharePoint file `UniqueId`: `[private native identifier; see the .local receipt]`.
- Native file version label: `1.0`; size 312,727 bytes; SHA-256
  `7a61e53ab6b031236dc05c2855ea2a6d9b3ebdc40b674f2d34261e355af153c8`.
- The document's internal edition is 4.0, dated 24 March 2026. This is distinct
  from its SharePoint file version label. SharePoint's version-list query
  returned no historical file versions for this item.

The ToR assigns the Committee Chair role to the Chief Medical Officer. It
describes monthly reporting to the Clinical Governance Oversight Committee:
confirmed minutes; Standard 4 outcomes captured in a self-assessment tool; a
KPI dashboard covering actions and trends; and an exception report for
significant alerts, high-risk medicine issues and mitigation status. It also
describes annual self-assessment and chair/member duties for assigning stewards
and reviewing actions. These are source-backed local expectations, not proof
that a specific PPG is sufficient evidence for any NSQHS action.

The ToR text says it was endorsed by the Committee, approved by the Chief
Medical Officer and noted by the Clinical Governance Oversight Committee. The
approval name/signature/date fields on the retained document are blank. The
native file status and a separate approval record were not established, so the
approval assertion is not treated as independently verified.

### Latest available committee minutes and folder contents

The exact `10 October` folder read returned two files: the September action
register and `Medication Safety Committee Minutes 17.09.2026.pdf`. The minutes
file is SharePoint version 1.0, 326,337 bytes, SHA-256
`f0e1f633232ad89c2dc22da2e194586a4f1d4dfd19222def261aa6b4378a5d65`. No later
minutes were present in that exact folder read; this is not a site-wide absence
claim.

The 17 September minutes record that the Committee's policy/procedure
endorsement role and boundaries with other governance groups would be clarified
through a Terms of Reference review. The review action concerns delegations,
executive sponsorship, committee interfaces and operational leadership. This
means the March ToR's apparent approval authority is under active clarification
in the latest meeting record found. The action register in the same folder is
not evidence that this review has closed: its two-page content concerns a
different Drugs and Therapeutics Management Committee, not the ToR review.

The PPG Catalogue contains an in-date Medication Safety policy record whose
`sourceCustodian` says `Chairs Standard 4 Committee`; its `sourceIdentityDecisionRef`
is empty. The catalogue metadata does not establish that this is the same body
as the Medication Safety Committee named in the ToR, nor does it identify a
current accountable person. No mapping was found for that `DocumentUID` in the
current PPG-to-NSQHS mapping list.

## Cross-site ToR copies and approval conflict — 26 October 2026

A read-only folder inventory and targeted SharePoint search found two
additional copies in the Executive Director Medical Services site. Its CMO
introduction pack contains a ToR DOCX and PDF, each at SharePoint file version
1.0 with no historical versions returned. The PDF is internal edition 4.0 and
contains an approval statement naming the CMO role. `pdfsig` reports a valid
DocuSign signature over its signed byte ranges, but also reports that the
signature does not cover the whole PDF and that certificate validation is
unknown. This is evidence of a signed portion of that copy, not proof that the
current complete ToR is approved or that the authority remained unchanged.

The Medication Safety Committee site also contains an August message with a
Word ToR draft marked edition 5.0 and dated 14 August. The message asks
colleagues to review suggested amendments; the draft's approval fields are
blank. The 20 August minutes record an action to provide a reviewed ToR, and
the 17 September minutes still assign a review of delegations, executive
sponsorship and committee interfaces, including clarification of the
Committee's PP&G endorsement role. Those are later records than the signed v4
copy and do not record closure or approval of v5.

The copies therefore conflict in status and currency: a signed-range v4 PDF
and a later proposed v5 draft coexist with an open September review. The
role-based v4 expectations remain useful evidence candidates, but they cannot
be bound as the current authority for the PPG catalogue's unresolved
`sourceCustodian` identity. This review covered the exact committee and CMO
folders plus targeted SharePoint search results; it is not an exhaustive
tenant-wide absence claim. Exact file identities, hashes, version reads, and
source captures are retained in the private
`.local/accreditation-ac10-search-20261026/` receipts. No list, mapping,
permission, notification, or request was changed.

## 27 October exact-packet re-read

The retained M365 CLI identity was used for a fresh read of the exact
`2026 Meetings - New Structure/10 October` folder and each of its six immediate
sections plus the eight immediate `3. Standing` subfolders. The packet still
contains `Medication Safety Committee Minutes 17.09.2026.pdf` (native item ID [private receipt],
SharePoint version 1.0) and `1.4 Medication_Safety_Committee-Action_Register-September.pdf`
(native item ID [private receipt], version 1.0); it does not contain later-dated committee minutes.
The requested-agenda subfolder contains the `CM Edits` ToR message last
modified 16 September 2026 (native item ID [private receipt], version 1.0), not an approved v5 ToR.
The `3.4 Governance` and `3.5 Accreditation` subfolders are empty in this
bounded packet read. Other packet items are not treated as ToR decisions.

The current packet's two-page September action-register PDF is 3,992,025 bytes,
SHA-256 `23a40fc8b6337170a2cb3a5397364de18de35c243c23018b4b412251c9f08947`,
SharePoint file version 1.0, with no historical file versions returned. Its
listed Terms of Reference action concerns the separate Drugs and Therapeutics
Management Committee. It does not record closure of the Medication Safety
Committee's ToR review.

The packet also contains the single-version
`3.3.1 Overdue Standards Polcies&Procedures.xlsx` copy (file UniqueId
`[private native identifier; see the .local receipt]`, modified 12 October 2026; 985 data
rows; SHA-256
`938359c790927483c57fe57a22526fb35c3847e3128fcbcb81062e5fe2982b28`). Its
Standard 4 Medication Safety policy row says `IN DATE`, review 1 June 2027,
custodian `Chairs Standard 4 Committee`, authorising officer `CE`, and
executive hierarchy `Executive Director Medical Services`; Published is blank
and the comment says the package was returned for questions and corrected
authoring signatures. The workbook supports these role and status attributions
as a current packet copy, but it is not an approval record. Its Chief Executive
authorising-role entry does not align cleanly with the v4/v5 ToR copies' CMO
approval path, while the September minutes still say the Committee's
endorsement boundary is under review. Current authority and operational
accountability therefore remain unresolved.

For the two Standard 6 procedures, this same workbook corroborates the
Catalogue statuses and records role attributions: the Discharge Summary
procedure is `OVERDUE` (review 1 August 2025; Director Medical Services
custodian; CMO authorising role; Published blank), while Patient Identification
is `IN DATE` (review 1 July 2029; Chair, Communicating for Safety Committee
custodian; EDAH authorising role; Published 1 July 2026). The exact Patient
Identification PDF nevertheless has a blank approval signature, says it
supersedes version 5.0, and has no version 5.0 row in its revision history.
Those conflicts are recorded in the [bounded source screen](accreditation-ac06-patient-identification-procedure-review-20261027.md);
the packet roles do not independently cure them.

The exact folder, source-file identities, version reads and hashes are in the
private `.local/accreditation-ac10-search-20261026/` receipts, including
`current-committee-agenda-folder-detail-20261027.json`,
`latest-committee-action-register-capture-20261027.json`, and
`overdue-standards-policies-history-20261027.json`. This is a bounded packet
check, not proof that no later approval exists elsewhere in SharePoint or in a
separate approval system. No native list, mapping, permission, notification,
or request was changed.

## Current master-register readback — 27 October 2026

A separate exact-file read captured the current `MASTER Procedure Register
SEP 2026.xlsb` from PSQU Team / Clinical Governance / Registers. The file has
SharePoint `UniqueId` `[private native identifier; see the .local receipt]`, native version
1795.0, size 2,055,398 bytes, modified 23 October 2026 at 06:49:19 UTC, and
SHA-256 `a4f2960aa072cdbaef7edd7817e87b793efce40f55f4313be3c54a62f7154037`.
SharePoint reports 1,794 contiguous prior file versions from 1.0 to 1794.0;
only the current binary was downloaded and the native version history was left
unchanged. The exact file receipt and filtered-row extraction are retained in
the private `.local/accreditation-ac10-search-20261026/` directory.

The current master register repeats the Standard 4 Medication Safety policy as
`IN DATE`, next review 1 June 2027, custodian `Chairs Standard 4 Committee`,
authorising officer `CE`, executive hierarchy `Executive Director Medical
Services`, with Published blank and the comment that the package was returned
for corrected authoring signatures. This current copy post-dates the 12 October
meeting-packet workbook and confirms the same unresolved approval status. It
does not resolve the mismatch between the CE register role, the CMO ToR
approval path and the committee minutes' open delegation review.

For Standard 6, the current master register repeats Patient Identification as
`IN DATE` with Published 1 July 2026, review 1 July 2029, and the Chair/EDAH /
Executive Director Allied Health role fields. Its recorded `Last Reviewed`
history ends at November 2024 and does not contain a v5.0 approval/revision
entry. The current Discharge Summary row remains `OVERDUE` with review
1 August 2025 and Published blank. These register rows are status, date and
role evidence, not independent approvals or delegation decisions. Accordingly,
they do not resolve the blank signature/self-referential supersession in the
captured Patient Identification PDF, establish the current ToR authority, or
identify a current accountable operational owner. AC-10 remains open and no
native record was changed.

### Standard 4 policy source and retained versions

The exact Catalogue record is native item ID [private receipt] (`DocumentUID`
`[private native identifier; see the .local receipt]`, catalogue list-item version 2.0),
source ID `[private policy source ID; see .local receipt]`, status `IN DATE`, and next review
June 2027. Its linked captured archive item is 3741 (`PPGPolicyEdition` 3.0,
list-item version 2.0), file `UniqueId`
`[private native identifier; see the .local receipt]`. The native file has current SharePoint
version 2.0 and prior native version ID [private receipt] / label 1.0. Both are 617,885 bytes and
have SHA-256
`c87657d5a553b505ec07da19070bd2af988f187a8aa9a8e225fbc18ef1c02259`; their
bytes are identical. The archive metadata points to two distinct OneDrive
Downloads file identities, each at source version 1.0 with no prior history;
both current source bytes have the same length and hash as the archive. These
source and archive versions were captured privately without changing any
native history. Exact identities, hashes and bytes are in
`standard4-source-version-capture-20261027.json`,
`standard4-onedrive-source-history-capture-20261027.json`, and the related
private receipts in `.local/accreditation-ac10-search-20261026/`.

The PDF itself identifies internal edition 3.0, effective 13 August 2024 and
review July 2026 (13 pages). Its approval page 11 gives ELC approval and
authorising/effective dates, names the Chief Executive Officer role, but has an
empty signature cell; `pdfsig` reports no digital signatures. The revision
table labels edition 3.0 and supersedes edition 2.1. Its PDF metadata dates to
22 August 2024. The current Catalogue/master-register identity says V3.0-0626
and review June 2027, while the captured policy says review July 2026 and the
master row's `Last Reviewed` ends at June 2024. The master row also says the
package was returned for corrected authoring signatures. Thus two SharePoint
file-history versions and two OneDrive copies preserve the same 2024 policy
bytes; they are not evidence of a later June 2026 policy edition or completed
approval. A bounded SharePoint exact-ID/title search returned this archive
copy and the register, but its 50-row search route does not establish that no
newer file exists elsewhere. AC-10 remains open; no approval, currency or
current-owner decision is inferred.

## Mailbox search boundary

The saved M365 CLI application remains unable to search mail because it has
`Sites.Read.All` but lacks `Mail.Read`. That denial is scoped to the CLI
client/resource/operation. A separate read-only search succeeded in the
already-authenticated Outlook browser session using
`hasattachments:yes "Medication Safety Committee" "Terms of Reference"`.

The results included the 18 September 2026 CMO-office conversation “Medication
Safety Committee Meeting Minutes - Draft” (conversation ID
`[private native identifier; see the .local receipt]`). Its first message includes the 198 KB
attachment `Standard 4 - Medication Safety Committee Terms of Reference - CM
Edits - revised with comments.docx`. The message describes it as an update
made before the last meeting and supplied for further review. The attachment
preview's first page identifies a Medication Safety Committee Terms of
Reference and names the Chief Medical Officer as Chair; its edition, approval
fields and remaining pages were not verified. The conversation's later reply
agrees to disseminate the draft minutes/action register; it does not explicitly
approve the ToR attachment. This is additional evidence of a reviewed draft,
not of an approved or current authority. No attachment was downloaded or saved
to OneDrive, no message state was changed, and no message was sent. The search
was targeted and is not an exhaustive mailbox-absence finding.

## AC-10 disposition

The ToR set supplies a useful local evidence expectation and a role-based
accountability model, but current authority is not settled: the CMO-hosted v4
PDF has a signature that does not cover the entire file, the later v5 draft is
unapproved, the September minutes leave the endorsement boundary under review,
and a later CMO-office email supplies a commented ToR draft for further review
without approval evidence. The catalogue's custodian label remains identity-
and body-unresolved.
Keep AC-10 partial and real request creation held until an authoritative record
resolves the ToR review and confirms the applicable current accountable role,
or an authorized unknown-owner disposition is recorded for a specifically
bounded case. No SharePoint list, mapping, permission or notification was
changed.


## 27 October mailbox attachment recheck

A read-only Outlook search across All folders for `hasattachments:yes "Medication
Safety Committee" after:2026-09-17` returned the 18 September “Medication Safety
Committee Meeting Minutes - Draft” thread with the attachment “Standard 4 -
Medication Safety Committee Terms of Reference - CM Edits - revised with
comments.docx”. The message says the attachment was supplied for further review.
Its Outlook Word preview identifies a six-page Medication Safety Committee ToR;
the first page showed a comment indicator. A second targeted search for
`hasattachments:yes "Terms of Reference" "Medication Safety"` returned the same
draft and no later exact ToR. These are scoped discovery results, not proof that
no approved ToR exists elsewhere in the mailbox or SharePoint. The attachment
remains a review draft and does not resolve current approval, authority or owner.
No attachment was saved, and no message or record was changed. Private receipt:
`.local/accreditation-ac10-search-20261027/outlook-tor-attachment-search.json`.

The already-authenticated internal browser was also checked on 27 October.
The targeted search `hasattachments:yes "Medication Safety Committee"
after:2026-09-17` opened the same 18 September message and exposed the exact
ToR attachment in its attachment panel (193.6 KB as displayed by Outlook). The
message again describes the ToR as supplied for further review. This confirms
the prior discovery without downloading the attachment or changing mailbox
state; it does not add approval or current-authority evidence. Private receipt:
`.local/accreditation-ac10-search-20261027/outlook-live-ui-recheck-20261027.json`.

## 27 October SharePoint phrase-search recheck

A fresh read-only SharePoint Search call used the retained, identity-pinned M365
CLI Toolkit client. The exact phrase query `"Medication Safety Committee Terms
of Reference"` returned 41 of 41 rows. These included the previously reviewed
CMO introduction-pack DOCX, the signed-range v4 PDF, the later CM-edits message,
and older/superseded ToR copies; no approved v5 record surfaced. Two broader
committee/Standard 4 searches reported 2,465 and 3,287 total rows and returned
only the first 100 each, so they are discovery only and support no absence
claim. Search metadata included title, path, modification time, format, size
and identity; no body or snippet was requested. This bounded result repeats the
known v4/v5 status conflict and does not prove tenant-wide absence, approval or
current authority. Receipt:
`.local/accreditation-ac10-search-20261027/sharepoint-committee-source-search-20261027.json`.
No source file or native record was changed.

## 27 October Standard 4 source-identifier search

A separate paged SharePoint Search for the exact catalogue source identifier
`[private policy source ID; see .local receipt]` returned all 474 reported rows across five
pages, with 474 unique SharePoint identities. Metadata-only results included
the already captured 22 August 2024 PDF, the existing October/September
committee register workbooks, and the September 2026 master register. No newer
PDF or Word source copy carrying that identifier appeared in these results.
The query may also match derived workbooks and retained records; it is not a
tenant-wide absence or approval search. The existing source approval/currency
conflict and current accountable-owner gap remain unresolved. Receipt:
`.local/accreditation-ac10-search-20261027/sharepoint-standard4-source-id-full-search-20261027.json`.

## 27 October complete ELC Operational minutes inventory

A fresh identity-qualified read enumerated the exact ELC `Operational` folder and
all four immediate month folders (April, May, June, July), then listed and
byte-read all six immediate minutes files. Every file is native SharePoint file
version 1.0; the exact `Versions` endpoint returned zero earlier file versions
for each. Current bytes, names, UniqueIds, sizes, SHA-256 values and the complete
folder inventory are retained privately in `.local/accreditation-ac10-search-20261027/elc-operational-folder-inventory/`;
the independent integrity audit covers all six current files with zero issues.

The 22 April minutes say Standards Committee ToRs had been updated to align with
the KPMG report, while membership, executive sponsorship and chair roles were
still being worked through. The 20 May minutes say the Medication Safety
Policy changes were in consultation, the ToR/membership/agenda had been
updated, and ELC supported proposed medication-governance changes with minor
changes. The 15 June Part A minutes say the Standard 4 Committee had convened
under revised ToR; a Drugs and Therapeutics Committee was planned for July,
with alternating cycles and interfaces. The 22 July minutes record a pharmacy
prescribing project endorsed through the Medication Safety Committee and
witness-swapping work to be taken to that Committee.

This gives a complete file inventory for the exact four-month ELC Operational
subtree and confirms governance activity after the March ToR. It does not
identify the approved ToR edition, close the later September delegation and
endorsement-boundary review, establish the current source authority, or identify
a current accountable operational role. The September Committee minutes and
blank/returned approval evidence therefore continue to control the AC-10
disposition: do not create a real request or bind a PPG expectation yet. No
SharePoint record, permission or mail state was changed.

## 28 October ELC Operational root refresh

A fresh qualified `m365 spo folder list` read of the exact ELC Operational
folder returned the same four immediate month folders as the 27 October
inventory: April (1 child), May (1), June (3), and July (1). Each folder's
SharePoint `TimeLastModified` remains 24 August 2026; no August–October folder
is present under this exact root. This is a bounded folder-metadata read, not a
search of other ELC sites or document locations and not proof that no later
decision exists elsewhere. The existing minute files were not reread or
changed. No current approved ToR or accountable evidence owner was found; AC-10
remains open. Private mode-0600 receipt:
`.local/accreditation-ac10-search-20261028/elc-operational-root-refresh-20261028.json`.

## 28 October OneDrive Downloads indexed-search recheck

Using the retained M365 CLI Toolkit client, a fresh exact-path read resolved
the user's OneDrive `Downloads` folder (item
`PRIVATE-NATIVE-DRIVE-ITEM-0003`, 4,424 immediate children). A folder-scoped
Graph search for `Medication Safety Committee ToR` returned seven indexed hits;
the filenames were an Outlook export, archive bundles, a project-basket CSV,
and `standard_tracker.xlsx`, with no direct approved ToR filename. A second
folder-scoped search for `Medication Safety Committee June 2026` returned seven
items, including unrelated archive/review exports and the same tracker. No
content was downloaded. These search results are content-index discovery, do
not cover OneDrive outside Downloads, and do not establish absence or approval.
The exact target, queries, result counts and metadata-only identities are in the
owner-only receipt `.local/accreditation-ac10-search-20261028/onedrive-downloads-search.json`.

This search found no new source-backed expectation or current operational
owner. The historical Committee/ELC assertions remain context only. Keep AC-10
open; do not create a request or bind a real evidence expectation based on these
search hits.

## 28 October ELC archive content reconciliation

A whole-OneDrive exact-phrase search surfaced `ELC minutes for CMO.zip` outside
Downloads. The retained M365 CLI read its exact SharePoint-backed OneDrive file
history: one native version, 1.0, modified 24 August 2026. Its downloaded bytes
were 1,368,803 bytes (SHA-256
`5a900e508defdedd35edaeb5aae1fd80a5656af73db6227a598ee6186238dc79`); the zip
integrity check passed. The archive contains seven DOCX files for May–July 2026.

Four operational minute copies match the already-read exact SharePoint v1.0
files by normalized body paragraph sequence, although their ZIP/DOCX bytes and
sizes differ. This confirms equivalent body text for those copies; it does not
make the OneDrive archive a new SharePoint file-history version. The three
strategic minutes contain no Medication Safety Committee/Standard 4 ToR or
approval passage; the June ToR reference is for the separate Innovation
Advisory Committee. No archive item supplied an approved current Medication
Safety Committee ToR or a current operational owner. No upload, native write,
permission change, or mail action occurred. Metadata, hashes and body-parity
results are in the private receipt
`.local/accreditation-ac10-search-20261028/elc-minutes-archive/content-reconciliation.json`;
the extracted files remain under the same private directory.

This resolves the archive as a content-equivalent copy of previously reviewed
operational minutes plus unrelated strategic minutes. AC-10 remains open on
current ToR authority and accountable operational ownership.

## 28 October Outlook attachment verification

The signed-in Outlook Web mailbox was searched read-only across All folders
for `hasattachments:yes "Medication Safety Committee"`. The 18 September
“Medication Safety Committee Meeting Minutes - Draft” conversation opened and
its 18 September CMO-office message visibly lists the attached file
`Standard 4 - Medication Safety Committee Terms of Reference — retained revised attachment.docx`
(198 KB as displayed in the attachment panel). The sender says this was the
ToR a reviewer had updated and supplied for further review. The conversation also
contains links to the September draft minutes and action register, but those
are not attachments to that message. I did not open or download the ToR, change
mailbox state, or send a message. This fresh view confirms the previously
identified commented review draft; it does not establish approval, currentness,
or accountable ownership. AC-10 remains open.

A further read-only Outlook query, `hasattachments:yes "ToR" "Medication
Safety" after:2026-09-18`, returned no results. This is a narrow follow-up
query only; it does not establish that no later approval or review record
exists elsewhere in the mailbox or SharePoint.

## 28 October SharePoint ToR candidate reconciliation

The already-authenticated internal SharePoint search for the exact phrase
`"Medication Safety Committee" "Terms of Reference"` surfaced
`b3d20f9a5401-tor-medication-safety.pdf` in the captured policy archive. The
six-page capture identifies itself as the Medication Safety Committee Terms of
Reference, edition 3.0. Its version-control table dates edition 3.0 to
5 September 2025, and its approval page records approval by the Acting
Executive Director Medical Services on 12 September 2025. This is materially
stronger than the previously reviewed blank-approval ToR capture: it is an
approved historical candidate, not evidence that a later proposed ToR review
was approved.

The archive item's capture fields point to the QHEPS source URL and record
capture time 14 September 2026 plus SHA-256
`b3d20f9a54014af349b6824caa30a2b53aaac82a2202488c77d0b1bae36bb724`. Its
Policy edition, Policy currency, Replaces edition, and Authoritative source
fields are blank. The native SharePoint version-history pane retains versions
1.0 and 2.0, both displayed as 332 KB; I left both intact. A later
identity-qualified M365 CLI read returned historical version 1.0 as 339,764
bytes (history ID 512), while the current-file read returned version 2.0,
also 339,764 bytes (UniqueId `PRIVATE-NATIVE-BINDING-0093`, ETag
version 2). The exact historical bytes were downloaded through `m365 request`
using the SharePoint `FileVersion` value endpoint; the current bytes were
downloaded through `m365 spo file get --asFile`. Both local hashes are
`b3d20f9a54014af349b6824caa30a2b53aaac82a2202488c77d0b1bae36bb724`, matching
the captured-source hash above. This proves the two retained native versions
are byte-identical to each other and to the captured edition-3.0 bytes. The
private mode-0600 receipt and files are under
`.local/accreditation-ac10-search-20261028/sharepoint-tor-versions/`. The exact
QHEPS URL still returns 403 Access Denied, so live-origin currentness remains
unverified. No SharePoint file bytes, version history, or permissions changed.

This recovers an approved edition 3.0 capture but does not show whether it
remains the current ToR after the 2026 endorsement-boundary review, establish a
current accountable owner for the evidence expectation, or authorize a real
request. Keep AC-10 open pending an accessible current source or authoritative
confirmation of current edition and role ownership.

A follow-up site search for `"Medication Safety Committee" "ToR review"`
returned no results. The first page of the broader `Medication Safety
Committee 2026` search showed captured meeting minutes dated through April
2025, but no newer ToR or review outcome. An exact-filename and exact-title
search limited to official Queensland Health domains also returned no public
web results. These are bounded search outcomes, not proof that no later source
exists. The QHEPS 403 remains the direct-source access blocker. Queries and
observations are retained in `.local/accreditation-ac10-search-20261028/sharepoint-tor-ui/followup-searches.json`.

A focused search result then exposed the shared file
`1.4 Medication_Safety_Committee-Action_Register-September.pdf` in the
Medication Safety Committee's `General/2026 Meetings - New Structure/09
September` folder. Its first page identifies the register meeting date as
17 September 2026. The only in-document “Terms of Reference” match is the
Drugs and Therapeutics Management Committee action: finalize that committee's
ToR and membership and submit it to that committee for endorsement. This is a
different committee and does not evidence the Medication Safety Committee ToR
review outcome or approval. The native preview showed a two-page file; only the
first page was needed for this bounded check. No file was downloaded or changed.
The search result showed a 29 September 2026 modification by Amanda Green;
file-version history and source bytes were not checked. Keep AC-10 open. The
observation is a read-only browser inspection; the indexed search metadata and
private UI receipts are not a content hash or proof of currentness.

## 28 October inaugural-meeting invite follow-up

The authenticated Outlook search for `"Accreditation Committee" "inaugural"`
returned the 1 October updated invitation for the inaugural meeting, scheduled
for 8 October, and the 23 September establishment email. The invite repeats
the committee's intended role: organisation-wide readiness and assurance,
risks and non-compliance, evidence management, self-assessment findings,
compliance status, and escalation through SQIC. It proposes a bi-monthly
schedule from November 2026. The update retained the same three attachments,
including `Accreditation Committee_Terms_of_Reference Final.docx` and the
quarterly readiness reporting workbook. The attachment was not opened in this
follow-up. Its earlier read-only preview contains unresolved approval
placeholders, so the “Final” filename and the endorsed establishment do not
prove approval of this ToR or of the medication-safety evidence expectation.
The invite is evidence of an organisation-level oversight remit, but it does
not assign the current accountable owner for the Medication Safety Committee
ToR or establish that the historical approved edition 3.0 remains current.
No meeting outcome or later ToR endorsement was found in this bounded query.
No attachment was saved, no mailbox state changed, and no message was sent.
AC-10 remains open pending an accessible current source or authoritative
confirmation of current edition and operational ownership.

## 28 October post-inaugural attachment search

The authenticated Outlook All folders search
`hasattachments:yes "Accreditation Committee" received>=2026/10/08` surfaced a
22 October expression-of-interest email for the separate PMAQ Accreditation
Committee. Its visible attachments include a PMAQ chair role description and
the PMAQ committee Terms of Reference v4.0. This is a distinct prevocational
training committee, not the CHHHS organisation-wide Accreditation Committee or
the Medication Safety Committee; I did not open or save those attachments.
A second attachment search for
`hasattachments:yes "Accreditation Committee" "minutes"` returned the
previous establishment email and inaugural invitation, but no post-inaugural
CHHHS committee minutes or approved Medication Safety ToR in the visible
results. These are bounded Outlook search results, not proof of absence across
all folders, SharePoint or other records. The invitation still provides no
meeting outcome; the current Medication Safety ToR and accountable operational
owner remain unresolved. No attachment was saved, mailbox state changed or
message sent. AC-10 remains open.

## 28 October OneDrive ToR draft content and version review

The existing authenticated OneDrive search result was opened read-only in Word
for the web. Its current content is a five-page, 1,921-word Terms of Reference
for the Medicines Advisory Committee – Cairns and Hinterland (MACCaH), a
committee that the draft says operates under the authority of the CHHHS
Medication Safety Committee. It is therefore a related subcommittee document,
not the parent Medication Safety Committee ToR sought for the current authority
and ownership decision.

The current file version is 8.0 (9 September 2026, 175 KB displayed); the
OneDrive version-history pane retains versions 1.0 through 8.0, dated 4–9
September 2026. The approval block in v8.0 still contains placeholders for the
endorsing committee, executive sponsor, authorising authority, signature and
date. Its version table also contains `<date>` and `xxx` placeholders. This is
not approval evidence, even for the MACCaH draft, and does not resolve the
parent committee's current ToR, the post-review authority boundary, or an
accountable owner for the evidence expectation. No version was restored,
downloaded or changed; the eight retained versions remain intact. The browser
preview did not expose historical bytes or hashes. Private mode-0600 receipt:
`.local/accreditation-ac10-search-20261028/onedrive-tor-draft-content-review-20261028T003440Z.json`.

AC-10 remains open. Do not bind this draft as the approved expectation source
or assign its editor as the operational owner.

## 28 October Medication Safety Committee minutes ToR search

The authenticated OneDrive/SharePoint preview of
`Medication Safety Committee Minutes 17.09.2026.pdf` was searched read-only.
The page-6/6 “Committee Work Plan” places “Terms of Reference (due July
2027)” under the Clinical Governance Oversight Committee work plan, with an
annual timing and Secretary responsibility. This is a CGOC work-plan entry;
the enclosing PDF title does not make it evidence of approval, currency, or
ownership of the Medication Safety Committee's own ToR or evidence expectation.
No version history, source bytes, or hash were inspected, and no file or
mailbox state changed. The visual observation is retained in private receipt
`.local/accreditation-ac10-search-20261028/medication-safety-minutes-tor-search-20261028.json`.
AC-10 remains open.

## 28 October retained CLI Graph renewal and OneDrive root search

The retained M365 CLI Toolkit client completed its `form_post` Graph identity
renewal in the existing internal-browser session. A fresh exact drive read
returned HTTP 200 for the Queensland Health business OneDrive
(`<private-onedrive-host>`). A root query for “Medication Safety
Committee” returned 100 first-page metadata results with a continuation link;
none of those filenames named the committee, a ToR or its full title. Two
more exact-phrase queries each returned 50 broad content matches with further
pages. A full attachment-filename query returned four differently named
files. No content was downloaded and no file, version, permission or mailbox
state changed. These first pages do not prove absence. The query receipts are
private and mode 0600 under `.local/accreditation-ac10-search-20261028/`:
`onedrive-root-medication-committee-page1.json` and
`onedrive-root-targeted-page1.json`. The prior CLI identity-validation failure
is superseded; AC-10's approved parent ToR, current operational owner and
complete source search remain unresolved.
