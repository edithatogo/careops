# T3 other Queensland Health collections — first bounded metadata delivery

The T3 source-membership blocker now has a versioned first subtranche, **T3-A**:
the complete observed Department of Health policy index, with HHS-labelled source
candidates selected by the publisher's literal Scope column. All 337 observations
are retained and represented natively. This is metadata delivery, not full T3
acceptance, publication identity acceptance, document acquisition or clinical review.
The parent track remains in progress and is not archived.

## Frozen source boundary and counts

Two exact CLI reads of the [policy directory](https://www.health.qld.gov.au/system-governance/policies-standards)
and [departmental policy index](https://www.health.qld.gov.au/system-governance/policies-standards/doh-policy)
returned 403. These are scoped public-index failures, not Microsoft permission
denials. Redirect counts were not instrumented for these failed requests and are explicitly unknown in the corrected v2 receipt; no redirect equivalence is claimed. No retries, new client, user-agent cycling or authentication reset were
used to defeat them. Normal rendering in this chat's separate browser tab worked.
Only index/directory pages were opened; no policy, PDF, spreadsheet or local PPG
content was opened or reviewed.

The index initially displayed 25 rows. Selecting its ordinary **All** control
exposed **1–337 of 337** rows. All four filter controls were at their empty defaults
and table search was empty. The complete visible-DOM snapshot retains the six
publisher columns, every offered link, observation timestamp and derived-evidence
hash. **2,022 field observations** cover Domain, Sub-domain, Document Type, Scope,
Document Title and Document ID. HTTP response status/body hashes remain unknown
for browser evidence; they are not reconstructed or labelled as original bytes.

| Publisher Scope | Observations | T3-A metadata disposition |
| --- | ---: | --- |
| HHS/DoH | 188 | Individual HHS-labelled source candidates |
| HHS | 3 | Individual HHS-labelled source candidates |
| DoH | 146 | Retained scope/reference-held observations |
| Total | **337** | **191 selected + 146 held; zero silently excluded** |

Document-type observations are 192 Policies, 90 Standards and 55 Guidelines.
Document identifiers are unique in this snapshot. They remain publisher index
assertions, not automatically accepted Publication or Edition keys. The literal
Scope labels support metadata selection only; they do not establish local
applicability, obligation strength or accreditation acceptance. DoH-labelled rows
are not rejected from the whole track: later qualified reference/scope evidence
may support selection.

The old **338-entry** figure was a dated aggregate discovery observation, not a
retained row-level baseline. The current 337 does not identify a removed policy,
prove withdrawal or justify a canonical-record change. The new complete snapshot
is the dated first row-level boundary for this subtranche.

## Directory register and remaining collection families

All ten content directory entries are retained with their offered labels, URLs
and publisher descriptions. Their dispositions are one selected departmental
index, one framework/control, one HHS-directive branch already represented by
T2, and seven membership/relevance-held directory leads. Navigation does not
commission every linked collection or turn every lead into a required capture.

For **CSCF, Chief Psychiatrist material and Clinical Guidelines**, the content
links differ from navigation links carrying the same labels. Both URL forms are
preserved as observations; no canonical alias, redirect equivalence, replacement
or edition relationship is accepted. The main offered collection routes are:

- [CSCF](https://www.health.qld.gov.au/clinical-practice/guidelines-procedures/service-delivery/cscf)
- [Chief Psychiatrist policies and resources](https://www.health.qld.gov.au/public-health/topics/mhaod/for-healthcare-providers/clinical-guidelines-policies-and-resources/cp-policies-forms-flowcharts-and-resources)
- [Clinical guidelines and procedures](https://www.health.qld.gov.au/clinical-practice/guidelines-procedures)

Those collections were not opened or acquired in this pass. Their bounded
membership, relevant source evidence and acquisition requirements remain to be
established. Evidence-supported ICT/HR and other relevant families remain explicit
work; unrelated directory leads are not new mandatory programme scope.

## Native delivery and recovery

The existing qualified source boundary, records.persist and native.connect perform
all row operations. Current exact-list identity, versioning, add permission,
indexed unique keys, subscriptions, receivers, rules, owner alert targets and
same-client realtime binding passed. The scoped Default flow audit observed 95
flows and inspected **36 active definitions**, including 14 recurrence definitions;
no relevant file-trigger or source-catalogue polling candidate was found. This
is not a tenant-wide absence guarantee. No flow, notification, subscription,
permission or authentication configuration changed.

The **208 new Collection records per target** comprise:

- 191 individually searchable HHS-labelled source candidates;
- 15 groups retaining all 146 DoH-labelled held observations;
- one ten-entry directory register and one separate scope manifest.

The held groups retain every field and evidence locator; grouping is storage
layout, not a reduced denominator or accepted publication merge. All real rows
are Proposed, Unknown and Unclassified, with null publication/edition keys and
requiredCapture=false. Each source assertion explicitly identifies derived browser
DOM evidence. Missing issuer identity, rights, editions and required representations
remain unknown. No accepted Publication/Edition/Capture/Reference/Resolution was
created or changed. The source crosswalk finds no exact existing Publication
identifier candidate or exact T2 observation identifier/URL candidate for these
337 rows; titles were not used to merge entities.

| Verification | Result |
| --- | --- |
| Source | 948 pre-existing rows preserved; 208 created; **1,156 business rows** |
| Isolated recovery | 954 pre-existing rows preserved; 208 created; **1,162 total** |
| Recovery accounting | 1,156 business + five prior fictional fixtures + one prior control |
| Full business graph | All 1,156 source keys/assertions reconcile to isolated recovery |
| Replay | Zero creates in both targets |
| Source kinds | 53 Publications, 25 Editions, 71 Captures, 293 Collections, 611 References, 103 Proposed Resolutions |
| T1 preserved | 81 no-retrieval decisions, frozen primary 248-row register and accepted 69-target acquisition cohort, with 23 evidenced/46 unknown edition associations |
| T2 preserved | All 48 real candidate/manifest Collections and its explicit open gates |

Four native browser cases verify an HHS candidate, a shared HHS/DoH candidate,
a held DoH group and the directory register. Their titles and Proposed/Unknown/
no-capture presentation render through the existing same-owner session. No native
UI edit or comment was made; no other-user test or new login was introduced. The
own temporary tab was closed.

A support package with **22 payload files plus its manifest** contains the derived snapshots, frozen manifests,
crosswalk, downloaded exports, journals and reconciliation receipts. Hash checks,
deterministic package replay, reconstruction into a new local target and refusal
to overwrite that target pass. Native metadata reconstruction covers all 208 new
Collections and the full 1,156-record business graph. Supporting files were not
uploaded to a native library; no policy original was acquired/restored. Package
SHA-256: `5a51bd151114f8bc26bbe073925cd23c56dc1aeb1fea4d3959404d50220d7a8d`.

## Maintenance, tests and review fixes

The new offline parser rejects partial/filtered views, missing controls, changed
columns/headings, invalid hashes, unzoned times and mismatched displayed totals.
It preserves duplicate/missing identifier cases as held observations and never
deduplicates by title. The reconciliation helper holds failed, malformed,
incomplete and older snapshots. Unchanged observations are idempotent even when
wrapper timestamps change. Changed links/metadata and apparent removals produce
review leads only; no baseline, canonical URL, edition or catalogue status changes.
The real index 403 receipt is processed through the same hold path.

Review found that set comparison could hide a change in identical duplicate-row
multiplicity. It now uses counters; a focused regression proves that losing one
such observation creates a review lead. Non-object JSON evidence is also refused
through the expected invalid-snapshot path. A pre-save private metadata label was
corrected to hostingBody; frozen source observations remain unchanged.

**15 new focused tests pass** on the actual qualified repo-local Python 3.15.1
runtime. The parser/tests also pass in a clean isolated selected-source directory
without pre-existing untracked catalogue callers. The unchanged T2 writer/source
integration hashes and its dated 40-Python/17-Node qualification were verified and
reused, including its recovery-only fictional exact-ETag/412/preservation receipt.
No new T3 conditional update or fictional fixture was needed or performed. No
whole-suite, hosted CI, release or recurring-monitoring claim is made.

## Gate reconciliation and next executable work

| Task/gate | Proven result | Remaining input/action |
| --- | --- | --- |
| EC-01: source scope | T3-A's 337-row snapshot and 191/146 selection/hold decisions are frozen; ten directory observations accounted | Establish bounded CSCF/Chief Psychiatrist/clinical-guideline and other evidence-supported collection membership. Do not turn all directory links into mandatory scope. |
| EC-03: metadata | All six fields/links retain provenance; 2,022 field observations represented | Qualify publication/issuer identity and any further supported metadata; preserve unknown editions and document-inspection fields |
| EC-04: references | Exact identifier/URL candidate crosswalk only; no inferred matches | Select a qualified already-extracted T3 occurrence ledger with local identity/edition, hashes and offsets, or explicitly record a bounded uninspected reference scope. The 611 T1 References are not T3 coverage. No local-policy review. |
| EC-05: presentation | 208 source-observation Collections native; four representative views pass | Verify qualified publication/edition/capture/reference paths when those entities exist |
| EC-06: metadata recovery | All 208 additions and 1,156 business records reconstruct; zero-create replay; unchanged conflict/preservation mechanism reused | Wider identity/reference state and any later updates remain outside this bounded proof |
| Milestone A | **Open** for full T3 and for complete entity/reference delivery | Finish the required scope and reference/identity gaps; explicitly test all five criteria |
| EC-07/08/09 | **Acquisition not eligible**; no accepted per-item representation/rights/access denominator | Define acquisition only after the corresponding metadata gate; index rows and offered links are not required-capture counts |
| EC-10/11 | Current bounded coverage and manual source ingestion/reconciliation evidence recorded | Wider membership/reference/acquisition/recovery and update-channel qualification remain open; no API/feed completeness, subscription or schedule claimed |
| Archive | **Not eligible** | T3 remains incomplete, as do other commissioned full-track requirements; no scope reduction or fabricated acceptance |

Unknown editions are supported states, not a reason to invent them or require a
new clinical panel. Publication identity, rights/access and representation needs
still require qualified evidence. Preserve all 81 no-retrieval decisions and
previous editions. Complete only the next eligible bounded task; do not retrieve
policy originals to bypass an open metadata/acquisition gate.

Private evidence: `.local/t3-qh-collections-20261028-v1/`, including frozen source
and directory registers, the 337-row crosswalk, native pre/postimages and journals,
source/presentation/recovery receipts, runtime checks, focused tests and support
package. [Conductor review and applied fixes](../conductor/tracks/ppg_external_publication_catalogue_20261024/t3-collections-review-20261028.md).
