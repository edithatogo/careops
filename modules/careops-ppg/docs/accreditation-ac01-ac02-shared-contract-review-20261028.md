# Review Report: AC-01–02 shared contract — 28 October 2026

> Historical technical evidence: observations, test results, permissions and task-state language below refer to their dated checkpoints. Later owner-only technical results supersede earlier partial-status statements; current delivery status is recorded in the [accreditation plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md). Other-person testing belongs to the roadmap. These records do not establish current clinical authority or production acceptance. Exact original text and operational bindings are preserved in owner-local evidence.

## Summary

The local shared-contract implementation is reconciled against the selected
533-node NSQHS ledger and current catalogue identity records, with review fixes
applied; AC-01/02 acceptance remains partial at the existing producer-owner and
native vocabulary boundaries.

## Verification Checks

- [ ] **Plan Compliance**: Partial — exact source-tuple and local vocabulary
  harness checks are implemented; FS-02 owner-confirmed cohort/destination-field
  agreement, full acquisition, later scheme coverage and native vocabulary
  persistence remain unqualified.
- [x] **Style Compliance**: Pass — existing Python standard-library module and
  JSON configuration; no new runtime, service or dependency.
- [x] **New Tests**: Yes — exact source endpoints, wrong kinds/hashes/membership,
  duplicate catalogue keys, repeated clause labels, retained vocabulary versions,
  non-inference rules, malformed source/version inputs and v1 preservation.
- [x] **Test Coverage**: Scoped — seven affected accreditation test modules;
  synthetic tests do not qualify native form enforcement or clinical authority.
- [x] **Test Results**: Passed — 135 tests under repo-local Python 3.15.1.

## Findings

### High — repeated clause labels were incorrectly edition-global — fixed

- **File**: `scripts/ppg_accreditation_contract.py`, requirement-code validation.
- **Context**: The actual 533-node retained ledger was rejected because publisher
  labels such as `a` recur under different actions. A stable RequirementKey and
  its parent identify these distinct clauses.
- **Fix**: Subclause and nested-list labels are unique within their source
  parent; numbered requirements retain edition-wide code uniqueness. Synthetic
  tests accept labels under different parents and refuse same-parent duplicates.
  The corrected CLI reconciles all 533 nodes without changing their keys/codes.

### High — graph validation did not reconcile complete EC source endpoints — fixed

- **File**: `scripts/ppg_accreditation_contract.py`, supplied catalogue validation.
- **Context**: A graph could pass with the expected EditionKey while naming a
  different publication, capture or source hash. Text-field presence is weaker
  than the AC-01 exact source tuple.
- **Fix**: Optional `--catalogue` validation resolves the exact Publication,
  Edition and Capture kinds/keys, publication/edition endpoints, explicit
  framework membership and source hash. Duplicate keys or any mismatch fail.
  Results retain a canonical catalogue digest and explicit false byte/authority
  verification flags. Without a supplied catalogue, binding verification remains
  false. Supplied JSON alone never authenticates a native read.

### Medium — local kind configuration and vocabulary version retention — fixed

- **Files**: `config/accreditation-contract-v2.json` and the shared validator.
- **Context**: V1 lists eight kinds while the qualified hierarchy includes
  `nested-list-item`. A vocabulary key alone also cannot identify its retained
  versions.
- **Fix**: V2 is an opt-in configuration revision for the existing graph
  contract v1. It preserves owners, native bindings and the source identity
  tuple, includes all nine kinds, and records publisher-code scopes. Vocabulary
  validation uses `(vocabularyKey, vocabularyVersion)`, verifies source/role
  references and keeps external ratings distinct from internal states.
  It rejects duplicate versions, empty required vocabulary/authority collections,
  non-integer schema versions and non-Boolean inference guards.

## Compatibility and native evidence

`config/accreditation-contract-v1.json` is unchanged, SHA-256
`a65aed774360c0c2f44dcedae2dae77cc711a793c111d3e92b0a595c4e982fef`.
Existing FS/EC handoff pins were preserved; no producer was silently repinned to
v2. The old 25 October handoff's earlier v1 hash still differs from the current
v1 file, as already reconciled in the 27 October identity receipt. V2 records
that history and does not turn it into producer acceptance.

A fresh identity-qualified, same-client read at 08:34 UTC (18:34 AEST) reconciled
the exact three NSQHS catalogue records, their native columns and stored JSON
payload hashes. The current and retained native source versions 2.0 and 1.0
both match the pinned 2,794,382-byte source hash. All catalogue rows remain
Proposed; source authority and full acquisition remain unaccepted.

The local 533-node graph was projected from the retained native-population
manifest and contains keys, kinds, parent/code and source locators only. It was
bound to that fresh three-record catalogue projection, then passed the CLI
validation and portable freeze/restore comparison. This is not a new read of
all 533 live requirement rows or a new full-corpus source inspection.

Private evidence is retained under
`OWNER_LOCAL_EVIDENCE` and the exact native receipt is
`OWNER_LOCAL_EVIDENCE`.
The final verification receipt records input/code/config hashes. No native
record, schema, flow, permission, file version, email or shared login was changed.

## CLI use and remaining gates

Use the existing graph CLI with optional `--catalogue <EC-export.json>`, whose
shape is `{"records": [<existing EC records>]}`. To validate the compatible
configuration, supply both `--contract-config config/accreditation-contract-v2.json`
and `--vocabularies config/accreditation-scheme-vocabularies-v1.json`.
Outputs are created exclusively in a new private directory. V1 graphs and
existing calls remain supported.

AC-01 still requires the existing catalogue owner's recorded cohort and
destination-field decision and the qualified producer handoff. AC-02 still
requires its remaining source-qualified scheme/native vocabulary adoption.
The current FS-02 record explicitly leaves those producer decisions unresolved;
an identity match, site-owner membership or this local configuration does not
provide them. Continue within the assigned owner boundaries; keep both tasks
partial and the full track active.
