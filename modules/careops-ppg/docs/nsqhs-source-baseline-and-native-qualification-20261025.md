# NSQHS source baseline and native qualification — 25 October 2026

> Historical technical evidence: observations, test results, permissions and task-state language below refer to their dated checkpoints. Later owner-only technical results supersede earlier partial-status statements; current delivery status is recorded in the [accreditation plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md). Other-person testing belongs to the roadmap. These records do not establish current clinical authority or production acceptance. Exact original text and operational bindings are preserved in owner-local evidence.

## Baseline decision

The applicable published source baseline remains **National Safety and Quality Health Service Standards, Second Edition, updated May 2021** (92-page official PDF; SHA-256 `f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`). The Commission says to continue using this edition while the third edition is being revised. The July 2026 third-edition draft and consultation material are development evidence, not current normative requirements. The 2017 release and earlier advisory publications remain historical records and are not overwritten by the 2021 capture.

The Commission's current hospital assessment-outcomes page reports **151 actions across eight standards** (updated 14 October 2026). This matches the pinned PDF's action index and the existing edition-specific native rows. The earlier 148 figure is retained only as a historical reference, not the denominator for this source edition.

Sources: [NSQHS landing page](https://www.safetyandquality.gov.au/national-standards/nsqhs-standards), [second-edition publication page](https://www.safetyandquality.gov.au/resources/national-safety-and-quality-health-service-standards-second-edition), [assessment outcomes](https://www.safetyandquality.gov.au/accreditation/assessment-outcomes-data/assessment-outcomes-data-hospitals), [third-edition draft announcement](https://www.safetyandquality.gov.au/news-and-media/latest-news/have-your-say-draft-nsqhs-standards-third-edition).

## Source collection boundary

The source pass refreshed five official Commission resources: the NSQHS landing page, second-edition publication page, resource hub, advisory index and the 2021 PDF. Exact downloaded bytes and hashes are held privately in `OWNER_LOCAL_EVIDENCE`; the PDF hash matches the already retained canonical May 2021 capture. No new edition was found in this refresh.

The resource-hub parser observed 101 links / 85 unique official URLs. The existing EC/AC required cohort comprises 43 current hub entries: 22 advisories, 18 accreditation/assessment resources, and three core implementation/support publications. All 43 exact URLs were present in the refreshed hub. This is a reconciled selected cohort, not proof that all 85 links have been classified or acquired. The other 42 unique URLs still require explicit in-scope, conditional-support, or reasoned-exclusion disposition before claiming complete collection accounting. Existing unresolved EC collection entries and two inaccessible captures remain open; no capture failure is converted into an exclusion.

Classification boundary:

- **Current normative baseline:** the May 2021 second-edition standards PDF, including its eight standards and normative criteria/actions and their clauses/qualifiers.
- **Current supporting/assessment sources:** the 22 advisory publications, 18 assessment/accreditation resources, hospital guide, action workbook and 2025 addendum in the required cohort. These inform implementation or assessment and are not silently merged into the standard's action count.
- **Historical:** 2017 PDF and superseded/older advisory pages, retained as distinct source/capture records.
- **Development:** third-edition draft/consultation material, retained separately and not treated as an operative requirement.
- **Not yet classified:** 42 other current resource-hub URLs plus previously unresolved collection entries. The selected 43-source cohort must not be described as the whole support universe.

## Normative hierarchy inventory

The pinned PDF’s eight “Criteria” overview pages yield eight standards, 29 criteria headings, and 151 coded actions. Criterion headings are unnumbered in this edition; the 29 source segments are enumerated by standard/order and exact locators in the AC-04 ledger.

The retained source inventory accounts for eight standards, 29 criteria and 151 actions. Publisher headings and wording remain in the retained source; consult the public publication links above.

“Reprocessing reusable equipment and devices” and “Antimicrobial stewardship” are
action-group headings under Standard 3’s second criterion, not separate criteria.
The earlier count of 31 conflated these two headings with the overview criteria.
The 148-action figure remains only a historical comparator; the pinned edition
contains 151 coded actions.

The prior private candidate ledger is an extraction artifact, not an accepted
normative register. Its 151 action identities and 281 line-start clause leads were
reconciled against the PDF’s word geometry in the [AC-04 normative reconciliation](nsqhs-normative-reconciliation-20261025.md). All 281 prior leads match their source lines; the independent source scan finds 336 lettered clauses, including 55 opening clauses missed by the earlier extraction. The action-body boundaries, clause order, 9 nested list items, notes, 40 action-table page headers and page coverage are recorded bidirectionally there. No source prose was copied into the new ledger.

## Native storage and navigation qualification

A fresh, read-only, double read of the exact bound SharePoint Framework Editions and Standard Requirements lists completed on 25 October 2026. Both result sets were stable and complete with no continuation link. It found 2 framework editions, 162 requirement rows overall and 159 rows for `nsqhs-2-2021` (8 standard headings and 151 actions). All selected action keys/codes/edition joins match the pinned source index. Native writes: zero.

The requirement list exposes 92 fields and two views, “All Items” and “Review register.” The native field contract still has these blockers to complete storage/navigation:

- no 29 criterion records in the selected edition;
- the existing `RequirementKind` choices are Standard/Criterion/Action only, and no subclause representation has been qualified;
- `RequirementCode` is required text, which cannot faithfully represent an unnumbered source criterion or subclause without fabricating a publisher code;
- `RequirementText` on existing action records is an index summary, not full normative text;
- no verified source-capture URL/hash/version fields or page/section navigation were present in the selected field contract;
- the two views were read back as definitions only; no operator navigation, link access, indexed query, or reverse source-to-record experience has been exercised.

Therefore native storage is qualified for **identity and existing action-index joins only**. Native requirement population, source navigation, full hierarchy navigation, replay, human-edit conflict, access, scale/pagination and isolated recovery are not qualified. No schema or records were changed because the complete source ledger and compatible optional-code/subclause design are prerequisites; this avoids populating a knowingly partial register or writing synthetic codes. The exact fresh private readbacks are in `OWNER_LOCAL_EVIDENCE`.

## Remaining acceptance work

1. AC-03: Account for every resource-hub and previously unresolved collection entry with a reasoned scope disposition and required capture receipt; resolve inaccessible entries or retain them as explicit failed requirements.
2. AC-04 is complete for the pinned normative source; see the source-to-record and record-to-source ledgers in the dated reconciliation.
3. AC-05: Prepare a minimal additive native migration with stable local keys, optional publisher codes, supported node kinds and exact capture/page references; preserve all current keys, summaries and human edits.
4. AC-05: Exercise bounded writes, exact readback, zero-duplicate replay, conditional conflict handling, forward/reverse views, indexed pagination, ACL-safe links and isolated recovery.

AC-03 and AC-05 remain open. AC-04 source-segment accounting is complete for the
pinned May 2021 normative standard. This source baseline does not determine local
clinical applicability, readiness or accreditation acceptance.

## Later same-day source-collection refresh

The source-count paragraph above records the earlier 25 October snapshot. It is superseded for current collection accounting by the [dated source collection reconciliation](nsqhs-source-collection-reconciliation-20261025.md), which reconciles all 103 current hub occurrences/87 unique URLs and all 81 frozen unresolved inventory entries. AC-03 source-accounting is complete against that derived manifest. The on-demand FS-04 acquisition workflow remains separately open; this refresh does not claim it acquired the full cohort.
