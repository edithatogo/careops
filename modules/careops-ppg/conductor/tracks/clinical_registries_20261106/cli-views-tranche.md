# CLI usability tranche — complete

Implemented and reviewed 7 November 2026 through the existing pinned CLI/API workload. Twenty-four additive non-default views are saved: seven registry model/information-gap views, five participation grouping/state/rejoin views, and six review/reporting views on each list. Existing defaults, original items, permissions, workflows and source gates were preserved.

## Verification and fixes

All 24 saved definitions and field lists were read back. All 24 CAML queries executed server-side; independent evaluation against retained full item snapshots matched every returned membership. Site timezone readback confirms UTC+10 Brisbane (Id 18); date-only queues separate overdue/today/future/null dates. Empty categories are valid and are not fabricated by adding records. Unchanged replay reused all exact views with no new view-create operations; all 24 original create journals have terminal responses.

Review corrected the initial verification approach: an unfiltered item snapshot was not proof of view membership. A separate strictly read-only GetItems transport now executes exact saved CAML queries; the original guarded domain writer and assurance guards are unchanged. Preflight stops were reconciled before creation: Microsoft-signed SharePoint webhook receivers/system-managed pushnp subscriptions were inspected and preserved; no custom workflow associations were found. Frozen rules reads are historical evidence and must not be used as perpetual mutation qualification.

## Usable output and limits

The [current private operator guide](../../../.local/clinical-registries-20261106/native-acceptance/operator-guide.md) includes all new links and date/gap/count conventions. [Private verification](../../../.local/clinical-registries-20261106/cli-views-tranche/verification.json), saved definitions, server query results, timezone readback and journals retain the detailed proof. Source-derived and tenant details remain outside Git. No new browser QA is claimed for these views; CLI saved/query behavior is verified.

The tranche is complete. It does not complete N04 or full N06/N07. PR302 required checks and canonical admission remain required; all 3,788 assurance item writes remain unperformed. No exception, access expansion, notification, activation or real registry census was performed. Bronze/silver/gold/platinum is a conceptual description, not deployment of a lakehouse or proof of complete registry-source intake.
