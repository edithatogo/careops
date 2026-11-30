# Review Report: Catalogue-wide PPG relationships and interdependencies

## Summary

Final reconciliation and review are complete for the delivered increments; full
catalogue acceptance fails because no real full assessment is complete and
source/evidence/application gaps remain. Keep the track in progress and unarchived.

## Verification Checks

- [x] **Plan Compliance**: Partial — CR-01/02/06/07 technical deliverables are qualified; CR-03/04/05 and full CR-08 closeout remain incomplete.
- [x] **Style Compliance**: Pass — existing CLI/SharePoint contracts, private operational receipts, no source rewrites or new framework.
- [x] **New Tests**: No new implementation required for this audit; existing meaningful accounting, completion, edition and recovery tests were exercised.
- [x] **Test Coverage**: Partial — technical boundaries are checked; substantive corpus review and clinical applicability are unperformed.
- [x] **Test Results**: Passed — 42 focused Python unittest cases and 13 Node cases, on the explicitly verified repo-local Python 3.15.1. No skipped tests or native mutations through a test runner.

## Fresh reconciliation

Private source/native snapshots, rebuilt coverage and workset, per-identity deltas,
count mismatches and summary: `.local/relationship-final-review-20261024/`.

| Measure | Reconciled result |
| --- | ---: |
| Native catalogue identities | 987 |
| Added / removed / changed catalogue rows against frozen baseline | 0 / 0 / 0 |
| Native assessment progress records | 987 |
| Real completed assessments / scoped no-finding assessments | 0 / 0 |
| Live Proposed / Accepted relationships | 18 / 0 |
| Preserved original annotations | 17 |
| Qualified retained-text cases awaiting assessment | 865 |
| Missing qualified-text or identity-held cases | 100 |
| Edition-held cases | 22 |
| Retrieval leads / disposed / pending | 2,164 / 4 / 2,160 |

The source workbook identity/version/length/last-modified metadata still matches
the retained 985-row source reconciliation. It was read without source mutation.
The catalogue has no delta needing additional delta assessments. Re-running the
existing coverage/workset builders reproduces the qualified manifests exactly,
including all text hashes and lead passage pins. All original frozen 1,948 leads
are retained; 216 later leads are additional. Four private lead dispositions are
accounted once and do not constitute completed case assessments.

The local qualified membership binding accounts for 985 active source rows and
two other retained native identities. Native progress still shows 984 active
members and three retained outside the source snapshot; the single alias/native
projection application is pending. These are different evidence layers, not a
new catalogue identity or proof of retirement.

Native stored progress remains 788 Needs relationship review, 155 Needs evidence
and 44 Source or extraction hold. Qualified evidence instead partitions the same
987 identities as 865/100/22. There are **79 state-delta rows**: 53 formerly missing
cases become reviewable, two formerly missing become edition-held, and 24 prior
holds become reviewable. These are 77 newly reviewable cases plus two category
changes, not 79 completed assessments. No native progress row was overwritten.

All 18 saved relationship endpoint identities resolve to the catalogue and carry
both version assertions. Types reconcile to eight references, one governed_by
proposal and nine depends_on proposals. Each dependency's two quoted passages,
text hashes and exact endpoint version assertions were reverified against the
qualified retained texts. Proposed state and absence of current-authority claims
are preserved. This does not complete assessment of the remaining comparison
cohort or establish current clinical applicability.

## Acceptance criteria audit

| Specification criterion | Verdict | Evidence / remaining requirement |
| --- | --- | --- |
| 1. Dated complete identity denominator and delta | Pass for reconciled evidence | 987 identities, 985 active source rows locally bound, two retained outside, zero catalogue delta; native alias projection remains pending under criterion 5. |
| 2. Completed assessment coverage | Fail | 0/987 complete; all 865 reviewable cases plus 100 missing/identity and 22 edition-held cases remain outstanding. |
| 3. Typed directional evidence and edition boundaries | Partial | 18 Proposed links; nine dependencies have verified evidence from both endpoints. Full assessment and additional inferred/excluded comparisons are unfinished. |
| 4. Native web context and representative access | Qualified technical increment | CR-06 native views/companion and fictional no-finding rendering qualified; current account only. Zero real no-finding results, and native progress/cached fields remain dated. |
| 5. Native persistence/count parity and recheck | Partial | Guarded writers/replay/conflict and requested-edition recheck qualified. 79 state deltas, 14 cached count mismatches, source-count/provenance changes and one membership projection remain unapplied. |
| 6. Downloaded isolated history recovery | Pass for stated scope | CR-07: 1,005 records, all 1,006 retained business versions, source provenance, association inventories, native reconstruction/replay and downloaded verifier. Not all evidence-library file bytes or original audit-stamp impersonation. |
| 7. Separate delivery/coverage/currency/human outcomes | Partial / correctly separated | Technical increments qualified; full annotation population incomplete; current-source authority and clinical applicability remain unaccepted. |

