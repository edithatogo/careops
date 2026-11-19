# T4 Ahpra/National Boards — bounded T4-A metadata delivery

The first T4 source scope and Ahpra/Medical Board route integration are implemented.
The native catalogue now contains **77 new source-observation Collections** from
two Ahpra Board directories and two Medical Board indexes. This is a bounded
metadata example; full T4 reference/identity, shared-adoption and acquisition gates
remain open. The parent track is not archived.

## Source scope and routes

The selected first example follows the recorded medical-accreditation direction;
it does not decide that other professions are irrelevant. Both Ahpra directories
retain their full lists, with other Board selections explicitly held. Hosting,
issuing Board, profession, publication identity and shared adoption remain distinct.

The exact official sources are:

- [Ahpra registration standards directory](https://www.ahpra.gov.au/Registration/Registration-Standards)
- [Ahpra codes and guidelines directory](https://www.ahpra.gov.au/Registration/Registration-Standards/codes-guidelines)
- [Medical Board registration standards index](https://www.medicalboard.gov.au/Registration-Standards)
- [Medical Board codes, guidelines and policies index](https://www.medicalboard.gov.au/Codes-Guidelines-Policies)

All four exact CLI source requests returned **403** with redirect following
disabled and response evidence retained. No retry loop, new authentication client,
user-agent cycling or security-warning bypass was used. Ordinary browser rendering
worked. These are scoped public-source failures, not Microsoft permission denials
or proof that originals are unavailable. No original document, PDF, Word file or
individual local PPG was opened or reviewed.

The source guard now admits only the two newly evidenced exact origins,
www.ahpra.gov.au and www.medicalboard.gov.au, in addition to the existing Commission
and QH origins. Other Board hosts are not automatically qualified by a gov.au
suffix or directory membership. Existing Python/Node callers use the maintained
helpers; no alternative native writer, credential transfer or broad host wildcard.

## Complete captured observations and their units

| Unit | Observed result |
| --- | ---: |
| Registration-directory Board links | 15 |
| Codes-directory Board links | 15 |
| Total Board-collection link observations | **30**; not 30 distinct Boards |
| Medical registration-index table rows | 32 across seven sections |
| Medical codes-index table rows | 39 across seven sections |
| Total Medical table-row observations | **71** |
| Rows under explicit Retired versions headings | 28 |
| Rows under other headings | 43; not a verified current-publication count |
| Offered table-link observations | 127 |
| Document-endpoint offers | 88, covering 86 distinct full URLs |
| Authoritative publication/capture denominator | **Unknown** |

All current/non-retired-heading and retired-heading sections are retained. A table
row can offer several resources or representations; one row is not automatically
one publication or one required capture. Blank/duplicate anchors and exact URLs
remain observations, not extra accepted documents. Page-review dates are not
publication dates or editions.

The document endpoints often share a documents/default.aspx path but have
**different opaque queries**. Queries are preserved exactly for observation and
candidate comparison. They are not stripped for deduplication and are not parsed
as official publication/edition identifiers. Exact full-URL matching found no
existing native Publication candidate for these rows; no title-only merge follows.

Every cell retains its literal text, links, column/row spans, observed header
context, source URL, observation timestamp, locator and derived-evidence hash.
Explicit colspan is preserved; incomplete grids are held rather than shifting
values into guessed columns. All actual grids align in this snapshot. Date of
effect, Effective date, Date of approval and Document date remain separate literal
publisher labels. All edition keys remain null because no issuer edition identity
was qualified and no original was inspected; dates, filenames and opaque endpoint
parameters are not edition evidence. Per-cell checked-source provenance remains.

## Issuers, shared standards and exceptions

The Ahpra registration directory's common-standard text, including its stated
exceptions, is preserved verbatim as **publisher-claim evidence**. Three visible
Medical Board index footnotes are retained separately, including wording about
other Boards adopting a shared framework. No exception is dropped and no claim is
converted into an accepted adoption map or evidence of an exact document edition.

Medical Board context identifies the source index, not necessarily the issuer of
every offered shared item. Actual item issuer, accepted publication identity,
edition, local applicability, obligation strength and accreditation acceptance
remain unqualified. A shared document should later resolve to one publication,
with separately evidenced Board/profession adoption relationships; this pass
creates neither duplicate canonical publications nor inferred adoption edges.

Both directories retain the non-Medical Board links as unresolved source selections.
Profession-label variations are not silently merged. Directory labels and offered
paths remain distinct from verified Board identity and page purpose. No other
Board collection is declared complete or removed from commissioned scope.

## Review corrections before save

The pages contain duplicate page-body IDs. An initial selector read a hidden help
widget and missed the visible adoption footnotes. Initial partial/incorrect
captures and draft preparation remain historical. **Only corrected prepared-v2
inputs** were saved: a uniquely visible source-body boundary for the registration
and Medical indexes, plus the one visible Board list for the codes directory.
The parser rejects unverified/duplicate container boundaries, missing expected
sections, bad evidence hashes/headings and missing/unzoned observation times.

The table collector was also corrected to find section headings in document order,
through layout wrappers. Retired tables cannot silently disappear. Header spans
are retained rather than assuming fixed cell positions; multi-offer cardinality
stays unverified. The refresh helper uses multiset comparison, preserves duplicate
multiplicity, detects query-only changes and holds malformed/older/failed polls.
Only review leads are emitted; it never advances a baseline or changes accepted
identity, edition, adoption, status or applicability.

## Native save, preservation and presentation

Fresh exact-target permission, versioning, unique indexed key and notification-
effects checks qualified each List. The scoped Default audit observed 95 flows
and inspected **35 active definitions**, including 14 recurrences, with no relevant
file-trigger or catalogue-polling candidate. Owner alerts belong to other targets;
the affected exact Lists pass the existing guard. This is not a tenant-wide
absence guarantee. No flow, notification, subscription, permission or client
configuration was changed.

One initial recovery read stopped at the saved-account uniqueness guard. The
independent exact-identity checks and one recovery-only read then passed using
the same saved client/account/tenant/resource. No authentication reset, profile
transfer, new app ID or guard relaxation was performed. Native saves started only
after qualified current preconditions passed.

The existing create-only writer saved:

- 71 individual table-row observation Collections;
- two complete Board-directory Collections;
- one shared-claim register, two ancillary-link registers and one scope manifest.

All 77 are Proposed, Unknown, Unclassified and metadata-only, with null publication/
edition keys and requiredCapture=false. Browser evidence is explicitly derived;
HTTP body hashes and response statuses for it remain unknown. These are not
accepted Publications, acquired Captures or accepted shared-adoption relationships.

| Native verification | Result |
| --- | --- |
| Source | 1,156 pre-existing rows preserved; 77 created; **1,233 business rows** |
| Isolated recovery | 1,162 pre-existing rows preserved; 77 created; **1,239 total** |
| Recovery split | 1,233 business + five prior fictional fixtures + one prior control |
| Full business graph | All 1,233 source keys/assertions reconcile to isolated recovery |
| Replay | Zero creates in both targets |
| Source kinds | 53 Publications, 25 Editions, 71 Captures, 370 Collections, 611 References, 103 Proposed Resolutions |
| New accepted publication/edition/adoption entities | Zero |
| Prior T1/T2/T3 decisions | Unchanged, including all 81 no-retrieval decisions and T1's accepted 69 targets |

Four native browser cases verify a mandatory-heading source row, a retired-heading
row, the shared-claim register and a Board directory. Titles, Proposed/Unknown/
no-capture states and the actual source hosts render correctly through the existing
same-owner session. No native UI edit/comment or new login; the own tab was closed.
Publication/edition/adoption/reference navigation is not accepted from these
source-only views. Wider-audience testing is neither performed nor imposed.

## Recovery and tests

The support package contains **30 payload files plus its manifest**. Hash/size
checks, full local reconstruction into a fresh target, deterministic package
replay and refusal to overwrite that target pass. Native metadata reconstruction
covers all 77 new Collections and the full 1,233-record business graph. Supporting
files were not uploaded to a native library; no original documents were acquired
or restored. Package SHA-256:
`71290ac0b7cbf8359b6559474a7755f06db36135bbac3e779bd5356b6fe5330d`.

**40 focused Python tests and 15 Node checks pass** on the qualified repo-local
Python 3.15.1 and installed Node routes. The new parser has 17 focused fictional
checks. Selected tracked source/tests also pass in isolation: 21 Python and two
Node checks without pre-existing untracked catalogue callers. Current source-host
changes were newly tested; only the unchanged conditional native transport reuses
the dated T2 fictional exact-ETag/412/preservation evidence. No new T4 conditional
mutation, full-suite/CI, clean whole release or recurring activation is claimed.

## Gates and exact next executable work

| Gate | Current result and required continuation |
| --- | --- |
| EC-01 source scope | Both 15-link directories and the two complete Medical indexes are frozen. Select other relevant Boards/professions and bounded collections from source/reference evidence; preserve held directory observations. |
| EC-03 identity/metadata | Literal cells, dates, offered links, retired sections and shared claims are retained. Qualify stable publication/issuer identity and any edition assertions; do not derive them from endpoint queries or dates. |
| EC-04 references | No qualified T4 local occurrence denominator is selected. Supply/select an already-extracted hash/edition/offset-bound ledger, or explicitly record a bounded uninspected scope. The 611 T1 References are not Ahpra coverage; no local policy review. |
| Shared adoption | Preserve exact claim wording, exceptions and version uncertainty; qualify each selected Board/profession relationship against the identified publication/edition before accepting an adoption map. |
| EC-05/06 | Source-only display, native 77-row reconstruction, full business graph and replay pass. Qualified entity/reference/adoption navigation and later updates remain outside this proof. |
| Milestone A | **Open** for full T4 entity/reference and Board coverage. Test all five criteria only after the remaining inputs are evidenced. |
| EC-07/08/09 | **Acquisition not eligible**. Establish item identity, selected representations, rights/storage/access and verification only after the metadata gate. Row/link counts are not an acquisition denominator. |
| EC-10/11 | Bounded manual-browser ingestion/reconciliation and current coverage recorded. Wider source/identity/reference, acquisition, recovery and channel qualification remain open. No API/feed, mailbox, subscription or schedule is qualified here. |
| Archive | **Not eligible**. T4 and other commissioned full-track scope remain incomplete; no scope reduction or false acceptance. |

Unknown editions are supported, but do not waive publication identity, rights,
access, byte verification or recovery requirements. No clinical panel or other-
person participation is invented as a software gate. Applicability, obligation
strength and accreditation acceptance remain unassessed until recorded through
their responsible existing decision route.

Private evidence: `.local/t4-ahpra-boards-20261028-v1/`, with qualified corrected
cohort in prepared-v2/, retained drafts, source/effects receipts, complete native
pre/postimages and journals, crosswalk, browser samples, test/runtime logs and
support package. [Conductor review and applied fixes](../conductor/tracks/ppg_external_publication_catalogue_20261024/t4-ahpra-review-20261028.md).
