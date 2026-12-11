# Bronze dataset intake

MYH0010 is now stored natively as a separate bronze dataset. The dedicated
SharePoint observation List contains 22,532 source records. Its document library
retains unchanged original API responses, a Parquet file and an immutable completed
batch manifest. A separate intake List retains capture status and links between
those stores. Exact native links and identities stay in the private binding.

The [contract catalogue](../config/bronze/dataset-contracts.json) describes the
remaining independently named datasets and flows. Defined source contracts do not
mean those datasets have been ingested or their flows deployed.

## Runtime

1. The dataset-specific CLI worker acquires MYH0010 daily after 07:00 Brisbane,
   preserves the original bytes in SharePoint and adds an `Acquired` intake request.
2. `bronze_aihw_myh0010_intake` uses the standard SharePoint connector to respond
   to that request. It reads the stored original, checks the measure/schema/count
   and conditionally admits it as `CapturedAwaitingBronzeWorker`.
3. The local worker polls every five minutes, converts the admitted original,
   uploads and reads back Parquet, and reconciles the dedicated observation List.
   It stores a completed manifest and advances the capture only after full native
   readback of files, identities, values and counts.

The worker runs in this chat's existing isolated worktree through the dedicated
LaunchAgent `au.gov.health.ppg.bronze.myh0010`. It needs the Mac awake and the
user logged in, with the existing saved Microsoft workload connection available.
This is a qualified local worker with a cloud admission flow; it is not an
always-on cloud compute service. No premium connector or paid runtime was added.
Do not archive or move its worktree or replace its environment while the job is
bound there. Runtime relocation requires an owner-controlled terminal handoff.

The job checks the selected repo-local Python pin. Qualification used Python
3.15.1 and Polars 2.0.0. Silent Microsoft acquisition validates the existing app,
account, tenant and connection; identity drift or an interactive challenge fails
closed. The job does not select another profile or perform interactive renewal.

## CLI operation

Run SharePoint and flow-management qualification in separate Node processes: the
existing SDK maintains process-wide authentication state. The worker uses only
the SharePoint workload.

The private binding contains the existing config reference, exact owned object
identities, operation journal directory, flow ID and qualified owned callback pin.
No credentials, tenant bindings, response data or detailed receipts belong in Git.

```sh
# Poll existing admitted captures; no new source acquisition.
node scripts/ppg_bronze_worker.mjs --binding .local/bronze-native-20261106/binding.json

# Acquire one original and submit it to the dedicated cloud intake.
node scripts/ppg_bronze_acquire.mjs .local/bronze-native-20261106/binding.json

# Scheduled behavior: acquire once per Brisbane day after 07:00, then poll.
node scripts/ppg_bronze_worker.mjs --binding .local/bronze-native-20261106/binding.json --acquire
```

Install the pinned dependency only in an isolated, non-running environment:

```sh
uv pip sync --python .venv/bin/python --require-hashes --only-binary :all: requirements-bronze-geography.lock
```

`scripts/ppg_bronze_provision.mjs` provisions and reads back only the dedicated
objects declared in its private binding. The flow generator prepares a stopped
SharePoint admission definition; native deployment/readback and alert suppression
are separate CLI operations. `scripts/ppg_bronze_worker_plist.py` prepares the
private launchd definition without changing another job.

## Preservation and recovery

A batch identity derives from the explicit source contract, source revision and
sorted source records; request timestamps alone do not produce another observation
batch. Every retrieved original remains retained. The native List uses a unique
indexed ObservationKey. Publisher dataset numbers use `PublisherDataSetId` because
SharePoint treats column names without regard to case; Parquet retains `DataSetId`.
Nested source records, caveats, suppressions, nulls and leading-zero codes survive
unchanged. JSON scalar columns preserve numeric/null representations alongside
source-code columns and complete source-record JSON. `Notes` is human-owned.

Writes use create-only immutable file operations and journaled, non-retried
mutations. Each group has at most four disjoint 100-record SharePoint batches.
All in-flight batches settle before a failure propagates. Readback reconciles
persisted identities before any subsequent invocation submits missing rows.
Original and Parquet byte hashes must match native reads. Schema, key, checksum,
source-field or identity conflicts stop the affected capture. Prior completed
manifests and records remain intact.

A worker lock prevents overlapping invocations. Do not remove a live lock. For a
terminal process, the owner verifies its exact PID and preserves the lock and
operation receipt before resuming. For HTTP 429, honour the native Retry-After
before a new invocation; never blindly resend a mutation. The worker's receipt
records the failure and the capture remains incomplete. Scheduled later attempts
first reconcile actual native state. Acquisition records one attempt per day;
a failed acquisition needs explicit operator recovery or the next daily attempt.

