# NSQHS discovery qualification — 25 October 2026

> Historical technical evidence: observations, test results, permissions and task-state language below refer to their dated checkpoints. Later owner-only technical results supersede earlier partial-status statements; current delivery status is recorded in the [accreditation plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md). Other-person testing belongs to the roadmap. These records do not establish current clinical authority or production acceptance. Exact original text and operational bindings are preserved in owner-local evidence.

The selected native RSS snapshot chain is qualified for fresh read, supplied-data
SHA-256, immutable persistence and unchanged replay. Full FS-01–04 acquisition
and the standards-sourcing track remain incomplete. Existing source/catalogue
owners retain their native objects; this increment uses two separately owned,
manual-only discovery flows and an isolated personal-library folder.

## Observed results

| Check | Actual result | Limit |
| --- | --- | --- |
| Native RSS reader | Two successful standard RSS reads, 10 complete FeedItem projections each | Connector projection, not raw RSS XML; no full-history assertion |
| Native RSS persistence | Two further successful runs; first creates one 46,242-byte snapshot, replay creates zero | One fixed public Commission feed; no catalogue or clinical writes |
| Integrity | Native Office Script SHA-256 equals independent Python hash of the exact native saved bytes; 14 signed action artifacts size/MD5 verified | Hash covers complete canonical FeedItem JSON, not publisher XML |
| Unchanged replay | Same key, bytes, file ID, ETag and version 1.0 | Fresh RSS was read; this is distinct from retained-snapshot resume |
| Durable file claim | Server create with overwrite=false refused a controlled collision (HTTP 400); existing bytes/pin/version preserved | No claim of publication/edition association or business checkpoint |
| Copy recovery | One separate native recovery copy, byte exact at version 1.0 | Not an isolated flow/environment restore or interrupted-run recovery |
| Source URL | Literal publisher feed URL in actual native input/report; no since filter | Native final URL/redirect chain is not exposed or qualified |
| Sitemap index | Native URL acquisition, byte readback and XPath parsed the eight declared children | Native index bytes differ from the prior reference; dynamic discovery changes are observed without inferring an edition |
| Native child acquisition | Latest run `PRIVATE-NATIVE-RUN-0018` failed at `S01_Upload_fixed_source` for page 1 with connector 502/inner 500; `S01_Probe_stage` returned expected 404 and the child destination remains absent | Do not retry the unchanged connector request or claim native child acquisition |
| FS-01.4 route disposition | Explicit hold recorded: the existing standard OneDrive `Upload file from URL`/CopyFile path is the only external-download action selected for this lane and it failed with BadGateway/502; no alternative standard-only external-download action is specified or qualified here | FS-01.4 deliverable is complete as a hold; native child transfer FS-06.3 remains deferred unless route/source support materially changes |
| Fresh public discovery | All eight child URLs returned HTTP 200 via bounded no-redirect CLI capture on 25 October | One of eight pages matches the fixed flow's pinned byte/hash; seven differ. Captures are discovery evidence only, not native connector acquisition or staging |
| Merged scoped leads | 164 literal-URL leads / 282 source occurrences across RSS/maps/resource and advisory indexes | Discovery leads only; HTML pagination completeness remains false |
| Catalogue bridge | Fresh eight-map CLI observations appended to the prior provenance-preserving leads (446 total occurrences), then read-only exact `OfficialURL`/`EvidenceURL` join against the 548-row catalogue export: 34 lead URLs have identity-row candidates (32 single-publication candidates, one multi-publication conflict, one without a publication identity); 130 unmatched. All 164 fresh scoped URLs were already in the prior set; their new source occurrences are retained | Candidate handoff only; no identity decisions, catalogue writes, or promotion of lead URLs |
| Private recovery export | 16 members; ZIP CRC and every manifest SHA-256 verified | Local export verification only |
| Local isolated extraction | All 16 manifest members' digests verified before and after a separate local extraction | Native isolated flow/environment restore and replay remain unqualified |
| Final native state | Both owned flows Stopped; actual owner alerts Off; five RSS successes and three sitemap-flow failures preserved | No schedule, mail, optional adapter or new sharing enabled |

