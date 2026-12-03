# CLI-first execution map — 24–25 October 2026

This execution map records the qualified routes and current handoff. Implementation
has started; qualification is bounded to the evidence below and does not establish
whole-catalogue or clinical acceptance. Use CLI to the maximum extent supported,
preserving existing native writers, shared authentication and the browser-only
operator workflow.

## Tool allocation

| Route | Assigned use | Qualification and limits |
|---|---|---|
| Microsoft 365 CLI (`m365`) — primary | Existing SharePoint catalogue, source files, relationship/assessment records, schemas, views, exports and native readback | Reuse the intended saved connection and qualified guarded adapters. Use SharePoint commands or scoped REST requests as appropriate. Do not assume generic commands provide atomic create-only protection or zero mutation retries. |
| CLI for Microsoft 365 MCP (`cli-microsoft365`) | Command discovery/documentation and bounded M365 command execution | An alternative interface to M365 CLI, not a separate SharePoint identity or additional permission. Verify the wrapper's actual connection and target; shell batch evidence does not automatically qualify MCP mutations. |
| Repo-local `.venv/bin/python` | Text inspection, candidate preparation, full-denominator coverage accounting, validation, manifests, comparison and recovery verification | Actual interpreter must be Python 3.15 at the newest qualified patch, currently 3.15.1. Reuse existing modules; evidence assessment still requires source passages and rationale. |
| Power Platform CLI (`pac`) — conditional | Flow/solution discovery, configuration packaging and recovery if a required existing-flow change warrants it | Pin the exact environment and existing owner. Successful organisation identity read is not flow-write or runtime qualification. |
| Git / GitHub CLI | Local source history and separately authorised repository publication | GitHub authentication is separate from Microsoft authentication; check exact repository rights when needed. |
| Azure CLI | No identified dependency in the core track | Do not introduce Azure provisioning or a new authentication stack merely to execute this track. |
| Native browser | Representative rendering, link/navigation, editing/access and operator-workflow checks; unsupported native actions | Prefer the in-app browser while preserving an existing authenticated session. Keep browser use bounded to required proof or a documented CLI gap. |

The exposed `sharepoint-embedded`/`spe` MCP registrations serve SharePoint Embedded
app-owned storage. They do not replace the existing SharePoint site, Lists and
libraries. No separate ordinary-site `sharepoint-cli` executable or MCP was
identified in this assessment; ordinary SharePoint CLI operations use `m365 spo`
or qualified same-client REST. Do not install or provision another route by default.

## Authentication and access assessment

Read-only checks on 24 October 2026 established:

- M365 CLI 12.0.0-beta.f682e10 reports the intended QH browser-authenticated
  connection. A live GET of PPG Document Relationships succeeded, returning eight
  items with versioning enabled. This is list-metadata access, not a fresh export
  of those eight payloads or proof of all catalogue/source/write permissions.
- The M365 CLI MCP status operation independently returned the same intended QH
  connection. Its exact-target request and mutation behavior remain to qualify
  if selected; do not infer them from the shell request alone.
- PAC saved profile and live `pac org who` succeeded for the intended QH Default
  organisation/account. No profile switch or login was performed.
- `.venv/bin/python --version` returned Python 3.15.1.
- GitHub.com authentication is valid. An unrelated NSW enterprise GitHub token
  is invalid and is not a dependency for this track.
- Azure CLI has an enabled saved account; live target permission was not checked.
  Browser authentication was not checked.

These are dated observations, not permanent credentials or a completion of CR-01.
At execution, verify intended client/account/tenant/environment and bounded exact
reads for the catalogue, relationship/assessment storage and retained evidence.
Keep identifiers, operational receipts and source data private. Reuse valid
sessions; coordinate shared auth changes, never transfer tokens or bypass denials.

## Flow decision

No new flow is required by default for catalogue acquisition, assessment,
bounded native population, view provisioning, exports or developer-led recovery.
Use M365 CLI and existing local validation/batch tools for that work.

Reuse **PPG | On-demand standards and relationship check** as the first candidate
for browser-only operator execution. Its documented existing behavior reads
SharePoint records and produces exact-version relationship context; it does not
populate assessments or relationships. Its historical qualification does not
prove the new full-catalogue assessment states or dependency types are supported.
See the [web check](../../../docs/standards-web-check.md) and
[operator guide](../../../docs/standards-web-operator-guide.md).

CR-02 must map required no-finding/incomplete states, incoming/outgoing dependency
context and changed-edition recheck behavior against current native views and
that existing flow/script contract. Prefer view/configuration changes; if a
required browser-only action needs orchestration, extend the existing owned
on-demand route through its owner. Record a concrete gap before proposing a new
flow. Manual documented recheck is sufficient only if it actually meets CR-07
and the browser-only operator requirements.

Any necessary existing-flow change needs exact definition/binding/state snapshots,
source-controlled changes, native saved-definition readback, representative actual
runtime/output proof, unchanged replay/refusal checks and a recovery route. PAC
and qualified flow-management APIs are conditional tools for that change.
Scheduling, notifications, email, new connections and premium dependencies are
not required or authorised by this planning update. Existing unrelated flows
and their state remain under their owners.

## Incremental production batch — 25 October 2026, 02:12 UTC

A fresh exact native reconciliation was taken before publication. It returned 987 catalogue rows, 987 assessments and 18 relationships; the catalogue and relationship content hashes matched the review packet snapshots. The existing assessment-list realtime effects were reread and qualified for this exact list and bounded accessible-flow scope (one subscription, eleven receivers, zero rules, two alerts on other libraries, 75 flows observed and 30 active definitions inspected). No tenant-wide effects claim is made.

A new sealed schema-v2 batch reviewed native item PRIVATE-NATIVE-ROW-0002, `PRIVATE-NATIVE-BINDING-0146` (Emergency Department Intravenous Resuscitation Dilution Table). Its retained two-page text and native source bytes were checked; the printed V4 date assertion 05/26 and catalogue register assertion 05/28 remain recorded as a qualified edition variant. The review found no named PPG relationship within this retained-text scope, disposed its zero literal leads, and recorded the generic cardiac-monitor phrase as unresolved uncertainty rather than inferring a dependency. This is not a clinical or current-authority decision.

The existing writer applied one conditional ETag merge and read back the exact complete after-image. A separate native replay returned `replay: true` with zero mutation sends. Fresh full-list comparison showed item PRIVATE-NATIVE-ROW-0002 at version 3.0 with versions 1.0 and 2.0 retained; version 2.0 matches the saved preimage and version 3.0 matches the transition. All other 986 assessment rows, all 987 catalogue rows and all 18 relationship rows were unchanged. A local lost-acknowledgement rehearsal using this exact transition confirmed resume reads the committed after-image without a second send; this is simulation evidence, separate from the native save. Private checkpoint and receipts are under `.local/relationship-assessment-batch-20261025-ed554/`.

Current counts: 863 Needs relationship review, 100 Needs evidence, 22 Source or extraction hold and 2 Assessed with no finding (987 total). The 865 reviewable identities therefore have 2 completed assessments and 863 remaining. The 100 evidence gaps remain 81 unlocated originals, 17 identity conflicts and 2 identities outside the active-source snapshot; all 22 edition holds and 2,160 retrieval leads remain open. The existing three-case batch remains 0 prepared and 3 blocked and was not altered. No relationships, catalogue identities, schedules or notification settings changed.

