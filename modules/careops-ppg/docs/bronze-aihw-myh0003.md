# AIHW MYH0003 bronze intake

`aihw_myh0003` retains the complete “Percentage of people who received surgery for malignant cancer within 30 days” measure response, with no
geography or period filtering. It has its own observation/control Lists, file
library, standard SharePoint admission flow and LaunchAgent
`au.gov.health.ppg.bronze.myh0003`. Its queue, lock, acquisition marker, cooldown,
receipts and completed-batch selection are independent of every other measure.

The first actual cloud-admitted capture completed 625 records. Original JSON
and Parquet passed native checksum readback, and every source field/key and count
reconciled before publishing the immutable completed manifest and conditional
Complete control update. The separate job passed commissioning with exit zero.
A second actual cloud-admitted capture verified the same observations with zero
creates, retained its distinct original and preserved the first completed manifest.
An actual automatic timer invocation also exited zero with the live flow and
native-object guards. Native readback showed both admission runs Succeeded. The
default completed-batch view returned 100 matching records with a next-page link.

```sh
node scripts/ppg_bronze_myh0003_worker.mjs --binding .local/bronze-myh0003-20261106/binding.json
```

The job polls its own admitted queue every five minutes and checks the full source
once per Brisbane day after 07:00. Mac awake/login and the existing qualified
workload are required. The next daily acquisition remains pending. Use
`--acquire-now` only for an intentional additional capture. An uncertain write is
reconciled against existing native records before creating missing observations.
Each original remains immutable, including a response whose records are unchanged.

The source contract and native flow definition are pinned. Before delivery, native
List/library identities, titles and paths must match this measure's three stores.
Cross-measure contracts, bindings, source captures and drift fail closed. Local
annotations and prior completed batches are preserved; failed or partial delivery
cannot advance the default completed-batch view. No HHS joins, computed summaries,
premium connector or notification to people is enabled.

Shared stateless code reuses the qualified MyHospitals delivery behavior; each
entry point remains bound to one literal measure. Keep its active worktree/runtime
in place and never remove a live lock or reset shared authentication. See
[MYH0001 recovery and runtime notes](bronze-aihw-myh0001.md). Native bindings,
original data, callback pins and journals stay in ignored
`.local/bronze-myh0003-20261106`. Directory registration remains pending.
AIHW attribution and its API page's CC-BY 3.0 wording remain in each completed
manifest; project code licensing does not relabel the source data.
