# Queensland hospital metrics bronze intake

`qld_hospital_metrics` is independent of facilities and MYH0010: dedicated
observation/control Lists, original/Parquet library, admission flow and LaunchAgent
`au.gov.health.ppg.bronze.qld-metrics`. It preserves the complete published resource
without computing benchmarks or joining HHS records.

The real capture passed its standard SharePoint admission flow, reconciled all 40
records with zero duplicate creates, and published a completed-batch view. Original
JSON and Parquet were checksum-read back. The separate job completed commissioning
and a subsequent timer invocation with exit zero, including the live definition
pin, Started-state and alerts-Off guard. Native receipts remain private.

```sh
node scripts/ppg_bronze_qld_metrics_worker.mjs --binding .local/bronze-qld-metrics-20261106/binding.json
```

The job acquires once per Brisbane day after 07:00 and polls admitted captures
every five minutes. It requires the Mac awake/logged in and the existing qualified
workload. The next daily 07:00 acquisition is not yet observed. Each invocation
uses its own lock, acquisition state, queue, cooldown and receipts; it never scans
or processes another dataset's control List. Recovery and complete-batch selection
follow the [qualified facilities pattern](bronze-qld-facilities.md).

The flow uses the standard SharePoint connector and the existing connection. No
premium dependency or notification to people is enabled. Native IDs, definition
pins, original files and journals stay under the separate private metrics binding.
Do not move its active worktree or replace the running environment. Directory
registration and other products remain pending in the full track.
