# OpenCitations consumer batch — 6 November 2026

The selected count, metadata and incoming-link consumer integrations are accepted
in the existing isolated subject model and discovery report. Accepted acquisition,
archive and collector recovery evidence is reused. No provider request, collector
rerun, source-register write, schedule change or business send occurs.

| Retained scope | Result |
|---|---:|
| DOI count observations | 48 |
| Returned metadata candidate records | 46 |
| Incoming citation observations / unique OCI | 344 |
| Uniquely bound source DOIs | 47 |
| Incoming observations with unique cited-publication binding | 341 |
| Ambiguous DOI / canonical candidates | 1 / 4 |
| Incoming observations kept unbound for that DOI | 3 |
| New typed discovery records | 438 |
| Total discovery records | 76,784 |
| Canonical publications / confirmed project links | 1,344 / 0 |

## Retained evidence and typed consumer

The existing accepted-manifest adapter independently checks the complete count,
metadata and incoming manifests and their raw-envelope hashes. Matching the DOI
selection across all three returns 48 identities. Fresh native publication keys,
DOIs and registered Crossref DOIs reproduce 47 unique exact bindings and the
same unresolved four-candidate DOI. No title/name/fuzzy matching is used.

The immutable consumer archive retains complete source envelopes for counts,
metadata and incoming responses, including zero-result responses, provider dates,
request URLs, headers, dispositions, raw identifiers and unknown fields. All
46 returned metadata records remain candidates; no-hit dispositions remain in
the 48 observation rows. No provider candidate is chosen to overwrite canonical
publication metadata. Incoming records retain OCI, both raw identifier strings,
raw dates/timespans and provider author/journal self-citation flags. DOI self-citation
is explicit and does not filter records. Canonical binding is to the cited
publication; external citing identities are not invented as canonical records.

Three immutable data files and a completion marker are uploaded once to a unique
child of the existing QH source archive. Every native file is independently read
back and SHA-256 matched. Typed fact tables and a shared DOI dimension consume
that exact generation. Four single-direction relationships let existing publication
filters reach uniquely bound observations; unresolved keys remain null. The
ambiguous DOI and its three incoming citations are retained and never assigned
to one of the four candidates.

The existing relevance-aware discovery table adds three scoped projections:
opencitations-counts, opencitations-metadata and opencitations-incoming. Their
source qualifiers and evidence remain visible through the existing published
page. Metadata-candidate keys identify retained response positions; a later
metadata generation requires explicit candidate-identity reconciliation before
promotion. Ordinary refresh of this pinned immutable generation cannot reorder
or silently replace those candidates.

## Native save, refresh and preservation

Two candidate saves are terminally rejected for TMDL indentation. Exact native
reads after each rejection prove the complete model preimage unchanged. The
corrected generator derives indentation from the retained expression and checks
that no line escapes it. The accepted save normalizes only new table formatting,
measure/reference ordering and separators. Every named object, M expression,
DAX measure and property is reconciled; all unselected parts and the changed
discovery part are byte-exact to their respective expected definitions.

One transactional refresh processes the four new tables and DiscoveryRecords,
with retryCount 0 and one processing attempt. HTTP 202/InProgress observations
continue polling the original handle; they do not restart the operation. The
terminal result is Completed. Full native table reads reconcile every selected
typed field in all 48/46/344 records and the 48-row dimension. Native filter checks
prove 341 bound citations, three ambiguous citations and zero linked ambiguous
citations. All canonical publication identities and DOI fields remain unchanged.

All 2,615 prior non-ARDC discovery records retain substantive fields and relevance.
Only the 67 previously qualified technical publication observation clocks
reevaluate. All 73,731 ARDC discovery keys and their relevance states match the
accepted key hash. Grants, DoRA activities, project-link candidates/confirmed
bridges, exclusions and all GrantConnect history counts remain unchanged.
The final refresh-schedule JSON equals its preimage. The complete existing report
definition remains byte-identical; no report publication or rebind is needed.

The three new source views render in the Codex internal browser. Count,
metadata-candidate and incoming-link screenshots are retained. Author-default
filters are restored afterwards. Candidate source links remain separate from
confirmed project relationships. Broader corpus coverage, new provider retrieval,
canonical metadata replacement and business identity adjudication are not inferred.

## Authorised evidence offload completed

The preceding completed-evidence offload remains accepted: 6,975 original files,
425,524,902 uploaded/hash-verified bytes, about 881 MiB of original internal
storage and 113 MiB on PortableSSD reclaimed. Its original target pin is retained.

This completed batch adds a separate, self-contained restoration capsule for
192 eligible evidence files (158 distinct payloads). The already verified consumer
archive payloads, credentials/bindings and mutation journals are excluded and
retained locally. Supplemental upload/readback verifies **81,771,636 bytes** in
nine files, including its index, restore tool and completion marker. Whole-archive
restoration verification covers every included payload and duplicate mapping.

The first supplemental attempt stops on SharePoint credential expiry before any
native request. One same-client, same-resource QH Toolkit form_post renewal
completes through ordinary account selection in the internal browser. The SDK
validates identity and persists normally; the resumed operation first verifies
the exact existing archive parent. No password, MFA, new consent, profile/client
switch or credential transfer occurs. The failed attempt remains retained. A
separate supplement pin preserves the original completed-offload target.

After full remote verification, an exact open-file check finds none of the six
selected superseded definition copies in use. Fresh size/timestamp/hash checks
precede the durable local-removal intent. Those six files reclaim 123,371,520
allocated bytes (about 118 MiB) internally; no additional original PortableSSD
files are removed. Temporary upload parts are cleared separately and are not
counted as reclaimed original evidence. Current model preimage/inverse/readback,
source inputs, screenshots, small receipts, credentials and all mutation journals
remain local. The affected root retains its restoration pointer. Post-removal
checks verify every retained indexed/excluded path still exists.

## Checks and receipts

The affected consumer group passes five focused tests, including ambiguity,
no-hit metadata, unknown-field retention, self-citation, duplicate refusal,
protected-model preservation and source indentation. The one repository milestone
passes 2,562 tests with 22 unchanged capability skips. The subsequent formatting
correction is checked by the affected group and exact submitted-byte reproduction;
unchanged broad tests are reused. Seventeen shared guard tests, 446 project checks,
web-first contracts and whitespace checks pass. Native save, processing, complete
data reconciliation, rendering and offload/restoration are separate receipts.

Private batch receipts:
private/ops/opencitations-consumer-20261106 in the internal evidence worktree.
Principal receipts: archive-01/acceptance.json, model-save-acceptance.json,
refresh-terminal.json, acceptance.json, render-acceptance.json and terminal-receipts.json.
Supplemental offload receipts:
private/ops/opencitations-evidence-offload-20261106 in the source worktree,
including native-upload-02/acceptance.json, offload-acceptance.json,
restoration-verification.json, retention-check.json and the renewal/pin journals.
No other chat's files or native object is changed; main promotion remains with
the existing sole integrator.

**Schedules are preserved. RMD-05 remains pending 1 December.**
