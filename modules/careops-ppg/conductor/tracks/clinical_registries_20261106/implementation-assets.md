# Implementation assets — prepared and reviewed

Completed 6 November 2026 for the user-selected preparation task. [Open the private asset pack](../../../.local/clinical-registries-20261106/implementation-assets/README.md). Assets are usable for offline staging; they do not implement a native importer or complete tenant acceptance.

## Deliverables

| Requested asset | Prepared result |
| --- | --- |
| Field definitions | All 186 baseline/supplementary logical entries in CSV/JSON, with meaning, type, requiredness, date handling, encoding and native-binding limits. These are not 186 new deployed columns. |
| Import templates | Nineteen exact-header CSV staging templates, an unqualified native-binding worksheet and a versioned JSON staging schema. Existing PPG groups remain references/proposals rather than duplicate registers. |
| Fictional examples | Twenty-nine staged records including two registries, four historical participation episodes, scoped authority/dataset/report/review examples and an evidence/context/role/mapping path. Explicit unknown external references remain unverified. |
| Validation rules | Twenty-eight rule rows distinguish automated local checks/CSV handling from future native/source/decision gates. Offline checker and CSV composer use the qualified worktree-local Python 3.15.1 profile and make no native calls. |
| Bounded native acceptance | Fourteen steps, all Not run: existing writer/target/effects qualification, actual source joins, finite fictional cohort, exact save/readback/scope/navigation/date/history, replay/conflict and isolated preservation/recovery receipts. |

The CSVs are typed staging input, not direct Microsoft Lists “From CSV” files or qualified native payloads. Envelope provenance columns are separate from record fields. JSON-valued cells preserve arrays, strings, nulls and explicit unknown reasons. Core registry/participation templates include their supplementary purpose/ownership/episode fields; related records include the common source/version envelope. Outputs/reports are create-only. A local pass always retains NativeReady false and all native-binding cells remain unqualified.

## Review and verification

Review fixed omitted common-envelope fields and participation purpose/lineage, then resolved a CSV provenance/payload column collision exposed by the actual round trip. Exact headers, duplicate/non-finite JSON rejection, nonempty batches, source pinning, unknown reasons, typed references/version checks, dates, fixture identity and no-obligation/no-unqualified-outcome rules preserve the design boundaries. The historical failed first preflight is retained; current verification is passing.

Focused checks confirmed 186 definitions, 19 template groups, 186 unqualified binding rows, all 29 fictional records, exact CSV/JSON round-trip preservation, 21 rejected corruption cases, existing report/draft preservation, duplicate/non-finite input rejection and a successful checker CLI. All 14 native steps remain unexecuted. Original field dictionaries, source mappings, expected-evidence schedule, register design and repository reconciliation packets were verified unchanged. Project-owned helpers retain Apache-2.0; external documents/data rights remain separate. Detailed review, verification and file hashes are private in the pack.

## Native handoff boundary

The retained PPG owner keeps catalogue qualification, source registration, authentication and mutation journals. A future writer must bind actual object IDs/internal names/types/choices/relationships, actual operation permissions/effects and source-qualified native identities before selecting a finite write plan. No actual owner/approval, policy-as-registry identity, source-code collision workaround, field/choice conversion or native acceptance is inferred from these files.

The initial future native cohort is limited to two visibly fictional registries and three participation episodes; a later rejoin episode is added only within the selected bounded plan. No automatic sends, access/sharing changes, workflow activation, source registration, blind retries, real clinical content or production deployment occurred in this increment. Preparation is complete independently of private native credentials; native implementation remains pending in the existing plan.
