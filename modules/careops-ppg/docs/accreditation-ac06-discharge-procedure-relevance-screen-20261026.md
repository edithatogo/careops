# AC-06 discharge-procedure content locator screen — 26 October 2026

## Scope and source identity

This is a bounded desk review of text present in the exact retained PPG capture. It supplies content locators and a cautious topical-relevance lead for the existing synthetic technical case. It is not approval of the PPG's currency, a clinical review, an implementation audit, an outcome evaluation, a sufficiency judgement, or an accreditation assessment. The native PPG mappings remain `Proposed`; their assessments remain `Unknown`.

- PPG Catalogue native item ID [private receipt]; `DocumentUID` `[private native identifier; see the .local receipt]`.
- SharePoint file `UniqueId` `[private native identifier; see the .local receipt]`, native item ID [private receipt]; native file versions 1.0 and 2.0.
- Both retained file versions are 325,080 bytes with SHA-256 `6e3c62522994a04389fa4b058449c9224fa66873eddfc696db21bb5261dda01d`; native version identity is retained even though the bytes are equal.
- The PDF labels itself internal version 7.0, effective 18 August 2023, with review date August 2025. The Catalogue item does not expose a publisher-edition assertion. Currency and any later publisher edition remain unverified; the review date shown in the capture has passed.

## Approval/control-page screen — 27 October 2026

Visual inspection of PDF page 9 in the exact retained 325,080-byte capture
(`SHA-256 6e3c62522994a04389fa4b058449c9224fa66873eddfc696db21bb5261dda01d`)
shows an approval block recording approval and effective dates of 18 August
2023, a review date of August 2025, and a named Executive Director Medical
Services approving-officer role. The signature cell is visibly blank. The
same page states that version 7.0 supersedes version 6.0 and includes a
revision-history row for version 7.0 (August 2023), with Director Medical &
Emergency Services as custodian and endorsing role and Executive Director
Medical Services as authorising approval. These are assertions printed in the
captured document; the blank signature field and overdue review mean this
capture alone does not establish current approval, current currency, or an
authoritative later source. The approval page was rendered locally to the
private ignored path
`.local/accreditation-native-links-v1-20261026/discharge-approval-page9-20261027.png`;
the source PDF bytes and native versions were not changed.

## Bounded Outlook attachment lookup — 27 October 2026

In the already-authenticated internal browser, a read-only attachment-only
Outlook search for the exact archived source filename returned no matching
result. This is a narrow mailbox search only; it does not prove that no newer
or approved procedure exists under another filename or source. No attachment
was downloaded or saved, and no message was changed or sent.

A fresh read of the exact PPG Catalogue item (native item ID [private receipt], list-item version 2.0) reports `sourceStatus=OVERDUE` and `sourceNextReviewMonth=2025-08`, corroborating that the Catalogue does not consider this capture in date. A bounded Catalogue lookup also found `Patient Identification procedure` (native item ID [private receipt], `[private policy source ID; see .local receipt]`, review month 2029-07, `IN DATE`, list-item version 2.0). Its exact captured file and content have since been read and hash-verified. It contains approved-identifier material and a discharge-summary section relevant to 6.05, as well as a patient-to-health-care-activity matching section relevant to 6.06. The exact identities, preserved source/file versions, content locators and limits are recorded separately in [the Patient Identification procedure screen](accreditation-ac06-patient-identification-procedure-review-20261027.md). These results establish content presence, not approval, practice, applicability, or effectiveness. Private initial Catalogue receipts are under `.local/accreditation-native-links-v1-20261026/ac06-source-currency-read-20261026.json` and `ac06-catalogue-lookup-20261026.json`.

## Fresh SharePoint exact-target refresh — 27 October 2026

The retained Microsoft 365 CLI Toolkit client renewed silently for its pinned
account and was identity-checked before read-only SharePoint requests. The exact
Catalogue record remains native item ID [private receipt], list-item version 2.0, with the same
`DocumentUID`, source ID, `OVERDUE` status and August 2025 review month. The
archive remains native item ID [private receipt] and file `UniqueId`
`[private native identifier; see the .local receipt]`, list-item/file version 2.0, 325,080
bytes. Its current bytes and native historical file version 1.0 both hash to
`6e3c62522994a04389fa4b058449c9224fa66873eddfc696db21bb5261dda01d`, matching
the retained local capture. The refresh found no new native version or changed
bytes. Version identity remains distinct despite byte equality. This exact
readback confirms the source is still marked overdue; it does not establish
current approval or an authoritative later edition. The private receipt is
`.local/accreditation-ac06-20261027/fresh-sharepoint-read.json`; no native data
was changed.

