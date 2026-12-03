# Native relationship progress refresh — 25 October 2026

The reviewed progress projection was applied to the existing versioned `PPG Relationship Assessments` list after the exact webhook effects check passed. This updates progress metadata only; it does not accept relationships or establish current authority or clinical applicability.

## Reviewed changes and result

The 987-row denominator, full native catalogue, relationship and annotation snapshots, and source workbook were re-read before writing. They matched the 24 October review exactly; the source workbook remained version 1795.0. The reconstructed coverage also reproduced its qualified counts: 865 awaiting relationship review, 100 missing qualified text, and 22 source or extraction holds.

The reviewed projection contained 79 assessment-state changes, 55 source-count changes, 16 cached incoming/outgoing link-count field changes across 14 rows, 987 evidence-manifest refreshes (including 99 source-detail changes), and one source-membership correction. Each item save used its captured ETag, patched only changed progress fields, and was read back before continuing. SharePoint versioning remained enabled.

A human updated row 922 while the batch was running. Its state became “Assessed with no finding,” `AssessmentComplete` became true, and its evidence manifest changed. The ETag stopped the reviewed patch on that row. We preserved that human result and its manifest without retrying or replacing it. All other business fields on the row were unchanged. The other 986 rows match the reviewed projection.

Final native readback: 987 rows; 986 projection rows; one protected human completion; source-membership counts 985 active and 2 retained outside; state counts 864 Needs relationship review, 100 Needs evidence, 22 Source or extraction hold, and 1 Assessed with no finding. One current completion is present; current authority remains verified on zero rows. These figures do not constitute full-catalogue or clinical acceptance.

A separate read-only replay verified the same 986 projected rows and preserved human row with zero assessment-item merges. All 987 current rows are version 2.0. No relationship or annotation records, source workbook, webhook subscription, notification setting, or schedule was changed.

## Private receipts and remaining work

Exact ETags, row payloads, evidence manifests, socket tokens and write journal remain in `.local/relationship-progress-refresh-20261025/`. The folder is private (mode 0700); individual receipts are mode 0600. The public handoff omits row contents and tokens.

The human row's evidence manifest intentionally remains outside the reviewed digest projection. Review that completed no-finding assessment and its preserved evidence through the normal assessment route before any future manifest reconciliation. Keep its current ETag and content as the preimage. Continue the remaining 864 relationship reviews, 2,160 pending retrieval leads, 100 missing-text/identity holds, and 22 edition holds as separate work. No clinical acceptance is implied.

Webhook qualification and its earlier list-level timestamp anomaly are documented in [the effects review](relationship-webhook-effects-20261025.md).
