# AIHW MYH0008 bronze intake

`aihw_myh0008` captures the complete “Percentage of patients who received their surgery within clinically recommended times” measure without geography or
period filtering. Its full local response qualified 12,477 records. It has its
own observation/control Lists, file library, standard SharePoint admission flow,
LaunchAgent `au.gov.health.ppg.bronze.myh0008` and private state.

Original JSON and Parquet passed native checksum readback. The full 12,477-record List reconciled after native throttling. A second real
cloud-admitted capture created zero observations, retained its distinct original
and preserved the first completed manifest. Both admission runs Succeeded. The
completed-batch view returned 100 matching records with a next-page link, and a
subsequent automatic timer invocation exited zero with no view writes. Native
receipts and stage recovery history remain private.

```sh
node scripts/ppg_bronze_myh0008_worker.mjs --binding .local/bronze-myh0008-20261106/binding.json
```

Do not run a second worker while its launchd process/lock is live. Observe the
existing label and PID; an observation timeout is not termination. Native 429
cooldowns are retained, all in-flight writes settle, and resumed delivery reads
actual rows before creating missing observations. The larger sources use one
100-record batch at a time and a 15-second pause on subsequent invocations.
Unknown Retry-After windows remain held for owner reconciliation.

The job checks the source daily after 07:00 Brisbane and polls its own queue every
five minutes. Mac awake/login and the qualified workload are required. The next daily acquisition remains pending. No HHS joins, derived summaries or premium connectors
are introduced; human failure alerts are Off.

The SDK constructor is serialized across these bronze jobs because its temporary
Keychain validation identifiers are shared. Existing MSAL cache handling and
client/account/tenant/resource pins remain unchanged. The initialization lock is
owned and removed only by its own callback; preserve an unexpected/stale owner
lock for reconciliation. This does not transfer shared authentication ownership.

AIHW attribution and its API page's CC-BY 3.0 wording are retained for the completed
manifest. Originals, credentials, native IDs and operational receipts stay outside
Git. See [MYH0001 recovery notes](bronze-aihw-myh0001.md). Directory registration
and other products remain pending.
