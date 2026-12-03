# Dependency-ready G4, G1 and G9 — 5 November 2026

The selected bounded work promotes registered Crossref observations into the
existing isolated subject model and existing report, reconciles DoRA observation
metadata, and admits the accepted WHO CSV as source observations. It does not
complete every item in these three implementation groups. Original schedules,
flow states, sharing and business-send settings are preserved. RMD-05 remains
pending the natural **1 December** occurrence: 07:00 exporter, 10:00 deadline and
10:05 observer, Brisbane time.

## G4: registered Crossref observations

The complete native publication register contains 1,658 rows. Independent native
item IDs and SourceKeys bind the existing 1,344 model publications to that
register. The model now exposes registered DOI provenance and the provider's
stored citation count, with 1,283 nonblank counts. Four other nonblank register
counts are outside this canonical publication set and are not added to coverage.
Missing counts remain missing; they are not converted to zero. The shared
CitationMetricsObservedUTC field is not presented as a Crossref-specific date.

Only Publication.tmdl changes. All other model parts are byte-preserved, including
relationships, protected consumers, canonical key guards and retained source
readers. A single transactional Publication refresh with zero retries completed.
All 1,344 canonical keys and existing substantive publication fields reconcile.
The readback separately records technical refresh/read clocks and native register
modified metadata; those are not claimed byte-identical across a real refresh.
All new count values match their independently bound native items. Native null
DOI text becomes the existing reader's empty string; numeric nulls stay null.
No source-list metadata, publication title, author, date or membership overwrite
was performed.

The existing report adds one Crossref observations page. The 127 prior definition
parts remain, with only the page-order append changing an existing part; five new
parts produce 132 total. Binding, prior pages and author-default page are retained.
Three bounded saves comprise initial publication and two layout corrections found
by visual review. Every save has its preimage, exclusive intent and complete
PBIR readback. The final payload has zero validation errors and zero warnings.
The internal browser verifies the scope text, 1,283 coverage, titles, registered
DOIs and citation values without clipped columns. The installed CLI preview
launches external Chromium, so it was not used under the user's internal-browser
instruction.

Semantic Scholar's retained cache was copied into this lane's private evidence
directory without changing the original cache, lock or continuation journal.
One bounded provider attempt returned HTTP 429, leaving 45 deferred lookups.
No retry, native generation promotion or completeness claim follows. The
collector's requestsThisRun counter counts successful requests and does not erase
that failed provider attempt. Newer PubMed and DoRA raw captures are complete at
their accepted acquisition scopes, but their raw subdirectory generations are
not the typed commit consumed by the retained publication reader. Explicit typed
generation/binding reconciliation remains; refreshing their live acquisition
queries would reacquire sources rather than promote the frozen captures.

## G1: DoRA observation admission and remaining identities

All 442 retained activity keys already exist. All 25 other producer-bound facts
match their fresh native rows. The observation-only executor updates exactly
DORAObservedUTC to the retained 27 October observation, once per item, using a
fresh ETag and durable intent. All 442 postimages verify the timestamp and every
other stored field, allowing only normal SharePoint editor/version/modified audit
changes. No source fact, human field, exclusion or relationship field is written.
The existing plain-text Note field is retained. The final native packet contains
442 writes and zero identity or relationship changes. This does not qualify the
original writer's wider races or other raw connector types.

