# AC-06 Patient Identification procedure identity and content screen — 27 October 2026

## Exact catalogue and captured-file identity

The exact Catalogue lookup returned native item ID [private receipt], title `Patient Identification procedure`, `DocumentUID` `[private native identifier; see the .local receipt]`, and source ID `[private policy source ID; see .local receipt]`. The Catalogue reports `IN DATE`, next review month `2029-07`, and list-item version 2.0. These are Catalogue fields; they do not by themselves establish document approval or implementation.

The exact matching file is native item ID [private receipt] in `PPG Review Evidence` (list `[private native identifier; see the .local receipt]`), file UniqueId `[private native identifier; see the .local receipt]`, named `d971b83fcca16cdcbf1e-pro-pat-id-matching _1_.pdf`. Its SharePoint file-history current label is 2.0 and its only historical file version is ID 512 / label 1.0. Both byte streams are 1,393,259 bytes, PDF-signature verified, and SHA-256 `d971b83fcca16cdcbf1ed78885b8023156d86f60d795b0f0ac07c7dd5a411fab`. The library list-item version is also 2.0, a separate version identity from file-history labels.

The archive metadata identifies three distinct OneDrive Downloads source items: `pro-pat-id-matching.pdf`, `pro-pat-id-matching (1).pdf`, and `pro-pat-id-matching (2).pdf`. Each has a distinct source item ID and file UniqueId, is at source file version 1.0 with no prior file-history versions, and is 1,393,259 bytes with the same SHA-256 as the archived bytes. They are three retained source identities with equal content, not three different editions. The archive's `PPGCaptureOrigins` preserves their paths, source IDs, ETags, and modified times. All three source identities, the SharePoint file-history version, and the separate list-item version were read without changing native records.

The PDF has 28 pages. Its cover identifies title `Patient Identification and Healthcare Activity Matching`, internal version 5.0, effective date 13 July 2026, and review date July 2029. Its text states that the procedure addresses NSQHS actions 6.05 and 6.06. Catalogue `IN DATE` and the cover's review date are retained as separate evidence; the archive's currency field remains `Unconfirmed`, and its authority link and currency-check fields are empty.

## Local register and approval-history discrepancy

A second local register copy is present in the Medication Safety Committee's 10 October meeting packet: `3.3.1 Overdue Standards Polcies&Procedures.xlsx`, native item ID [private receipt], file UniqueId `[private native identifier; see the .local receipt]`, file version 1.0, modified 12 October 2026. Its 985 data rows were read from the exact retained 229,405-byte capture, SHA-256 `938359c790927483c57fe57a22526fb35c3847e3128fcbcb81062e5fe2982b28`. The matched Patient Identification row agrees with Catalogue status `IN DATE`, next review 1 July 2029, and records Published 1 July 2026, custodian Chair, Communicating for Safety Committee, authorising officer EDAH, and executive hierarchy Executive Director Allied Health. The matched Discharge Summary row agrees with `OVERDUE`, next review 1 August 2025, has no Published date, and records Director Medical Services as custodian and CMO / Chief Medical Officer as authorising officer / executive hierarchy. These are role attributions in a meeting-packet register, not a separately verified delegation or approval record.

### Current master register recheck — 27 October 2026

The current `MASTER Procedure Register SEP 2026.xlsb` was captured read-only
from the PSQU Team site's Clinical Governance/Registers folder. Its SharePoint
file `UniqueId` is `[private native identifier; see the .local receipt]`; the captured file is
version 1795.0, 2,055,398 bytes, modified 23 October 2026 at 06:49:19 UTC,
SHA-256 `a4f2960aa072cdbaef7edd7817e87b793efce40f55f4313be3c54a62f7154037`.
The native version listing contains 1,794 contiguous prior labels (1.0–1794.0).
Only current version 1795.0 was downloaded for this screen; prior native
versions and the register were not changed. Exact filtered rows and provenance
are in the private `master-register-target-rows-20261027.json` receipt.

The current master-register row for Patient Identification agrees with the
packet on `IN DATE`, next review 1 July 2029, Published 1 July 2026, and the
Chair/EDAH/Executive Director Allied Health role fields. Its `Last Reviewed`
history ends at `11/2024 amend`; comments include `12/01/26 document package
released`. The register supports a recorded publication/status and role
attribution, but does not resolve the gap between the v5.0 cover and its
approval block: the captured PDF still has a blank signature, says it
supersedes v5.0, and has no v5.0 revision-history row. No separate approval or
delegation record was found in this bounded check.

The same current register's Standard 4 row is `IN DATE`, review 1 June 2027,
with custodian `Chairs Standard 4 Committee`, authorising officer `CE`, and
executive hierarchy `Executive Director Medical Services`; Published is blank
and the comment again says the package was returned for corrected authoring
signatures. This is a later register capture than the 12 October committee
packet copy, but it still does not supply an approval or resolve the ToR
authority conflict. The Discharge Summary row remains `OVERDUE`, review
1 August 2025, with no Published date. These latest register rows corroborate
the recorded status/role fields only; they do not close AC-06 or AC-10.

Visual inspection of PDF page 21 confirms that the Procedure Approval block names a role-based approving officer (Executive Director Allied Health), but its signature cell is blank. The same block says `Supersedes: V5.0`, which is self-referential for a document whose cover says version 5.0. Its revision-history table ends at version 4.1 and contains no version 5.0 entry. The workbook's Published date and role fields do not resolve these source defects or prove a completed approval. Treat internal version 5.0 as the file's stated version; keep approval, superseded edition, and authority unresolved until reconciled against an authoritative source.

