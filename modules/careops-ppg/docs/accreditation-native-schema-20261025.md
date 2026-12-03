# AC-05 additive native schema qualification — 25 October 2026

> Historical technical evidence: observations, test results, permissions and task-state language below refer to their dated checkpoints. Later owner-only technical results supersede earlier partial-status statements; current delivery status is recorded in the [accreditation plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md). Other-person testing belongs to the roadmap. These records do not establish current clinical authority or production acceptance. Exact original text and operational bindings are preserved in owner-local evidence.

This records schema qualification before population. Its original 162-row
readback and `Remaining AC-05 work` section are superseded by the later
[native requirement register population](nsqhs-native-register-population-20261025.md)
and [native evidence/assessment pilot](nsqhs-native-evidence-assessment-pilot-20261025.md).
AC-05 is complete for the scoped pinned edition; the selected-case history and
recovery limits are recorded in the [access/recovery report](nsqhs-native-access-isolated-recovery-20261025.md).

## Result

The AC-05 schema slice is qualified on the existing standards-register site. I
used the saved M365 CLI connection and exact list bindings. A fresh target and
assigned-owner read preceded the migration; a conditional diff was checked
against that snapshot; one guarded field-property update was applied; and the
exact final schema was read back through the CLI.

The signed-in account matched the author of each bound target list. The account
was confirmed as a site administrator. All five target lists retain versioning
and list-level permission inheritance. No permissions, bindings, views, lists,
keys, or records were changed by the final migration operation.

## Schema contract

- `RequirementKey` remains the required, unique, indexed stable local node key.
  Existing values and parent relationships remain intact.
- `PublisherCode` is optional and records only a code printed by the publisher.
  Unnumbered source nodes do not receive fabricated publisher codes.
- `RequirementNodeKind` supports `Standard`, `Criterion`, `Action group`,
  `Action`, `Subclause`, `Qualifier`, `Note`, `Quality statement`, and
  `Nested list item`.
  `RequirementKind` retains its existing required `Standard`/`Criterion`/`Action`
  grouping and values for compatibility; the new field carries exact node kind.
- `PublicationKey`, `EditionKey`, `CaptureKey`, `SourceSHA256`, `SourceURL`, and
  existing `SourceLocator` bind each node to its publication, edition, exact
  retained capture, bytes, URL, and locator. `RequirementText` remains the
  existing editable summary; normative text stays in the pinned source capture.
- Existing `PPG Standards Mappings` provide requirement-to-document links and
  now also carry optional indexed `ReviewContextKey` and `EvidenceVersionKey`
  references. The versioned `PPG Review Contexts`, `PPG Evidence Versions`, and
  `PPG Requirement Assessments` lists hold only the scoped entities needed for
  review purpose/period/scope, exact evidence identity/version/hash, and human
  applicability/outcome/rationale. Evidence links do not imply an assessment
  outcome.

These relationships use the workbench's existing stable text-key pattern.
  Referential integrity is checked by workflow validation; SharePoint does not
  enforce cross-list foreign keys for these text fields.

## Applied conditional change

The fresh preimage showed `RequirementCode` was required even though unnumbered
source nodes need no publisher code. Its exact field ID and type were checked,
and all 162 current requirement rows had unique nonblank `RequirementKey` values
and nonblank `RequirementCode` values. The guarded M365 CLI update changed only
`RequirementCode.Required` from `true` to `false` on the bound requirements
list. The CLI transport allowed one exact ProcessQuery mutation, disabled
redirects, and rejected replay.

A full before/after comparison of all 162 requirement rows produced the same
canonical values hash. Existing keys, codes, summaries, human edits, and row
versions therefore remained untouched. The list stayed versioned and retained
its prior permission inheritance. No item, mapping, or assessment rows were
written.

The inverse is conditional: `RequirementCode.Required` can be restored to
`true` only if the exact field is still bound and every row still has a
nonblank `RequirementCode`. If unnumbered rows have since been entered, keep it
optional; do not invent codes to make rollback pass. Added fields/lists are not
deleted as a rollback because deletion would destroy their version history.

## Native readback

Fresh exact list IDs and counts:

| List | Item count | Versioning | List-specific permissions | Relevant schema |
|---|---:|---|---|---|
| PPG Standard Requirements | 162 | On | Inherited | Stable `RequirementKey`; optional code; eight node kinds; exact source fields |
| PPG Standards Mappings | 8 | On | Inherited | Existing mappings plus optional indexed review-context and evidence-version keys |
| PPG Review Contexts | 0 | On | Inherited | Unique context key, indexed scope key, purpose, period, state |
| PPG Evidence Versions | 0 | On | Inherited | Unique evidence-version key, source item/version, URI, hash, observation time |
| PPG Requirement Assessments | 0 | On | Inherited | Unique assessment key, indexed context/requirement keys, applicability, outcome, rationale |

Private receipts in `OWNER_LOCAL_EVIDENCE` preserve
the pre-migration exact target snapshot, full 162-row preimage, conditional
diff, guarded apply/readback, final exact schema readback, and validation hashes.
The schema contract is [accreditation-native-schema-v3.json](../config/accreditation-native-schema-v3.json).

## AC-05 status at original schema-only checkpoint

At this checkpoint, this completed schema preparation and exact readback only.
Later work populated and reconciled the selected requirement rows, replay,
navigation, indexed pagination and a bounded synthetic evidence/assessment case.
Broader human workflow, principal-specific access and complete source-history
recovery remain open; no accreditation readiness is claimed.
