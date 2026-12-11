# Clinical Care Standard selection candidate — 26 October 2026

> Retained technical design and dated observations: present-tense source, native and acceptance claims below refer to the recorded checkpoints. Use current track plans for later technical dispositions; other-person testing is roadmap work. No clinical applicability or current-source authority is established. Exact originals and private operational evidence are preserved separately.

## Decision prepared for AC-17

**Selected candidate:** Australian Commission on Safety and Quality in Health Care (ACSQHC), *Stroke Clinical Care Standard*, June 2026 (ISBN 978-1-923353-41-1). The Commission released the updated standard on 11 June 2026; it replaces the 2019 *Acute Stroke Clinical Care Standard*. Selection is prepared, but AC-17 remains dependent on AC-16 acceptance and is not yet closed.

**Why this example:** it is the latest published standard shown in the current Commission catalogue, and its official resource page exposes the full standard as both PDF and DOCX. It provides a useful structural contrast with NSQHS: eight numbered quality statements, audience-specific explanation for patients, clinicians and healthcare services, plus quality-improvement indicators whose applicability is differentiated by setting. It has a defined clinical scope and explicitly says not every statement applies to every service. This makes it a suitable test of scheme-specific hierarchy and applicability without inventing an accreditation cycle.

The Commission describes Clinical Care Standards as quality-improvement guidance, distinguishes them from the minimum performance expectations in NSQHS, and says its indicators have no benchmarks and need not all be used. Therefore this example will not translate indicators into mandatory requirements, targets, ratings, or accreditation outcomes. The official page identifies the adult stroke care scope and exclusions; any later example remains fictional/non-personal and does not assert the local site applicability.

## Source and capture manifest

Local acquisition and locator evidence is now recorded in the [source ledger](../config/accreditation-stroke-source-ledger-v1.json). It references 78 hash-verified files retained in the ignored directory `OWNER_LOCAL_EVIDENCE`, including current source pages, the 2026 PDF and DOCX, 25 current METEOR definitions, support assets, archived 2015/2019 standard PDFs, the 2019 indicator set and 17 prior definitions. The local keys in that ledger are proposed reconciliation identities only. No SharePoint capture or requirement records were written, and the local captures are not a native recovery package.

The source-completeness claim remains **false** while METEOR item-level edition lineage remains unresolved. The current 2026 indicator set (817660) explicitly lists the 2019 set (719072) as superseded. The retained set pages enumerate 25 current and 17 prior definitions; all 42 individual item captures are present and hash-verified. A source review found no item-level relational-attribute section on any of those item pages. Fourteen legacy codes recur in the current set, three (5d, 5e, 6b) have no same-code current entry, and the current set adds eleven codes. These are inventory comparisons, not item aliases or successor links: code 2b, for example, denotes endovascular thrombectomy in the 2019 set but a time-to-intravenous-thrombolysis measure in 2026. The code comparison is preserved in `OWNER_LOCAL_EVIDENCE`; it does not establish semantic equivalence or item revision sequences. The public API is free; access requires a natural-person account, API registration and approval, then subscription/key generation. No account or request was created. The live publisher URLs for the 2015 and 2019 PDFs returned 404, so those originals were retained from timestamped Internet Archive captures. The PDF bibliography is now accounted for as 49 references (7 Commission-issued and 42 third-party) with source-page locators and private citation hashes. The underlying third-party works remain reference-only; their bodies are not acquired or counted as Commission-issued source content.

