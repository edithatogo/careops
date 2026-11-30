# Queensland facilities bronze intake

`qld_hospital_facilities` has its own observation List, capture-control List,
file library, `bronze_qld_hospital_facilities_intake` flow and local LaunchAgent
`au.gov.health.ppg.bronze.qld-facilities`. Exact native IDs, connection references,
source data and operational receipts stay in its private binding directory.

## Runtime and operator commands

The job checks the complete public facilities resource once per Brisbane day after
07:00 and polls admitted captures every 300 seconds. It requires the Mac awake,
the user logged in and the retained workload available. A standard SharePoint
flow validates the stored original, declared count, resource ID and capture
preimage before admission. The worker reconstructs preparation from stored raw
bytes, verifies original/Parquet checksums, reconciles every List field, then
conditionally marks the capture Complete and selects its completed-batch view.

```sh
# Poll admitted captures without another public acquisition.
node scripts/ppg_bronze_qld_worker.mjs --binding .local/bronze-qld-facilities-20261106/binding.json

# Perform one explicit public acquisition and submit a changed original.
node scripts/ppg_bronze_qld_worker.mjs --binding .local/bronze-qld-facilities-20261106/binding.json --acquire-now
```

A private worker lock serializes delivery. A standalone delivery command refuses
an existing lock. Never delete a live lock; inspect the exact process before
preserving a terminal lock and resuming. Each invocation records a private receipt.
Native Retry-After creates a per-dataset cooldown; an unqualified window remains
held for operator reconciliation. Resumption reads persisted source identities
before sending missing records. It never overwrites existing source values or Notes.

Before native work, a separate process reads the exact flow and checks Started,
failure alerts Off and its retained definition hash. Missing or changed pins stop
work. The separate process avoids initializing two SDK workloads in one Node
process. A scheduled preflight timeout stopped safely before native processing;
a bounded subsequent invocation passed with the same guard and account settings.
No login, cache transfer or profile change was performed.

## Verified behavior

- Real admission and completion of a 40-row capture through the dedicated flow
  and worker; source originals and Parquet retained and checksum-read back.
- A genuine publisher revision changed `DataUploadedTimestamp` for all 40 rows.
  The prior batch remained retained; the new completed view selects 40 rows from
  the new batch. This is a publisher timestamp change, with no clinical conclusion.
- Native replay of the previous batch verified all 40 records with zero creates.
  Source-field/count, IDs and annotations are checked; completed manifests retain
  their original provenance instead of being rewritten for a later raw capture.
- Original-response recovery works offline with the same deterministic batch ID.
  Local fictional checks cover leading-zero codes, immutable replay, incomplete
  capture and refusal of identifiers outside qualified native Number precision.
- The LaunchAgent completed its commissioning invocation and actual timer runs.
  A later timer invocation passed the live flow-definition guard. The next daily
  07:00 acquisition has not yet been observed.

Raw history can contain multiple revisions. Consumers use `Current complete batch`
or Complete control records, not an unfiltered union. The resource currently fits
in one complete response; the flow refuses declared totals above its qualified
single-response bound. Larger live resources require separate qualification.

The source is the public Queensland hospital-performance CKAN facilities resource,
with publisher CC BY 4.0 attribution retained. No premium connector, paid runtime,
HHS join, calculated benchmark, clinical interpretation or notification to people
was introduced. MYH0010 and existing operational Queensland imports retain their
own bindings and state. Directory registration and remaining resource/family
expansion stay visible in the full track rather than being implied complete here.