### Authenticated SharePoint search follow-up — 27 October 2026

The signed-in internal SharePoint browser session was confirmed on the Clinical
Leadership (CHHHS) site. A site-scoped and then organization-scoped exact source-ID
search for `[private policy source ID; see .local receipt]` returned no results. The SharePoint
search interface displayed a Restricted Search Banner, so this is not evidence
that no approval or replacement exists. A title search found the already known
OneDrive Downloads copies and the captured PPG Review Evidence file, plus a
historic result titled `[private local procedure identifier] Patient Identification and Procedure Matching
v1.0 SIGNED` in the separate Final Evidence - ACHS Assessment site. Opening that
exact result returned SharePoint Access Denied. No file content or metadata was
read; no alternate identity or access path was attempted.

The historical hit is only a search result for an older, differently titled
version. It does not establish a signed approval for the current v5.0 source,
its authority, or a complete edition chain. The scoped denial applies to that
site/item read only. Existing mappings remain Proposed and assessments Unknown.
The private browser-search receipt is
`.local/accreditation-native-links-v1-20261026/ac06-patid-sharepoint-search-20261027.json`.

### Public Queensland Health source distinction — 27 October 2026

A public-source search surfaced the current [Queensland Health guideline for
patient identification and procedure matching in diagnostic imaging](https://www.health.qld.gov.au/system-governance/policies-standards/guidelines/patient-identification-diagnostic-imaging), document `QH-GDL-957`. Its page states an effective date of 13 November 2024, review date of 12 November 2027, and version 4 superseding version 3; the [Queensland Health guidelines index](https://www.health.qld.gov.au/system-governance/policies-standards/guidelines) lists it as a statewide diagnostic-imaging guideline. This is a separate publication and scope from local `[private local procedure identifier] Patient Identification Procedure`; it does not identify or approve the local version 5.0 source. Search discovery is not proof that no public or internal alternative exists. No local PPG bytes or native records were changed.

### Outlook attachment search — 27 October 2026

In the already-authenticated Outlook web session, the All folders query
`hasattachments:yes "Patient Identification"` returned an empty message list.
The earlier exact identifier query
`hasattachments:yes [private local procedure identifier]` also returned no result. No message was opened,
and no attachment was previewed or downloaded; mailbox contents were not
changed and no message was sent. These bounded search results do not establish
mailbox-wide absence, approval status, or source authority. Private sanitized
observation: `.local/accreditation-ac06-20261027/outlook-patient-identification-search-20261027.json`.

## Bounded content locators

The text-level review found plausible subject-matter relationships to the pinned May 2021 NSQHS source. Locators below use the PDF page number printed in the file, which also matches its 1–28 PDF page sequence.

| Requirement | Exact PPG locator and observed content | Relationship and limit |
|---|---|---|
| NSQHS action 6.05, source PDF p. 61 (printed p. 57) | PPG PDF p. 3 lists approved identifiers and describes a three-identifier requirement; p. 4 describes identity confirmation; p. 16 has a section on correct patient identification on discharge summaries. | Content is directly relevant to the subject of approved patient identifiers and discharge-record identification. The text does not show that identifiers were used correctly in any case or that the procedure is approved, implemented, or effective. |
| NSQHS action 6.06, source PDF p. 61 (printed p. 57) | PPG PDF p. 2 states its purpose includes matching a patient to a health-care activity; p. 3 lists occasions for matching identity to care, medicines, therapy, or services; p. 7 begins `Matching the Patient to a Health Care Activity` and describes verification of the intended activity and consent. | Content is directly relevant to the subject of matching a patient to intended care. The text does not evidence staff practice, local implementation, or effectiveness. |

This is a source-content locator screen only. It is not clinical review, sufficiency judgement, applicability, service assessment, or accreditation judgement. No patient or service data were accessed. Existing native PPG mappings remain `Proposed`; their assessments and applicability remain `Unknown`. No new mapping was written and no existing native record was changed.

## Read receipts

The bounded read used the retained M365 CLI browser client and pinned tenant/account identity. Private, permission-restricted receipts and byte capture are under `.local/accreditation-native-links-v1-20261026/`:

- `ac06-patient-id-item-inspect-output.json` — Catalogue-linked captured-file item and source-origin metadata.
- `ac06-patient-id-source-history-inspect.json` — exact SharePoint file-history and all three OneDrive source-item metadata, version labels, lengths, and hashes.
- `ac06-patient-id-source-capture-receipt.json` — exact archive file identity and byte-capture receipt.
- `patient-identification-procedure-source-v1.0.pdf` — byte-verified local review copy.
- `overdue-standards-policies-capture-20261027.json` and `overdue-standards-policies-history-20261027.json` — exact meeting-packet register identity and version readback.
- `master-register-current-capture-20261027.json` and `master-register-target-rows-20261027.json` — exact current master-register identity/history metadata and filtered target rows from the verified current binary.
- `overdue-standards-policies-2026-10-12.xlsx` — byte-verified committee packet copy; its single native file version is retained.
- `current-committee-agenda-folder-detail-20261027.json` — exact folder and immediate section inventory.

The workbench file and source copies were not overwritten, and no native upload or link-state change was made in this increment.