The native index digest differed from its reference because generated lastmod
values changed. Its eight child URLs were unchanged. The original strict failure
and earlier bytes remain retained. The explicit XML/RSS discovery-only
observe-changes policy accepts a verified, well-formed observation with a changed
reference digest; it does not infer a new edition or weaken existing strict
publication/PDF acquisition. The latest native sitemap run again reached page 1,
where the OneDrive connector returned 502 with an inner 500 from the source
download. Its stage probe returned 404 before upload, and a fresh CLI read-only
capture of page 1 matches the fixed expected byte count and hash. Pages 2–8 also
downloaded successfully over the bounded CLI route, but their current hashes do
not match the flow's fixed expected hashes. No mismatched data was copied into
the create-only stage and no unchanged failing connector download was retried.

The exact retained-snapshot RSS resume form is now natively qualified once using
the verified snapshot key. Run `PRIVATE-NATIVE-RUN-0017` read the
retained pin and saved content and succeeded; the RSS flow was then returned to
Stopped and read back through the CLI. Two fictional recovery runs now qualify
the missing-canonical-snapshot hold and edited-content/stale-hash hold; both
stopped before snapshot save/report. At that point, native version/ETag edit and
interrupted-run tests were still open; the final FS-05 continuation below records
the version hold and fixture-backed interruption/resume evidence.

The read-only catalogue bridge output is
`OWNER_LOCAL_EVIDENCE`. It adds 164
occurrence-level citations from the eight fresh CLI sitemap captures to the
prior 164 scoped leads, preserving source URLs and hashes, then matches against
the saved 548-row catalogue export from 25 October at 15:10 local time. Exact
URL matches remain candidates for the catalogue owner to reconcile; the bridge
does not create or change catalogue records. A verified local extraction of the
recovery archive is separately recorded under
`OWNER_LOCAL_EVIDENCE`; it does not
qualify a native isolated restore or an execution from that restore.

## Portable implementation and checks

- `scripts/ppg_sourcing_rss_flow.py`: fixed-feed standard reader.
- `scripts/ppg_sourcing_rss_persistence.py`: serial manual fresh/resume graph,
  pinned supplied-data Office Script, server create-only persistence, exact
  before/content/after verification and false decision/checkpoint flags.
- `tools/source-integrity/rss_projection.ts`: bounded pure canonical projection
  and UTF-8 SHA-256; no workbook, network or external runtime access.
- `scripts/ppg_sourcing_snapshot_flow.py`: serial bounded XML source scopes,
  DTD/entity/root guards, strict pins and explicit discovery-change policy.
- `scripts/ppg_sourcing_discovery.py`: provenance-preserving scoped merge and
  native FeedItem snapshot CLI; duplicate GUID variants remain explicit.

Repo-local Python 3.15.1: 25 focused unittest cases passed. Node projection suite:
16 checks passed, including Unicode/SHA parity, input refusal and no workbook or
network access. These include changed old-dated content, duplicate/conflicting
GUIDs, missing feed observations, missing children and layout failures. Those are
local fixture results, not native changed-source runtime qualifications.
A further 50 affected existing integration/discovery regression tests passed.
The repo-local environment has no pytest; tests use their native unittest runner.

```sh
.venv/bin/python -m unittest tests.test_sourcing_snapshot_flow tests.test_sourcing_discovery tests.test_sourcing_rss_flow tests.test_sourcing_rss_persistence -q
node --test tests/test_rss_projection.mjs
.venv/bin/python -m scripts.ppg_sourcing_discovery --native-feed-report /absolute/private/native-report.json --output /absolute/private/new-snapshot.json
```

The CLI consumes the earlier `ppg-native-rss-observations-v1` report with all nine
FeedItem fields and explicit false flags. It refuses overwrite. It does not itself
authenticate provenance or deploy a flow. Do not substitute the final persistence
receipt (which has no items) for that input.

Catalogue candidate handoff was generated by
`scripts/ppg_sourcing_catalogue_bridge.py` from the merged discovery report and a
fresh catalogue export. It joins only exact lead URLs to existing Publication,
Edition and Capture identity rows, preserving occurrence-level provenance. It is
read-only and deliberately leaves ambiguous and unmatched leads unresolved.

## Recovery/operator handoff

