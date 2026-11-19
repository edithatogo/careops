# AC-18 native shape preflight — 28 October 2026

> Historical technical evidence: observations, test results, permissions and task-state language below refer to their dated checkpoints. Later owner-only technical results supersede earlier partial-status statements; current delivery status is recorded in the [accreditation plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md). Other-person testing belongs to the roadmap. These records do not establish current clinical authority or production acceptance. Exact original text and operational bindings are preserved in owner-local evidence.

## Exact-target read

The retained CLI Toolkit read the assigned-owner identity and exact Cairns
Services workbench site. The caller matched the saved SharePoint binding and
was the site collection administrator. `PPG Standard Requirements`
(`PRIVATE_NATIVE_IDENTIFIER`) has 536 items and inherits site
permissions. A bounded metadata projection returned all 536 items:

| Framework key | Rows | Existing broad `RequirementKind` values | Canonical node kinds |
|---|---:|---|---|
| `nsqhs-2-2021` | 533 | 8 Standard, 29 Criterion, 496 Action | 8 Standard, 29 Criterion, 151 Action, 336 Subclause, 9 Nested list item |
| `nsqhs-3-initial-draft-2026` | 3 | 3 Standard | Missing on all 3 draft placeholders |

The deployed `RequirementNodeKind` choice supports nine values, including
`Quality statement` and `Nested list item`. The required legacy
`RequirementKind` remains restricted to `Standard`, `Criterion`, and `Action`.
The active local schema-v3 contract and validator omitted `Nested list item`;
they now include it, matching the existing SharePoint choice and recovery
contract. No native row or SharePoint field was changed by this correction.

The 110-list site inventory contained no indicator-definition list. The selected
June 2026 Stroke Clinical Care Standard source ledger has eight quality
statements and 25 current METEOR definitions, but its source-completeness claim
remains false. The external-publication readback has no matching Stroke capture
row, so no assigned capture keys are available to bind native rows. The source
manifest is local and 78/78 captured files passed its recorded hash audit; this
does not make those captures native workbench sources.

## Decision and remaining AC-18 work

Do not populate the requirements list by putting indicator definitions into
requirement node kinds or by assigning a misleading legacy kind. The supported
quality-statement node kind may be reused only after exact publication, edition,
and capture identities are handed off. Indicator definitions need one additive,
cross-scheme native entity with stable identity, source capture/version
references, statement relationships, and preserved publisher semantics. No
per-standard list or generic graph service is proposed. Design and qualify that
entity against the exact source contract before creating it.

AC-18 is now in preflight, not population. Next, reconcile the assigned external
catalogue capture handoff, finish the source-history/representation limitations
without claiming completeness, and prepare a reversible indicator-entity
schema. Then apply only compatible additive changes, write bounded idempotent
batches, read back every source identity and relationship, and exercise
unchanged replay and isolated recovery.

The owner-only native receipt is
`OWNER_LOCAL_EVIDENCE`.
No native list, item, permission, source file, or version was changed.

## 28 October source-binding follow-up

Fresh CLI reads found `PPG External Publications` has 852 rows. Seven text
matches for Stroke/METEOR were unrelated advisories or an applicability fact
sheet; none was the selected Stroke Clinical Care Standard publication or
edition. `PPG Framework Editions` has only the May 2021 NSQHS published edition
and the 2026 NSQHS draft placeholder. `PPG Review Evidence` has 4,775 items;
the exact filename queries found four unrelated Stroke procedure PDFs and no
filename matching `meteor`, `clinical-care-standard`, or `stroke-clinical`.
This filename check does not substitute for a content-hash inventory. The
assigned owner was verified and all targets inherit existing site permissions.
The additional readback is in
`OWNER_LOCAL_EVIDENCE`.

The existing Proposed Capture identified by the sourcing consumer's exact
readback is the May 2021 NSQHS source (`acsqhc:nsqhs` /
`edition:nsqhs-2-2021`), not the June 2026 Stroke Clinical Care Standard. It
does not satisfy AC-18's source binding. Its payload hash is intact, but its
capture-navigation link remains absent and its review state remains Proposed;
do not relabel or reuse it. See the owner-only
`OWNER_LOCAL_EVIDENCE`.

## 28 October qualified CLI resumption

The CLI's `m365 status` read returned the saved Toolkit public-client app,
Queensland Health account, tenant, and browser auth type; no new sign-in was
needed. A fresh exact-target `m365 spo list get` for
`PPG External Publications` returned the same list identity, 852 items, and
inherited site permissions. This is metadata-only access evidence; it does not
replace the earlier item projection or establish a content-hash inventory.
No native writes or permission changes occurred. Private receipt:
`OWNER_LOCAL_EVIDENCE`.

