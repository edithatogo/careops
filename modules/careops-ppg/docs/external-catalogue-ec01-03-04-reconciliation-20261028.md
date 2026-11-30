# EC-01 / EC-03 / EC-04 — source and reference reconciliation, 28 October 2026

Completed an evidence-only follow-up for T1-NSQHS. The accepted T1 metadata,
69-target acquisition, recovery and N16 delivery remain complete. Parent EC-01,
EC-03 and EC-04 remain partial for their wider commissioned scope. The full track
is not eligible for archival; no later tranche was started or scope removed.

## Verified work

| Task | Result |
| --- | --- |
| EC-01 | Re-fetched the three selected official index pages through the existing public CLI route. Each returned HTTP 200 at the exact URL, with timestamp, response headers, byte count, hash and retained HTML. All 315 main-region anchors are accounted: 271 link leads and 44 navigation/sharing/feedback controls. No pagination was exposed by the checked selectors. This is a dated selected-page snapshot, not proof of the complete NSQHS required-source universe. |
| EC-01 inventory | A new 248-row overlay joins every frozen inventory/supplementary row to current exact index observations and retains row-specific gaps and existing owner/input fields. The frozen 180 entries remain 76 included, 23 excluded and 81 unresolved. All 81 no-retrieval decisions and all 149 conservative flags remain unchanged. |
| EC-03 | All 76 retained metadata candidates are preserved, with additive field-level index-label/link/heading observations and exact page/hash/time provenance. Nine unlinked labels are again observed in the publisher's “Rescinded advisories” section. This does not invent corresponding publication identities, bind editions or change native status. Fields requiring other source evidence remain unknown. |
| EC-03 supplementary observations | Ten of the 68 existing supplementary observations point only to navigation, same-page sharing controls or feedback. The overlay explicitly identifies these non-publication controls. Original rows, no-retrieval flags, membership and human decisions are preserved; ten observations are not silently deleted from the denominator. The other 58 observations are not thereby accepted as publications. |
| EC-04 | Fresh native exports exactly match the prior N16 source export. All 299 direct and 308 broader retained spans bind to current Reference records, with four prior additional spans separately counted: 611 total. The 25 unresolved direct occurrences and all 308 broader candidates retain their dispositions. Hashes, source versions, document identities, offsets and literals are checked against retained occurrence evidence for the unresolved/broader cohorts. Unchanged full native rows permit reuse of the prior 274 publication-only checks. All 103 resolutions remain Proposed; none is promoted. |

All 81 held rows have exact URL observations somewhere in these three pages;
77 have a non-control link observation. Four appear only through controls/navigation.
Neither number establishes publication identity or resolves the held rows. The
older 37-of-81 observation used two different selected pages and a non-navigation
filter; these counts must not be presented as 44 newly resolved identities.

## Sources and baseline changes

The selected pages are the Commission's [NSQHS resource hub](https://www.safetyandquality.gov.au/national-standards/nsqhs-standards/resource-hub),
[advisories index](https://www.safetyandquality.gov.au/accreditation/advisories),
and linked [summary index](https://www.safetyandquality.gov.au/national-standards/nsqhs-standards/resource-hub/summary-advisories-fact-sheets-and-guides).

Compared with the retained 27 October versions, one page has changed bytes;
none has added or missing main-anchor observations under the current parser.
The changed bytes remain an observation, not a new edition or status change.
Previous snapshots/baselines were not overwritten or advanced. No publisher-wide
resource total or authoritative complete required-source boundary is established.

## Remaining inputs and sequencing

| Task / scope | Exact remaining input or operation | Existing responsible role |
| --- | --- | --- |
| EC-01, wider T1 | A defensible dated wider collection/required-source membership and inclusion rules beyond the accepted cohort; reconcile held/unlinked entries against qualified publisher metadata or supplied identity/scope evidence. All 81 remain no-retrieval. Visible index links alone cannot supply the missing identity/representation decisions. | Existing source/catalogue integration owner with accreditation source-consumer owner |
| EC-03, held/unlinked metadata | Qualified field evidence for unsupported publication identities and any newly selected entries. The nine publisher-listed unlinked labels still lack qualified publication/capture bindings. Null/unverified editions remain supported and are not edition-only blockers. | Existing source/catalogue identity owner |
| EC-04, T1 | No missing technical disposition in the current retained cohort. Preserve the 25 unresolved references, 308 unaccepted candidates and 103 Proposed resolutions. The dated 155 text gaps remain explicit unsearched upstream scope; this pass does not commission retrieval or policy review. | Existing reference/catalogue owner |
| EC-01/03/04, later families | Freeze the dated T2 Queensland Health HHS-directive manifest, then bounded T3 other-QH and T4 Ahpra/Board manifests in the recorded order. Establish their metadata and retained-reference denominators before collection/matching. These are unfinished commissioned families in this same track. | Existing source/catalogue integration owner |
| Whole-track gate | Deliver each commissioned tranche's metadata, selected acquisition, maintenance and recovery, then reassess EC-10. This pass completes neither EC-05–EC-10 for later families nor the entire track. | Existing track/native owners |

Unresolved references, unknown editions and unperformed clinical decisions are
supported states. They must not be recast as a requirement to review local
policies, accept Proposed resolutions or retrieve the protected originals.

## Verification, review and evidence

Repo-local `.local/external-catalogue-20261024/profile-v2/bin/python` was verified
as Python 3.15.1 with the existing catalogue dependencies. The default `.venv`
lacks Beautiful Soup; it was not modified. Eleven new fictional/private audit
checks and 31 existing catalogue/coverage/reconciliation checks pass. These are
targeted local checks, not hosted CI or whole-repository acceptance.

Private evidence directory: `.local/ec01-03-04-source-reconciliation-20261028-v1/`.
The final outputs are under `reconciled-v3/`; earlier v1/v2 outputs are retained.
The directory contains index HTTP receipts/raw pages, current source/recovery
exports, 248-row source overlay, 76-candidate metadata overlay, 607-span reference
crosswalk plus four extra keys, baseline comparison, tests and a hash manifest.

Native writes: zero. Original-document requests: zero. Local policy documents
read: zero. Authentication reset/transfer, flow runs, subscriptions, schedules,
email/notifications, permission changes and clinical decisions: none.

[Conductor review and applied fixes](../conductor/tracks/ppg_external_publication_catalogue_20261024/ec01-03-04-review-20261028.md).
