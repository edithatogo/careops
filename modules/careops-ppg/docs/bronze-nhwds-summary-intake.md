# NHWDS private summary bronze intake

Nursing, medical and allied summary pages are three independent static-source
datasets: `nhwds_nursing_summary`, `nhwds_medical_summary` and
`nhwds_allied_summary`. Each has its own literal source/provision/flow/worker
entry points, acquisition state, control List and document library. Full NHWDS
portal cubes remain a separate source contract; these pages do not substitute
for them. No HHS joins, numeric inference, span expansion or calculated summaries
are performed. The user authorises this private project use; publisher notices
remain retained and public redistribution is not authorised.

The complete unchanged HTML is retained as the original. `cells.parquet` keeps
all explicit table cells, text, markup and attributes; `page.parquet` retains the
whole source page bytes, including notes outside tables. SharePoint stores the
original as inert `.html.source`, both Parquet files, actual HTTP proof, both
publisher notices and an immutable completion manifest. The List is an intake
control List for this static source, not an invented observation summary.

## Run one dataset

Run from the isolated repository root with its qualified Python 3.15.1. Replace
`<dataset_id>` with one exact ID above, and `<binding>` with its private binding.
Do not substitute another dataset's root, flow or stores.

```sh
.venv/bin/python scripts/ppg_bronze_<dataset_id>.py --output <exact-dataRoot>
.venv/bin/python scripts/ppg_bronze_<dataset_id>.py --output <exact-dataRoot> --verify-manifest <exact-dataRoot>/batches/<batch_id>/manifest.json
node scripts/ppg_bronze_<dataset_id>_provision.mjs <binding>
node scripts/ppg_bronze_<dataset_id>_worker.mjs --binding <binding> --stage-originals
node scripts/ppg_bronze_<dataset_id>_worker.mjs --binding <binding> --acquire --verify-all
```

Provisioning requires the existing guarded route and exact object readback.
The stopped flow builder is `scripts/ppg_bronze_<dataset_id>_flow.py`; it accepts
`--binding` and `--output`, using a separately qualified flow binding. Commission
that dedicated standard SharePoint admission flow through the existing guarded
flow client before normal worker delivery. Its hourly serial queue changes only
exact source captures from Acquired to CapturedAwaitingBronzeWorker. Alerts stay
off. A local definition does not prove creation, activation or a successful run.

The worker verifies every local batch read-only before delivery. `--acquire`
attempts source refresh once daily after 07:00 Brisbane; `--acquire-now` requests
an explicit immediate acquisition. An external per-dataset job is still needed
to invoke the worker; no scheduler is installed by these commands. The worker
retains throttle holds, per-attempt receipts, unknown/duplicate history holds
and matching-owner lock cleanup. Never remove another owner's lock or reset
shared authentication. A lost native mutation acknowledgement stops the attempt;
resume through readback rather than blind retry.

Delivery requires the admitted original's same native ID, bytes and SHA256.
Completion follows full file readback, immutable manifest verification and an
ETag-guarded control transition. `--verify-all` rechecks completed delivery
without creating missing files. A missing completed original is a hold, never
silent repair. Source schema/year changes stop acquisition before its successful
checkpoint; retain previous captures and qualify an explicit contract update.

## Native commissioning — 7 November 2026

All three separate native List/library pairs and admission flows are deployed.
Flows were saved stopped, checked against their exact source/store/connection
pins, then started serially with failure alerts off. Originals, actual HTTP
proofs, both Parquet files and both publisher notices are retained per dataset.
Each completed batch also has an immutable native completion manifest.

| Dataset | Source tables | Source cells | Native files per batch |
| --- | ---: | ---: | ---: |
| Nursing and midwifery | 4 | 161 | 7 |
| Medical | 5 | 246 | 7 |
| Allied | 2 | 187 | 7 |

Native completion and separate completed-batch replay passed for all three.
Original native IDs and complete file bytes/hashes were checked, followed by an
ETag-guarded Complete transition/readback. Replay verifies the retained outputs
without recreating completed files. This remains source-cell/page preservation;
no workforce totals or HHS join has been calculated.

Each dataset has a distinct owner-local LaunchAgent named
`au.gov.health.ppg.bronze.<dataset-id-with-hyphens>`. It invokes only that dataset's
literal worker every 300 seconds with `--acquire`. Source acquisition is attempted
once daily after 07:00 Australia/Brisbane, while queued delivery can progress on
each invocation. Native cloud admission checks its own queue hourly. The computer
must be awake and the owning user logged in; a LaunchAgent is not a hosted
always-on service. Native bindings, logs, mutation journals, flow readbacks and
worker receipts remain private under `.local/bronze-nhwds-native-20261107`.

Initial and natural timer outcomes are retained separately in those receipts.
Both authorized lock releases and the nursing and medical manual replays
passed. All three jobs then recorded successful natural timer runs after
the first post-release SDK deferrals and cache probe failure.
Installing a schedule does not prove a future annual publisher release or the
next day's daily acquisition. Current full NHWDS cubes, schema-changing future
pages, directory registration and the wider track remain separate acceptance.

## Resume and recovery

Inspect the selected dataset's newest worker receipt, its `worker.lock`, exact
LaunchAgent state, source `state/acquisition.json` and native control record.
A live process is still in progress; do not start another writer or remove its
lock. A receipt with `deferred=true` and the exact SDK coordinator reason
means another live owner held initialization; it does not mean delivery completed.
The next normal timer checks again without removing the lock or repeating a
native mutation. Real authentication, cache-lock, HTTP and timeout errors remain
failures. The NHWDS-only preflight permits 180 seconds for its existing guarded
SDK wait and read budget; no identity, definition or permission check is skipped. A terminal failure retains original files, earlier Complete batches and
mutation journals. Read back uncertain effects before an explicit resume. Never
reset shared authentication or change another dataset's bindings to recover one.

After the cause is resolved, the same scheduled worker resumes the retained
queue; use its literal `--verify-all` invocation for full completed-output
verification at a safe checkpoint. If a daily source attempt failed and requires
an immediate authorized recovery, `--acquire-now` explicitly reattempts source
acquisition; it is distinct from normal once-per-day polling. Preserve the first
failure and qualify any source schema/year change before updating the contract.

The separate [current public metrics export qualification](bronze-nhwds-current-availability.md)
records the observed CSV-route limitation and interactive export options. These
HTML summary intakes do not claim to replace full NHWDS cubes.