## Source-to-source locator findings

The pinned NSQHS second-edition capture identifies action 6.02 on PDF page 60 (printed page 56) and action 6.05 on PDF page 61 (printed page 57). Their subclauses are separately recorded in the 533-node source ledger. This screen compares the retained PPG capture against those source locators without copying normative prose.

| Requirement | PPG capture locator | Text-level relationship observed | Limit |
|---|---|---|---|
| NSQHS action 6.02, PDF p. 60 (printed p. 56), subclauses a–c | PPG PDF pp. 6 and 8: discharge-summary completion/quality indicators, content audits, reporting cadence, audit responsibility and stated audit strategy | The procedure describes planned monitoring and reporting mechanisms concerning discharge communication. This is a plausible topical link to parts of 6.02(a) and (c). | The capture does not provide evidence that the Clinical Governance quality-improvement system has been applied, that improvement strategies were implemented, or that communication effectiveness/outcomes were achieved. No audit result or operational outcome was reviewed. The relationship to 6.02(b) is not established by this text screen. |
| NSQHS action 6.05, PDF p. 61 (printed p. 57), subclauses a–b | PPG PDF p. 2: discharge-summary content list; page 1 establishes the procedure's inpatient scope | The procedure specifies patient-identification details for discharge summaries and refers to a separate Patient Identification Procedure. This is a plausible topical link to the use of identifiers on discharge documentation in 6.05(b). | This procedure does not itself define the approved identifiers required by 6.05(a); the referenced Patient Identification Procedure was not reviewed in this screen. The text does not prove any identifier was correctly used in practice. |

These are content-presence and locator findings only. They do not change the existing `Proposed` states or resolve applicability, implementation, sufficiency, effectiveness, current authority, local service scope, or compliance. No native row was changed. No patient or service data were accessed.

## Next qualification

Before a human reviewer considers changing either mapping from `Proposed`, reconcile the discharge procedure's current approved source. Any later decision must retain the exact file version, a narrow page/section locator, separate rationale per action, and an explicit assessment state. A document link or text match must not set an assessment to met.

The source bytes are retained privately at `.local/accreditation-native-links-v1-20261026/ppg-discharge-source-v2.0.pdf`. Earlier exact identity/version and native-link evidence is recorded in [the PPG identity extension](accreditation-ac06-ppg-identity-extension-20261026.md). Normative text remains in the pinned captured PDF and is not reproduced here.


## Whole-OneDrive exact-name recheck — 27 October 2026

Using the already-authenticated internal browser, a `My files` search for the
the bounded filename search returned two results in Downloads:
`source PDF [private receipt]` (file UniqueId
`[private native identifier; see the .local receipt]`, modified 11:33 AM) and
`source PDF [private receipt]` (file UniqueId
`[private native identifier; see the .local receipt]`, modified 11:40 AM). The exact
filename query `source PDF [private receipt]` returned no result. This differs from
the prior native capture-origin record, which lists three distinct OneDrive
source IDs, including the unnumbered file, each at source file version 1.0.
The direct recorded path opened a blank page with no readable metadata. Search
visibility is not proof of deletion or of current version history; retain the
prior captured source and do not infer absence. A qualified read of the exact
source item ID is still needed to reconcile current presence and versions.
The sanitized search receipt is private at
`.local/accreditation-ac06-20261027/onedrive-discharge-source-search-20261027.json`.

## Exact OneDrive item and history reconciliation — 27 October 2026

The authenticated SharePoint search UI had returned only the two numbered
copies. After exact-ID reads through the retained SharePoint CLI route, all
three capture-origin identities were found in the OneDrive Downloads folder:
`source PDF [private receipt]` (UniqueId
`[private native identifier; see the .local receipt]`), `source PDF [private receipt]`
(`[private native identifier; see the .local receipt]`), and
`source PDF [private receipt]` (`[private native identifier; see the .local receipt]`).
Each file is 325,080 bytes, has current native file version 1.0, and its
SharePoint CLI file-version query returned an empty history list. Their
downloaded bytes have the same SHA-256 as one another and the archived capture:
`6e3c62522994a04389fa4b058449c9224fa66873eddfc696db21bb5261dda01d`. The three
source file identities and three downloaded copies are retained separately.