Private receipts are under `OWNER_LOCAL_EVIDENCE` and
`OWNER_LOCAL_EVIDENCE`. Keep them private: native bindings and
signed artifact locators must not be published. Main entry receipts:
`persistent-first-verification.json`, `persistent-replay-verification.json`,
`persistent-{replay,collision,recover}-observation-proof.json`,
`private-recovery-export-proof.json`, both `qualification-final-stopped-proof.json`
and `policy-first-complete-actions.json` (all 427 actions across five pages).
The source owner's separate acquisition/association evidence remains authoritative
for their selected objects; these discovery flows do not replace that producer.

Before running, read exact current definition/connections/creator/alerts and
terminal histories. Enable only the selected owned manual flow. For RSS, select
`sourceKey=nsqhs-rss`; leave resume empty for a fresh read. Inspect
`Report_snapshot`: sourceURL, snapshotKey, itemCount, payloadBytes, creates,
snapshotPin and the explicit false decision fields. Independently verify stored
bytes and native pin. To resume a retained snapshot, enter its 64-character lower
hex key in `resumeSnapshotKey`; do not manufacture a key or retry a missing file.
The graph is implemented and locally checked. The retained-snapshot resume form
was invoked with the verified key and succeeded as described above. Missing
canonical snapshots and edited-content/stale-key mismatches have separate native
hold evidence. The final FS-05 continuation below records the subsequent
version/ETag hold and the fixture-only interruption case. No missing key is to be
manufactured.

On an uncertain create, read existing path, bytes and metadata first. If exact,
reuse it; if absent, reconcile the failed run before a separately authorised
fresh invocation; if edited or mismatched, preserve it and hold. Never overwrite,
advance a checkpoint, assign edition identity or treat feed disappearance as
withdrawal. Recovery-copy proof does not authorise replacing the source snapshot.
At a terminal point stop the flow and verify actual alerts remain Off. Export
current definitions, non-secret binding references, parser/script pins, manifests
and evidence before a future isolated restore; verify every manifest digest.

## Remaining gates and next actions

1. Complete the existing source owner's selected page/PDF metadata acquisition,
   association/commit/checkpoint integration and exact consumer accounting.
   Keep native finalURL/redirect evidence separate from no-redirect CLI captures.
2. FS-05.3c native version/ETag hold is complete. The durable-claim interruption
   is covered by the association component fixture with explicit resume; a
   separate native interruption remains unqualified. See the final FS-05 section.
3. FS-01.4 route disposition is complete as a specific hold. The exact sitemap
   flow run `PRIVATE-NATIVE-RUN-0018` was re-read: the flow is Stopped,
   the creator matches its retained owner, all three run histories are terminal,
   `S01_Upload_fixed_source` is `BadGateway`, and the pre-upload stage probe is
   `NotFound`. Keep the eight bounded CLI captures as discovery-only evidence;
   seven current maps do not match the flow's fixed pins. Do not retry unchanged
   connector inputs or claim native child acquisition. Revisit only after a
   material source/connector or qualified standard-route change; until then
   FS-06.3 remains deferred.
4. Qualify authoritative-page extraction/layout/pagination, changed-source and
   human-edit conflict cases, publication/edition association and affected-case
   handoff against the existing catalogue owner contract.
5. Restore into a separately owned isolated target and exercise operator recovery
   before FS-09/10 closeout. No ordinary-user acceptance is implied.

[Optional channels](fs08-source-channel-disposition-20261025.md) remain explicitly
deferred. Scheduling remains off. The track is not archived.

## FS-05.3c–5.5 continuation — 25 October 2026

The native version/edit hold is now qualified on an isolated fictional snapshot.
The seed bytes matched the content-derived key at native version 1.0. One
conditional `If-Match` update wrote the same bytes; exact metadata/content readback
confirmed unchanged SHA-256 and length with changed ETag and version 2.0. The
existing missing-snapshot run input was explicitly resubmitted against that exact
fixture. It failed with native error `SnapshotEdited`; snapshot completion and
reporting were held. Exact action readback showed both retained-content/pin reads
succeeded, `Hold_SnapshotEdited` succeeded, and `Report_snapshot` was skipped.
The selected RSS source snapshot, script and workbook remained
byte/pin identical. The flow was returned to Stopped; exact graph, bindings, creator
and owner alert settings were preserved, and all eight runs were terminal. Private
receipts are in ignored `OWNER_LOCAL_EVIDENCE` and `-v3/`.
The original RSS capture remains separate from the fictional edit fixture.

