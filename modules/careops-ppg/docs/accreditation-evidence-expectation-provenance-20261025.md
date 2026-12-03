# NSQHS evidence-expectation provenance — 25 October 2026

This source review supports AC-10 contract design. It distinguishes normative
requirements from Commission guidance and local evidence expectations. It does
not select evidence for a real service or decide sufficiency.

## Official source findings

The Commission's [NSQHS Standards resource hub](https://www.safetyandquality.gov.au/national-standards/nsqhs-standards/resource-hub)
distinguishes the Standards, which describe what is required, from setting guides
and the accreditation workbook, which provide supporting information such as
reflective questions, key tasks, evidence examples and improvement strategies.

The [Accreditation Workbook for the second edition](https://www.safetyandquality.gov.au/sites/default/files/resources/attachments/National-Safety-and-Quality-Health-Service-Standards-Accreditation-Workbook.pdf)
states that its evidence examples are not mandatory, are not exhaustive, and should
be interpreted against each organisation's service model (PDF pages 3–4). It also
describes evidence categories such as policies, training, committee records and
audit results (PDF pages 4–5). These are guidance examples, not a universal
evidence checklist or a substitute for the standard's action text.

On 22 April 2026, the Commission reported that it had updated the [workbook addendum](https://www.safetyandquality.gov.au/resources/addendum-nsqhs-standards-accreditation-workbook-2025)
to reflect emerging evidence, including material accompanying the Preventing and
Controlling Infections Standard. Treat that guidance revision as its own source
assertion/version and retain it separately from the May 2021 normative edition;
its exact binary capture is already present in the frozen source inventory. The
Commission's [assessment framework fact sheet](https://www.safetyandquality.gov.au/resources/fact-sheet-12-assessment-framework-safety-and-quality-systems)
describes assessment against evidence of actual performance, including observations,
interviews and records. This is assessment guidance; it does not authorize the
workbench to infer an outcome from a linked file.

The source inventory already contains exact native captures for both guidance
documents:

| Guidance source | Publication / capture identity | Native binary evidence | Edition assertion |
|---|---|---|---|
| NSQHS Standards Accreditation Workbook | `acsqhc:nsqhs:accreditation-workbook`; `capture:acsqhc:nsqhs:accreditation-workbook:4efd1de5886a7ecff0d05aee` | 3,314,000 bytes; SHA-256 `4efd1de5886a7ecff0d05aeeeadaa4bb23a2b59a33c9e79bda0dffdda615e422`; native file version 1.0 | Document text asserts November 2017 and includes second-edition references; EC leaves `EditionKey` null rather than inferring one from title/date. |
| Workbook addendum for the Preventing and Controlling Infections Standard | `acsqhc:nsqhs:workbook-addendum`; `capture:acsqhc:nsqhs:workbook-addendum:16a6d9ea4887c0ee7e5ee226` | 535,144 bytes; SHA-256 `16a6d9ea4887c0ee7e5ee22686f90d31065fb1930f4fcf5636e744074e903806`; native file version 1.0 | Captured PDF states December 2025; the Commission's 22 April 2026 page reports an update. Keep these as separate source-date/update assertions; `EditionKey` remains unresolved. |

The manifest and native readback receipts are retained privately under
`.local/nsqhs-ac03-reconciliation-20261025-v2/`. The exact native file bindings
are intentionally confined to that private receipt. The catalogue report notes that
the addendum's captured first-page title/date differs from its landing-page
assertion; this review does not merge identities or infer an edition key.

## Contract consequence

An official-guidance record should retain the exact Publication/Edition/Capture
identity, source role, locator, observed date and a type such as `EvidenceExample`
or `AssessmentGuidance`. It must not alter normative action text or create a
mandatory evidence type. A local expectation must be separately identified as
local, scoped to an explicit service/review context, versioned with an effective
interval, rationale and responsible role/reference. It must not be represented as
publisher text or silently inherited by child scopes.

Currency dates are also separate: a source publication/capture date describes the
source; an evidence observation period describes when the evidence relates to; a
review-by date is a locally governed review prompt. Expiry can raise a review lead,
but cannot automatically fail an action or mark evidence inadequate. Evidence
relevance, applicability, sufficiency, outcome and external accreditation decision
remain separate human-recorded concepts.

No local evidence expectation, currency interval, accountable service owner or
clinical sufficiency judgement is invented here. These require an explicitly
authorized service owner and remain open in AC-10. No native schema or records
were changed by this source review.

## Read-only OneDrive follow-up — 26 October

A read-only Microsoft Search query scoped to the user's personal OneDrive path
returned 464 drive-item results for `NSQHS evidence`. The targeted follow-up
found two relevant October drafts:

- `CHHHS_CDM_ELC_NSQHS_Alignment_v0.1.docx`, file UniqueId
  `[private native identifier; see the .local receipt]`, native item ID [private receipt], 122,328 bytes,
  SHA-256 `5375c230afe3ea1543fbd26c11c3e6983f52ecde2fdacf991e9a34a8aeaee8c0`,
  current version 1.0 (no prior versions returned).
- `CHHHS_CDM_ELC_Brief_v0.1_medical_leadership.docx`, file UniqueId
  `[private native identifier; see the .local receipt]`, native item ID [private receipt], 123,590 bytes,
  SHA-256 `9c3e9551488ac5df3989a8011b43433e71493f365c91082f512bf27b7cf33c3e`,
  current version 1.0 (no prior versions returned).

The brief labels itself “For decision”, leaves the meeting date to be
confirmed, and has a blank ELC outcome field. It recommends endorsement in
principle and confirmation of the reporting and approval route before
adoption. The attached action/evidence mapping is explicitly proposed and is
not an assessment of compliance. These files are useful local proposal
provenance, but they do not establish an approved service expectation, an ELC
decision, or an accountable operational evidence owner. No native expectation
or request was created from them. A targeted OneDrive search for a Clinical
Directors/ELC decision or minutes returned only these drafts, an older 2023 ToR,
and two CMO action-system bundles; that bounded result is not proof that no
decision exists elsewhere.

The native file metadata, source search result identities, downloaded bytes,
and extracted text are retained privately in
`.local/accreditation-guidance-native-20261026/`. No email was sent. The M365
CLI Exchange search remains unavailable to this client because it lacks the
`Mail.Read` permission; no new consent or alternate client was attempted.

## Read-only ELC SharePoint follow-up — 26 October

After the Queensland Health CLI session was renewed, the exact Standard 4
medication-safety ELC briefing was read and downloaded from the Executive
Director Medical Services site. Its SharePoint UniqueId is
`[private native identifier; see the .local receipt]`, current label `1.0`; the file-version
query returned no prior versions. The meeting date remains a template
placeholder, the paper recommends ELC approval, and it contains no approval
outcome or approved evidence mapping. It does not identify an accountable
evidence owner.

A path-scoped search of the ELC Operational folder for `Standard 4` or
`Medication Safety` returned four results and no further pages: May and June
minutes, July minutes, and the operational outstanding-action workbook. The
May minutes record ELC support for proposed medication-governance changes and
request another update; their Responsible Officer field names the A/Director
Clinical Governance. The June minutes are headed `Standard 4 – Medication
safety (ELC action)`, identify the same historical Responsible Officer, and
record concerns about unsigned or inconsistently governed medication
procedures/guidelines, unclear ownership, and authors approving their own
procedures. They say work was underway to strengthen controls and that ELC
noted the update. These minutes support a bounded local governance concern and
historical operational accountability, but do not define an approved evidence
set, due date, action closure, or current role validity. The July result
concerns Standard 6 and a pharmacy-prescribing update; it does not close the
Standard 4 action.

The four SharePoint file identities, current version labels, local byte hashes,
and source locators are retained in the ignored private receipt
`.local/accreditation-guidance-native-20261026/sharepoint-elc-expectation-followup-20261026.json`.
This is source provenance only. No native expectation, responsibility, request,
or assessment was written. AC-10 remains partial pending evidence of the
approved local expectation and current accountable role, or an explicit
unknown-owner disposition authorized for the bounded case.


### Read-only ELC Strategic branch follow-up — 26 October

A direct native folder inventory found a separate Strategic branch. Its recursive
file listing returned 15 records. Four relevant meeting sources were read: the
May, June, and July 2026 strategic minutes and the outstanding-actions workbook.
The current SharePoint labels are 1.0 and each file-version query returned no
prior versions. Local byte hashes, file identities and the exact inventory are
retained in `.local/accreditation-native-expectations-v1/postchange/`.

Text extraction over the three minutes and workbook found no occurrence of
`NSQHS`, `Standard 4`, or medication-related terms. The folder is a bounded
source check, not a site-wide absence claim; it did not establish a Standard 4
approval, closure, evidence set, or current owner. The neighboring agenda and
message file were not opened. No native expectation, responsibility, or request
was created.