An additive cross-scheme candidate is now recorded at
[`accreditation-indicator-definitions-v1.json`](../config/accreditation-indicator-definitions-v1.json).
It gives each logical indicator a stable key and each exact capture a distinct
version key derived from the catalogue-owned, edition-bound `CaptureKey`; the
prepared local handoff leaves `IndicatorVersionKey` null until that exact key is
available. SHA-256 verifies bytes and remains separate from capture identity. It references, but does not mint,
PublicationKey/EditionKey/CaptureKey values; stores no definition prose; leaves
unobserved publisher revision identifiers null; and does not infer links from
repeated codes. A review against all 25 source-ledger entries also added
`PublisherReleaseDateAssertion`, retaining the publisher's literal date string
alongside source provenance rather than interpreting its locale. All 25 captured
entries currently contain the same release-date and registration-status text;
those assertions do not establish local currency or approval. This is a local
candidate contract only. Native provisioning and population remain held until
AC-16/17 and the catalogue owner supplies exact source capture identities.

## 28 October local indicator-source handoff

The new [`ppg_accreditation_indicator_preflight.py`](../scripts/ppg_accreditation_indicator_preflight.py)
consumes the existing source ledger and pinned acquisition directory. It
requires all 25 current item IDs/codes/order values, exact item URLs, capture
receipt hashes/lengths, and each file's actual bytes to agree; it also checks
the 817660 set capture. It also verifies all eight quality-statement order/code
locators against the single byte-verified Standard PDF. The output contains
concise metadata only, with no definition prose, no inferred indicator-to-
statement link, and null catalogue keys until the assigned catalogue owner
supplies them. The private run reconciled 8/8 statement locators, 25/25 item
captures, the Standard PDF, and the set capture; it explicitly reports zero
native-eligible rows, unresolved item history, and
`sourceCompletenessClaim=false`.
Focused tests on Python 3.15.1 cover successful reconciliation, changed bytes,
and path traversal. Latest receipt:
`OWNER_LOCAL_EVIDENCE`.

At 09:55 AEST, the owner-local source handoff was regenerated against the current
ledger using the explicitly selected repo-local Python 3.15.1 interpreter. It
again verified 25/25 current indicator capture byte hashes, 8/8 quality
statement locators, the Standard PDF and the 817660 set capture. The current
ledger SHA-256 is `0023be9b14599ee57f47cc8aa0af4753e8bb0121322aa0d705f05b7286bf1e9a`;
the private receipt SHA-256 is `dd194021be792db5b8485925e1117394bad669a87188ad348e4d9f8f60ee42d6`.
The handoff still has zero catalogue bindings and zero native-eligible records,
does not copy definition prose or infer indicator-to-statement links, and keeps
unresolved item history and `sourceCompletenessClaim=false`. This revalidates
the local captured slice only; it does not resolve AC-16/17, assigned catalogue
identities, native owner approval, or source completeness. No native data changed.
Receipt: `OWNER_LOCAL_EVIDENCE`.

## 28 October edition-bound source-version key correction

Review found the candidate `IndicatorVersionKey` formula used only
`IndicatorKey` and `SourceSHA256`. Because the catalogue defines `CaptureKey` as
an exact captured representation bound to an edition and verified byte hash,
hash-only keying could collapse identical bytes associated with distinct
editions. The candidate formula now uses
`indicator-version:<IndicatorKey>:<CaptureKey>`, and requires the assigned
catalogue owner's exact key. The local preflight now leaves
`IndicatorVersionKey` null while the catalogue binding is absent; it does not
mint a provisional native identity. The existing focused assertion was updated
to match the held state; no test suite was run in this continuation.

The corrected local handoff ran at 09:57 AEST under repo-local Python 3.15.1
and still verified 25/25 indicator captures, 8/8 quality-statement locators,
the Standard PDF and the 817660 set. All 25 `IndicatorVersionKey` values remain
null, native-eligible rows remain zero, item history remains unresolved and
`sourceCompletenessClaim=false`. Python compilation and JSON parsing succeeded;
no native data changed. Receipt:
`OWNER_LOCAL_EVIDENCE`
(SHA-256 `144501baf8f8a5918512eb136b478b9d98646dae4f11ac7ba289f7d6d777214e`).

## 28 October full catalogue payload search