| Role | Official source and locator | Required handling in AC-18 |
|---|---|---|
| Current catalogue | [Clinical Care Standards catalogue](https://www.safetyandquality.gov.au/clinical-care-standards), entry “Stroke Clinical Care Standard” | Capture catalogue occurrence, page version/date, and selected entry locator. Confirm it remains published/current at acquisition. |
| Standard landing page | [Stroke Clinical Care Standard](https://www.safetyandquality.gov.au/clinical-care-standards/stroke) | Capture page and its publication/update notice, scope/exclusions, eight-statement list, indicator list, settings/applicability guidance, implementation-resource links, and copyright notice. |
| Canonical publication record | [Stroke Clinical Care Standard (2026)](https://www.safetyandquality.gov.au/resources/stroke-clinical-care-standard-2026) | Capture resource metadata, publication year 2026, resource type Standard, accessibility statement, licence notice, and both offered file variants. |
| Normative/primary full text | [June 2026 PDF](https://www.safetyandquality.gov.au/sites/default/files/2026-06/stroke-clinical-care-standard-2026.PDF), 66 pages | Retain the original bytes and hash; record printed page and PDF page for each statement, indicator, applicability qualifier, structural heading, and change note. The published structure includes 8 quality statements; indicator leads appear on printed pages 3–6 (PDF pages 6–9). |
| Accessible/editable variant | DOCX linked from the canonical publication record above | Captured from the Commission resource page as a 2026 publication file (SHA-256 `dd00c3804c3d29a1412f6dd9b439d4ccf8ef0108c906966b224221819054a77b`); it is not a separate edition. Eight exact statement callouts match. The earlier paragraph audit recorded 582 exact matches, 107 short fragments and five longer nonexact paragraphs. The five longer cases now have PDF page locators; four are attributable to hyphenation/line-wrap extraction and one to reference-list layout extraction. Exact representation parity remains unresolved because PDF page 66 text extraction and copyright year differ from the DOCX. See the dated recheck below; the DOCX is not treated as equivalent text. |
| Indicator definition authority | AIHW METEOR, aggregate reference [817660](https://meteor.aihw.gov.au/content/817660), plus the individual METEOR links shown beside each indicator on the Commission page | Enumerate all indicator codes and resolve every individual definition, version, numerator/denominator, setting, and effective/current metadata. The publication exposes 25 indicator leads (1a–1b; 2a–2h; 3a–3d; 4a–4e; 5a–5c; 6a; 7a; 8a); 25/25 must reconcile before claiming source completeness. METEOR definitions are separate captures and editions. |
| Commission implementation material and cited works | Resource Hub and “Implementation resources” sections of the [Stroke standard page](https://www.safetyandquality.gov.au/clinical-care-standards/stroke), plus the Standard bibliography | Commission-produced supporting items have separate captures and dispositions. All 49 bibliography entries are accounted for by reference number and PDF/printed-page locator. The 42 third-party works remain citation-only and are not Commission-issued requirements; no third-party publication body is represented as captured. |
| Superseded edition / change comparison | Commission’s notice on the [current Stroke page](https://www.safetyandquality.gov.au/clinical-care-standards/stroke) and Appendix “Updates in the 2026 Standard” in the PDF, printed pp. 49–52 | Resolve the official 2019 source capture and compare editions. Preserve the prior edition and its identity; record title change, added follow-up statement, scope changes and indicator retirements/revisions without overwriting the 2019 edition. |

## Comparison and intended model

The NSQHS ledger is structured as standards → criteria → actions → clauses/subclauses. The selected Clinical Care Standard is structured around quality statements and indicator definitions, with audience-specific explanatory sections and setting-specific applicability. The second example should therefore use a distinct scheme configuration and source-node kinds for statement and indicator, preserving the Commission’s source identifiers and order. Keep statement-to-indicator associations separate from evidence mappings. Do not force indicators into NSQHS action/criterion fields or copy their content into synthetic NSQHS nodes.

Before any shared-schema change, AC-18/19 must show whether the existing generic requirement identity, parent relationship, source locator, edition and kind fields already represent these nodes. Prefer configuration/adapters if they do. Any gap must be demonstrated with a source-backed counterexample and compatibility-tested against the NSQHS register. Store concise descriptive summaries separately from verbatim source text. The publication identifies its material as CC BY-NC-ND 4.0, subject to third-party material and its reproduction terms; record attribution and rights metadata and do not create modified or redistributed source text without the necessary permission.

## Bounded proof cohort

The planned AC-18/19 cohort is a source-structure-only, non-personal fixture:

- expected top-level quality statement nodes: **8**;
- expected indicator definition leads: **25**, with all individual METEOR definitions resolved and edition-identified;
- expected patient/service records: **0**; no patient data or live service case;
- accreditation cycle, accreditor and award fields: **absent**;
- exclusions: clinical judgment, service applicability decisions, targets, performance ratings, evidence sufficiency conclusions and operational readiness.

Counts are reconciliation expectations, not a completeness proof. AC-18 must reconcile source order, each full-text segment, all linked definitions, supporting material dispositions, capture identities, edition/version and hashes. Any unresolved segment or unavailable required capture keeps completeness false.

## Evidence checked on 26 October 2026

- The Commission catalogue listed Stroke among published standards and Osteoporosis separately as in development.
- The current Stroke page says the update was released 11 June 2026, replaces the 2019 Acute Stroke standard, has eight quality statements and includes indicators.
- The resource page provides PDF and DOCX formats; the PDF is 66 pages and its contents pages enumerate all eight statements.
- The PDF identifies the 2026 publication, ISBN, scope, exclusions, source structure, and CC BY-NC-ND 4.0 terms. It distinguishes indicators as quality-improvement support and directs users to METEOR definitions.
- The PDF has SHA-256 `1c14af6b978d61c259b1708f964a7048e1e51fb9094bbfd9ba899ada046b9945` (2,195,414 bytes; 66 pages). Its eight statement locators are PDF pages 23, 27, 32, 36, 40, 43, 47 and 50, corresponding to printed pages 19, 23, 28, 32, 36, 39, 43 and 46. The ledger contains source-order entries and reverse capture/page references without duplicating the full statement text.
- The current METEOR set `817660` and 25 linked public definition pages reconcile to the 25 indicator codes in the Commission page. The ledger records each code, METEOR ID, source URL, current registration, local capture path and SHA-256. This establishes current public-page identity only; it does not resolve each record's historical version sequence.
- The 2019 set `719072` and 17 linked definitions were retained as a separate historical identity. The 2015 and 2019 standard PDFs were captured from timestamped Internet Archive snapshots of Commission-hosted source URLs after the live origins returned 404; provenance remains distinct from a live-origin capture.
- Support dispositions distinguish audience and applicability materials, provenance/evidence context, promotional/example material, historical editions and third-party dependencies. Third-party guidelines/tools are not represented as Commission-issued requirement nodes.
- The source PDF bibliography contains references 1–49 on PDF pages 61–63 (printed pages 57–59). All 49 numbers are present once and in order: 7 cite Commission-issued material and 42 cite third parties. Private receipt `OWNER_LOCAL_EVIDENCE` stores each number, locator, citation hash and role without copying citation text. The 42 external works are retained as reference-only dependencies; their full text, edition currency and rights are not claimed. They are excluded from the Commission-issued requirement/source corpus unless a later scoped workflow requires one as evidence.
- A fresh read of `PPG External Publications` on 26 October returned 548 items and zero matches for `stroke`; no native catalogue write was made. AC-16 remains open, so this does not authorize AC-18 population.
- Private local receipt paths are ignored and are not part of a SharePoint archive or verified recovery package. The source-history and representation limits above keep source completeness false.



## METEOR history-model follow-up — 26 October 2026

The official [METEOR FAQ](https://meteor.aihw.gov.au/content/748428) explains that
older metadata records remain available and are connected by superseded-item
relationships rather than sequential versions. The captured [2026 Stroke indicator
set](https://meteor.aihw.gov.au/content/817660) directly supersedes the separate
[2019 set](https://meteor.aihw.gov.au/content/719072). The sets enumerate 25 current
and 17 prior indicator definitions. Current individual items are registered as
Standard on 10 June 2026; the sampled 2019 item remains Qualified from September
2019. This evidence establishes set-level history and distinct item identities;
it does not establish a one-to-one or one-to-many relation for every current/prior
indicator pair. The 25 current item pages do not expose full revision sequences.

The official [METEOR API endpoint inventory](https://meteor.aihw.gov.au/content/811645) lists published-item search and GET-by-ID operations; it does not list an item revision-history endpoint. The API is free but access requires a natural-person account, approval, and key generation, as described in the [API guide](https://meteor.aihw.gov.au/content/811642) and [terms](https://meteor.aihw.gov.au/content/811652). An account request was not created because no API history endpoint is documented and it would not remove the need to establish item-level source relationships from publisher evidence.
A further 27 October check fetched the standard (non-print) HTML pages for all 25 current indicator IDs (817898 through 817964, as listed in the set). All 25 returned HTTP 200; none exposed a `Relational Attributes` heading or predecessor/supersession text. The private capture receipt and an independent hash/inventory audit are `OWNER_LOCAL_EVIDENCE` and `OWNER_LOCAL_EVIDENCE` (25/25 exact IDs, bytes and SHA-256 verified, zero issues).

The public OpenAPI file was also fetched and hashed on 27 October (private receipt `OWNER_LOCAL_EVIDENCE`). It documents GET-by-ID and search for Indicators/IndicatorSets, no history/revision path, and an Indicator response schema with `versionId` plus `links` whose `ResourceLink` shape includes `rel` and `entityId`. Thus the API may expose item-level relationship/version evidence not rendered on the HTML pages, but it does not document an endpoint for enumerating an item's revision sequence. The API endpoint documentation also exposes `fromRevisionDateUtc` and `toRevisionDateUtc` search filters; the API guide defines these as last-modified date filters and cautions they may not equal a registration-status change. The credential-gated API has not been queried because account registration and approval are required and no account request was made. Its links/versionId remain an unexamined possible source for item lineage. Therefore current/prior item crosswalk and revision sequence are still unresolved, and source completeness remains false.

A 27 October recheck fetched the standard HTML page (not the print view) for all 17 retained 2019 indicator IDs. All 17 returned HTTP 200; none contained a `Relational Attributes` heading or a superseded-item reference. All 17 retained ledger rows record METEOR's publisher `registrationStatus` as `Qualified`, not `Superseded`. That is a registry-status assertion, not a local source-capture quality label, proof of item lineage, or a crosswalk to the 25 current indicators. It is consistent with METEOR's FAQ that predecessor/replacement links are shown for superseded items, but it still does not establish a one-to-one or one-to-many crosswalk. Raw responses and hashes are preserved under `OWNER_LOCAL_EVIDENCE`; the 17-row response receipt is `OWNER_LOCAL_EVIDENCE`; a Python 3.15.1 integrity audit verified all 17 paths and SHA-256 values with zero issues at `OWNER_LOCAL_EVIDENCE`.

A further 27 October 12:45 UTC check fetched the publisher's generated Technical PDF view for all 25 current and 17 prior METEOR item IDs. All 42 returned HTTP 200. The extracted text was searched for relational attributes, supersession, predecessor/successor, replacement, and revision/version-history terms; none matched. The private TSV receipt records each ID, response code, generated-PDF byte count and SHA-256 at `OWNER_LOCAL_EVIDENCE`. PDF bodies were not added to the project capture ledger. This extends the public-page check to the Technical PDF representation, but still cannot establish item-level relationships or revision sequence from API-only fields.

The [AIHW METEOR API User Guide](https://meteor.aihw.gov.au/content/811642) says access requires an account registered and approved for API access, an API subscription, and per-call HMAC authentication; the [endpoint inventory](https://meteor.aihw.gov.au/content/811645) lists public Indicator GET/search routes but no history route. The current OpenAPI schema recorded in the private receipt exposes `versionId` and `links` on Indicator responses, so a qualified API response could supply link evidence even though no revision-history endpoint is documented. No account, subscription or key was created. The current/prior item crosswalk and revision sequence remain unresolved; `sourceCompletenessClaim` stays false.


The API route is a free access path, not a paid-subscription blocker. It remains
unpursued because registration and approval require a natural person and may
require organizational representation; no user-owned account request or API key
was created.

The [METEOR API guide](https://meteor.aihw.gov.au/content/811642) states the API
and its access steps are free. Access still requires a natural-person METEOR
account, API registration and approval, then API subscription/key generation;
the [terms](https://meteor.aihw.gov.au/content/811652) require a human applicant,
and the [getting-started guide](https://meteor.aihw.gov.au/content/811643) says
approval may take several days. No account or request was created. Keep the
current and historical captures separate,
reconcile the 25-to-17 item-level relationships as source assertions where the
publisher exposes them, and leave source completeness false while that mapping,
PDF/DOCX paragraph parity, and other listed source gaps remain unresolved.


## PDF/DOCX representation recheck — 26 October 2026

The current Commission resource page lists both the PDF and DOCX as 2026
downloads. Re-fetching the exact links returned bytes identical to the retained
captures: PDF SHA-256 `1c14af6b978d61c259b1708f964a7048e1e51fb9094bbfd9ba899ada046b9945`
and DOCX SHA-256 `dd00c3804c3d29a1412f6dd9b439d4ccf8ef0108c906966b224221819054a77b`.
The PDF link is case-sensitive (`.PDF`); a lowercase `.pdf` request returned 404
and was not treated as source evidence.

The five longer paragraph differences have locators: DOCX paragraph 236 maps to
PDF page 17; paragraph 313 to pages 23–24; paragraph 443 to page 36; paragraph
577 to page 47; and paragraph 681 to page 62. Four cases reflect hyphenation or
line-wrap tokenization in PDF extraction. The reference-list paragraph has complete
word-token coverage in source order on page 62 after layout tokenization. This
verifies those five paragraphs’ words, not character-level or visual parity.

A separate residual discrepancy remains on PDF page 66. The extracted PDF text
layer includes a Colonoscopy Clinical Care Standard title, although the rendered
page shows no such visible title. Its footer carries 2026; the DOCX body text
projection contains a repeated contact/copyright block carrying 2025. A local LibreOffice 26.8.0.3 render of the current publisher DOCX has 68 pages
and ends on printed page 64 with the same plain Stroke-branded back-cover design,
with 2025 in the footer. The PDF has 66 pages and ends on printed page 62 with
that back-cover design and 2026 in the footer. Both rendered final pages show no
title, but PDF text extraction still contains the unrelated title. These are
format-level differences within the same June 2026 edition: the Commission resource
page offers both formats under one 2026 Standard record. Preserve separate PDF and
DOCX capture identities; do not infer a second edition or supersession. Do not treat
the formats as equivalent based on matching visible cover art. The exact publisher re-fetch
confirms these differences are in the current source files, not a local transfer
change. Preserve both source files and their hashes. Do not claim representation
parity or source completeness until the publisher resolves this discrepancy and
the other ledger gaps are closed. The private byte and locator receipt is
`OWNER_LOCAL_EVIDENCE`.

A separate locator triage compared 107 DOCX paragraphs with fewer than four
tokens against PDF page text using normalized whole-token matching. Initially,
29 had one page candidate, 77 matched multiple pages, and one had no match.
Bounding by adjacent uniquely matched longer paragraphs in DOCX order yielded
99 single-page candidates. A stricter token-position pass between the nearest
globally unique longer-paragraph anchors yields 96 unique position candidates,
10 with multiple positions, and one unmatched extraction. Rendered-page and
section-context review then assigned page locators to those 11 rows: 25 and 32
to page 5; 247 to page 18; 276 to page 20; 297 to page 22; 345 to page 27; 431
and 436 to page 36; 565 to page 47; 716 to page 64; and 732 to page 65. The
paragraph 25 heading belongs to the synopsis on page 5, distinct from a similar
table-of-contents heading on page 4. Paragraph 297 is an anchored DOCX text box
whose Choice/Fallback content duplicates in extraction; the rendered page 22
shows one `Quality statements` divider heading. The rendered-page receipt records
the PDF and image hashes. These locators resolve page ambiguity but do not prove
full paragraph or visual parity. The raw, page-bounded, position-bounded and
manual-reconciliation receipts are
`OWNER_LOCAL_EVIDENCE`,
`OWNER_LOCAL_EVIDENCE`,
`OWNER_LOCAL_EVIDENCE`,
and `OWNER_LOCAL_EVIDENCE`.
Short-paragraph page locators are now reconciled. The longer paragraph, source-history
gaps and final-page discrepancy still keep representation parity and source completeness open.

The final paragraph-accounting pass covers all 694 nonempty DOCX body paragraphs:
668 have a whitespace-normalized page-text match, 19 have ordered token-only
matches, five longer paragraphs are reconciled after hyphenation/layout
normalization, and the duplicated text-box heading is reconciled to page 22.
Paragraph 761 remains a specific PDF/DOCX mismatch: the extracted DOCX
Choice/Fallback text box duplicates a contact/copyright block dated 2025, while
the PDF back-cover block is dated 2026 and the PDF text layer includes an
unrelated `Colonoscopy Clinical Care Standard` title. The rendered PDF page shows
no such title. This accounts for the paragraph set but does not qualify the two
representations as equivalent. The private count-and-locator receipt is
`OWNER_LOCAL_EVIDENCE`.

## Local capture hash audit — 27 October 2026

A read-only audit under repo-local Python 3.15.1 rechecked every source-ledger
capture path against its stored byte count (where present) and SHA-256. All 78
receipt paths exist, are unique, and match; there were zero missing files or
hash/length mismatches. The private receipt is
`OWNER_LOCAL_EVIDENCE`.
This verifies local retention and transfer integrity only. The ledger still has
one unresolved source-completeness item, and its `sourceCompletenessClaim`
remains `false`; no requirement nodes or SharePoint records were written.

## Representation disposition — 27 October 2026

The Commission's [canonical 2026 resource record](https://www.safetyandquality.gov.au/resources/stroke-clinical-care-standard-2026)
lists both PDF and DOCX downloads under the same Stroke Clinical Care Standard
(2026) record. The exact current publisher links were re-fetched and matched the
retained PDF and DOCX hashes. The files therefore remain one June 2026 edition
with two distinct representation capture identities; no second edition or
supersession is inferred.

The comparison now accounts for all 694 nonempty DOCX paragraphs: 668 normalized
page-text matches, 19 ordered token-only matches, five hyphenation/layout
matches, one duplicated text-box heading, and one back-cover contact/copyright
block difference. The PDF page-66 text layer contains an unrelated Colonoscopy
title that is absent from the rendered page. The rendered back covers show 2026
in the PDF and 2025 in the DOCX. These differences are preserved as known
representation differences; they are not treated as missing normative body
segments. The eight quality statements and 25 current indicator definitions
remain linked to the source ledger. Full PDF/DOCX equivalence is **not** claimed,
and neither source file has been modified.

This disposition supersedes the earlier wording that publisher clarification
was required to classify the back-cover/text-layer difference. Bibliographic
accounting of all 49 PDF references is now complete; the underlying 42 third-party
works are explicitly reference-only and were not copied or claimed captured. The
remaining source gap is historical METEOR item revision evidence. The 2015/2019 publisher URLs remain unavailable, but both
required PDF captures have separately verified archive-origin CDX digests and
matching local SHA-256/byte lengths; no live-origin retrieval is claimed. Accordingly,
`sourceCompletenessClaim` remains `false`; no native records were written. The
machine-readable disposition is in
`config/accreditation-stroke-source-ledger-v1.json`.

A fresh official-page check still identifies the June 2026 Stroke Standard as
released on 11 June, with eight quality statements and the 2026 PDF/DOCX
published under the same Commission resource record. METEOR's current 817660
page still lists the current indicator set and its superseded-set relationship
to 719072. These current publisher pages do not resolve the retained-item
revision sequences, third-party reference coverage, or the PDF/DOCX back-cover
discrepancy. The historical 2015/2019 archive provenance is separately verified
below against the Internet Archive CDX records. See the [current Stroke page](https://www.safetyandquality.gov.au/clinical-care-standards/stroke),
[canonical publication record](https://www.safetyandquality.gov.au/resources/stroke-clinical-care-standard-2026),
and [2026 METEOR set](https://meteor.aihw.gov.au/content/817660).

## Exact current-source recheck — 27 October 2026

Using repo-local Python 3.15.1, I fetched the exact 29 ledger URLs for the
Commission catalogue page, Stroke landing page, canonical resource page, METEOR
indicator set 817660, and all 25 individual current indicator definitions. All
29 requests returned HTTP 200. Two responses were byte-identical to the prior
capture; 27 had raw-byte differences. Exact byte comparison after normalizing
only response-specific CSP nonce attributes and generated accordion DOM IDs
showed zero remaining differences across those 27 responses. The current
standard page, set membership, and individual definition content therefore
showed no content change in this recheck. The landing-page response carries a
27 October Last-Modified value; its differing bytes were generated accordion
IDs. New raw HTML response captures were preserved separately under
`OWNER_LOCAL_EVIDENCE`.
The full request, response hash, and normalization receipt is
`OWNER_LOCAL_EVIDENCE`;
the Python 3.15.1 integrity/semantic audit is
`OWNER_LOCAL_EVIDENCE`,
produced by the retained checker
`OWNER_LOCAL_EVIDENCE`.

This freshness check does not supply METEOR historical item revision sequences
or add third-party references to the selected Commission source scope. The
published PDF/DOCX back-cover differences have since been classified in the
representation disposition above; full equivalence remains unclaimed. A separate same-origin browser
capture rechecked the exact 2015 and 2019 Commission URLs and the candidate
alternate 2019 PDF URL on 27 October; all three returned HTTP 404 with redirects
rejected and response bodies discarded. The current Stroke landing-page capture
contains a link to the 2026 Standard and no 2015/2019 PDF links. The retained
Wayback PDFs remain byte-verified against their CDX rows; current live-origin
retrieval remains unavailable. The private raw and processed receipts are
`OWNER_LOCAL_EVIDENCE`.
The METEOR item-history gap remains visible; bibliography citations have been
accounted for as reference-only dependencies, and the historical PDFs have
verified archive-origin hashes but no current live-origin retrieval. Known
PDF/DOCX differences are classified and full equivalence remains unclaimed;
`sourceCompletenessClaim` remains `false`. No native records were written.

## Historical publisher URL recheck — 27 October 2026

The exact retained Commission URLs for the June 2015 and October 2019 PDFs and
two candidate alternate 2019 Commission URLs were checked through BrowserOS
with cache disabled, credentials omitted, redirects rejected and a bounded
timeout. Three exact URLs returned HTTP 404. The `/2022-05/` candidate was
redirected by browser navigation to the already checked `/resources/attachments/`
URL, whose page title was “Not Found”; the redirect-error fetch returned no
response and read no body. A Python 3.15.1 import through
`ppg_source_surveillance.py capture --browser-capture` records the three direct
404s and the redirect failure separately, leaving the candidate snapshot
incomplete. The existing archive files still match their ledger byte counts and
SHA-256 values. The exact request receipts, processed receipts and source
registries are preserved under
`OWNER_LOCAL_EVIDENCE`.
This is evidence of current URL availability only; it does not alter edition
identity or archive provenance.

The Commission-indexed `/2022-05/` candidate URL is
https://www.safetyandquality.gov.au/sites/default/files/2022-05/Acute-Stroke-Clinical-Care-Standard-2019.pdf.
The live browser redirected it to the previously captured 404 endpoint. This
fresh route check does not support treating the indexed candidate as a live
publisher capture. See the private
`redirect-followup-20261027.json` and
`processed-capture-with-redirect-20261027/snapshot.json` receipts.

## Historical archive-origin byte verification — 27 October 2026

The retained Internet Archive CDX rows identify successful PDF captures from
the Commission's original domain: the 2015 file at timestamp `20220122091410`
and the October 2019 file at `20210317105837`. For each capture, the CDX row
records the exact original `safetyandquality.gov.au` URL, HTTP 200, and PDF MIME
type. Recomputing the Internet Archive CDX SHA-1 Base32 digest over each local
archived PDF exactly matched the CDX digest. The local SHA-256, byte length and
path are independently preserved in
`config/accreditation-stroke-source-ledger-v1.json`.

This resolves archive-origin and transfer-integrity evidence for these two
historical standard PDFs. The fresh publisher URL recheck above still returned
404 for both original URLs and one alternate 2019 URL. It does not establish
live-origin retrieval, native
publisher file history, approval status, or item-level revision history for the
2019 METEOR definitions. The original CDX responses are retained in
`OWNER_LOCAL_EVIDENCE`
and `wayback-cdx-2019.json`; no native records were written.
The reproducible comparison result is retained in
`OWNER_LOCAL_EVIDENCE`.

## Printable item-link and history check — 27 October 2026

A GET-only audit captured the public printable page for each of the 17 prior
2019 and 25 current 2026 indicator items. All 42 responses were HTTP 200. The
98 internal METEOR item links resolve to the respective set records plus
ancillary metadata for stroke subtype, hospital service, and diagnosis terms;
none links one indicator item to another. The visible item text contains no
predecessor, successor, supersession, revision-history, or version-history
entry, and prints no item version identifier or revision sequence. This
expands the public-page check beyond the standard HTML route, but does not
prove that API-only or restricted registry history is absent. Item lineage
and revision sequence remain unresolved, so source completeness stays false.
The complete byte receipts and link classification are retained privately at
`OWNER_LOCAL_EVIDENCE`.

## 28 October direct METEOR relationship recheck

A fresh read of the public [2026 Stroke Indicator Set](https://meteor.aihw.gov.au/content/817660)
shows its formal `Supersedes` relationship to the [2019 acute-stroke set](https://meteor.aihw.gov.au/content/719072)
and lists 25 linked 2026 indicators. The 2019 set shows the reciprocal
`Has been superseded by` relation and lists its 17 prior indicators. A read of
current item [817898](https://meteor.aihw.gov.au/content/817898) confirms it is
an Indicator in set 817660 with Standard registration date 10 June 2026. These
public pages freshly confirm set-level supersession, current/prior set membership,
and one exact current item-to-set link. They provide no individual old-to-new
indicator crosswalk or full item revision sequence. The 817898 page exposes a
`Compare items` control, which was used in a separate bounded same-code content
comparison below; no inferred lineage was used.
This is a live rendered-page check, not a new byte/hash capture; no API account,
key, native record, or source capture was created. The source-completeness claim
remains false pending item-level lineage and remaining scope/representation
dispositions.

The retained 2019 print-page titles were reconciled to the 2026 ledger's
publisher codes using the exact local capture hashes. All 17 prior titles and
25 current titles parsed without mismatch against the current ledger codes.
Fourteen codes occur in both sets, 11 occur only in the 2026 set, and three
occur only in the 2019 set. The ledger retains the 14 exact ID/hash pairs as
same-code candidates and the unmatched code lists. These are candidate matches
for publisher review, not approved item lineage or an old-to-new crosswalk;
no item-to-item relationship is asserted. The candidate reconciliation does
not resolve the remaining item revision sequences or make the source
completeness claim true.

## METEOR same-code item-content comparison — 28 October 2026

The public METEOR `Compare items` selector for current item
[817898](https://meteor.aihw.gov.au/content/817898) accepted prior item
[719046](https://meteor.aihw.gov.au/content/719046) and displayed its item
metadata. Both are Indicator records for code 1a and ambulance stroke
screening, but the captured content materially differs: the current item sets
an age floor of 18 years and ambulance-service applicability; the prior item
allows an ambulance-service or local-hospital-network reference population
and describes suspected acute stroke. Their numerator wording and cited
Stroke Foundation guidance also differ. This establishes a same-code,
subject-matter candidate and documents a change in content; the selector and
content similarity do not state a predecessor/successor relation or prove
equivalence. No item crosswalk or revision sequence is asserted. Source
completeness remains false pending publisher lineage and revision evidence.
The exact pair and observed field differences are in the ledger's
`itemPairComparison20261028` entry.

### Advanced public export check

The public Advanced options were also used for both items 817898 and 719046,
with **Show more** and **Include timestamps** selected, producing separate
Word exports. Text-level inspection found the registration-status field but
no Relational Attributes label or visible created/modified/revision/version
fields in either export. This extends the bounded public-page check to the
generated exports, but cannot establish what the authenticated API or
restricted registry exposes. The export hashes, lengths and audit limitations
are retained in the private
`OWNER_LOCAL_EVIDENCE`
receipt and in the ledger's `advancedExportAudit20261028` entry. The generated
exports are not treated as item-history records; source completeness remains
false.

## METEOR API route qualification — 28 October 2026

The official [METEOR API User Guide](https://meteor.aihw.gov.au/content/811642)
and [API registration page](https://meteor.aihw.gov.au/MyApiSubscriptions)
state that API use requires a METEOR account, API registration/approval, and a
subscription key and secret. The [published endpoint list](https://meteor.aihw.gov.au/content/811645)
documents current Indicator-by-ID and search endpoints; the earlier schema
inspection recorded no item-history endpoint. No public API response is
available in this worktree without those account credentials.

A direct unauthenticated GET to
`https://meteor-api.aihw.gov.au/api/v1.0/Indicators/817898` returned HTTP 403
with a Cloudflare challenge page. Because this response is an edge denial, it
does not prove whether the API itself would accept anonymous reads, what its
item response contains, or whether the publisher account would return lineage.
No credential, API key, or personal information was sent; no account,
subscription, or API request was created. Thus the exact public HTML item
comparison remains the available evidence in this pass. Item revision history
and publisher lineage are unresolved; source completeness remains false.

## METEOR supersession model clarification — 28 October 2026

The current AIHW METEOR FAQ explains that superseded metadata items are retained
as historical records and that replacement is represented through superseded
relationships rather than item versioning. It also describes predecessor and
replacement links in an item's Relational Attributes. This publisher guidance
clarifies the expected public lineage model, but does not establish a relation
for any specific Stroke indicator pair.

The captured 2019 cohort contains 17 `Qualified` indicators and the 2026 cohort
contains 25 `Standard` indicators. The retained public rendered-page,
printable-page, and advanced-export audits found no item-to-item relationship
for those cohorts. The 2026 and 2019 set-level supersession remains verified;
the 14 repeated publisher-code pairs remain comparison candidates only. The
authenticated API's exact `links` values remain unexamined, so no item-level
crosswalk or source-completeness claim is made. No account request, API
subscription, key, or external contact was created.