Unchanged presentation, runtime and recovery receipts are reused from
[CR-06](../../../docs/relationship-native-presentation.md) and
[CR-07](../../../docs/relationship-maintenance-recovery.md). This audit did not
re-run native mutations, re-issue documents or treat their earlier technical
qualification as full catalogue acceptance.

## Findings

### High — Full relationship assessment coverage is unmet

- **File**: `plan.md`, CR-03/04/05/08; `metadata.json` coverage/acceptance fields.
- **Context**: Source availability is preparation. Zero complete real assessments
  remain zero even after retained evidence grew to 865 reviewable cases. All
  2,160 undisposed leads, implicit dependencies, endpoint editions and comparison
  exclusions still need attributable assessment work. The original 199 gap cases
  and later edition flags remain accounted; 122 evidence/edition cases remain.
- **Suggestion**: Continue bounded full-text/both-endpoint review through the
  existing sealed completion workflow. Retain fullCoverageAchieved=false,
  catalogue_coverage_complete=false and full_track_acceptance_achieved=false.
  No scope reduction or technical fixture can satisfy the population gate.

### Medium — Native progress and relationship count caches lag qualified evidence

- **File**: Private `coverage-state-deltas.json` and `relationship-count-mismatches.json`.
- **Context**: 79 native states differ from qualified evidence. Fourteen native
  assessment rows have stale incoming/outgoing counts; stored outgoing counts sum
  to eight while the current register contains 18 relationships. One membership
  projection also differs. The live relationship views query the current register,
  so this is a progress/cache application gap, not loss of the saved relationships.
- **Suggestion**: Reconcile the existing assessment write effects, then apply a
  dry-run reviewed conditional progress/cache refresh through its assigned writer,
  preserving any subsequent human edits and completion evidence. Apply the alias
  only through the existing importer mechanism. Do not blindly rerun initial
  progress creation or overwrite current rows to make acceptance green.

The fresh effects read shows one subscription, zero list rules and 11 event-type
receivers of the same Microsoft SharePoint webhook class. These 11 registrations
are not evidence of 11 email workflows. The subscription/effects hold remains
unresolved; this audit neither disabled it nor inferred permission to mutate the
production assessments. Effects, source and catalogue writes remain zero.

The full payload comparison also identifies 55 SourceCount changes and 987
EvidenceManifest differences. Every manifest carries the older global source
reconciliation digest; 99 additionally differ in source details and eight each
in outgoing/incoming key sets. The digest changed because 17 local source
reconciliation rows gained new match/status evidence (nine edition variants and
eight identity holds), not because the workbook changed. These overlaps must
not be summed into extra identities or completed reviews. Private complete field
deltas and semantic manifest-key counts are retained alongside the 79/14 lists.
A refresh must preserve/version the old evidence, review the complete field-level
difference, and conditionally apply provenance to all affected rows; correcting
only visible states/counts would leave stale manifest evidence.

### Medium — Referenced execution/readiness drafts are not source-controlled

- **File**: `execution.md`; `conductor/implementation-readiness-20261024.md`.
- **Context**: These existing working-tree drafts are referenced by the track but
  are untracked at this audit. The execution draft also retains its earlier
  unstarted planning scope. A working-tree read is not clean-clone/release proof.
  The delivered source modules and isolated recovery ZIP remain separately
  qualified; this is a source-controlled planning/handoff gap.
- **Suggestion**: Preserve the existing drafts and their ownership. Qualify and
  commit the current execution/readiness guidance, or explicitly redirect those
  references to maintained tracked instructions, before a clean-source closeout.
  This audit did not stage another writer's pre-existing untracked work.

### Low — Track entry-point and task-contract summaries were stale; corrected

- **File**: `index.md`, `task-checklist.md`.
- **Context**: The index still said implementation had not started and described
  only four dependency proposals. The task contract treated CR-06/07 as partial
  despite their subsequent bounded technical qualification.
- **Suggestion**: Replaced these summaries with current task status and linked
  this review, preserving dated historical reports. The registry's in-progress
  status remains correct; no archive/completion transition is appropriate.

## Review decision and next action

Do not close/archive the track. The final audit is delivered, while CR-08 remains
partial because its full-population closeout prerequisites fail. Technical native
presentation/maintenance/recovery remain qualified within their stated scopes;
full corpus annotation, evidence progress application, source currency and human
acceptance remain separate outcomes. No current-policy or clinical approval,
email, native item write, flow activation or permission change was performed.

Prioritise: (1) reconcile write effects and apply the 79 evidence-state deltas,
14 link-count cache corrections, 55 source-count changes, complete manifest
provenance refresh and source membership alias through their existing writers; (2) complete the 865 available-text case assessments and account for all
2,160 pending leads; (3) resolve the 100 missing/identity cases and 22 edition
holds; (4) repeat final reconciliation after real completions/source changes.
Available-text review can proceed independently while specific source gaps or
native writes remain held. Technical completion of this audit is not completion
of those remaining tasks.