At 10:00 AEST, the installed M365 CLI read all 852 items from the exact
`PPG External Publications` list (list ID
`PRIVATE_NATIVE_IDENTIFIER`). The response had 852 unique
`RecordKey` values and 852 parseable `RecordJSON` payloads. A full in-memory
scan of title and payload fields searched all 25 current and 17 historical
METEOR item identifiers, the selected Standard PDF filename and the selected
Stroke edition marker; it found zero matches. A separate title-contains-Stroke
query also returned zero. No catalogue owner handoff or native change was
observed. This exact-list result is stronger than the earlier title-only
filename query, but it does not establish absence from other SharePoint
libraries or stores, and no file-library content-hash search was performed.
Receipt SHA-256 is
`aa76f46cf0ffb880c4d438c79b20d548327b7284e15def7e3aa8cea8c00b326e`;
owner-only receipt:
`OWNER_LOCAL_EVIDENCE`.

## 28 October local edition-binding guard

Review of the local preflight found that it checked current item IDs, codes,
source URLs, order and hashes but did not require each row's source-edition
assertion to match the selected set. The preflight now requires all current
indicator rows to assert `meteor:stroke-ccs:2026` and all eight quality
statements to assert `acsqhc:stroke-ccs-2026` before accepting their source
locators. These local ledger assertions remain distinct from the external
catalogue `EditionKey`, which stays null until supplied by its assigned owner.

The corrected preflight ran at 10:01 AEST under repo-local Python 3.15.1. It
verified all 25 current indicator captures, eight quality-statement locators,
the Standard PDF and the 817660 set capture. All prepared indicator
`IndicatorVersionKey` values remain null; native eligibility is zero and source
completeness remains false. Python compilation succeeded; no test suite was run
and no native records changed. Receipt:
`OWNER_LOCAL_EVIDENCE`.

## 28 October current set-member reconciliation

The edition guard review also found that the local handoff checked the 817660
set page's bytes and declared member count but did not independently match the
prepared IDs to the set's linked item identities. The preflight now parses
anchors from the exact hash-verified set capture and requires all 25 prepared
current indicator IDs to occur once each in the same source order. The captured
page contained 29 METEOR item links overall; all 25 expected current members
matched in order, with no missing or duplicate expected member. This link check
does not establish item-level succession from the 2019 edition.

The corrected source handoff ran at 10:02 AEST with repo-local Python 3.15.1;
all 25 indicator captures and set memberships, eight quality-statement
locators, and the Standard PDF were verified. `verifiedCurrentSetMembers=25`,
all prepared `IndicatorVersionKey` values remain null, native eligibility is
zero, and source completeness remains false. Python compilation succeeded; no
test suite was run and no native data changed. Receipt:
`OWNER_LOCAL_EVIDENCE`
(SHA-256 `176382e315155fcf7f9f26a8b92e5012c6cc0c1d37b1379c2d2cb3afa7c23e5b`).

## 28 October focused regression verification

The focused test run initially found that the synthetic quality-statement
fixture lacked the required `acsqhc:stroke-ccs-2026` source-edition assertion.
The production guard correctly rejected the incomplete fixture, so the fixture
was updated to reflect the contract. The focused Python 3.15.1 run then passed
all three tests, covering byte-verified handoff construction, changed source
bytes, and path traversal refusal. A fresh production handoff run again
verified 25/25 indicator captures and current-set memberships, 8/8 quality
statement locators, the exact PDF, and the set capture. Its deterministic
output SHA-256 matches the existing 10:02 receipt above; no duplicate receipt
was retained. Zero catalogue bindings/native-eligible records, unresolved item
history, and `sourceCompletenessClaim=false` remain. No native changes occurred.

## 28 October fresh catalogue payload scan

At 10:10 UTC, CLI for Microsoft 365 read the exact `PPG External Publications`
list (ID `PRIVATE_NATIVE_IDENTIFIER`) in one 1,000-row page. All
852 returned rows had unique `RecordKey` values and parseable `RecordJSON`.
The local scan found zero rows containing any of the 25 selected current or 17
historical METEOR item IDs, and zero rows whose payload contained “Stroke”.
This does not establish absence from other SharePoint libraries or stores and
does not substitute for assigned owner-issued catalogue identities. No list
item or permission was changed. The raw response is retained privately at
`OWNER_LOCAL_EVIDENCE`
(SHA-256 `cd640775b5cc7b8914c90507def12e753d1016c4a3e0a7e93b691b2b1b9aa15e`);
the sanitized scan receipt is
`OWNER_LOCAL_EVIDENCE`
(SHA-256 `23196f377ca356222b92dba8c0b9f76432a2734665c1b1c6f9d189668d3e9807`).

