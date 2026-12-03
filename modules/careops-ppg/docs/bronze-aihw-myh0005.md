# AIHW MYH0005 bronze intake

`aihw_myh0005` captures the complete “Percentage of patients who depart the emergency department within four hours of arrival” measure without geography or
period filtering. Its full local response qualified 37,185 records. It has its
own observation/control Lists, file library, standard SharePoint admission flow,
LaunchAgent `au.gov.health.ppg.bronze.myh0005` and private state.

Original JSON and Parquet passed native checksum readback. The full 37,185-row
List reconciled after throttling and interruption recovery. A second freshly
acquired, cloud-admitted capture preserved its distinct original, verified every
source field/key/count and created zero observations against the same batch.
Both admission runs Succeeded. The native completed-batch view returned 100 rows
and a next-page link from the selected completed batch. Private receipts retain
all destination and checkpoint proof.

```sh
node scripts/ppg_bronze_myh0005_worker.mjs --binding .local/bronze-myh0005-20261106/binding.json
```

Do not run a second worker while its launchd process/lock is live. Observe the
existing label and PID; an observation timeout is not termination. Native 429
cooldowns are retained, all in-flight writes settle, and resumed delivery reads
actual rows before creating missing observations. The larger sources use one
100-record batch at a time and a 15-second pause on subsequent invocations.
Unknown Retry-After windows remain held for owner reconciliation.

The job checks the source daily after 07:00 Brisbane and polls its own queue every
five minutes. Mac awake/login and the qualified workload are required. Initial automatic seed delivery, unchanged replay and subsequent automatic timer
acceptance passed. The later invocation exited zero, verified native objects/flow
and retained the completed-batch view without writes. Next daily acquisition
remains pending. No HHS joins, derived summaries or premium connectors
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
