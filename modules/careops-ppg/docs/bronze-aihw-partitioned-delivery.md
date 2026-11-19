# Separate full-partition MyHospitals delivery

Twenty-three prepared source measures each have literal provision, flow and
worker entry points. The MYH0021 [delivery design](bronze-aihw-myh0021-delivery.md)
applies to each independently: original publisher responses, provenance indices,
full Parquet, full source-grain List rows and immutable capture manifests.

| Dataset measures | Dedicated native delivery package |
| --- | --- |
| MYH0007, MYH0009 | Full reported-measure partitions |
| MYH0011–MYH0024 | Each measure remains a separate dataset and intake |
| MYH0030, MYH0032–MYH0036, MYH0039 | Each measure remains a separate dataset and intake |

MYH0037 and MYH0038 have empty published sources and are excluded from this
prepared delivery set. MYH0006 retains its separate earlier recovery ownership;
existing commissioned MyHospitals routes retain their original implementation.

## Exact scope and storage

For each lowercase dataset ID, the literal entry points are
`scripts/ppg_bronze_<dataset>_provision.mjs`,
`scripts/ppg_bronze_<dataset>_flow.py` and
`scripts/ppg_bronze_<dataset>_worker.mjs`. There are 23 flow names and 69 reserved
native titles: `Bronze AIHW MYHnnnn`, its `Batches` capture List and its `Files`
library. These packages do not create a combined List, checkpoint or orchestration
flow. MYH0030 and MYH0032–MYH0034 have completed native delivery and replay,
with independent schedules installed.
MYH0013, MYH0020 and MYH0036 started seeding after successful native admission.
MYH0013 stopped on HTTP 429 and will reconcile existing rows before resuming.
The other 16 measures await native commissioning.

`tools/bronze/myh-partition-scope.mjs` admits only those 23 measures and pins their
existing qualified source/artifact locations. Each binding has a distinct
contract hash, journal, required capture inventory and batch inventory. MYH0024
retains its already separated artifact volume; no source files are relocated.
Provisioning and delivery both check the source and artifact root pins.

Bodies with identical SHA-256 bytes may share a file within that dataset's
library. They retain distinct capture HTTP provenance. No dataset borrows another
dataset's originals, controls, List observations or delivery acceptance.

A resumed capture can reuse verified partition responses from an earlier
attempt. Its delivery index retains the actual earlier registry response that
brackets those responses, the resumed session's own initial registry response,
and its final registry response. All must describe the same complete source
snapshot/version. The extra `registry_resume` response is an original publisher
body, not a synthetic replacement; it makes the capture inventory one response
larger. Missing preceding proof still holds delivery.

## Commissioning sequence

Retain the existing authentication workload and shared SDK ownership rules.
Qualify one exact dataset at a time:

1. Read the frozen source verification and private binding; verify exact native
   target permissions and absence/ownership of its reserved objects.
2. Provision only that dataset's three objects, and retain native schema/effects
   readback. Stage every publisher original and its separately labelled index.
3. Generate its stopped flow with `--binding` and `--output`; save/read back the
   exact definition and standard SharePoint connection. Preserve definition and
   connection-reference hashes. Qualify activation before starting it.
4. Run its worker after metadata admission. Verify every original, full Parquet
   and every List observation, immutable manifest, Complete checkpoint, unchanged
   replay and user-owned Notes. Recover uncertain writes through readback.
5. Commission its own scheduler using its literal worker and private binding.
   Witness natural acquisition and isolated failure/recovery; a saved flow or
   local fixture test cannot establish ongoing native operation.

All original response bodies must remain retained. A generated index is technical
provenance, explicitly `original_response:false`. Full source parsing preserves
codes, suppression/null values and source records; this work introduces no HHS
joins, derived summaries, harmonisation, predictions or notifications.
