# NSQHS on-demand transport and unchanged replay — 24 October 2026

The existing source owner handed over only the stopped fixed-source transport
flow for one unchanged-input replay. Its original acquisition and the new replay
both succeeded. Existing flow identity, definition, connection references, creator,
source file and historical receipts are preserved. The flow is **Stopped** and
actual owner failure alerts are **false**. No schedule or notification was enabled.

## Qualified selected route

The Standard OneDrive for Business `CopyFile` operation (Upload file from URL)
previously acquired the pinned May 2021 NSQHS PDF with `overwrite=false`. Exact
operation metadata was re-read using the existing environment. The selected
existing connection and destination were reused; no new consent, client, licence,
connection, flow, destination or permission was introduced.

Fresh native readback first proved Stopped, alerts Off and exactly one prior
Succeeded run. Strict email and standard-only definition checks passed. The
source-owned graph contains no indirect script, mail, approval or scheduled path.
The native Excel hash helper remains separately qualified and stopped; it was
neither invoked nor modified during this replay.

The manual flow was enabled with the existing single-send CLI transport guard,
read back, submitted once through the existing web form with the identical source
key, and stopped immediately after terminal success. Full native run/action reads
show exactly one new successful run and 33 action records. The existing-stage
probe and reuse branch succeeded; the upload action was **Skipped**. Neither the
graph nor connection bindings were changed. Flow checker showed zero errors and
only the expected `This flow is off` warning.

## Actual byte and preservation evidence

- Independent native metadata/content/metadata reads before and after replay
  verified **2,794,382 bytes**, PDF signature and SHA-256
  `f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`.
- File UniqueId, ETag, native version **1.0**, timestamps and full file-history
  response were unchanged. The replay created no second capture or file version.
- Five actual run artifacts were fetched from their management-returned, run-bound
  signed content links, without forwarding a Microsoft bearer token. Native
  content size/MD5 framing was verified; the already-observed JSON BOM framing
  rule was retained only for JSON artifacts. Original PDF bytes were untouched.
- The report's metadata and content equal the actual native action bodies. Decoded
  native content equals the independent downloaded original byte for byte, and
  the evaluated `uploadAttempted` value is false.
- Native terminal reads prove two Succeeded runs, Stopped state, actual alerts Off,
  and unchanged graph, creator and bindings. Source/catalogue records were not
  edited, and no clinical state or accepted baseline was advanced.

This qualifies the requested **selected acquisition plus duplicate-free unchanged
staging replay**. It does not qualify refreshing the remote URL on every invocation:
this graph intentionally reuses its existing staged file. Equal-source replay,
changed-source acquisition and a durable observation-association commit are
separate behaviours.

## Evidence and checks

Exact IDs, snapshots, journals, native action content, independent originals and
terminal screenshot remain private under `.local/sourcing-on-demand-20261024/`.
The terminal machine-readable receipt is `replay-qualification.json`; its inputs
include `complete-replay-actions.json`, `replay-native-content-proof.json`,
`post-stop-flow.json`, `post-stop-runs.json` and both independent byte proofs.
The existing owner retains the original acquisition/hash evidence directories.

`scripts/ppg_sourcing_replay.py` verifies the bounded receipt invariants offline;
three focused refusal/preservation tests passed on actual repo-local Python 3.15.1.
Run `.venv/bin/python -m unittest -q tests.test_sourcing_replay`. Supplied JSON is
not independent authentication; retain the actual native reads alongside it.
No test runner invoked or retried a native mutation.

## Remaining source-track gates

FS-01–04 remain partial at their full scope. Final publisher URL/redirect
observability, integrated acquisition plus native hashing plus persistence,
durable cross-flow claims/concurrency, changed-source handling, producer recovery
and the complete consumer web path remain open. Existing source-side association
persistence is still owned by the original source lane; this replay did not race
or replace it. Discovery expansion has not started in this increment.

Reuse the [source handoff contract](acquisition-capture-handoff.md),
[original transport proof](nsqhs-native-url-transport-qualification-20261024.md)
and [separate native hash proof](nsqhs-native-byte-hash-qualification-20261024.md).
Native save, selected runtime qualification, full-track closeout and operational
acceptance remain distinct.
