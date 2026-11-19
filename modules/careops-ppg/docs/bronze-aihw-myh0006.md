# AIHW MYH0006 bronze intake — seed in progress

`aihw_myh0006` captures the complete “Number of elective surgeries” measure without geography or
period filtering. Its full local response qualified 223,990 records. It has its
own observation/control Lists, file library, standard SharePoint admission flow,
LaunchAgent `au.gov.health.ppg.bronze.myh0006` and private state.

Original JSON and Parquet passed native checksum readback. The source-grain List
seed/recovery is still active. **No Complete batch or end-to-end recurring
acceptance is claimed.** Raw views explicitly require completion verification;
the completed-batch view will advance only after full field/key/count readback and
an immutable completed manifest. See the private stage/worker receipts for progress.

```sh
node scripts/ppg_bronze_myh0006_worker.mjs --binding <workspace>/ppg-bronze-intake-20261106/myh0006/binding.json
```

Do not run a second worker while its launchd process/lock is live. Observe the
existing label and PID; an observation timeout is not termination. Native 429
cooldowns are retained, all in-flight writes settle, and resumed delivery reads
actual rows before creating missing observations. The larger sources use one
100-record batch at a time and a 15-second pause on subsequent invocations.
Unknown Retry-After windows remain held for owner reconciliation.

The job checks the source daily after 07:00 Brisbane and polls its own queue every
five minutes. Mac awake/login and the qualified workload are required. The first
List completion, unchanged replay, completed-batch selection and subsequent timer
acceptance remain pending. No HHS joins, derived summaries or premium connectors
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

The complete response was 114.5 MB, beyond the initial 100 MB collector bound.
A source-specific 128 MiB bound is now qualified. Because Power Automate has a
[100 MB default message limit](https://learn.microsoft.com/power-automate/limits-and-config#request-limits),
this admission flow reads metadata by file GUID and verifies path, length and ETag;
the CLI worker verifies the entire original and all source records. This changes
the admission route, not the selected data or required full List mirror.

Private data/binding/state are on the external SSD. The launchd service could not
start with external stdio paths; after its terminal EX_CONFIG result, only its own
stdout/stderr destinations moved to the internal private folder. The same Node
process then read the external binding and began delivery. No permission, cache
or system setting changed. The SSD must remain mounted; keep the active worktree
and Python environment in place.
