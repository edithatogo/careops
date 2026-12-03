# Authority and provenance evidence map

> Historical technical record: state, permissions, test counts and next-step language refer to the dated checkpoints below. Later scoped records and current track plans supersede earlier partial-status statements. This retained report is not a new native qualification; other-person testing is roadmap work. Exact originals are preserved privately.

## Disposition

No operative approval route, current controlled source version, or review interval
is selected by this map. Retain the conflicts as evidence holds. The two retained
local source copies are useful content evidence, but their present approved status
and the authority of individual roles have not been established from an authoritative
current master record.

The source-discovery lane's latest handoff qualifies public ACSQHC NSQHS source
samples and supplementary announcement channels. It explicitly reports no
controlled Queensland Health (QH) source or operative-rule evidence. Its 103
public discovery candidates are not CHHHS policy-control evidence. Existing
QHEPS requests returned 403 in both the CLI and in-app browser; that records an
access failure, not proof that a source or register does not exist. No unchanged
403 retry or alternate-client bypass is justified.

## Conflict-to-evidence map

| Unresolved area | What the retained evidence says | Exact evidence needed to resolve it | Safe status until then |
|---|---|---|---|
| **Controlled-source provenance** | Private captures `control-policy.txt` and `control-guide.txt` are content snapshots with hashes, not a verified current master record. The source-discovery handoff covers public NSQHS originals, not QH control documents. QHEPS access returned403. | For each document: exact current controlled-register/master entry with title, document number, kind, status, version/edition, effective and review dates, custodian, authority route and master-file reference; native version history and bytes for the selected revision; matching approval/release record and superseded-version relationship. Bind the register entry to the downloaded bytes using native identity/version/ETag and a cryptographic hash. Also obtain the current controlled Approval Matrix and Document Decision Making Matrix where referenced. | `currentControlledProvenanceEstablished=false`; do not call either captured copy the current operative source or infer absence from failed access. |
| **Delegation and approval route** | The retained policy says custodian consultation precedes relevant committee and Endorsing Officer endorsement; some categories require mandatory committee consultation under the Controlled Document Approval Matrix. Final approval is by the Executive Authorising Approval Officer or relevant Officer/Committee Chair; service/department documents use the manager/director/directorate. It separately describes coordinator processing and orphan-document escalation. The referenced matrices and effective role delegation are not in the retained evidence. | Exact effective-dated approval-matrix row for the document category and purpose; current delegation instrument showing who may endorse, recommend, authorise, approve, publish and appoint a custodian; applicable committee terms of reference/resolution; incumbent and acting delegation on the decision date; category/scope and thresholds; required approval form/signature record. Preserve each role as a separate step. If an orphan exception applies, obtain the relevant committee's recorded custodian/rescindment decision. | `operativeRuleSelected=false`; do not treat an Endorsing Officer recommendation, coordinator check, role title, fictional actor or recorded “Approved” test event as authority. |
| **Risk and review interval** | Captured policy v3.1 says risk-based cycles: Very high1 year, High2 years, Medium–Low3 years (pages7/14, extracted lines321–323). Captured guideline v3.0 says 1,2,3 or4 years, with Low Risk3–4 years (page10, lines496–499), and very-high-risk review within12 months (page11, line522). The terms Medium–Low versus Low Risk and the extra fourth year are not reconciled. | Current approved Risk Analysis Matrix and its edition; the specific controlled document's recorded risk rating and rationale; governing policy/guideline precedence decision that states whether Low may use year4 despite the policy's Medium–Low3-year rule; effective date and approving authority for that interpretation; source register's recorded next-review date. | Keep both source assertions and the interval conflict. Do not calculate or schedule a real due date from a guessed risk category. |
| **Policy version/effective-date conflict** | Retained policy cover identifies version3.1/review November2027. Page footers say version3.1 effective10/12/2024, while revision history says 3.1 was a minor formatting correction in11/2025; final approval page gives authorising/effective10/12/2024. Which effective date belongs to3.1 is unclear. | Authoritative master version history and approved change record for3.1, with 3.0/3.1 source bytes, approval and effective-date decision, publication history and register update. Confirm whether 11/2025 is a formatting-only repagination without a new effective date or a true revision requiring corrected metadata. | Preserve file hash, extracted text and every printed assertion; do not silently normalize effective date or label. |
| **Guideline version/footer conflict** | Cover identifies version3.0, document number ending V3-11/27, review November2027. Page1 footer says3.0 effective31.12.2025, while pages2–16 footer say2.0 effective31.12.2025. The approval block says authorising/effective31.12.2024 and review November2027; revision history records3.0 in12/2024 superseding V2. | Authoritative v3.0 master file and native revision history; approved v2-to-v3 change/redline; publishing/approval record and effective-date decision; corrected pagination/footer evidence or confirmation that pages2–16 are stale template remnants. Compare native original bytes and extracted page-level content. | Do not decide v2 or v3 based only on the cover, footer, native file version or revision-history table; treat the captured copy's page/version identity as unresolved. |

## Source discovery handoff and evidence anchors

Reused lane findings:

- `OWNER_LOCAL_EVIDENCE` and
  `handoff-summary.json`: eight public sitemap children,103 scoped public
  discovery candidates and two retained public PDF originals; FS-01 remains
  partial, with no native end-to-end acquisition or approved consumer contract.
- `OWNER_LOCAL_EVIDENCE` and
  `handoff-summary.json`: existing standard OneDrive/SharePoint API visibility
  is not DLP/runtime qualification; destination and field ownership are unset;
  no write or invocation qualified. This source is not the local controlled
  document authority route.
- `OWNER_LOCAL_EVIDENCE`:
  the exact retained policy/guideline passages, source SHA256 values and prior
  “no operative rule selected” dispositions. It records six assertions, not a
  current controlled-version or delegated-authority finding.
- `conductor/handoff.md`: QHEPS403 was observed in CLI and browser during prior
  source recovery; preserve it as the observed access result.

Current captured-text anchors (all private source snapshots, not authoritative
current-master proof):

- Policy SHA256 `d5742430b9f18b02bdd2703bf6efe604bb19d3845391715384897f1f61690da1`:
  cover/version in `control-policy.txt` lines6–7; consultation/endorsement and
  approval route around lines282–302; risk cycle lines319–323; orphan and
  coordinator/custodian accountability around lines442–500; revision history
  lines621–643; final approval record lines580–608.
- Guideline SHA256 `64154ed5feff40f83b47d84c41ca5a7919df96a511f9e73ff32dfe02b7e60b73`:
  cover lines5–7; internal page1 footer line48; review interval lines496–499;
  very-high-risk rule line522; approval block lines714–721; history and v2/v3
  page footers lines739–765.

## Minimal evidence request when a qualified source route is available

Collect the current controlled register/master entries and bytes for the policy,
guideline and both referenced matrices in one provenance-bound read. Then obtain
the effective approval/delegation instrument and risk-matrix decision. Reconcile
the dates and page footers against the master and approved change records. Record
exact source identities, native versions, hashes, approval evidence and unresolved
fields together. Until those artifacts are present, leave provenance, operative
route, real risk interval and real approval authority unselected.

This map is analysis only: no source, register, permission, native object, flow or
policy content was changed. Fictional lifecycle preparation and publication
receipts do not resolve any of these governance conflicts.
