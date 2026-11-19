# MYH0010 end-to-end acceptance — 6 November 2026

Scope: one bronze dataset, dedicated source-grain SharePoint List, original API
responses, Parquet, independent intake flow and qualified CLI worker. Other
products and the remaining full-track work are not accepted by this record.

| Phase 2 requirement | Evidence |
|---|---|
| Python runtime and dependencies | Own `.venv` Python 3.15.1; qualified Polars 2.0.0; no shared environment replacement or paid dependency. Project code retains Apache-2.0. |
| Complete original capture and source metadata | Real unpaginated MYH0010 envelope and publisher revision retained. Original bytes are stored in SharePoint and hash-read back; source URL, schema, version, checksum, keys and row count retained in manifests/control. |
| Source-grain Parquet and List | 22,532 native records fully reconciled against prepared source fields; Parquet bytes and local roundtrip verified. Leading-zero codes, null/zero, caveats, suppression and complete source-record JSON retained. No HHS join, computed summary, synthetic data or analytical judgement. |
| Repeat-safe identity and immutable history | Deterministic source/batch/observation keys; real unchanged native replay created zero observations. Originals from each capture remain retained. Existing complete manifests and batches are not overwritten. |
| Revision and incomplete-source behavior | Production converter fixtures preserve prior batches when data/version changes, keep source keys while changing revision observation keys, reject truncated envelopes, unqualified pagination, duplicates and schema drift. These are local fictional checks, not a claimed native publisher revision. |
| Partial and uncertain writes | Production delivery-function fixtures show verified Parquet with a partial List write, no completed manifest/checkpoint, then exact missing-row resumption and zero-write replay. Incomplete readback and manifest binding drift refuse completion. Prior IDs and owner Notes survive. |
| Native recovery and throttling | Earlier real SharePoint 429 during readback was followed by cooldown and full reconciliation with zero duplicate creates. Persisted Retry-After and malformed-window/manual-hold behavior are now covered by targeted checks; no native failure was injected. |
| Complete-batch consumer selection | Default `Current complete batch` view requires Complete control plus matching verified manifest and indexes the selected BatchId. Native rendering returned 100 matching rows and a next-page link. Raw views warn that they can include incomplete batches. |
| Directory/library integration | Existing dedicated file library reused. Three physical-store registrations created in the existing PPG Dataset Catalogue and read back; unchanged replay created zero entries. Stable links identify the stores and complete selection. Other catalogue rows are untouched. |
| Effects and ownership | Same isolated writer/private binding/journals. Exact current flow remained Started, failure alerts Off, definition unchanged. Directory checks found no active rules/subscriptions/owner alerts; its old subscription was expired and left untouched. Active unknown effects still refuse writes. |
| End-to-end usability | A fresh real acquisition passed cloud admission and the updated worker, preserved its original and Parquet, reconciled all 22,532 records and reached Complete without new observations. Detailed frozen receipts remain private. |

Twenty focused checks passed (nine Python, eleven Node). Native receipts and local
failure fixtures are separate evidence; neither is presented as the other.

The local LaunchAgent needs the Mac awake/logged in and the saved qualified
Microsoft workload. Actual timer invocations are proven; the next daily 07:00
acquisition has not yet been observed. Daily-cadence acceptance and the remaining
dataset deployments remain Phase 3 work. Main integration/runtime relocation and
full-track closeout remain pending; do not archive/move this active worktree or
replace its environment without the owner-controlled terminal handoff.

Use the [operator runbook](../../../docs/bronze-dataset-intake.md) for polling,
partial-state inspection, cooldown, registration and recovery. Exact native links,
bindings, raw files and one-send journals stay in the lane's private source of truth.
