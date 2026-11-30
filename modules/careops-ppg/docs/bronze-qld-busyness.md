# Queensland hospital busyness bronze intake

`qld_hospital_busyness` has its own observation/control Lists, original/Parquet
library, standard SharePoint admission flow and LaunchAgent
`au.gov.health.ppg.bronze.qld-busyness`. It retains every published record without
computing benchmarks, combining source grains or joining internal HHS data.

The selected public CKAN query returned all 6,720 records in one response within
a 10,000-row request bound. Original bytes, Parquet and every source field/key
passed native readback before the immutable completed manifest was published.
The actual flow admitted a fresh original capture; worker reconciliation verified
all 6,720 records with zero duplicate creates. The native default completed-batch
view returned 100 records from that batch and a next-page link. That view check
complements the full delivery reconciliation; it is not full browser UI proof.

```sh
node scripts/ppg_bronze_qld_busyness_worker.mjs --binding .local/bronze-qld-busyness-20261106/binding.json
```

The separate job checks the source once per Brisbane day after 07:00 and polls
admitted captures every five minutes. Commissioning exited zero with the live
Started-state, alerts-Off and exact definition guard. A subsequent automatic timer
invocation also exited zero with the live definition guard and no view writes. The next daily 07:00 acquisition has not occurred.
The Mac must be awake/logged in with the existing qualified workload available.

Each invocation uses the dataset's own lock, queue, acquisition marker, cooldown
and private receipts. Interrupted List delivery reconciles existing rows before
creating missing records; it preserves local annotations and prior completed
batches. Failed/partial batches cannot advance the completed-batch view. Original
responses remain immutable, including captures with unchanged semantic records.
Recovery follows the [facilities runbook](bronze-qld-facilities.md).

Native bindings and receipts stay under `.local/bronze-qld-busyness-20261106`.
Do not move this active worktree or replace its environment. Directory registration
and other datasets remain pending. No premium connector or notification to people
is enabled. The initial seed job was unloaded after verified completion, so it
cannot replay on a later login.

The working reconciliation reads the complete observation history with ID
pagination. An optional indexed REST batch filter returned HTTP 500 and is not a
qualified replacement. The separate native CAML completed-batch view passed its
render check. Publisher snapshot isolation and absence-as-deletion are not claimed.