The durable-claim interruption scenario is covered by the existing association
component test `lost create response is not retried; explicit later reconciliation
preserves the created file`. It interrupts immediately after the create-only first
member (the shared claim) has landed, verifies no completion marker, then resumes
from current state and creates only occurrence and commit. All 16 focused Node
association tests pass. Existing native association persistence/replay evidence
remains valid, but interruption after a native claim was not separately run; no
additional native association member was written for this test.

FS-05.5's selected native observation remains the exact 10-item, 46,242-byte RSS
snapshot with stable identity/ETag/version on replay. Source-scoped HTTPS allowlist,
URL normalization and occurrence-preserving deduplication are covered by focused
local fixtures. Changed old-dated content, duplicate/reordered/conflicting GUIDs,
and truncated/empty-feed behavior are also fixture-only; they do not assert a full
feed history, removal, publication identity or checkpoint advancement. Seven
focused `test_source_discovery` cases and the changed-old-date native-feed projection
case pass under repo-local Python 3.15.1. The `pytest` module is not installed in
this environment; equivalent selected cases were run with `unittest` selectors.

## FS-06.3–6.5 continuation — 25 October 2026

The FS-01.4 prerequisite for native child transfer remains held. A fresh exact
readback of the selected sitemap flow shows it Stopped, with its creator,
definition, connection-reference identifiers and alerts unchanged/off. All three
runs are terminal; the latest still fails `TransferNotVerified` on the existing
URL-copy route. No unchanged connector request was retried. Private readback and
sanitised proof are under ignored `OWNER_LOCAL_EVIDENCE`. Native
child acquisition, child write/readback through Power Automate and checkpointing
remain unqualified.

FS-06.4's retained local reconciliation was revalidated directly from the
capture bytes. All 12 RSS/sitemap/resource-hub/advisory inputs match their private
capture receipt hashes and lengths. Re-parsing the eight declared sitemap child
captures yields 9,003 unique URLs, 15,803 occurrences and 6,800 repeated
occurrences. The prior/current scoped report has 164 rows, all `unchanged`. The
selected official resource hub and advisories pages reparse to 103 and 70 link
occurrences. Neither page establishes pagination completeness; both explicitly
remain `paginationComplete=false`. These are bounded public CLI captures and local
reconciliation, not native flow acquisition. No publication identity, complete
catalogue coverage, removal or checkpoint is asserted.

FS-06.5's 15 focused Python `unittest` cases pass for occurrence-preserving
cross-channel replay, old-dated changes, truncated/missing RSS backstop, failed or
missing sitemap children, unknown prior baselines, literal URL scope, duplicates,
moved-map provenance, external URL rejection, and HTML layout/error-page refusal.
These are fixture branches; no new native failed-child run was invoked. Repo-local Python 3.15.1 was
used. `pytest` is not installed; targeted repository-native `unittest` selectors
were used instead.

## Legacy external URL-copy candidate read — 27 October 2026

A bounded read-only FlowAgent connector-index review found the OneDrive `CopyFile_Old`
operation alongside `CopyFile`. The legacy operation was tested once against the
existing source flow's assigned page-1 staging path, with `overwrite=false`, no
retry, a preexisting-file fail-closed guard and a stop after page 1. The stage probe
returned 404. Its connector call returned HTTP 400: “The file id … is not valid”,
showing that this backend treats the supplied public sitemap URL as a OneDrive file
ID. Page-1 transfer/hash/parse checks and later child maps were not reached; no
successful create, catalogue write or checkpoint was recorded. The page-0 branch
reused an existing stage.

The flow was briefly enabled for that manual Request/Button run and restored to its
original `CopyFile` action, stage behavior, trigger and connection references; final
readback is Stopped with alerts Off. Thus `CopyFile_Old` does not resolve the
existing `CopyFile` 502 hold. Connector discovery was bounded: the full listing was
too large and the broad operation search timed out, so no tenant-wide absence claim
is made. Private evidence: `OWNER_LOCAL_EVIDENCE`.