## Incremental production batch — 25 October 2026, 02:34 UTC

A retained-edition relationship for PPD item 228 was prepared from the verified native capture and exact retained procedure edition. The proposal is a `references` link from `PRIVATE-NATIVE-BINDING-0147` to `PRIVATE-NATIVE-BINDING-0047`. The fresh relationship-list qualification covered the exact versioned list and the recorded accessible automation scope (one subscription, eleven receivers, zero rules and two alerts); it is not tenant-wide. One native row was created, exact readback showed `Proposed`, the original 18 rows were preserved, and the writer replay created zero rows. No relationship is Accepted.

A fresh schema-v2 checkpoint against all 987 catalogue rows prepared item 228 (986 pending, zero blocked, zero native writes during preparation). The existing completion CLI then applied one conditional assessment merge, read back the full transition after-image, and a separate replay returned `replay: true` with zero mutation sends. The full native reconciliation returned 987 catalogue rows, 987 assessments and 19 relationships. Item 228 is `Assessed with candidates`, `AssessmentComplete=true`, `CurrentAuthorityVerified=false`; versions 1.0 and 2.0 remain and the new state is version 3.0. All other 986 assessment rows and all catalogue rows match their pre-save snapshots; all original 18 relationship rows remain exact. A local lost-acknowledgement rehearsal against this exact transition resumed from its after-image without a second send; this is simulation evidence, not a native failure event.

Current assessment counts are 862 Needs relationship review, 100 Needs evidence, 22 Source or extraction hold, 1 Assessed with candidates and 2 Assessed with no finding. Thus 3 of 865 reviewable cases are complete and 862 remain. The 100 evidence gaps (81 originals not located, 17 identity conflicts, 2 outside the active-source snapshot), all 22 edition holds and 2,160 retrieval leads remain unresolved or pending. The PPD source still contains blank signature/date fields and conflicting review/expiry assertions; the link and assessment are retained-edition technical evidence only, not clinical acceptance or current-authority verification. Private receipts and exact snapshots are under `.local/relationship-proposal-ppd-20261025-r3/` and `.local/relationship-assessment-status-20261025-ppd-post/`.

## Incremental production batch — 25 October 2026, 02:52 UTC

