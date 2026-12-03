# AIHW MYH0001 bronze intake

`aihw_myh0001` retains the complete “Number of surgeries for malignant cancer”
measure response, with no geography or period filtering. Its observation List,
control List, file library, standard SharePoint admission flow and LaunchAgent
`au.gov.health.ppg.bronze.myh0001` are separate from MYH0010 and Queensland sources.

The first actual cloud-admitted capture completed with 625 records. Original JSON
and Parquet passed checksum readback; every observation field/key and record count
reconciled before the immutable completed manifest and conditional control update.
A second actual cloud-admitted capture reconciled the same 625 records with zero
creates, retaining its distinct original response and the first completed manifest.
The default completed-batch view returned 100 matching records with a next-page
link. The separate LaunchAgent passed commissioning with exit zero and the live
Started-state, alerts-Off and exact flow-definition guard.

```sh
node scripts/ppg_bronze_myh0001_worker.mjs --binding .local/bronze-myh0001-20261106/binding.json
```

The job polls its own admitted queue every five minutes and checks the full source
once per Brisbane day after 07:00. Mac awake/login and the existing qualified
workload are required. An actual automatic timer invocation also exited zero with
the live flow guard and no view writes. The next daily acquisition remains pending. Use `--acquire-now` only for an intentional additional
capture, not as an uncertain-write retry. Each capture keeps its original bytes;
unchanged records share a semantic batch and preserve their prior observations.

The worker uses its own lock, daily acquisition marker, queue, cooldown, private
journal and delivery-stage files. Recovery reads existing native observations
before creating missing records, preserves Notes and IDs, and publishes Complete
only after original, Parquet, List and manifest verification. A failed capture
cannot advance the default completed-batch view. Keep the active worktree and
runtime in place; never remove a live lock, reset shared authentication or start
a second writer. Consult the [MYH0010 recovery notes](bronze-dataset-intake.md).

The converter retains raw bytes before parsing. It refuses incomplete/schema-drift
responses, duplicate source identities, JSON decimal precision loss, oversized
List payloads and publisher IDs outside the qualified native numeric bound.
Parquet and the List retain all source context, null/suppression distinctions,
codes and revision history. There are no HHS joins or computed summaries.

AIHW attribution and the publisher API page's CC-BY 3.0 statement are retained in
the completed manifest. Project code licensing does not relabel the source data.
Native IDs, callbacks, original data and receipts remain in ignored
`.local/bronze-myh0001-20261106`. Directory registration remains pending. No premium
connector or notification to people is enabled. The source capture contract is
frozen for deterministic batch identity; its initial status is historical. Current
operational qualification is recorded in the dataset catalogue and track handoff.
