# MBS/PBS native intake acceptance — 7 November

Full source acquisition, hosted output and unchanged replay are qualified for both
products. Both dedicated automatic worker invocations passed with exit zero
and all 34 resource checkpoints Complete. Daily-after-07:00 acquisition, directory registration and main
integration remain separate open track tasks.

| Independent product | Resource files | Source records across those files | Original bytes |
| --- | ---: | ---: | ---: |
| MBS item utilisation | 34 | 3,745,149 | 341,559,643 |
| PBS item utilisation | 34 | 13,579,488 | 909,494,521 |

These record counts include overlapping monthly and half-year publications. They
are inventory counts, not a deduplicated utilisation series. All selected releases
remain separate; state grain does not establish SA3, postcode, age or sex coverage.

## Source and output evidence

Every selected source file has a complete, checksum-verified original and a
lossless eight-column string representation in Parquet. Preambles, headers,
whitespace records and unlabelled measure-only source rows retain their exact
content and logical-record position. Item codes, suppression, empty strings,
currency and numeric lexemes are preserved without calculation or type inference.
Each resource/revision has a distinct batch identity and immutable manifest.

Each product has its own control List, document library, metadata-admission flow,
worker, acquisition state, staging receipts, journal and local lock. Static CSV
records remain in full Parquet; control Lists do not stand in for an API row
mirror. Native byte readback covers every original, Parquet/context artifact and
manifest before its resource control advances to Complete. CKAN discovery bodies
are also retained unchanged. Source data retains CC BY 3.0 Australia and Services
Australia attribution, separately from the code licence.

Both native flows were saved Stopped, read back against the intended complete
definition and connection reference, then started with human failure alerts Off.
Their hourly queues are serial and use only standard SharePoint operations, with
explicit retry-none policies and ETag/preimage admission guards. Each first real
scheduled admission run Succeeded for the seeded queue.

Fresh public acquisition and complete native replay passed for all 34 resources
per product. Replays created zero controls, originals, discovery files or output
artifacts, retained control identities and Complete checkpoints, and made zero
view updates. Previously completed revisions remain discoverable. Native default
views expose only Complete resource revisions; a separate paged view exposes all
intake states. Native rendering during MBS delivery returned only completed rows
while another resource was still pending.

## Ongoing runtime and recovery

Dedicated 300-second LaunchAgents poll each product. Public acquisition is checked
once per Brisbane day after 07:00, using resource-specific HTTP validators and
verified retained originals for 304 responses. Hourly cloud admission can add up
to an hour of queue latency. The Mac must remain awake/logged in, with its external
data volume mounted; this is an owner-local conversion runtime.

Known failed refreshes remain pending at product/resource level. The prior good
revision remains readable, but a metadata/licence/schema failure cannot relabel
it as a successful current refresh or advance the whole-product checkpoint.
Previously discovered resources stay selected even if a failed new resource later
disappears from metadata. Uncertain creates reconcile exact existing identities;
native throttling is retained as a hold. Complete replay refuses missing artifacts
rather than repairing them silently. Twelve focused Python checks and three Node
scope/recovery checks passed. No fictional records or injected failures were put
into native production stores.

Private bindings, activation/readback, per-resource native delivery/replay,
source HTTP receipts, view rendering and timer evidence remain under the two
`.local/bronze-{mbs,pbs}-item-20261107` roots. Source data remains in the separate
external roots recorded in the lane handoff. These receipts establish technical
intake behavior, not clinical or wider operational acceptance.

No joins, derived summaries, cross-release union, forecasting or notifications
were introduced. Keep this standard Git worktree and private native journals with
the current owner while jobs remain bound to it. Do not prune/move it as part of
source integration. [Operator commands](../../../docs/bronze-utilisation-intake.md)
describe normal polling, explicit full replay and recovery.