## 28 October repeatable source-attribute handoff

The earlier source-attribute receipt established that each current METEOR
capture contains concise structured attributes, but the prepared handoff did
not emit them. The repeatable preflight now extracts `RepresentationClass`,
`DataType`, `UnitOfMeasure`, `Format`, and `IndicatorType` from their exact
identified source cells, retaining the field ID and normalized-value hash. It
also audits the normalized byte/word counts and hashes for computation
description, computation, numerator, and denominator fields without copying
their prose. `accreditation-indicator-definitions-v2.json` preserves v1 and
adds the evidenced optional `IndicatorType` field; the preflight output schema
is v2. These are locally prepared source assertions, not measurements,
applicability decisions, native records, or catalogue CaptureKeys.

The focused repo-local Python 3.15.1 test command
`./.venv/bin/python -m unittest tests.test_accreditation_indicator_preflight -v`
passes 5/5, covering exact attribute extraction, refusal of missing or
duplicate attributes, changed-byte refusal, capture-path traversal refusal,
and alignment between extracted attributes, preflight-only audit fields, and
the additive v2 contract.

## 28 October evidence-library source-identity and capture-hash inventory

The exact `PPG Review Evidence` list reports 4,800 items. A fresh CLI read
selected item ID, filename/title, source URL/key, source edition, capture kind,
document key and capture hash fields, returning all 4,800 rows in one
5,000-row page with unique item IDs. It compared the existing metadata with
all 78 unique capture hashes, 103 exact requested/identity/final URLs, and 78
capture filenames from the pinned Stroke source ledger. No capture hash, exact
source URL, SHA-256 source-URL key, original filename, or file name matched.
This narrows discovery beyond prior title and filename queries but does not
prove that files with absent or stale metadata lack matching bytes; no native
file bytes were downloaded or changed. No schema, item, permission or version
was modified.

The private raw response
`OWNER_LOCAL_EVIDENCE`
is mode 0600 and has SHA-256
`c5c3eb53b3cf906e0a76350a540a0e26a2de43b5aae16304455a0ed066651ebc`.
Its private audit is
`OWNER_LOCAL_EVIDENCE`.
The broader metadata response is mode 0600 with SHA-256
`992b167435f8de6e25cc4a3711ad5d61854d12ed5efd41e0be5ccbd6961ea2ca`; its
audit is mode 0600 at
`OWNER_LOCAL_EVIDENCE`
(SHA-256 `21ba59f3c88dda215b11e6c02f3ab7452ad9a11a8c2ac932a7cb5d6a9c0b596b`).
AC-18 remains open: exact catalogue CaptureKeys/EditionKeys and assigned native
owner are missing, item-level METEOR history is unresolved, and source
completeness remains false.
A fresh production run verified all 25 current indicator captures and set
memberships, all eight quality-statement locators, the exact Standard PDF and
the current METEOR set capture. The output has zero external catalogue
bindings, zero native-eligible rows, unresolved item history, and
`sourceCompletenessClaim=false`. No native record, field, permission, or source
file changed. Mode-0600 receipt:
`OWNER_LOCAL_EVIDENCE`
(SHA-256 `aec583d3aee0e71509965b0b2a2c60b5920dea916dec3d6bc8f2d3217fe1bfba`).

## 28 October exact native indicator-target check

A fresh exact-target `m365 spo list get` returned that
`PPG Standard Indicator Definitions` does not exist at the qualified Clinical
Leadership site. The site's current list inventory omits that title. It does
contain `PPG Standard Requirements`, `PPG External Publications`, and
`PPG NSQHS Recovery Requirements 20261025`; none has been treated as the
indicator-definition target. Since the planned target is absent, an assigned
owner check for that object is unresolved. This does not establish absence in
other sites, nor authorize creating a list. No schema, item, permission, or
version changed. Private mode-0600 receipt:
`OWNER_LOCAL_EVIDENCE`
(SHA-256 `1667ca93dd0345d096d3780eccac8158fb27edfa6fd9aaee09ae297864e83c3d`).

