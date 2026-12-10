# Controlled offer inputs and restricted workforce reporting

Use the existing Lists schemas and the manual Word/library route first. The optional premium connector, a native offer UI and BI adapters are not prerequisites. No calls to the tenant, automatic approval, letter generation or email transmission occur in this tool.

## Prerequisites

Prepare the version 2 eight-table cohort through [offline staging](offline-staging.md). Obtain an independently complete receiving Lists export normalized to the same fields and identities. Establish actual scope, coverage, source/current revisions, permissions, classification/retention rules and human authority in the approved environment. The `--complete` switch is an operator assertion of independently established readback completeness, not a permission or certification. The utility repeats reconciliation and refuses any missing/extra/changed row or inconsistent ledger/manifest. It conservatively holds if a required table contains exclusions; resolve scope in a new approved packet rather than reinterpret missing records as zero.

## Manual offer preparation (F04)

Select the exact approved template edition and hash its actual bytes in the restricted environment. Verify the authority and effective date for the offer, classification, appointment dates, all pay/expense/incentive terms and applicable clauses against existing HR policy. Record those reviews separately. Template digest and review references are supplied by the operator; the tool cannot authenticate them or read the maintained template. Create a private request JSON with these fields (fictional example; not valid operational authority):

```json
{
  "applicationKey": "00000000-0000-4000-8000-000000000002",
  "templateRef": "fixture-template",
  "templateEdition": "1",
  "templateSha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "selectionReviewRef": "fixture-selection-review",
  "termsReviewRef": "fixture-terms-review",
  "effectiveDate": "2027-01-01",
  "clauseKeys": ["00000000-0000-4000-8000-000000000006"],
  "requiredKinds": ["Appointment expenses"]
}
```

Use the approved date basis, not the current computer clock. Select clause keys in the required document order. The human review establishes `requiredKinds` and intentional optional absence; the tool does not infer applicability or prove a reviewer selected all required clauses. At most one appointment and one refund clause may apply; conflicting editions of one code are held. For eligible verified identity and an Offer drafting application with classification and contract dates, the utility checks approved state, approval reference, exact text digest, inclusive effective dates and required kinds. Other appointment terms not represented in the Lists schema remain separately reviewed. Unresolved conditions hold, not silently default.

From the module directory using the pinned interpreter:

```sh
python prepare_outputs.py offer /private/request.json /private/prepared.json /private/receiving-readback.json /private/offer-input.json --complete
```

The result contains a proposed `offers` row with full multiline `AppointmentExpenses`, `RefundExpenses` and other selected text, an ordered individual full clause snapshot, a key/edition/digest/approval manifest and `DraftDigest`. It is always **Review required**, with approval, issuance and acceptance fields empty. The stable key binds the exact request, template hash, application/identity and entire reconciled snapshot; changes create a new proposed draft, never overwrite an approved/issued version. That deliberately conservative binding may require a new draft after unrelated snapshot changes. Do not use the packet as a signed contract or approval.

Use the existing approved Word template and copy the exact text into the relevant sections (or separately qualify its supported data binding). Compare each actual Word and PDF paragraph against the selected original text including Unicode, line breaks, all long expense clauses, optional absence and ordering. Verify final formatting, rates and dates; retain the actual output document hash/version and human edits privately. A qualified delegated officer reviews that exact output. Re-read current application, identity, template, clause revisions and authority before approval; any material change invalidates prior approval. A separately authorised human issues the document through the established process. No send action or implied human approval is present. For native draft creation use the existing stable-key/conditional-write route and compare any duplicate key's complete fields; reconcile before retry.

## Restricted workforce report (F05 / WR-04)

```sh
python prepare_outputs.py report 2027-02-01 term-1 /private/prepared.json /private/receiving-readback.json /private/workforce-report.json --complete
```

The report is an internal, single-scope candidate for review, not a new BI feed or a public dashboard. Stage counts are distinct applications from the reconciled **current** snapshot, not historical stage counts on the selected date; omitted stages have no rows in that snapshot. The date and term select active approved establishment and reviewed allocations with inclusive endpoints. Values are integer thousandths of FTE. Funded FTE remains null if any included approved establishment lacks funding data. Draft, held and superseded rows are not counted as approved or reviewed; active state counts accompany the measures. `approvedLessReviewed` is a signed arithmetic difference, not a vacancy, contracted FTE or actual worked-hours estimate. Negative differences are possible and require review. No contracted or actual FTE is inferred. A report with no active approved establishment, unlinked/held/declined/withdrawn reviewed applications or multiple simultaneous reviewed allocations for one candidate in the selected scope holds. Split placements and time-weighted comparisons require an accepted rule rather than a speculative aggregation. Establishment record identity, completeness, economic duplication and denominator applicability still require owner review. Do not sum across terms or unqualified scopes. Private, minimum-necessary reporting and independent small-cell/access approval precede any wider release.

## Recovery rehearsal and evidence

Keep the exact reviewed normalized source files, manifest and prepared packet in protected versioned storage. Preserve native IDs, revisions/ETags and independently observed receiving exports separately. The synthetic test runs prepare, serializes/deserializes the packet, detects truncation and a missing allocation, holds downstream offer/report preparation, restores fictional records, reconciles them and then detects altered provenance. This is an offline test, not evidence of native backup or restoration. Native restore must separately prove access, complete readback, files/attachments, retention, rollback and approval/issue history. The CLI never overwrites an existing output; use a fresh restricted path, record the reason for the correction and re-evaluate the complete snapshot. All prepared inputs, outputs and receipts remain private, never Git data.

## Increment 0.5

The packet now includes the selected application appointment-field snapshot. The generic review-only DOCX generator in `render_offer.py` consumes this newer packet and its exact generated template; see [standard workflows](standard-workflows.md). Regenerate older offer packets for this renderer. Existing approved organisational templates and actual issuance remain outside the offline route.
