# T2 Queensland Health directives — native metadata delivery, 28 October 2026

The source-host integration blocker is resolved in the current qualified working
implementation. All **47 official-index candidates and a separate scope manifest**
are saved, read back and replayed in the source and isolated recovery Lists.
They are 48 source-observation Collections, **not 47 accepted Publications or
acquisition targets**. T2's full metadata milestone remains open because its local
reference denominator and publication/representation qualification are unfinished.
The full track is not archived.

## Source snapshot and current verification

The retained official [Health service directives index](https://www.health.qld.gov.au/system-governance/policies-standards/health-service-directives)
returned HTTP 200 at 10:24 UTC and contains 47 table entries: 23 Health Service
Directives, 12 Guidelines, two Standards, nine Protocols and one Fees and charges
register. Its 235 field observations retain title, document type, document number,
publisher-stated scope and topic, plus all 47 offered links. Fields absent from
the index remain unknown; publisher scope is not local applicability.

This follow-up's exact CLI index GET returned **403**. No user-agent cycling,
new client, authentication reset or retry was used to defeat it. The failure is
scoped to that request, not SharePoint or every access route. The retained HTTP
baseline was not advanced. A separate normal browser tab displayed **1–47 of 47**
entries. All five visible fields and all offered links match the retained snapshot,
with zero observed changes. The new evidence is a derived visible-DOM table and
accessibility snapshot; no current HTTP-body hash or response headers are invented.
No linked policy, spreadsheet, PDF or local PPG document was opened.

## Integrated source boundary

New Python/Node source-URL helpers admit only HTTPS on the exact Commission and
Queensland Health hosts. Foreign/lookalike hosts, user credentials, nonstandard
ports, fragments, raw controls, spaces and backslash normalization are refused.
The existing Python official_url and Node checkRows call those helpers; no alternate
writer or spoofed Commission URL is used. The change does not grant acquisition
rights or accept publication identity, edition, status or clinical applicability.

The existing two caller files were already untracked work. Only the small new
helpers, tests and [minimal integration patch](../conductor/tracks/ppg_external_publication_catalogue_20261024/qh-source-boundary-integration.patch)
are incorporated into this scoped commit; complete pre-existing caller files were
not claimed or committed wholesale. Private preimage/postimage hashes demonstrate
the actual integrated working source used for tests and native execution. The
patch supersedes the earlier isolated-only proposal. A clean release/package of
the pre-existing implementation is not qualified by this slice.

Review caught a direct-script import regression when the helper was introduced.
Both module imports and the existing direct-script --help route now pass under
the qualified Python 3.15.1 profile. The guard also has Python/Node parity checks
for default TLS ports and URL normalization hazards.

## Native records, replay and recovery

The existing records.persist/native.connect owners perform serial create-only
save. Fresh exact-list identity, versioning, permissions, indexed unique keys,
subscriptions, receivers, rules, owner alert targets and same-client realtime
binding passed before each target. The scoped flow audit observed 95 flows and
inspected 35 active definitions; zero relevant file triggers or source-catalogue
polling candidates were found, including 14 active recurrence definitions. This
is not a tenant-wide guarantee. No flows, subscriptions, notification delivery,
permissions or authentication selection changed.

Each candidate retains its observed source-entry identifier and field evidence.
Every new real row is Proposed, Unknown, Unclassified, metadata-only, with null
PublicationKey/EditionKey and requiredCapture=false. Issuer identity, edition,
dates, status, required representations and reuse basis remain explicit unknowns;
Queensland Health is recorded as the hosting body, not inferred as every issuer.
No T1 reference row, accepted mapping or human decision was altered.

| Unit | Result |
| --- | --- |
| Real T2 native rows | 47 candidate observations + one separate scope manifest = 48 per target |
| Source | 900 prior rows preserved; **948 current business rows** |
| Recovery before separate maintenance fixture | 905 prior rows preserved; 953 rows after the 48 real additions |
| Final recovery | **954 = 948 business + five fictional fixtures + one recovery-only control** |
| Full business graph | All 948 source keys and assertions reconcile to isolated recovery |
| Real-row replay | Zero creates in both targets |
| Source kinds | 53 Publications, 25 Editions, 71 Captures, 85 Collections, 611 References, 103 Proposed Resolutions |
| New accepted identities/editions/captures/references | Zero |
| T1 preserved | Frozen 248 primary source rows, 81 human no-retrieval decisions, 69 accepted representations and 23 evidenced/46 unknown edition associations |

Three native browser samples cover a Directive, Guideline and Protocol candidate.
Titles, Proposed/Unknown/no-capture states and the official-index destination
render correctly in the existing view. Access uses the existing same-owner browser
session. No edit or comment was made, no other-user test was imposed, and the
separate tab was closed. Deeper accepted Publication/Edition/Capture paths are
not claimed for these unresolved source observations.

A **separate recovery-only fictional fixture** qualifies one create and one
conditional update through the existing exact-ETag owner. A stale ETag returns
**412**, its simulated correction survives, replay of the old payload is refused,
and replay of the corrected payload creates nothing. Both native versions are
retained; all 953 pre-existing recovery rows remain unchanged. This is a simulated
edit, not a real human decision, and adds no real publication or source item.

The downloaded metadata exports and source/browser evidence form a **23-member
support package**. Its hashes, complete local reconstruction and deterministic
package replay pass. Native metadata reconstruction covers all 48 real T2 rows
and the complete 948-record business graph. Supporting files were not uploaded
to a native library; no policy original was acquired or restored. Package SHA-256:
`f6bdb895bb0bdc4b26de684e5fc5954ce534ef5a7998e98f31acd9796938bd1f`.

## Maintenance harness and tests

The offline QH reconciliation helper accepts only the exact hash-bound index
contract. Failed retrievals, missing/truncated/changed-parser pages, incomplete
pagination and older snapshots hold the baseline. Duplicate/unchanged polls are
idempotent. Additions, apparent removals, changed metadata/links and changed bytes
at the same URL produce review leads only; they do not change catalogue status,
identity, edition or applicability. No baseline is automatically advanced.
The real 403 receipt passes this same failure/hold path.

**40 focused Python checks** pass: three source-guard/integration checks, 18 QH
parser/refresh checks and 19 existing catalogue checks. **17 Node checks** pass:
four QH guard/partial-batch/preservation checks and 13 existing catalogue checks.
The affected new modules were rerun after fixes; unchanged checks retain their
successful scoped results. Python 3.15.1 and the existing qualified dependency
profile were verified. Selected tracked source/tests also pass in an isolated directory (20 Python/one Node check), without the pre-existing untracked callers. Caller integration tests remain separate private qualification evidence. No whole-suite, hosted CI or release claim is made.

## Gates and exact remaining work

| Gate | Current evidence and remaining action |
| --- | --- |
| A1: source and reference scope | Selected 47-row table is dated and fully accounted, with current browser verification. **No qualified T2 local occurrence denominator is selected.** Locate an already-extracted QH occurrence ledger with source identity/edition, hash and offsets, or explicitly record a bounded uninspected reference scope. Do not count the 611 T1 References as QH coverage or review local policies to fill the gap. |
| A2: native dispositions | All 47 source observations have native Proposed records. Their publication identities and T2 reference dispositions remain unqualified; these are not accepted Publication entities. |
| A3: identity/provenance | Field evidence, null/unknown states and the unchanged T1 graph are verified. Qualify further publisher identity evidence before linking to Publication/Edition entities; titles and URL shapes are insufficient. |
| A4: native usability | Three representative source-candidate displays pass. Qualified publication/edition/capture and local-reference navigation must be tested when those entities exist. |
| A5: maintenance/recovery | Native 48-row reconstruction, exact-ETag conflict/preservation, replay and focused failure fixtures pass. Live CLI index refresh remains 403; normal browser/manual verification works, with derived evidence and the HTTP baseline held. Wider source/referral state is not qualified. |
| EC-07 / acquisition | **Not eligible:** metadata milestone is open, required per-item representations/rights/access denominator is unestablished. Index rows and observed links are not an acquisition cohort. |
| EC-08/09/10 and archive | No T2 originals acquired. Reassess only after metadata and acquisition gates; wider NSQHS, T3 other-QH and T4 Ahpra/Board scope remain commissioned and unfinished. |

The remaining source inputs are evidence requirements, not a new clinical panel,
other-person test or invented permission gate. Unsupported editions may remain
explicitly unknown under the existing policy; publication identity, rights and
representation requirements still need evidence. Preserve all 81 no-retrieval
decisions. Do not substitute zero for an unknown denominator or reduce scope to
obtain archival.

Private evidence: `.local/t2-qh-directives-native-20261028-v1/` contains source
preimages/integration pins, retained-versus-current index reconciliation, guarded
save journals, native exports, browser samples, conditional fixture receipts,
failed-poll reconciliation, versioned support packages and test logs.
[Conductor review and applied fixes](../conductor/tracks/ppg_external_publication_catalogue_20261024/t2-native-review-20261028.md).
