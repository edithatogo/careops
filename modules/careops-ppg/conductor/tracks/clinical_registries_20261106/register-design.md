# Register design — local completion

Completed 6 November 2026 for the user-selected design task. [Open the complete private design](../../../.local/clinical-registries-20261106/register-design/register-design.md), [design pack](../../../.local/clinical-registries-20261106/register-design/README.md) or [fictional records](../../../.local/clinical-registries-20261106/register-design/fictional-records.json). This is a finished local design, not native implementation or an operational registry inventory.

## Coverage

| Requested area | Design outcome |
| --- | --- |
| [retained deployment reference] and external registries | One stable RegistryKey per registry; separate ParticipationKey for each service/cohort/role/episode. Local/shared/external/unknown models and uncertain classification retained. |
| Ownership | Operating organisation, governing entity, shared roles, data owner, custodian, local participation responsibility, catalogue steward and technical writer are distinct; actual identities/effectivity remain unverified. |
| Purpose | Registry quality/outcome purpose and local participation purpose are separate, source-qualified facts. Research/other uses and uncertain classification do not imply approval. |
| Approvals | Repeatable exact-version authority/agreement references with explicit subjects, issuer/basis, need, recorded decision, conditions, scope, dates and unresolved facts. No blanket approval flag or automatic external-to-local inheritance. |
| Datasets | Exact dictionary versions, local mappings, collected/allowed/submitted scope, purpose/cohort/recipient/period, authority and handling/retention references. A changed dictionary preserves history and creates a review lead without authorising new collection. |
| Reporting | Definition/arrangement and actual output occurrence are distinct, as are production, publication, receipt, clinical interpretation and action. Actual cadence/anchor/source rule determines a due date; unknowns remain unknown. |
| Review dates | Typed review schedules retain basis, actual completed review, next date or unknown reason and event triggers. Visible as-of/date convention separates due today, overdue, scheduled and unscheduled without changing clinical outcomes or sending notifications. |

Registry and participation metadata reuse existing PPG source/evidence/expectation/responsibility/context/mapping/assessment capabilities. Original decisions, dictionaries, reports and protected evidence remain with their producers; Clinical Hub/RIMS references stay typed and versioned. No patient database or duplicate standards/report/decision register is introduced.

## Forms, views and implementation boundary

The design specifies readable registry/participation form groups and related reference items, all/local/external/gap/change/due-review/reporting/history views, distinct count denominators and forward/reverse navigation through scoped requirements/evidence/findings/actions. Operational users are not required to edit raw payloads. Honest unknown inventory facts can be recorded without inventing approval or an owner.

The baseline 93-field dictionary is preserved with a field-by-field disposition. Additional logical reference/envelope definitions fill the requested detail; these are not an instruction to create a new list per group or 93 new native columns. Reuse a suitable existing inventory if qualified, otherwise add the minimal missing Registry/Participation capability only. Physical native layout, exact target fields/choices/keys/access and permitted writes remain an implementation binding decision. No actual list, permission, flow, schedule or record was changed.

## Review and evidence

The private review applied fixes for approval scope/conditions versus temporal validity, unknown end-date conventions, shared operating roles, dataset version history, report receipt versus clinical review, date cues, reference preservation and local-versus-native evidence. Baseline example NSQHS outcome labels are not adopted as the CQR scheme vocabulary; logical evidence-review fields remain unqualified native bindings.

Fictional examples cover two registries, two external service scopes and four historical participation episodes including an ended/rejoining South episode; three have a fictional recorded Participating state. Separate authority, dictionary versions, reporting, review schedules, operator/participation/project scopes and shared evidence rationales demonstrate the design. These are not actual approvals, named appointments or observed runtime behaviour.

Focused Python 3.15.1 checks passed for requested design-domain coverage, baseline dispositions, supplementary field uniqueness, referential/episode/version integrity, authority subjects and unknown conditions, reporting-period/deadline and receipt/review distinctions, review-date/end-date boundaries, scoped shared evidence, document links and unchanged frozen packs. Twenty-five native acceptance scenarios remain explicitly unexecuted. The prior source mapping and expected-evidence schedule are unchanged. Normal commit guards apply to this sanitised track record; detailed design/fixtures/verification remain ignored/private.

The selected design goal is complete. Native saved-record/readback/navigation/replay/recovery acceptance and actual operational/clinical decisions remain in the existing implementation plan, with no new approval programme or dependency on the PPG owner's private qualification for this local result.
