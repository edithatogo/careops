# NSQHS source collection reconciliation — 25 October 2026

This is a dated evidence review; observations describe the recorded checkpoint and do not establish current native state or full-track acceptance.

## Result and boundary

The current Commission NSQHS resource hub and every row in the frozen T1 unresolved inventory now have a derived, occurrence-preserving disposition. Required capture accounting is complete for the selected 2021 normative/accreditation source cohort. This closes the source-accounting slice of AC-03; it does not claim that the separate FS-04 on-demand flow acquired the cohort, nor does it close AC-04, AC-05 or AC-16 beyond their separately recorded states.

The source snapshot is the [Commission NSQHS resource hub](https://www.safetyandquality.gov.au/national-standards/nsqhs-standards/resource-hub), last updated 29 April 2026. Its captured HTML is 388,778 bytes, SHA-256 `e6a5a9bb4f5e6d6adaf41200a80511d01a25164323f02568f395a18d0c79037f`. The parser retained all 103 main-scope link occurrences in order and resolved 87 unique URLs. Four duplicate-URL groups remain as separate occurrence identities. Of the 87 URLs, 80 are Commission publication candidates, three navigation/framework landing pages, one fragment control, one dynamic literature-search channel, one contact link and one feedback endpoint.

The 80 publication candidates are disposed as 43 selected required publication pages, one normative-standard landing page, and 36 supplementary pages retained outside the selected required core. All 43 required publication pages returned HTTP 200 and their local byte length and SHA-256 match their receipts. The 36 supplementary pages also returned HTTP 200 and have local hash-verified page captures; their attached originals are not designated as required captures in the frozen cohort.

## Previously unresolved inventory

The frozen T1 manifest remains unchanged (180 total entries, 81 previously unresolved). A derived crosswalk contains all 81 exact inventory IDs, URLs, labels, original source locator, proposal match, disposition rationale, edition/publication identity, current hub occurrence links and capture state. The derived dispositions are:

| Disposition | Rows |
|---|---:|
| Non-publication/navigation/search/control routes | 4 |
| NSQHS or cross-scope supplementary material retained outside the required core | 40 |
| Other-framework items retained in the wider catalogue backlog | 37 |

The source-page tranche contains 77 attempts: 75 HTTP 200 captures with verified local hashes and two HTTP 403 responses for filtered-search routes. Those two routes are retained as held search locators, not treated as required-document failures. No required publication capture failed. Nine legacy selection reasons were resolved, and the four alias groups were preserved rather than merged. The broader framework identities and support-page locators remain available for future work.

## Required captures and version distinctions

The frozen selected-publication page denominator is 43/43. The native required-capture denominator is 65/65: 43 HTML pages and 22 PDFs. A fresh Microsoft 365 CLI readback of every required native file confirmed exact bytes and lengths against the pins; a separate readback confirmed the current SharePoint file-history labels match the prior native pins (65/65, each `1.0`). The 21 PDF links from selected publication pages all resolve to retained required native PDF captures. The second-edition normative landing page links to both the May 2021 updated source and the historical November 2017 release; both exact captures remain distinct.

Five current HTML page captures have raw hashes different from their corresponding previously stored native HTML captures. For all five, normalized visible text and the complete parsed link sequence match. The raw local captures and native file bytes remain separate; nothing was overwritten. This is a representation difference, not evidence of a new publication edition or a SharePoint file-history change.

The existing `edition:nsqhs-2-2021` identity and May 2021 PDF remain authoritative. Advisory number/publication identity, hub and page “last updated” assertions, attached-PDF title/date assertions, acquisition time, SHA-256 and native file-history version are retained as separate facts. A page-update assertion does not create an `EditionKey`; no edition identity has been fabricated for the 43 publication records that lacked one in the frozen contract. The 2017 release and third-edition development material remain separate historical/development identities.

## Reproducible private evidence

The detailed derived manifest is `.local/nsqhs-ac03-reconciliation-20261025-v2/source-disposition-manifest-v2.json` (SHA-256 `b98aecbd8f95f6ed53ce54037dbe16a3216057779732e844e6a4f0915cd6ceae`). It contains occurrence-level hub provenance, the 81-row inventory crosswalk, 77 source-page attempt receipts, metadata-only PDF identity/date assertions and all required-capture accounting. The frozen inputs and exact source/capture receipt hashes are embedded in that manifest. It copies no normative source prose. Private evidence retains restrictive local permissions.

The derived reconciliation does not rewrite the frozen T1 manifest, source contract or SharePoint catalogue rows. The earlier 25 October baseline report records its earlier 101-link/85-URL snapshot; this refresh supersedes that snapshot for current hub coverage only. It does not supersede the frozen source cohort or change source/edition keys. FS-04’s native acquisition, integrated association, replay and recovery checks remain separate open work.