The first completed reader refresh exposed an existing projection gap: the 2.0
connector returned null for this Note column. A bounded model repair reads only
activity keys and observation timestamps through the same site's SharePoint.Tables
ApiVersion15 route, retaining the original 2.0 reader for every other field. Both
reads must have identical, unique, complete key sets. Missing/invalid timestamps
raise an error; no date is guessed. Explicit UTC Z/+00:00 values convert to UTC
before storing the model's offset-free DateTime. See the documented
[SharePoint.Tables options](https://learn.microsoft.com/en-us/powerquery-m/sharepoint-tables).

The repair saves only the existing activity table part; all other model parts
remain byte-identical. Its separate transactional two-table refresh completed
with zero retries. All 442 model dates and discovery observation texts now match
the retained 27 October timestamp, while every other activity field is unchanged.
This is a retained observation date, not a new 5 November provider observation.

The existing 48 OpenCitations assertions retain their count and metadata source
facts. A frozen admission-readiness packet verifies their counts and 344 unique
incoming OCI observations against the accepted archive hashes. Exact DOI
matching finds 47 uniquely bound publications and one DOI with four candidate
publication records. No title/name matching or automatic confirmation is used.
An explicit typed consumer/solution integration remains implementation work;
the readiness packet is not native typed-link admission. Provider self-citation
flags and all ambiguous candidates remain source facts.

ARDC's two lookup assertions remain tied to the retained 73,731-identifier
lineage. That inventory does not supply 73,731 typed activities or genuine project
relationships. Broader typed activity admission remains separate. No genuine
DoRA/project-link evidence was introduced by this batch. Candidate links stay
separate from confirmed project totals.

## G9: WHO source observations

The accepted native CSV bytes are reused and SHA-256 checked against their
retained acceptance receipt. All 13 primary trial representatives and all 58
source columns are retained in the protected Source Assertions register. The
stable source keys are WHO-scoped: 11 ACTRN and two NCT identifiers. They are
observations of the WHO export, not automatic canonical merges into ANZCTR or
ClinicalTrials.gov. Source titles and WHO record URLs support discovery; complete
source projections/provenance preserve secondary IDs, bridge flags, source dates
and source uncertainty.

The dedicated create-only adapter refuses hash/row/field drift, changed existing
source identities and adoption/overwrite of another producer's records. Thirteen
creates reconcile exactly. The original 217 stored rows are unchanged; the
register now has 230 rows. A bounded native replay returns unchanged_replay with
zero writes. Stable keys use the existing relevance journal, so exclusions are
not reset by a source refresh. Neither this admission nor the earlier raw replay
qualifies custom-query forwarding, complete secondary registrations/bridges,
canonical study merges, an API or recurrence. The original WHO flow stays Stopped.

## Reader reconciliation and validation

Both targeted reader refreshes completed. The first admits WHO source records;
the second qualifies the DoRA Note-column repair. Final native queries verify:

| Preserved or admitted scope | Result |
|---|---:|
| Discovery records, all included at the restored default | 2,173 |
| Existing discovery identities/relevance states preserved | 2,160 |
| New WHO source observations | 13 |
| DoRA model/discovery timestamps reconciled | 442 |
| Canonical publications / registered Crossref count coverage | 1,344 / 1,283 |
| Protected Grants Registry rows | 121 |
| Confirmed project links / separate candidate fixture | 0 / 1 |
| GrantConnect award / closed-opportunity / source-pair history | 369,349 / 1,072 / 144,237 |

The discovery comparison permits only the 442 repaired DoRA observation clocks
and the 67 publication technical refresh clocks that reevaluate with the existing
reader. No substantive record field, identity, relevance decision or confirmed
total changes. The accepted exclusion/undo qualification is reused: its expression
and journal mechanism are unchanged; QGIP64004 remains included exactly once and
all 36 QGIP records remain. No new temporary exclusion was written. WHO selection
renders all 13 records on the existing discovery page; author-default All filters
are restored after review. The final schedule JSON equals the frozen preimage.

The repo-local Python interpreter is 3.15.1. The full unittest milestone passes
2,546 tests with 22 existing capability skips. Focused Node tests for the new
timestamp writer, unchanged Source Assertions executor and M365 guard pass
27/27. New tests cover immutable report parts, preimage drift, source hash/field
forgery, create-only replay/collision, timestamp regression, source-fact drift,
schema drift, exact item/ETag, target refusal and the timestamp-only reader
join/recovery contract. No new skips or retries were
added. Project validation passes all 446 checks; web-first contract validation passes.

Raw native identifiers, source records, screenshots, inverse definitions and
mutation journals remain ignored and private under the internal-disk evidence
worktree's private/ops/g4-g1-g9-20261105. Key receipts are crossref-promotion/
model-acceptance.json, report-layout-final-acceptance.json, dora-observation/
apply-01/acceptance.json, who-admission/acceptance.json, who-admission/replay-01/
result.json, admission-acceptance.json and dora-reader/acceptance.json. No raw evidence is committed.