The prior UI search discrepancy is resolved as a search-result omission, not
source absence or deletion. This does not establish a later approved edition or
current currency: the captured procedure still records an overdue August 2025
review and a blank approval signature cell. No catalogue row or evidence mapping
was changed; mappings remain `Proposed` and assessments remain `Unknown`.
Private native receipt: `.local/accreditation-ac06-20261027/discharge-onedrive-source-history-read-20261027.json`.
The downloaded comparison bytes are under
`.local/accreditation-ac06-20261027/onedrive-source-bytes/`.
No file or native record was changed.

## Exact Catalogue and archive search — 27 October 2026

After renewing the retained SharePoint CLI Toolkit client through its qualified
same-client flow, a read-only exact-target query for Catalogue titles beginning
`Discharge Summary` returned only native item ID [private receipt], `Discharge Summary - Completion &
Distribution Procedure`, source ID `[private policy source ID; see .local receipt]`, status
`OVERDUE`, and review month `2025-08`. A second exact filename-stem query in
`PPG Review Evidence` returned only archive native item ID [private receipt], the captured PDF already
reconciled above. The private receipt is
`.local/accreditation-ac06-20261027/discharge-catalogue-exact-search.json`.

This bounded catalogue/archive search found no additional matching row or
candidate file in those two targets. It is not a tenant-wide SharePoint search
or proof of absence elsewhere; approval, current currency, and a later edition
remain unresolved. No file, catalogue row, mapping, or assessment was changed.

## Public statewide-guideline disambiguation — 27 October 2026

A current Queensland Health public source search found QH-GDL-416, *Criteria
Led Discharge*, a statewide guideline. Its linked PDF identifies version 5.0,
effective 1 June 2026, with review due 1 June 2029. The web page and PDF describe
criteria-led discharge; the page directs implementation resources to QH's
internal CLD site. This is a different publication and source role from the
local Catalogue item, *Discharge Summary - Completion & Distribution Procedure*.
It does not supply a replacement edition or approval for that local procedure.

The statewide guideline's scope and date metadata are current public-source
evidence only. It refers HHS implementation to local policy/procedures, so the
local source's overdue review and blank approval signature remain unresolved.
No bytes or native records were changed; mappings remain `Proposed` and
assessments remain `Unknown`. Sources: [Queensland Health guideline page](https://www.health.qld.gov.au/system-governance/policies-standards/guidelines/criteria-led-discharge)
and its [version 5.0 PDF](https://www.health.qld.gov.au/__data/assets/pdf_file/0020/147440/qh-gdl-416.pdf).

## Related local discharge-planning source — 27 October 2026

A signed-in, site-scoped SharePoint search for the exact discharge-summary
procedure title surfaced the already captured *Discharge Planning and
Estimated Date of Discharge Determination Procedure*. The retained PDF
identifies internal version 5.0, effective 15 September 2022, with review due
June 2025. Its supporting-documents section lists a separate discharge-summary
completion-and-distribution procedure. This establishes a source relationship,
not an edition relationship: the planning procedure is not a replacement or
later edition of the overdue completion-and-distribution procedure.

The existing archive metadata associates this PDF with three distinct
OneDrive source items whose captured bytes have the same SHA-256. The archive
records its currency as `Unconfirmed` and has no replacement-edition or
authoritative-source link. The SharePoint search also returned Catalogue and
recovery-list rows and generated review materials; those are not independent
approval or source-currentness evidence. The search was site-scoped and is not
an absence proof. The exact file/hash and source-copy identities are retained
in the private import receipt and prior OneDrive capture receipts under
`.local/onedrive-workbench-import-20261023/` and
`.local/accreditation-ac06-20261027/`.

This related procedure does not change the current source state. The local
completion-and-distribution capture remains `OVERDUE`; mappings remain
`Proposed` and assessments remain `Unknown`. No file, native record, or
relationship was changed.

### Related archive SharePoint version history — 27 October 2026

The SharePoint file preview's Version History pane for this related archive
item displayed native file versions 1.0 and 2.0, both 135 KB and modified on
23 October 2026 one second apart. This confirms two SharePoint file-history
entries for the archived planning procedure. The pane did not expose source
edition metadata or content hashes for either historical version; therefore
it does not prove that their bytes are equal. These native history labels are
distinct from the PDF's printed internal edition 5.0 and the three captured
OneDrive source items' version labels 1.0. The source-copy captures have
separately verified identical bytes, but that comparison does not establish
the content of both SharePoint history entries. The receipt is
`.local/accreditation-ac06-20261027/sharepoint-exact-title-search-browser-20261027.json`.
No version was restored, downloaded or changed, and this evidence does not
resolve current authority or the overdue completion-and-distribution source.
