# Native processing-claim recovery — implementation/review, 29 October 2026

The qualification episode began on 28 October and finished on 29 October,
Australia/Brisbane. Technical receipts retain native UTC timestamps.

## Implemented and integrated

Added `scripts/ppg_processing_claim.py` and integrated it into the maintained
page/PDF builder. CLI rebuilds now include the tested stage; this is not a private
one-off flow patch. The existing capture/approval claim stays read-only. A separate
immutable `source-processing-<key>.json` is created by the producer with overwrite=false,
no automatic mutation retry, a frozen source binding and the actual origin run ID.

Creation failure/timeout is followed by a native read, not a second create. Exact
bytes, byte length, version 1.0 and before/after identity/ETag/path pins must match.
A different origin or edited/replaced claim holds before observation persistence.
A missing claim plus a nonempty resume ID holds without fabricating ownership.
A verified existing owner claim permits recovery when the observation is still missing;
the previous observation-exists-only resume guard would have prevented that recovery.

## Four actual native runs

- Initial owner: created the processing claim natively, then paused for 15 minutes
  before any observation/association write. Exact-action CLI polling confirmed Running.
  Independent file reads verified the producer's actual origin and frozen binding,
  stable claim pins and a two-file set: capture claim plus processing claim only.
- Competing origin: ran while the owner was paused and failed at
  ProcessingClaimConflictOrEdited. Both claim byte hashes, identities, ETags and
  versions stayed unchanged; no observation/association file appeared.
- Cancellation/resume: cancellation was sent while the exact pause was Running;
  native readback confirms Cancelled. After normal-graph restoration, an invocation
  using that exact origin succeeded. It verified/reused the existing processing claim,
  created the missing observation and two association files and verified the commit.
- Replay: another exact-origin invocation succeeded with claim created=false and
  association state=replayed/created=0. All five receipt file identities, ETags,
  versions, lengths and downloaded hashes remained unchanged. Both claims also
  retain their pre-cancellation pins/hashes across resume and replay.

Protected source-record preimages, original-capture pins and stage bytes/pins remained
unchanged. Both successful association reports retain catalogueRowsChanged=0,
originalCapturesCreated=0, checkpointAdvanced=false and fullAcquisitionQualified=false.
The final normal graph exactly matches the maintained builder, is Stopped with
alerts Off and has no qualification pause. Native digest preference reads before
initial, competing, resume and replay operations explicitly returned failingFlows=false.
No schedule, source/capture/relationship edit, new connection or notification setting
was introduced. The original completed R1 receipt files are not repurposed as recovery.

## Review and verification

Twenty-three targeted tests pass on explicitly selected repo-local Python 3.15.1.
Review fixes cover fake/missing resume claims, existing-file replacement between
probe/read, byte-length checks and the verified-claim exception for a missing
observation. The default-builder regression and exact regenerated candidate match
prevent private-only implementation. Communication scans and strict native alert
readback pass. Before/after native evidence, not test flags alone, proves the scenario.

Native other-origin overlap is qualified. Simultaneous POST/409, lost-acknowledgement
and source-drift fault branches retain fixture evidence; no native network fault
injection or same-origin concurrent-resume guarantee is claimed.

Private source of truth: `.local/fs09-interruption-r2-20261028-v1/`, including
`durable-claim-proof.json`, `checkpoint-before-cancel.json`,
`post-competing-claim-proof.json`, native create/cancel/run/report responses,
`replay-files-before.json`, `replay-files-after.json`, `final-native-flow.json`
and `final-recovery-proof.json`. The four run IDs and signed content links stay private.

## Task disposition and remaining scope

FS-04.4 is complete for the ratified acquisition producer: a producer-created durable
processing claim, actual cancellation before missing writes, recovery and zero-write
replay are now native proof. Human-edit preservation remains user-deferred.

FS-05.4 and FS-07.4 now have qualified shared processing-claim/overlap/recovery
components. Do not infer the separate RSS adapter or the still-unimplemented merged
signal processor consumes this stage: their integration-specific acceptance remains
open. Fresh downloading/provenance, native sitemap children, integrated signal/content
scenarios, the current recovery export, web operator path and FS-10 closeout remain
open. The track is not eligible for archive.
