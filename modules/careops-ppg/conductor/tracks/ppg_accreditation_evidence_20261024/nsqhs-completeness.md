# NSQHS acquisition and requirement completeness

## Current scoped status — 25 October 2026

The pinned May 2021 source and normative ledger gates are complete for their
specified cohort. AC-03 accounts for the frozen source inventory and dispositions;
AC-04 reconciles 8 standards, 29 criteria, 151 actions, 336 lettered clauses and
9 nested items against all 92 source pages; AC-05 read back the 533-node native
register, source locators and bidirectional navigation. See [collection
reconciliation](../../../docs/nsqhs-source-collection-reconciliation-20261025.md),
[normative reconciliation](../../../docs/nsqhs-normative-reconciliation-20261025.md),
and [native register population](../../../docs/nsqhs-native-register-population-20261025.md).
These are edition/cohort-specific results, not a claim that every publisher page
or every future edition has been captured. AC-06/07 workflow change/snapshot,
AC-09 full source-history recovery and AC-16 integrated acceptance remain open.

NSQHS is the first full implementation; a one-publication flow pilot is only the
acquisition capability proof. Completion below is a separate, dated corpus outcome.

## Source baseline and manifest

At implementation recheck the Commission's [NSQHS landing page](https://www.safetyandquality.gov.au/national-standards/nsqhs-standards),
[second-edition publication](https://www.safetyandquality.gov.au/resources/national-safety-and-quality-health-service-standards-second-edition),
[resource hub](https://www.safetyandquality.gov.au/national-standards/nsqhs-standards/resource-hub),
[advisories](https://www.safetyandquality.gov.au/accreditation/advisories) and
[third-edition development](https://www.safetyandquality.gov.au/national-standards/third-edition-engagement-hub).
The current planning baseline is second edition updated May 2021; refresh authority
and effective status before selecting an operational baseline. Third-edition/draft
material and historical editions stay separate. RSS is a discovery signal, not a
complete inventory. Inspect required sitemap pages and authoritative collection pages.

EC owns one dated inventory: each candidate has source URL, publisher, role,
edition/status evidence, applicability scope, priority, required-capture flag,
inclusion/exclusion reason and disposition. Classify normative standards, applicable
advisories/assessment requirements, supporting guides/tools, historical copies and
future drafts separately. Record traversal/pagination, redirects, inaccessible
items and unresolved classification. Do not call all publisher web content required.
The first cohort includes the normative publication and all identified mandatory
material applicable to the selected hospital/service scope; guides/tools are an
explicitly enumerated supporting cohort. No silent exclusions to reach completion.

## Complete normative hierarchy

AC imports all eight second-edition standards and every criterion, action and
normative subclause/qualifier from the selected source. Include action groups as
structural nodes if needed; do not invent criteria/codes. Reconcile the commonly
published 148-action baseline against the actual selected edition: the verified
source-derived inventory is the denominator, not a hard-coded count. A discrepancy
is investigated and retained rather than forced to fit. Record counts per kind and
standard, original order and exact source locators. Referenced tables/notes that
qualify obligations must be represented or explicitly linked and accounted for.

Produce a coverage ledger from every source section/action/bullet to a requirement
or documented non-normative exclusion. Existing topic summaries and heading seeds
are reused as identities where compatible, but do not establish full coverage.
Compare source-to-record and record-to-source; detect omissions, duplicate codes,
orphan/cross-edition parents, altered text, truncation and accidental draft mixing.
Every required normative segment needs a verified source binding. Validate every
item structurally; inspect all extraction anomalies and source parity, using
independent source enumeration rather than importer counts alone.

## Acceptance denominators (reported separately)

| Measure | Completion evidence |
|---|---|
| Inventory accounting | Every entry in dated selected official collections included, excluded with reason, or unresolved; unresolved required scope prevents complete claim |
| Required capture coverage | Every required publication/edition/representation stored and downloaded with byte/hash parity; access/extraction failures remain open |
| Normative requirement coverage | Every normative node/segment accounted for with full text or a recorded rights limitation; missing required text prevents full-content claim |
| Source linkage | Every requirement navigates to exact retained source version and locator |
| Native population | Expected vs actual keys/fields/counts reconcile; unchanged replay creates no duplicates; human corrections survive |
| Maintenance/recovery | Source changes create review leads, outages show stale state, prior baseline remains; isolated export/reconstruction preserves keys, bytes and links |
| Accreditation readiness | Separate human assessment by cycle/scope; never inferred from any of the above |

FS owns standard-only acquisition and maintenance mechanisms; EC owns corpus,
editions and captures; AC owns granular requirement completeness and assessment
consumption. CLI/manual captures may advance the corpus while a cloud adapter is
held, but native flow acceptance remains open. No premium/Copilot substitution.