A follow-up read of the existing `PPG Organisational Roles`, `PPG Role
Appointments`, and `PPG Responsibility Assignments` lists found 3, 4, and 3
rows respectively. Every role, holder, document, and evidence reference in
those rows is explicitly fictional; these registers establish no real assigned
owner for the missing indicator-definition target. The exact site Owners-group
membership was not inspected, so this remains a bounded role-register result.
No list or schema was created. Private mode-0600 receipt:
`OWNER_LOCAL_EVIDENCE`
(SHA-256 `508ea0cc20044476f9d9d462ceb30f9aae5930fdb60b2daa494b5aba97a40c32`).

## 28 October selected-source origin and manifest reconciliation

A direct CLI `curl` 8.7.1 GET of the selected June 2026 Stroke Clinical Care
Standard PDF and DOCX returned HTTP 200 from their exact requested official
URLs with no redirect. The PDF's 2,195,414 bytes and SHA-256
`1c14af6b978d61c259b1708f964a7048e1e51fb9094bbfd9ba899ada046b9945`, and the
DOCX's 2,244,947 bytes and SHA-256
`dd00c3804c3d29a1412f6dd9b439d4ccf8ef0108c906966b224221819054a77b`, match
their existing source-ledger captures byte-for-byte. The frozen EC T1-NSQHS manifest
(`OWNER_LOCAL_EVIDENCE`, 180
entries, SHA-256 `3e62ef3453958dbc40ebd2fc52ad884f206f75eccb57620a33f118770c9169f0`)
contains no exact Stroke PDF URL or any string matching both Stroke and
Standard. Its frozen May 2021 NSQHS scope was not expanded. This qualifies the
publisher endpoint and local byte identity; it does not prove source
completeness, METEOR item history, FS/EC flow acquisition, or native capture
persisted for the selected Stroke source. Private mode-0600 receipt:
`OWNER_LOCAL_EVIDENCE`
(SHA-256 `513bc2a4fcd4cf185c4932c22477cd8519c3b259bac6930a760a086411e08ab5`).

## 28 October focused accreditation regression set

After the additive AC-18 changes, repo-local Python 3.15.1 ran the five
affected accreditation suites: register, contract, normative audit,
improvement, and indicator preflight. All 56 tests passed. This is local
regression evidence for the selected suites; it does not establish native
indicator persistence, item-level METEOR lineage, or source completeness.
Private output: `OWNER_LOCAL_EVIDENCE`.

## 28 October source-assertion reconciliation fix

Review found that the local indicator preflight verified each captured page's
bytes but copied `PublisherCode`, `releaseDate`, and `registrationStatus` from
the prepared ledger without comparing them to the same page. The builder now
checks the code against the exact `short-name` prefix, the date against
`content-release-date-value`, and the status against
`content-registration-status-value` (whitespace before punctuation is
normalized for comparison). Output retains capture-field IDs and normalized
value hashes in the local-only `PublisherAssertionEvidence` object; no source
title, definition, calculation, numerator, or denominator prose is copied.

The exact captured source set reconciles all 25 publisher codes, dates, and
registration-status assertions. Focused regression cases reject mismatches in
each of those three ledger fields. This verifies metadata assertions within the
selected 25-item set only; METEOR item history, complete source coverage,
catalogue bindings, and native population remain unresolved. No native data or
permissions changed.

## 28 October complete selected-capture accounting pass

A fresh read-only audit verified the 78 unique paths in the pinned source
ledger under the acquisition root. Every SHA-256 matched, all supplied byte
counts matched, paths stayed within the root, and no path was duplicated. One
historical METEOR set receipt has no expected byte-count field; its source hash
matched. The ordered source-to-prepared-node ledger contains all eight quality
statements and 25 current indicator definitions, each bound to exactly one
capture receipt with unique keys and indicator IDs. The full capture audit
receipt is mode 0600 at
`OWNER_LOCAL_EVIDENCE`
(SHA-256 `5d27cd8ed2664c1a8adb68f75b1c222640c5b759da8115c019bd5318283dc42a`).

This closes the selected-ledger path/hash and prepared-node binding check. It
does not resolve item-level METEOR succession or revision sequences, prove
completeness outside the selected source set, or authorize native population;
`sourceCompletenessClaim` remains false.

## 28 October native-standard and snapshot regression

Repo-local Python 3.15.1 ran `tests.test_native_standards` and
`tests.test_review_snapshot_delta`; all 13 tests passed. Together with the 56
focused accreditation tests above, 69 selected local tests cover the additive
contract/preflight, register and hierarchy checks, source linkage, and snapshot
behavior. No native indicator schema or record was written. The exact indicator
target/owner and item-level METEOR history remain unresolved. Private output:
`OWNER_LOCAL_EVIDENCE`.