Frusemide assessment item 929 was completed against fresh full native snapshots (987 catalogue rows, 987 assessments and 19 relationships). Its two pre-existing exact-edition Proposed relationships were retained as findings after byte-pinned source and endpoint review. The adult-infusion endpoint was fully reviewed; the cardiac-monitoring endpoint’s complete eight-page text was reviewed, with the link retained only as an explicit reference and no cardiac-monitoring requirement inferred. The PPG’s “Clinical and Related Waste Guideline” citation resolves by title/agency to the public Queensland [DETSI policy registry](https://www.detsi.qld.gov.au/our-department/policies), where the listed document is ESR/2015/1571; the edition cited by the PPG is unspecified. It is an external guideline, not a local PPG relationship endpoint.

The fresh schema-v2 checkpoint prepared 1 case (986 pending, 0 blocked and 0 native writes); its independent preparation replay was byte-identical. Fresh effects qualification passed for the exact assessment list and recorded accessible flow scope. The existing completion CLI made one conditional merge, read back the exact after-image, and separate replay sent zero mutations. A fresh full-list read confirms item 929 is `Assessed with candidates`, complete and `CurrentAuthorityVerified=false`; versions 1.0 and 2.0 remain and the new state is version 3.0. All other assessment rows, all catalogue rows and all 19 relationship rows are unchanged. A local lost-acknowledgement simulation resumed from the persisted after-image without another send; it made no native calls.

Latest counts: 861 Needs relationship review, 100 Needs evidence, 22 Source or extraction hold, 2 Assessed with candidates and 2 Assessed with no finding. Four of 865 reviewable cases are complete, with 861 remaining. The 100 evidence gaps (81 unlocated originals, 17 identity conflicts, 2 outside the active-source snapshot), 22 edition holds and 2,160 pending retrieval leads remain open. There are 19 Proposed and zero Accepted relationships. The waste-citation edition, current authority and clinical acceptance remain unverified. Private checkpoint, packet, effects, exact save/replay and recovery receipts are under `.local/relationship-assessment-frusemide-20261025-r1/`; native after-snapshot and version history are under `.local/relationship-assessment-status-20261025-frusemide-post/`.

## Current execution and handoff — 25 October 2026

- A real retained-edition technical assessment has a validated packet, native
  save/readback, zero-write replay and working navigation in a deliberately
  isolated sample list. It is not a production completion.
- Production items 922 and 554 have scoped no-finding assessments; item 228 has
  one retained-edition proposed reference. All three have exact after-image
  readback and native zero-write replay. Current authority remains false and no
  clinical acceptance is claimed.
- `scripts/ppg_relationship_assessment_batch.py` prepares schema-version 2,
  resumable checkpoints for one to 25 explicitly reviewed packets. It validates
  evidence and pins but does not write native state or perform the substantive
  assessment. Incomplete selected cases remain blocked. The current three-case
  handoff is 0 prepared, 3 blocked, 0 native writes.
- The existing `complete-assessment-cli.mjs` is the only qualified completion
  writer. Re-read exact current preimages and effects before each save; require
  one conditional ETag write, complete after-image readback and zero-write replay.
  Stop on human edits, ambiguous acknowledgements, changed source pins or stale
  transition schemas; never repair by overwriting or automatic retry.
- Latest full native reconciliation: 987 catalogue rows, 987 assessments, 19
  Proposed relationships and zero Accepted; 861 awaiting assessment, 100
  evidence-held, 22 source/edition-held, two assessed with candidates, two
  assessed with no finding, and 2,160 pending retrieval leads. Four of 865
  reviewable cases are complete; full coverage remains unmet.
- Current source gaps remain 81 originals not located, 17 identity conflicts and
  two identities outside the active-source snapshot. Twenty-two edition holds
  remain unresolved. Consume newly verified source-lane outputs incrementally;
  keep unresolved cases blocked and preserve prior editions/history.

See [batch and coverage reconciliation](../../../docs/relationship-batch-publish-reconciliation-20261025.md),
[real sample and resumable batches](../../../docs/relationship-complete-sample-batches-20261024.md),
and [completion CLI contract](../../../docs/completed-relationship-assessments.md).

## Incremental native and source reconciliation — 25 October 2026

A fresh read-only native export again returned 987 catalogue rows, 987
assessment rows and 19 relationship rows. Assessment states remain 861 Needs
relationship review, 100 Needs evidence, 22 Source or extraction hold, 2
Assessed with candidates and 2 Assessed with no finding; four of the 865
reviewable assessments are complete. All 19 relationships remain Proposed.
No native rows were changed. Exact snapshots are under
`.local/relationship-assessment-status-20261025-resume/`.

A targeted tenant-wide SharePoint CLI search for the exact cited name
`Paediatric Tobramycin/Gentamicin Therapeutic Drug Monitoring` returned the
already captured Tobramycin paediatric guideline and a 2024 Medication Safety
Committee meeting document, but no exact chart result. A fresh read of the
retained guideline at
the private captured-policy library location
returned native file identity bound in the private native receipt,
SharePoint version 2.0 and 226,015 bytes. Its SHA256
`ca701a7c363bda950ed02c3f1a4ddd56aba135cdd93dadd909df3f6d145da46f` exactly
matches the existing qualified source and native capture 4220. The PDF itself
is printed Version 1.0 and explicitly delegates dose/TDM to the named chart.
The exact-name search is bounded indexed-search evidence, not proof that the
chart does not exist elsewhere or under another identity. The waste citation
edition also remains unresolved. Preserve the Tobramycin assessment as
incomplete; no chart identity, relationship or assessment transition is
inferred from this search. The next useful step is qualified acquisition or
identity evidence for the chart through its source route, followed by endpoint
review. Requalify webhook effects, exact preimages and the existing writer
immediately before any production assessment-row update.

The production assessment-list write hold has now been requalified for a
bounded window. At 2026-10-25 03:10 UTC, native readback matched one exact-list
subscription, 11 expected receivers, zero rules and two alerts targeting a
different list; the current socket binding also matched. The accessible Default
flow listing contained the same 77 identities as the prior inspection. All 31
previously active definitions were reread; 30 remain Started and none references
the assessment list or uses a SharePoint list trigger. One NSQHS RSS flow is now
Stopped (modified 02:59 UTC) and was left untouched. The existing on-demand
standards/relationship flow is Started with a manual trigger and read-only
SharePoint HTTP actions. The effects qualification is exact-target and expires
at 04:10 UTC; its flow scope is accessible Default personal/team solution and
non-solution flows, not tenant-wide. Full private receipts are under
`.local/relationship-webhook-effects-refresh-20261025-resume/`. This clears the
technical effects precondition only for a fresh, exact conditional assessment
transition; it does not justify a write without a completed review packet,
current preimage, and immediately revalidated effects.

The source-identity search found the exact chart link in the 2024 Medication
Safety Committee Tobramycin document (native item PRIVATE-NATIVE-ROW-0003, UniqueId
`PRIVATE-NATIVE-BINDING-0126`, version 1.0). The linked filename is
`658202_v4.00_032020.pdf`, which supports only a filename-level claim of V4.00
and March 2020. The bytes could not be retrieved: tenant search returned no
indexed file, the M365 file route rejected QHEPS with `AADSTS500011`, and the
in-app browser returned 403. Therefore the chart contents and actual edition
remain unverified; do not treat this as resolved endpoint evidence. Keep the
Tobramycin case incomplete pending a qualified source-owner route. The private
receipt, including source hash and acquisition outcomes, is under
`.local/tobramycin-chart-discovery-20261025/receipt.json`.

## Progress projection and subsequent batch reconciliation — 25 October 2026

The progress-refresh final readback and its separate replay readback are exactly
equal across all 987 assessment rows; replay sent zero mutations. A fresh native
snapshot at 03:01:39 UTC differs from that projection in exactly three expected
later completion rows: item 228 (PPD), item PRIVATE-NATIVE-ROW-0002 (resuscitation table) and item
929 (Frusemide), each with the documented version-3.0 after-image. The other
984 rows are exact matches, including human-completed item 922, which remains
`Assessed with no finding`, complete, current-authority false and version 2.0.
Current counts are therefore 861 Needs relationship review, 100 Needs evidence,
22 Source or extraction hold, 2 Assessed with candidates and 2 Assessed with no
finding: 4 of 865 reviewable cases complete. The projection/replay evidence is
in [the progress-refresh reconciliation](../../../docs/relationship-progress-refresh-20261025.md);
the current comparison and full native snapshots are private under
`.local/relationship-assessment-status-20261025-resume/`.

## Fresh native read and source-boundary update — 25 October 2026, 03:20 UTC

A new read-only CLI snapshot of the exact catalogue, assessment and relationship
lists returned 987, 987 and 19 rows respectively. Compared with the prior full
native snapshot, all 987 assessment rows are byte-for-byte equal; no native
assessment or relationship write was made. The four complete reviewable cases
remain items 228, 554, 922 and 929; each still has `CurrentAuthorityVerified=false`.
The new read receipt is private under
`.local/relationship-assessment-status-20261025-live-0320/`.

The Tobramycin discovery receipt now includes two official-source identity
findings. Children’s Health Queensland [lists CHQ-PMG-01294](https://www.childrens.health.qld.gov.au/for-health-professionals/antimicrobial-stewardship/infection-management-guidelines?pfstyle=wp)
and its current [V3.0 intravenous aminoglycoside publication](https://www.childrens.health.qld.gov.au/__data/assets/pdf_file/0031/176917/paed-tobramycin-gentamicin-therapeutic-drug-monitoring.pdf)
(effective 2 December 2025); it is a related current source, not proven to be the
historical QHEPS chart named by the local document. No byte parity is asserted.
The linked waste reference resolves to external publication ESR/2015/1571: the
legacy asset is indexed as V4.04, while the current [DETSI register](https://www.detsi.qld.gov.au/our-department/policies)
lists V4.07 ([current PDF](https://www.detsi.qld.gov.au/_global/policy-register/policy-register-pdf?getdoc=1571&name=pr-gl-clinical-and-related-waste.pdf)).
Because the local PPG does not specify an edition, retain both external edition
assertions separately; neither is a local PPG relationship endpoint. The
historical TDM chart bytes and contents remain inaccessible, so Tobramycin stays
incomplete. Receipt:
`.local/tobramycin-chart-discovery-20261025/receipt.json` (SHA256
`eabc2a6d4a5cfcb282b438abfebb96a7941a76e1dcbf9eecc62879002ae84f0f`).

## Source visibility exception — item 635

An additional source-quality check found that the retained Aspirin NIMSO PDF
(item 635, UID `PRIVATE-NATIVE-BINDING-0045`) has a 1,030-character
`pdftotext` result dominated by signature overlays, despite covering seven pages.
The original-byte and old-text hashes match their pins. A separate seven-page
OCR derivative has independently rechecked page-text and aggregate hashes, but
its manifest explicitly does not accept full visible text or clinical accuracy.
Keep the original, old extraction and OCR derivative as distinct evidence; do not
complete this assessment from a zero-cue result or from the OCR alone. The source
identifier says V7 while the retained file prints V8.0, so edition applicability
also needs resolution. No catalogue, assessment, relationship or edition state
was changed, and this observation has not been folded into the 03:20 native
coverage counters. Evidence is private under
`.local/relationship-disjoint-batch-20261025/aspirin-inspection/` and
`.local/relationship-disjoint-batch-20261025/inspection-warnings.json`.

No production assessment update was attempted: no completed new review packet
is currently ready to consume. Before the next write, repeat exact-list webhook
effects and writer checks, refresh the row preimage/ETag, and require one
conditional save, full native after-image readback, zero-write replay and
separate recovery evidence. Current-authority verification and clinical
acceptance remain unproven.

## Retrieval-lead ledger reconciliation — 25 October 2026, 03:26 UTC

The CR-08 ledger's 2,164 rows were all labelled `Unreviewed`, although four
exact legacy disposition receipts had been mapped to its lead keys. A separate
reconciliation overlay now matches all four unique keys against their source
identity/version/hash and candidate target. Its two `linked-finding` keys also
match exact current native Proposed relationship keys, endpoints and versions;
the two `not-a-relationship` receipts carry no relationship key. The original
ledger and workset labels are preserved. Current accounting is 2,164 total,
4 lead dispositions (2 linked findings and 2 false positives), and 2,160 leads
still pending disposition; none of these four dispositions completes a PPG
assessment. The overlay and its input hashes are private at
`.local/relationship-cr08-final-coverage-20261025-e8a00d1c-5f16-4130-bf14-29104cc2f130/lead-ledger-reconciled-20261025-0326.json`
(SHA256 `a0464ca53f0f337118be8c26aa1ca5dd923eababd31280760da32f9dcee66ed7`).

## Esmolol source-only review and auth wait — 25 October 2026, 03:37 UTC

The retained local inspection text for item 940 (Esmolol) was rechecked against
the full catalogue. The literal identifier/title matcher returned zero leads;
the explicit citation-cue pass found two local procedure references and one
external waste citation. “Cardiac Monitoring of Adult Intravenous Drugs 2023”
has one catalogue target (item 255). “Adult Drug Infusion Guidelines
(Intravenous) 2022” yields two title candidates (items 57 and 255) under the
cue matcher; the reference still needs human disambiguation against the full
source passages and both endpoint editions. “Clinical and Related Waste
Guideline” has no local catalogue candidate. These are leads only; no new
relationship or assessment was written. Source hashes and cue offsets remain
in the private retained inspection inputs.

Focused local validation of the current completion-writer changes passed 24
Python assessment/batch tests and 7 Node native-transition tests. This verifies
offline validation behavior only, not a live native mutation.

The exact native byte re-read of captures 4245, 3518 and 3654 is still in flight
inside the existing M365 auth restoration path. At 03:37 UTC, the same process
had run for about eight minutes, held the shared MSAL cache lock, had emitted
no capture or receipt files, and a two-second process sample showed an idle
event loop with no SharePoint network request. The process was left running and
no second authenticated request was started. Until it returns, exact current
capture parity is unverified. Before any assessment-row update, qualify the
existing webhook effects and writer, then refresh exact native list/row state,
submit only a reviewed packet, and require exact after-image readback,
zero-write replay and separate recovery evidence. Clinical acceptance and
current-authority verification remain separate and unproven.

## Offline Esmolol assessment preparation — 25 October 2026, 03:42 UTC

A provisional retained-edition review packet for item 940 now validates with
the local completion validator against the stored 03:20 catalogue/assessment
snapshot and a projected relationship snapshot containing two exact-edition
Proposed references. It accounts for the full 5,637-character subject text,
all four review dimensions, both endpoint source/text hashes and passages, and
all three citation cues; the exact-title literal matcher produces zero leads.
The adult-infusion cue was manually disambiguated to item 57 using its title
and 2022 effective-from assertion, while preserving its distinct 08/25 register
identifier and 2019 internal reference. This is a provisional offline review,
not a live assessment or relationship write. Private inputs, packet, candidate
links and simulated transition are under
`.local/relationship-assessment-esmolol-20261025/` and remain unusable for a
native save until source bytes and current native lists/rows are freshly read,
the two Proposed links are separately published and read back, and webhook
effects/writer qualification is current. No clinical acceptance or current
authority is inferred.

## Assessment counter reconciliation and current read hold — 25 October 2026

The disjoint-batch workspace contains a native catalogue/assessment/relationship
snapshot captured at 03:24 UTC. Recomputing its relationship membership at 03:46
found one reviewable assessment whose incoming counter is 0 while one Proposed
incoming relationship is present; the proposed repair changes only the incoming
counter and the matching manifest key. It preserves all other assessment fields,
including state, completion, authority flag and source membership. This is a
read-only reconciliation, not a native save. Exact evidence and the sealed
two-field proposal are private under
`.local/relationship-disjoint-batch-20261025/`.

An eight-request CLI effects read collected at 03:43:47 UTC and validated at
03:44:57 matched the recorded accessible list/service and automation scope, made
no writes and did not extend the existing qualification expiry (04:10:15.900 UTC). The live effect comparison is therefore
bounded and time-limited. A current exact-row/ETag read is still required before
the correction. The supported M365 CLI status check returned “Your login has
expired. Sign in again to continue. Lock file is already being held”; the earlier
SDK source-capture read remains live holding that cache lock. No login, cache
reset, exact-row native read or mutation was attempted. Keep the two-field correction
held until the exact intended connection can return a fresh row and relationship
preimage with the same identity and effect qualification.

## Offline prepared case — item 957, Benralizumab

Using the retained subject and endpoint captures, item 957's full 5,580-character
text review now has one passage-backed Proposed `references` candidate to item
378, the uniquely identified V4.0 monoclonal-antibody handling procedure. Subject
and endpoint original/text pins were independently rechecked; the proposal records
the exact retained editions and cited passages. A separately qualified external
receipt maps the subject's Clinical and Related Waste guideline title to DETSI
ESR/2015/1571, registry-listed V4.07 at 02:48 UTC. The PPG does not specify the
edition it cited, so V4.07 is not asserted as the cited edition and no local PPG
edge is inferred. Its Alemtuzumab endorsement heading also conflicts with the
Benralizumab body. Both remain explicit source limitations.

The existing completion validator prepared an `Assessed with candidates`
transition against the saved 03:24 catalogue and a projected relationship snapshot
containing the one Proposed reference. The repo-local Python 3.15.1 schema-v2
batch preparer produced one prepared case, 986 pending, zero blocked and zero
native writes; selected-case replay was byte-identical (SHA256
`d430255d174b0cec94db43ce22007382578ad29ae06eea6c3d0e1015daec40bf`). This is
offline preparation, not a native relationship or assessment completion. Publish
and read back the exact Proposed relationship first, then refresh current list/row
preimages, effects and writer qualification before any assessment merge. Private
packet, endpoint pins, projected relationship, transition and replay receipts are
under `.local/relationship-assessment-benralizumab-20261025-r1/`. Clinical
acceptance and current authority remain false/unset.

## Two-case offline batch — items 957 and 985

The retained Omalizumab text for item PRIVATE-OMALIZUMAB-CATALOGUE-ROW (UID
`PRIVATE-NATIVE-BINDING-0124`) independently supports a second Proposed
`references` record to item 378. Its source and endpoint original/text hashes,
identifiers, editions and cited passages were verified. It carries the same
explicit external waste-guideline edition gap and Alemtuzumab endorsement-heading
discrepancy; neither is normalized or presented as clinical acceptance.

The two packets were then revalidated together against all 987 catalogue
identities and the saved 19-row native relationship snapshot plus the two
projected proposals. The repo-local Python 3.15.1 schema-v2 batch checkpoint has
2 prepared, 985 pending, zero blocked and zero native writes. Resume/replay is
byte-identical (SHA256
`9bb99180f8716133bba9cb175d1026bdbcc84a2dafcecb3c1272e766e8581f8b`). This does
not change native coverage: the two Proposed references and assessment
transitions remain offline until exact relationship create/readback and fresh
assessment preimage/effects/writer gates pass. Inputs, projected snapshot,
transitions and replay receipts are under
`.local/relationship-assessment-two-case-20261025-r1/`.

## Offline retained-edition assessment — item 344, SANE Azithromycin

The complete retained four-page text for item 344 was reviewed against its
original-byte and text hashes and the saved 03:20 UTC catalogue, assessment and
relationship snapshots. No exact-edition active relationship was present and
the literal candidate matcher returned zero leads. The full catalogue comparison
found no identity for the explicitly cited `CHHHS-Clin-Proc-SHS-842-V1-06/20`
Chlamydia protocol; its target bytes and identity remain unresolved, so the
packet asserts no edge to it. External STI guideline references remain external
and unverified for edition/current authority. The offline completion validator
prepared `Assessed with no finding` within the saved 987-identity catalogue;
the sealed schema-v2 checkpoint has 1 prepared, 986 pending, 0 blocked and
0 native writes. Exact resume/replay is byte-identical (SHA256
`469d0520038cc6fd6d63ef94fb7a22649817f2520a4ae9892a65b1d9ccb3109a`). This is
not native completion, current-authority verification or clinical acceptance.
The snapshot must be refreshed, and exact writer/effects qualification repeated,
before any save. Private inputs, packet, transition and replay receipts are in
`.local/relationship-assessment-sane-azithromycin-20261025-r1/`.

A read-only lookup of the exact QHEPS PDF URL cited in the retained standing
order was inaccessible through the public web route, and exact Queensland
Health identifier/title searches returned no results. This does not establish
that the target document is absent; its identity and bytes remain unresolved.
The check receipt is private at
`.local/relationship-assessment-sane-azithromycin-20261025-r1/qheps-source-access-check.json`.

The existing disjoint three-case owner checkpoint was then resumed into a new
output using the same three selected identities and identical catalogue and
relationship seals; its original checkpoint and case packets remain unchanged.
The separate item 344 packet prepared one transition while the prior item 114
and 957 packets remain blocked: 1 prepared, 2 blocked, 984 pending, 0 native
writes. A second resume was byte-identical (SHA256
`297df6b936c62903ab5d29fd695a23347de23795523fa77c414da374b859c631`). This
is a local checkpoint update only. The item 344 transition still cannot be
published until the live catalogue/assessment/relationship preimages and writer
effects are refreshed and qualified; its out-of-catalogue protocol reference
remains unresolved.

## Offline prepared assessment — item 114, Isoprenaline for EP Studies

The previously blocked item 114 packet was completed against its retained
4,548-character source and the saved 987-catalogue/19-relationship snapshot.
Both exact subject/target source and text pins were rechecked. Its two existing
`Proposed` `depends_on` relationships were matched to their cited passages and
retained endpoints: item 57, the V4.0 adult infusion procedure effective
16/09/2022, and item 255, the V5.0 cardiac-monitoring procedure effective
16/11/2023. Their existing keys and membership were preserved; this work created
no relationship records. Other professional-resource/waste references remain
external or unresolved. The subject's retained validity assertion ends
21/02/2026, so no present authority, currency or clinical applicability is
inferred.

The completion validator prepared `Assessed with candidates`, with both existing
Proposed links retained as findings. Resuming the same three-case checkpoint
now yields 2 prepared, 1 blocked (item 957), 984 pending and 0 native writes.
Replay is byte-identical (SHA256
`5dbec84eb888c795820effeb458ffcc6a1ce97b9b7f6af418b883f9cd570951b`). Focused
Python 3.15.1 assessment/batch tests passed (24 tests). This is offline
preparation only: refresh exact native assessment/list preimages and requalify
the webhook effects/writer before any assessment merge. Private inputs, endpoint
pins, packet, transition and replay receipts are at
`.local/relationship-assessment-isoprenaline-20261025-r1/`.

## Refreshed effects, native assessment batches and coverage — 25 October 2026

A fresh read-only native snapshot was taken immediately before the writes from
the exact bound site and versioned lists. The saved pre-write rows contain 987
catalogue identities, 987 assessment rows and 19 relationship rows. The
assessment-list webhook was requalified against its current native effects and
socket binding: one subscription, 11 expected receivers, zero rules and two
alerts on a different list. The webhook/receiver/rule digest was unchanged; the
alert digest changed because one alert on that same other list had been replaced
by another. The current state passed structural validation. Its short-lived
qualification expires at 2026-10-25 05:52 UTC. The current accessible Default
flow inventory contained 77 flows; all 30 Started definitions and the stopped
NSQHS RSS flow were read through the existing M365 CLI route. None references
the assessment list. The RSS flow is Stopped and was left untouched. This is
the accessible CLI scope, not tenant-wide/all-environment proof. Receipts and
definition hashes are private under
`.local/relationship-assessment-native-refresh-20261025-r1/` and
`.local/relationship-webhook-effects-refresh-20261025-r3/`.

Item 114, Isoprenaline for EP Studies, was recompiled from the current row and
full current catalogue/relationship snapshots. Its reviewed retained-text
assessment preserves both existing Proposed `depends_on` findings (items 57 and
255), exact endpoint editions and passages, and unresolved external/self
citations. One conditional ETag merge produced item version 3.0 with the exact
transition after-image; no relationship or catalogue row changed. A native
replay returned `replay: true` with zero mutation sends. A separate
lost-acknowledgement rehearsal against this exact transition left the intent
only, then resumed from the simulated committed after-image without a second
send; this recovery rehearsal is local simulation evidence, not an induced
native failure. Receipts and the refreshed transition are private under
`.local/relationship-assessment-isoprenaline-20261025-r2/`.

Item 344, SANE Azithromycin, was recompiled against the post-item-114 full
catalogue and relationship snapshots. Its scoped no-finding result is limited
to the active 987-identity catalogue. The cited Chlamydia protocol remains an
unresolved out-of-catalogue identity with inaccessible bytes; no relationship
was inferred. One conditional ETag merge produced the exact after-image, native
replay returned `replay: true` with zero mutation sends, and a separate
lost-acknowledgement rehearsal resumed without a second simulated send. These
recovery rehearsals are separate from native save/readback and do not claim
native failure injection. Receipts and the refreshed transition are private
under `.local/relationship-assessment-sane-azithromycin-20261025-r2/`.

The 25 October 04:54 UTC post-write full-list snapshot contains 987 catalogue
rows, 987 assessment rows and 19 relationship rows. A complete row comparison
shows only assessment rows 114 and 344 changed across the two saves; each
unrelated assessment row remained identical, and all catalogue and relationship
rows remained identical. Coverage is now 859 Needs relationship review, 100
Needs evidence, 22 Source or extraction hold, 3 Assessed with candidates and 3
Assessed with no finding: 6 of 865 reviewable assessments complete. All 100
evidence gaps (81 unlocated originals, 17 identity conflicts and 2 identities
outside the active-source snapshot), all 22 edition holds and 2,160 pending
retrieval leads remain open. Relationships remain 19 Proposed and 0 Accepted;
current-authority verification remains false for all 987 assessment rows and
clinical acceptance remains unset. The exact post-write snapshot hashes and
readback evidence are private under
`.local/relationship-assessment-native-refresh-20261025-r3/`.

## Esmolol relationship and assessment batch — 25 October 2026

The provisional item 940 packet's three retained PDFs were rechecked against
their exact native capture receipts: Esmolol capture 4245 (230,650 bytes,
`53c3241b4f1933a4334e3f7e89f8f29c9462620c24872a12e63e04fccbd0b49f`), adult
infusion capture 3518 (315,014 bytes,
`b20213cd1260b266a3ae6d392dbc49db1f2e10d449c790acced90718cc41be42`) and
cardiac-monitoring capture 3654 (342,938 bytes,
`0b14a464418ca9253d4769494589a495c84ba2a902ad11aef87da1b54be3a79c`). Local
bytes matched every receipt length and SHA-256. The packet's two exact-edition
`references` proposals were checked against the current relationship register:
the required/indexed unique `RelationshipKey` field and existing `references`
choice were retained; all 19 pre-existing relationship rows and keys matched;
both proposed keys were absent.

The relationship-list webhook/effects and socket were freshly qualified for
the exact versioned list, and the current accessible flow definitions showed
only the existing manual, read-only standards/relationship flow referencing
that register. A single bounded create batch added exactly the two reviewed
Proposed references. Each key had one exact payload readback. Rerunning the
guarded create-only writer against the 21-row after-image created zero rows;
the pre-existing 19 rows remained exact. A separate local partial-create
lost-acknowledgement rehearsal using the exact proposals resumed by key,
created only the remaining proposal, and replayed with zero creates. This is
simulation evidence, not an induced native failure. Private preimage, effects,
save/replay receipts and recovery rehearsal are under
`.local/relationship-assessment-esmolol-publish-20261025-r1/` through `-r5/`.

The retained-text assessment was then recompiled for item 940 from its current
assessment row, current full 987-row catalogue and 21-row relationship
after-image. Two overlap fractions in the generated evidence were represented
as `1.0`; Python and JavaScript serialized these numerically as `1.0` and `1`,
so the native writer rejected the first transition before any network mutation.
The original provisional packet remains unchanged. A private wire-normalized
copy changed only those two integral JSON number representations to `1`, after
which both the Python compiler and JavaScript transition validator passed.
One conditional assessment merge advanced item 940 from version 2.0 to 3.0,
retained both Proposed references and corrected its outgoing count to two. Exact
native after-image readback passed; native replay returned `replay: true` with
zero mutation sends. A separate exact-transition lost-acknowledgement
simulation resumed from the simulated after-image without a second send; no
native failure was induced. Private inputs and receipts are under
`.local/relationship-assessment-esmolol-20261025/` and
`.local/relationship-assessment-esmolol-20261025-r2/`.

The 25 October 05:04 UTC full native snapshot contains 987 catalogue rows, 987
assessment rows and 21 relationship rows. Compared with the pre-item-940
snapshot, only assessment row 940 changed; the catalogue and all 21
relationships are identical. Coverage is 858 Needs relationship review, 100
Needs evidence, 22 Source or extraction hold, 4 Assessed with candidates and 3
Assessed with no finding: 7 of 865 reviewable assessments complete. All 100
evidence gaps (81 unlocated originals, 17 identity conflicts and 2 identities
outside the active-source snapshot), all 22 edition holds and 2,160 pending
retrieval leads remain open. Relationship membership is 21 Proposed and 0
Accepted. Current-authority verification remains false for all 987 assessment
rows and clinical acceptance remains unset. Exact post-write list snapshots and
hashes are private under
`.local/relationship-assessment-native-refresh-20261025-r4/` and
`.local/relationship-assessment-native-refresh-20261025-r5/`.

## Item 538 neonatal-transfer batch and lead reconciliation — 25 October 2026

The exact retained source for assessment item 538 was fetched through the
existing M365 CLI route and matched native capture 3858 by SHA-256. Its printed
inspection text reproduced the pinned 6,229-character text exactly. Target
item 487's retained source matched capture 3816 and its pinned 74,054-character
inspection text. Before/after capture list-item and file metadata matched; only
the dynamic OData response IDs changed. Private byte, capture and text evidence
is under `.local/relationship-assessment-neonatal-transfer-20261025-r1/` and
`-r2/`.

The subject explicitly lists “Inter Hospital Transfer – Safe to Transfer-every
time.” as a supporting procedure. Its exact retained endpoint has that title
and describes a coordinated transfer process. A single `references` proposal
was created for this pair with both retained editions, source hashes and exact
passages. The relationship-list qualification at 05:33 UTC covered the exact
versioned list and current accessible automation scope: one subscription, 11
receivers, zero rules, two alerts and 77 observed flows, of which 30 active
definitions were inspected. The existing manual, read-only relationship flow
was the only accessible flow referencing this list; this is not tenant-wide
coverage. The guarded create preserved all 23 prior rows and read back the
complete 24-row after-image. A separate run of the same guarded writer against
that after-image created zero rows.

The full source review recorded one generated literal lead, all four review
dimensions and the exact source/endpoint passages. The separate supporting
“Communicating for Safety Policy” citation remains unresolved: catalogue item
355 has no source identifier and no retained policy text was available. The
subject's printed approval date `13/03/20025`, approval-block effective date
`13/03/2025`, footer effective date `13/05/2025`, and differing review-date
assertions are preserved as contradictions. No policy-date correction,
clinical judgement, current-authority assertion or wider absence claim was
made.

A fresh schema-v2 batch checkpoint prepared item 538 against the full 987-row
catalogue and current 24-row relationship snapshot (986 pending, one prepared,
zero blocked, zero native writes). Deterministic checkpoint resume reproduced
the exact transition. The assessment-list effects check passed at 05:36 UTC for
the exact current list, socket and recorded accessible automation scope. The
existing completion CLI applied one conditional ETag merge and read back the
full after-image. Native item version 3.0 and the complete version history
(1.0, 2.0, 3.0) show prior history retained. A separate save replay returned
`replay: true` with zero mutation sends. A local lost-acknowledgement rehearsal
using the exact transition resumed from its simulated after-image without a
second send; it did not inject a native failure. The private transition,
receipts, replay, history and recovery rehearsal are under
`.local/relationship-assessment-neonatal-transfer-20261025-r2/`.

The exact post-save full native snapshot contains 987 catalogue rows, 987
assessment rows and 24 Proposed/0 Accepted relationships (14 references, 1
governed_by and 9 depends_on). Compared with the pre-save snapshot, only
assessment row 538 changed; the catalogue and all 24 relationships remained
exact. Coverage is 854 Needs relationship review, 100 Needs evidence, 22
Source or extraction hold, 8 Assessed with candidates and 3 Assessed with no
finding: 11 of 865 reviewable assessments complete. Current-authority flags
remain false for all 987 rows and clinical acceptance remains unset.

The CR-08 ledger's exact matching item-538 lead was independently confirmed by
lead key, source/text hashes, locator and unique candidate UID. A new disposition
receipt and additive overlay preserve the original 2,164-row ledger and its four
prior receipts while matching the current native relationship snapshot. Five
leads are now dispositioned (three linked findings, two false positives), and
2,159 remain pending; three disposed lead rows currently point to completed
assessments across two unique source cases. The new receipt and overlay are
private under `.local/relationship-assessment-neonatal-transfer-20261025-r2/`.

The 100 source/identity gaps (81 unlocated originals, 17 identity conflicts and
2 outside the active-source snapshot) and all 22 edition holds remain open. The
pending retrieval leads are not evidence, proposed references are not clinical
acceptance, and the unresolved policy citation above remains a source gap.
Focused validation passed 24 Python completion/batch tests and 7 Node
transition-writer tests; these check the offline workflow contract, not clinical
acceptance.

## 25 October item 434 completion

The item-434 packet reviews the exact retained Version 3.0 capture (native capture
3784, source SHA256 `89d2f1075481b289504c0f945f0b34b07172de250842b12869e425084f149385`,
text SHA256 `241c299390b83060ce0b1b185f800d357402bac1b7627e84618ab39bc0eeb0cb`).
The printed document number `...V3-0927` and native register identifier
`...V3-09/27` remain separate assertions, bound by the exact source UID and
capture hash. Manual full-text review found no exact, verified local endpoint for
the cited state-wide blood-glucose protocol, ieMR Placing Orders or
Hypoglycaemia-Newborn guideline. No relationship was inferred from topical title
similarity; these citations remain unresolved/out-of-catalogue references.

A schema-v2 checkpoint prepared one reviewed transition (986 pending, zero
blocked and zero native writes); deterministic resume reproduced the checkpoint
exactly. Before save, a fresh full native snapshot matched all three prepared
preimages exactly: 987 catalogue rows, 987 assessment rows and 24 relationship
rows. Item 434 was still incomplete at version 2.0. The refreshed exact-list
effects qualification passed at 06:16 UTC: one live subscription, 11 webhook
receivers, zero list rules, two alerts both targeting the Documents library, and
the matching socket registration. The accessible Default flow inventory showed
77 flows and 30 started flows; recently changed flows were inspected and none
referenced the assessment list. This flow scope is limited to accessible
personal/team solution and non-solution flows, not tenant-wide coverage. The
completion CLI independently rechecked effects with zero writes before save.

The existing completion CLI made one conditional ETag merge of item 434 and
read back the exact transition after-image. Native version 3.0 is present and
history labels 1.0 and 2.0 remain. A separate save replay returned
`replay: true` with zero mutation sends. A local lost-acknowledgement simulation
used the exact transition, resumed from its persisted after-image after one
simulated send, and made no native calls. Full post-save snapshots show only
assessment row 434 changed; all 987 catalogue rows and all 24 relationship rows
remain exact. The private source packet and checkpoint are under
`.local/relationship-assessment-nurse-blood-tests-20261025-r1/`; refreshed
pre/post snapshots, effects qualification, save, replay, history, recovery and
lead reconciliation are under `.local/relationship-assessment-nurse-blood-tests-20261025-r2/`
and `...-r3/`.

Latest native counts are 12 of 865 reviewable assessments complete: 853 Needs
relationship review, 8 Assessed with candidates and 4 Assessed with no finding;
100 remain Needs evidence and 22 remain Source or extraction hold. The native
relationship list remains 24 Proposed and zero Accepted (14 references, 1
governed_by and 9 depends_on). All 987 current-authority flags remain false and
clinical acceptance remains unset.

The CR-08 ledger reconciliation found no item-434 row by source UID, retained
source hash or title. No disposition was added; the original 2,164-row ledger
and current additive overlay remain intact with 5 dispositions and 2,159 leads
pending. Item-434 citations are not reclassified as retrieval leads or evidence.
The 100 source/identity gaps (81 unlocated originals, 17 identity conflicts and
2 outside the active-source snapshot), all 22 edition holds, 853 remaining
reviews and 2,159 pending leads remain open.

## NSQHS retained-text relationship assessment — 25 October 2026, 06:56 UTC

This update supersedes the earlier 12-of-865 native count above. The real
retained source for assessment item 1, *Nursing Roles in Procedural (Concious)
Sedation during Endoscopic Procedures*, was reviewed across its full eight-page
text. The source capture is pinned to SHA256
`fa45657b3d2d29b32806dc8ccc034604c3121e113ecd93d157e6f23996006b70`; extracted
text is pinned to
`c18b0896ed8c1d134f322409757cce1f9c0f040073fc077a4c17c83876cf641a`. Five
passage-backed Proposed relationships now connect the retained source to its
named Medication Safety policy, three named supporting procedures, and the
Endoscopy recovery procedure. Source and target captures, dates and uncertainty
are recorded separately; the source's 2019 effective date and February 2021
review date do not establish current authority or applicability. Clinical
acceptance remains unset.

Before the assessment update, the exact assessment-list webhook/socket effects
were refreshed and passed: one system-managed subscription, 11 receivers, no
list rules, and two alerts targeting other lists. The current accessible flow
inventory contained 77 flows (30 started); the assessment-list references were
empty in 35 inspected definitions, and the corrected current state records the
previously-started qualification flow as stopped. This is accessible
Default-environment scope, not tenant-wide coverage. The relationship register
was separately checked at 24 rows with versioning enabled and an indexed unique
`RelationshipKey`; its five-row guarded publish preserved all 24 existing rows,
read back 29 unique rows, and retained zero Accepted relationships. A fresh
guarded replay created zero rows and returned the same after-image hash.

The existing completion CLI made one conditional merge of assessment item 1
(ETag `"2"` to `"3"`) and read back the exact compiled after-image. Native
version history now contains 3.0, 2.0 and 1.0. A separate native replay returned
`replay: true` with zero mutation sends; a lost-acknowledgement recovery
rehearsal against the same transition was simulated locally and made no native
writes. The full post-save snapshot changed only this assessment row; the
catalogue and 29 relationship rows remained unchanged. Private source, native
snapshots, transition, effects, save/replay receipts, history and recovery
evidence are under `.local/relationship-assessment-live-refresh-20261025-r1/`
through `...-r6/`.

Current native coverage is 13 of 865 reviewable assessments complete: 852 Needs
relationship review, 100 Needs evidence, 22 Source or extraction hold, 9
Assessed with candidates and 4 Assessed with no finding. All 29 relationships
are Proposed (17 references, 2 governed_by and 10 depends_on); zero are
Accepted. All 987 current-authority flags remain false. The 100 source/identity
gaps, 22 edition holds and 2,160 pending retrieval leads remain open. The
schema-v2 resumable batch preparer remains the route for future explicitly
reviewed groups; its focused 10-test resume, tamper, duplicate and preservation
suite passed alongside 14 completion-contract and 7 native-writer tests. These
checks do not establish clinical acceptance or full-corpus coverage.

## Native progress reconciliation — 25 October 2026, 07:09 UTC

The fresh 987/987/29 snapshot identified ten stale incoming relationship counts
and manifest-key projections on incomplete assessments. The existing conditional
writer applied ten reviewed patches to `ExistingIncomingCount` and
`EvidenceManifest.existingIncomingKeys`; exact row readback, separate zero-send
replay and native version-history readback passed. Full-list reconciliation
confirmed all assessment counts and manifest membership match the 29 current
Proposed relationships; catalogue and relationship rows remained exact. State,
coverage, source membership and authority counts did not change. The separate
local lost-acknowledgement rehearsal is explicitly simulated, not a native fault.
See the [correction reconciliation](../../../docs/relationship-progress-correction-20261025.md)
and private exact receipts under `.local/relationship-progress-refresh-20261025-r8/`.
The 852 remaining reviews, 100 evidence/identity gaps, 22 edition holds and 2,160
retrieval leads remain open; no clinical acceptance or current authority is
inferred.

## Delegated assessment batches and native publication — 25 October 2026, 07:50 UTC

The three disjoint agent worklists were reconciled against a fresh native
snapshot: all 865 reviewable assessment identities are assigned exactly once,
with zero missing, extra or item/key/UID-mismatched rows. The earlier apparent
six-case gap was caused by a stale denominator comparison; no unassigned case
was found. Agents prepared items 127 and 648 as sealed schema-v2 transitions;
the central writer independently regenerated both packets against a fresh
987-catalogue/987-assessment/29-relationship snapshot. Both transitions and
their hashes matched the agent checkpoints, and each full saved-field preimage
matched its native row before publication.

The newer exact-list effects qualification was current at save time and the
writer rechecked effects immediately before each conditional mutation. Item 127
was saved once (ETag 2.0 to 3.0) as `Assessed with no finding`; item 648 was
saved once (ETag 2.0 to 3.0) as `Assessed with candidates`. Both complete
after-images were read back exactly. Separate native replay for each item
returned `replay: true` with zero mutation sends. Independent version-history
reads retained versions 1.0 and 2.0 for both rows. Exact full-list comparison
showed only these two assessment rows changed; all catalogue and relationship
rows remained exact. Exact-transition lost-acknowledgement rehearsals recovered
from the simulated committed after-image without a second send or native calls.
The simulation is recovery evidence, not a native fault event.

Current native totals are 987 catalogue identities, 987 assessment rows and
29 Proposed relationships (17 references, 2 governed_by and 10 depends_on;
zero Accepted). Fifteen of 865 reviewable assessments are complete: 850 still
need relationship review, 100 need evidence, and 22 are source/extraction
holds. Membership is 985 active-source and 2 retained outside; all 987
current-authority flags remain false and clinical acceptance remains unset.
Full-list reconciliation found zero endpoint, count or manifest-membership
differences. The 100 text/identity cases (81 unlocated originals, 17 identity
conflicts, 2 outside the active-source snapshot), 22 edition holds and 2,160
pending retrieval leads remain unresolved. The full 865-case denominator stays
in scope, with 15 completed and 850 still needing relationship review; the
additional evidence and edition holds remain separately accounted. Private
worklists, transitions, exact snapshots, effects check, save/replay/version-
history receipts and simulations are under
`.local/relationship-assessment-delegation-20261025/` and
`.local/relationship-assessment-publication-20261025-r2/` through `...-r3/`.

## Case 292 publication and full projection reconciliation — 27 October 2026

The r6 writer artifacts contained an existing relationship-create intent and a
43-row after-snapshot with the case 292 candidate as item PRIVATE-CASE-292-RELATIONSHIP-ROW. A later assessment
effects failure stopped before assessment projection writes. We resolved this
as a partial publication: verified the exact native row and did not resend the
create. A fresh assessment-effects qualification passed after confirming the
current system-managed notification endpoint, 11 receivers, zero rules, two
alerts on other lists, socket binding and 65 accessible flow definitions. The
assessment-list route had previously failed closed because its provider-managed
endpoint host rolled within `pushnp.svc.ms`; the refreshed readback validated
the current endpoint and resource before any assessment write.

The conditional projection writer updated only count and manifest-membership
fields for items 292 and 216, then repaired six legacy completed assessments
(1, 228, 538, 940, 957, 985) whose counts matched but outgoing membership arrays
were empty. Each write used the exact ETag and preserved state, completion,
authority and other content fields. Exact native readback confirmed the changes.
A separate two-pass replay sent zero writes and reconciled all 987 catalogue
identities, 987 assessment rows, 43 unique relationship rows, and every
assessment's count and evidence-manifest membership. All 43 relationships are
Proposed; zero are Accepted. Native assessment totals are 30 complete, 835
needing relationship review, 100 needing evidence and 22 source/extraction
holds; all current-authority flags remain false and clinical acceptance remains
unset. The 2,160 pending leads remain open. See the [case 292 reconciliation](relationship-publish-and-progress-case292-20261027.md).

Native version-history reads for assessment items 1, 216, 228, 292, 538, 940,
957 and 985 confirm the new versions coexist with the preserved 1.0–3.0/4.0
history; receipt: `.local/relationship-projection-history-20261027-r1/history.json`.

This resolves the discovered partial publication and projection mismatch. It is
not an induced native lost-acknowledgement test. The completed case 424 sample
remains the assessment-to-native-navigation proof; case 292 adds a second exact
relationship/projection sample. The full review population, external acquisition
gates, source/identity gaps and edition holds remain open.

## Case 484 publication and replay — 27 October 2026

The central writer validated case 484's source and target against current
catalogue identities, native capture edition associations, stable metadata,
byte hashes, extracted-text hashes and cited passages. It qualified current
effects for both the relationship and assessment lists before sending one
create and two conditional progress merges. Exact readback confirmed Proposed
relationship item 44 and the two assessment membership projections, with state,
completion and authority fields unchanged. Version history retains assessment
484 versions 1.0–3.0, assessment 216 versions 1.0–4.0 and relationship item 44
version 1.0. A separate two-pass read-only replay reconciled 987 catalogue rows,
987 assessment rows, 44 unique relationships and all 987 projection manifests;
the key appeared once and replay sent zero writes. See the [case 484 report](relationship-publish-case484-20261027.md).

Coverage remains 30 complete, 835 needing relationship review, 100 needing
evidence, 22 source/extraction holds, 2,160 pending leads, 100 text/identity
gaps and 22 edition holds. The full corpus remains open; no clinical acceptance
or current authority is inferred.

## Case 888 assessment completion and current write boundary — 27 October 2026

The delegated item 888 no-finding packet was centrally revalidated against live
source bytes and text, the R18 exact native preimage, all 987 catalogue identities
and all 48 relationship rows. The existing conditional assessment writer made one
merge under a freshly qualified assessment-list effects snapshot; exact readback
and separate zero-write replay passed. Full R19 reconciliation found only item 888
changed, with catalogue and relationship rows unchanged. The case report records
source pins, bounded effects, exact counts and remaining gates:
[case 888 assessment completion](assessment-completion-case888-20261027.md).

At the same time, the separate relationship-list subscription was found expired;
its persisted webhook route and manual list-reading flow were recorded, but no
relationship write was sent. Requalify that list before the next relationship
publication. Assessment-list qualification is also short-lived and must be
refreshed before each conditional assessment transition. Keep item 888's
completion distinct from clinical acceptance and from the frozen retrieval-lead
ledger, which remains at 2,160 pending.
