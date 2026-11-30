# MYH0021 full-source bronze delivery

This pilot has dedicated provision, flow and worker entry points. Local source
verification and delivery checks have passed; its SharePoint objects, cloud flow,
scheduled job and native runtime acceptance have **not** been commissioned.
The shared SDK coordination hold remains unresolved. The other 22 prepared
MyHospitals datasets now also have independent delivery packages; see the
[full-partition delivery runbook](bronze-aihw-partitioned-delivery.md). Their
source contracts and roots remain separate.

## Capture history and observation identity

The complete selected MYH0021 source has 28,195 observations, 45 publisher dataset
IDs and three reported-measure responses. Every successful capture retains those
three original JSON responses and the actual full publisher registry responses
before and after them. Publisher bodies are never replaced by a generated index.

Each capture has a distinct key derived from its ordered original-response HTTP
receipts. Its generated index is explicitly marked `original_response:false`.
Original bodies use SHA-256 file names; identical bytes may share one stored file,
while each capture retains its own HTTP provenance. The two locally verified
captures share one logical observation batch. Their List observations, full
Parquet and source context are reused without duplicate observation rows.

The worker revalidates original bodies, complete partition coverage, full source
records and Parquet/List payloads before staging. Read-only verification cannot
recreate a missing local batch. A previously Complete capture cannot recreate
missing originals, shared Parquet or observation rows. Such drift requires
explicit recovery, preserving existing native history and user-owned Notes.

## Separate native objects and execution

Reserved names are `Bronze AIHW MYH0021` (full observation List),
`Bronze AIHW MYH0021 Batches` (capture controls), and
`Bronze AIHW MYH0021 Files` (originals, provenance indices, Parquet and manifests).
No IDs have been allocated. Private bindings retain the existing workload profile
pointer, not credentials or copied caches.

After the SDK owner resolves its hold, use the literal provision entry point with
the private binding, retain exact native readback, then stage originals with
the literal worker's `--stage-originals` option. Build the dedicated stopped flow
with `scripts/ppg_bronze_aihw_myh0021_flow.py`. Qualify its exact target,
permissions, standard SharePoint connection, definition and connection-reference
pins before activation. Do not activate or schedule based on local checks alone.

The hourly serial cloud flow admits metadata for generated indices; the CLI
worker verifies original bytes, Parquet and every source observation. Only after
that verification does it write an immutable capture manifest and update the
capture checkpoint to Complete with an ETag guard. Full List reads use indexed
ID intervals of at most 4,000 IDs, with 500-row pages, preserving the shared
transport page cap. This route still needs actual SharePoint qualification.

`scripts/ppg_bronze_aihw_myh0021_worker.mjs --binding PRIVATE_BINDING --verify-all`
verifies every completed capture as well as admitted captures. Normal delivery
reuses prior Complete controls after rechecking their originals and indices;
its receipt does not certify a new full physical readback of older shared rows.
`--acquire` attempts the separate source intake once per Brisbane day after
07:00. Natural scheduled operation and isolated recovery remain acceptance work.

## Failure and focused checks

Batch mutation responses must acknowledge every individual request. Missing,
failed or uncertain acknowledgements stop delivery with a private failure receipt;
there is no automatic resend. Reconcile native rows before resuming. Existing IDs
and Notes must survive unchanged. Completed rows are never repaired implicitly.
Unknown captures, native objects, contracts or source fields hold the worker.

Run the repo-local Python 3.15.1 checks with `unittest` for
`test_bronze_aihw_partitioned.py`, `test_bronze_myh_partition_bundle.py` and
`test_bronze_myh_partition_flow.py`; run
`node --test tests/test_bronze_myh_partition_native.mjs` for bounded reads,
unchanged reconciliation, uncertain writes and missing completed files.

All processing is bronze preservation and intake provenance. There are no HHS
joins, harmonised measures, derived summaries, forecasts or notifications.