## 28 October authenticated Site Contents target refresh

The already-authenticated internal-browser session opened Site Contents for
the exact the retained private group SharePoint site. Its rendered inventory
contained 51 list links and no next, previous, or load-more controls. The exact
`PPG Standard Indicator Definitions` target was absent. `PPG External
Publications`, `PPG Framework Editions`, and recovery lists were present but
were not treated as substitutes. The browser returned to the original NSQHS
Technical Pilot page after this read. No list, schema, record, permission, or
version changed. This does not establish an assigned indicator owner or
permission to create a replacement list. Private mode-0600 receipt:
`OWNER_LOCAL_EVIDENCE`
(SHA-256 `566937fb74d0f34a10b6996ab3960d3915b361b738ff41a897014dca0d270ad4`).

## 28 October fresh exact-target and owner-register revalidation

At 03:42:53 UTC, the exact-title CLI read again returned “list does not exist”
for `PPG Standard Indicator Definitions`. A fresh FlowAgent `GetTables` call
returned 81 lists for the same site and had no exact-title match. Fresh reads
of `PPG Organisational Roles`, `PPG Role Appointments`, and `PPG
Responsibility Assignments` returned 3, 4, and 3 rows; every role, holder,
document, or evidence reference in those results is explicitly a fictional
fixture. These registers establish no real assigned indicator/catalogue
owner. This still does not prove the absence of a site owner or an assignment
elsewhere, and it does not authorize creating a list. No native state changed.
Private mode-0600 receipt:
`OWNER_LOCAL_EVIDENCE`
(SHA-256 `aac5943304ee55c34495ef79398b60bea18a32687f5da689a80197ad1cc924c7`).

## 28 October indicator-set link validation review fix

Review found that a member link using `http`, a different host, credentials,
an explicit port, or query/fragment data could be ignored by the parser while
the relation's `data-relation-item-id` still matched. The parser now accepts
only canonical relative content paths or HTTPS links on the exact METEOR host,
rejects query/fragment variants, and counts malformed content links as a
mismatch even if a second valid link is present. This closes a local identity
validation gap without changing the source ledger or native state. The focused
`tests.test_accreditation_indicator_preflight` module passes all 16 tests on
Python 3.15.1; `git diff --check` passes. Item history, source completeness,
assigned catalogue capture identities, and native indicator population remain
unresolved.

A fresh run of the corrected preflight against the pinned source ledger and
capture directory verified 25/25 indicator bytes, 8/8 quality-statement
locators and captures, and all 25 ordered current set members. It retained
zero catalogue bindings, zero native-eligible records, unresolved item
history, and `sourceCompletenessClaim=false`. The mode-0600 output is
`OWNER_LOCAL_EVIDENCE`
(SHA-256 `8bd36908a19ed37aab7e3fe36127cb0e65cd9b2f8f928e68316921ec588c6d40`).
This verifies the existing captured source set still passes the stricter local
link check; it does not clear the native handoff or completeness gates.

## 28 October indicator-set completeness review fix

The Conductor review found that the local preflight searched every link in the
METEOR set page, retained only IDs already present in the expected 25-row
ledger, and then compared that filtered result to the ledger. An unexpected
additional indicator could therefore be ignored. The verifier now reads only
the publisher's `Indicators linked to this Indicator set` relation field and
compares every ordered `data-relation-item-id`, including duplicates and
unexpected IDs, against the exact ledger member sequence. It also requires the
single content link within each relation to resolve to that same ID; a matching
row attribute cannot mask a changed or misdirected link. This keeps glossary
links and the superseded-set relation outside the indicator denominator while
preventing extra members or broken identity navigation from being silently
discarded.

Three regression cases add an unexpected member, duplicate an existing member,
and mismatch a relation ID with its content link; all now fail. The focused
`tests.test_accreditation_indicator_preflight` suite passes all 8 tests on
repo-local Python 3.15.1. A fresh preflight against the
retained captures still verifies 25/25 current definitions and 8/8 quality
statements, with zero catalogue bindings and zero native-eligible records;
item history remains unresolved and `sourceCompletenessClaim` remains false.
The private output is `PRIVATE_LOCAL_EVIDENCE`
(SHA-256 `aec583d3aee0e71509965b0b2a2c60b5920dea916dec3d6bc8f2d3217fe1bfba`).
The first test attempt hit a full system temp volume before test setup; rerunning
with `TMPDIR` on the PortableSSD test directory passed. No native record changed.