Expired subscriptions are left untouched and are excluded from active-effect checks
only after their valid native expiry and a five-minute grace period. Missing,
malformed or near-expiry values remain active/unknown and guarded. The shared
directory’s old subscription was already expired; subsequent native reads showed
no active subscriptions, rules or owner alerts.

The only accepted active SharePoint subscription on the intake List is the pinned callback
created by this dataset's verified cloud flow. Rules, human alerts and unknown
subscriptions cause the mutation preflight to stop. Native flow failure alerts
were explicitly unsubscribed and read back Off. No mail, Teams or other human
notification action is included.

## Qualification — 6 November 2026

- MYH0010 data revision 2026110201: 22,532 unique source records, all fields read back.
- Unchanged native replay: zero observation creates; original response bytes retained.
- Initial and cloud-admitted captures reached Complete with original, Parquet and
  completed manifest links. A retained pre-activation original was requeued through
  the active flow and completed without duplicate observations.
- Cloud admission succeeded on a real new intake request. The local LaunchAgent
  completed its commissioning invocation and a subsequent timer invocation with
  exit code zero. The next daily 07:00 acquisition has not yet occurred.
- Twenty focused checks cover source fidelity, revisions, schema/duplicate refusal,
  separate flow identity, field-name mapping, human-note preservation and bounded
  failure handling. Normal source publication hooks remain required.

OneDrive's URL-copy action failed on this API; that exact capability was replaced
with CLI acquisition, retaining the failure history. A real SharePoint HTTP 429
occurred after initial writes during readback. After cooldown, native reconciliation
completed with no duplicate creates. These are bounded observed recovery results,
not an injected native fault test or proof against every failure mode.

The existing PPG Dataset Catalogue now registers this logical dataset's three
physical stores: observations, intake control and files. Native readback verified
all three; unchanged registration replay created zero rows. No other catalogue
rows were edited. Stable links lead to the original/Parquet library, the current
complete observation view and capture records containing manifest/file paths.
The expired subscription was neither removed nor renewed. No page was replaced.

No HHS joins, summary calculations, forecasts, synthetic microdata or analytical
judgements are part of the pipeline. Source data retains publisher terms; project
code remains Apache-2.0.


## Complete-batch selection and recovery

The observation List defaults to `Current complete batch`. The worker selects only
a Complete control record with a matching native verified manifest, then publishes
its indexed BatchId filter. New source rows may be staged while the previous
complete batch stays selected. A failed view update does not publish an incomplete
batch; the next worker invocation rechecks the completed control/manifest and
reconciles the view. Native paging was read back at 100 rows with a next-page link.
Raw-history view labels explicitly warn that they may include incomplete batches;
use their BatchId with the intake control records when investigating a partial run.

The worker uses the same delivery function as the focused failure checks. Original
and Parquet upload/readback precede List reconciliation. A failed or uncertain
List write stops before the completed manifest and checkpoint. On resumption it
reads actual native identities and writes only missing observations. It refuses
source-field, manifest, ID or annotation drift. Existing completed manifests and
batches remain immutable; previous source revisions are not deleted.

Private `delivery-state-<capture-id>.json` records acquisition, original, Parquet,
List, manifest and checkpoint states separately, including partial delivery.
Timestamped worker receipts retain failed attempts. These operational records are
not source observations and do not belong in Git. Native Complete control records
and immutable completed manifests remain the consumer authority.

`throttle-state.json` retains native Retry-After across scheduled invocations. The
worker honours the longest returned delay after all in-flight batches settle.
An absent/malformed delay on a throttled response creates an explicit manual hold;
a malformed saved state also fails closed. During a hold no native operations run.
After the qualified cooldown, resume the normal poll command above; it reconciles
actual outputs before sending missing work. For a manual hold, inspect the retained
error/journal and exact target first, then preserve the old hold file before the
owner clears it. Do not blindly resend mutations, delete completed batches, change
source keys or bypass the saved-client identity checks to force progress.

For directory registration, `scripts/ppg_bronze_register.mjs` takes a separate
private directory-only binding referencing the three owned stores. It creates only
missing MYH0010 registrations, reads them back and refuses conflicting existing
rows. It does not overwrite manual edits or register unrelated datasets.

Changed publisher revision, truncated/unqualified paginated response, schema drift,
Parquet-success/List-failure, uncertain partial write, manifest drift, annotation
preservation and retry-window behavior were checked using fictional local data
and the production converter/delivery functions. No fictional observations or
injected failures were put into the native production dataset. A genuine changed
publisher revision has not yet been observed; the real native runs to date are
unchanged replays. Native throttling/reconciliation evidence is retained separately.

MBS/PBS local acquisition and per-resource fidelity/resume commands are documented
in [the utilisation intake notes](bronze-utilisation-intake.md). Their native and
recurring deployment remains separate from MYH0010 acceptance.
