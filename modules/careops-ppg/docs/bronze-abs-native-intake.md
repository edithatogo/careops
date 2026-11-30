# Separate ABS API bronze intake commissioning

Four independent packages cover ERP SA2, monthly LFS, Census 2021 age SA2 and
Census 2021 occupation SA2. Each has its own contract, source root, private
binding, observation List, capture List, file library, flow and intake entry
point. Monthly LFS has native stores and a Started admission flow. The other
three API packages retain reserved titles. Quarterly EQ08 is a separate static
workbook route.

## Current evidence and outstanding work

The three promoted datasets have 2,240,982 observations in 63 Parquet parts.
Full source projection, payload loading and simulated two-readback reconciliation
passed for every row. The latter used a 3,072 MiB Node heap and observed roughly
996–1,862 MiB heap use. This does not qualify native List thresholds, permissions,
network memory or unattended operation. ERP's 4,145,325-row stage, lock release,
promotion, replay and memory/native scale qualification remain separate holds.

The composed fixture covers original and artifact staging, Acquired creation,
simulated flow admission, List delivery, immutable manifest, ETag Complete,
zero-write replay and Notes preservation. It is local evidence. The ongoing
driver has syntax/scope checks; its complete recurring path remains unqualified.
The previously authorized SDK coordination recovery enabled guarded native
commissioning. The ERP acquisition lock remains a separate ownership hold.

## Commission one exact dataset

Use its retained private binding and qualified workload profile. Read the exact
native target and establish absence or ownership of its reserved stores before
provisioning. Keep one native writer.
For a lowercase dataset ID such as `abs_lfs_monthly`:

```sh
node scripts/ppg_bronze_abs_lfs_monthly_provision.mjs PRIVATE_BINDING
node scripts/ppg_bronze_abs_lfs_monthly_worker.mjs \
  --binding PRIVATE_BINDING --manifest PROMOTED_MANIFEST --stage-originals
```

Retain actual schema/effects and original/control readback. Generate the separate
stopped standard SharePoint flow with the literal Python builder:

```sh
.venv/bin/python scripts/ppg_bronze_abs_lfs_monthly_flow.py \
  --binding FLOW_BINDING --output NEW_FLOW_JSON
```

Save and read back the exact flow definition and connection references; retain
their hashes. Qualify activation before starting it. Admission is serial hourly
with notifications off. After the control is admitted:

```sh
node --max-old-space-size=3072 scripts/ppg_bronze_abs_lfs_monthly_worker.mjs \
  --binding PRIVATE_BINDING --manifest PROMOTED_MANIFEST --capture-id CAPTURE_ID
```

Use `--verify-only` for a Complete capture replay. Every original/body identity,
Parquet/schema artifact, full source-grain List row, manifest and checkpoint must
reconcile. User Notes and existing native IDs must survive. An uncertain send
stops; inspect journal and exact native state before resuming. Completed missing
files/rows and unknown source contracts are holds, not implicit repairs.

## Ongoing operation

After per-dataset qualification, its independent recurring entry point is:

```sh
node scripts/ppg_bronze_abs_lfs_monthly_intake.mjs \
  --binding PRIVATE_BINDING --acquire
```

It attempts full source acquisition/preparation once per Brisbane day after
07:00, archives every retained successful data/structure response and HTTP proof,
and routes every promoted batch by control state. New batches stage, Acquired
waits, admitted delivers and Complete is retained; `--verify-all` requests replay.
The driver invokes prepared workers with the qualified 3,072 MiB heap setting.
Each native request has a 60-second deadline. Delivery runs to its own terminal
result under the dataset lock. Monthly LFS requires roughly 18 hours for the
15-second pauses between 100-row batches alone, so a fixed 12-hour whole-seed
deadline would interrupt a valid first delivery. Stage and verification retain
their existing deadlines.
Retry-After holds and current-attempt failure receipts remain private. Source or
preparation pending state prevents a completion claim. No scheduler is installed
by these commands. Verify actual scheduled acquisition and isolated recovery
before recording ongoing operation acceptance.

Original compressed bytes, source codes/lexemes, null/suppression distinctions,
source JSON, full Parquet and publisher terms remain preserved. There are no HHS
joins, harmonisation, forecasts, derived summaries or notifications.


## ABS all-capture archive qualification — 7 November

Every retained successful source capture for the three promoted APIs passed
through the original-body stager and a strict in-memory destination, then
replayed with creates disabled. Monthly LFS had two captures/two distinct raw
bodies/four total archive files; Census age had two/three/five; Census occupation
had two/three/five. In total, all six captures retain eight distinct publisher
bodies and six HTTP-proof files. Both Census structure-response revisions remain
separate originals even though their semantic structures/observation batches
match. Replay created zero files and capture-file mtimes remained unchanged.
Private receipts are `.local/bronze-abs-history-20261107/verification.json`.

This proves local complete retained-history staging/replay behavior, not actual
SharePoint storage or the full ongoing driver. ERP archive history, native
permissions/scale and unattended timer acceptance remain open. No native
request, source rewrite, existing lock/auth change or other-owner mutation occurred.


## Full ABS bounded-reader memory qualification — 7 November

All actual promoted rows passed the connected delivery adapter with its bounded
4,000-ID reader, duplicate-identity sets, full source reconciliation and two
independent simulated native readbacks. Separate Node processes used a 3,072 MiB
heap limit and issued zero writes: LFS verified 434,496 rows with observed peak
heap 1,231,531,560 bytes; Census age 912,186 with 2,204,272,360; Census occupation
894,300 with 2,187,378,784. Receipts and the runner remain private at
`.local/bronze-abs-memory-20261107/bounded-verification.json`.

This extends prior memory evidence to the reader's ID/duplicate bookkeeping,
not just direct readback arrays. The injected transport returns full indexed
windows; actual SharePoint page transport, thresholds, permission and network
behavior remain unproven. ERP scale, unattended driver and timer acceptance
remain open. No native request, source/lock/auth or other-owner mutation occurred.


## Monthly LFS live seed — 7 November

The exact three-title absence check, native schema and notification readback,
original staging and dedicated admission recurrence passed. The existing
intake driver archived both retained source captures and started full delivery
of the admitted 434,496-row batch. Exact native List readback observed 300
rows at 17:30 Brisbane. The private binding root retains the seed process
receipt and mutation journals. Observe that process through its terminal
receipt, then reconcile and replay the full batch before scheduling.
