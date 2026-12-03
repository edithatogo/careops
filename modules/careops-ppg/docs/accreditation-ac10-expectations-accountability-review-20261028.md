# Review Report: AC-10 expectations and accountability — 28 October 2026

> Historical technical evidence: observations, test results, permissions and task-state language below refer to their dated checkpoints. Later owner-only technical results supersede earlier partial-status statements; current delivery status is recorded in the [accreditation plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md). Other-person testing belongs to the roadmap. These records do not establish current clinical authority or production acceptance. Exact original text and operational bindings are preserved in owner-local evidence.

## Summary

The selected native expectation-key constraint is corrected and read back, and
the compatible local v2 provenance/accountability contract passes focused review;
AC-10 remains partial for approved local expectation/current operational owner
evidence and the remaining native workflow qualification.

## Verification Checks

- [ ] **Plan Compliance**: Partial — local provenance, dates, explicit unknown
  ownership and compatible native key correction are verified. The unresolved
  ToR/source-authority and operational-accountability gates remain explicit.
- [x] **Style Compliance**: Pass — existing Python validator, JSON configuration
  and retained Microsoft 365 client; no new runtime or dependency.
- [x] **New Tests**: Yes — guidance edition/framework separation, explicit null
  edition, unsafe source locators, unknown-owner identity metadata, effective-date
  states, malformed input and the version-key constraint.
- [x] **Test Coverage**: Scoped — seven affected accreditation modules. Native
  checks cover the exact two expectation/responsibility lists and one schema
  property; they do not substitute for an operational source/owner decision.
- [x] **Test Results**: Passed — 141 tests under repo-local Python 3.15.1; scoped
  whitespace checks pass.

## Findings

### High — unique stable expectation key prevented retained versions — fixed natively

- **Files**: `config/accreditation-native-expectations-v2.json`; private native
  snapshot, one-send journal and readbacks under
  `OWNER_LOCAL_EVIDENCE`.
- **Context**: A fresh exact-target read found both `ExpectationKey` and
  `ExpectationVersionKey` unique. That prevents two version rows sharing one
  stable expectation identity, although the local contract explicitly preserves
  expectation versions. The live lists contained one synthetic expectation and
  zero responsibility rows; both inherit permissions and retain versioning.
- **Fix**: One metadata MERGE changed only
  `ExpectationKey.EnforceUniqueValues` from true to false. The field remains
  indexed and required; `ExpectationVersionKey` remains unique/indexed. The
  exact field GUID, all other schema properties, existing row bytes, item-version
  history, list settings and permissions were preserved. HTTP 204 and complete
  native readback passed; a separate installed M365 CLI field read independently
  confirmed indexed=true and unique=false. No item write or new version record
  was performed.
- **Concurrency limit**: The exact REST field reads, including verbose metadata,
  supply no ETag. The installed CLI field-update command uses CSOM without an
  exposed compare condition. The qualified correction therefore used the retained
  identity and assigned writer, exact schema/list/row preimage comparisons, a
  private one-send journal and redirects disabled. It does not establish atomic
  competing-schema conflict rejection. Every response was reconciled without
  mutation retry. The rollback plan requires a fresh uniqueness check before
  re-enabling the constraint; it never discards later version rows.

### High — guidance edition was conflated with the normative edition — fixed in v2

- **File**: `scripts/ppg_accreditation_refinements.py`.
- **Context**: V1 required the guidance EditionKey to equal the requirement's
  normative EditionKey. The retained workbook/addendum are separate publications
  whose catalogue edition may be unresolved; borrowing the normative edition
  would fabricate identity.
- **Fix**: Package v2 retains guidance's own EditionKey and requires an explicit
  `AppliesToFrameworkKey` matching the selected requirement framework. A null
  EditionKey must be present with `EditionState=unknown`; missing fields and
  inferred editions fail. Capture/hash/locator/source URL stay separate. V1
  remains supported under its retained rules, and both v1 configuration/fixture
  files are preserved. This validates the supplied binding; it does not authenticate
  publisher authority or accept a local evidence obligation.

### Medium — effective-date and unknown-owner ambiguity — fixed

- **File**: `scripts/ppg_accreditation_refinements.py`.
- **Context**: False/zero/empty end dates could be treated as open-ended; an
  unknown disposition could retain identity-kind or verification metadata. The
  result also did not distinguish active, future and expired assignments.
- **Fix**: Dates use explicit calendar ISO format and null for open end dates.
  Unknown ownership requires a reason with no identity metadata. The result
  identifies active/future/expired records at the supplied as-of date and lists
  active assigned and unknown references separately. It preserves source records
  and returns `actorAuthorityVerified=false`; an active interval alone never
  authenticates an actor or appoints a real owner. Malformed packages, collections
  and schema versions fail as explicit contract errors.

## Evidence and remaining acceptance

The source configuration is
`config/accreditation-evidence-refinements-v2.json`, with fictional fixture
`tests/fixtures/accreditation/evidence-refinements-v2.json`. The native correction
is recorded in `config/accreditation-native-expectations-v2.json`; earlier v1
files and private receipts remain intact. These revisions create no operational
expectation, assignment, review, applicability or sufficiency judgement.

Private evidence includes `prechange.json`, `field-verbose.json`,
`prechange-item-versions.json`, `field-correction-one-send.json`,
`field-correction-readback.json`, `independent-cli-field-readback.json` and
`focused-tests.log` under the dated AC-10 review directory. The verification
receipt pins these artifacts and implementation inputs by SHA-256.

AC-10 still needs the approved local expectation or an authorized explicit
unknown-owner disposition for its bounded case, current operational accountability,
and native v2 record/version/replay and conflict qualification. The existing ToR
approval/currentness uncertainty is unchanged by these software/schema fixes.
No local expectation or person was invented to close it. No record, source file,
permission, flow, email or authentication selection was changed; the one native
change was the documented key-constraint correction. The overall track stays active.

## Later owner-only technical proof — 28 October 2026

The approved operational expectation/current service owner described above is an
unresolved business fact, not an active technical completion gate under the later
owner-only scope decision. Synthetic expectation versions and typed native recovery
are qualified in the [version review](accreditation-native-expectation-versioning-20261028.md).
Verified-owner technical custody, exact replay/navigation, isolated restore and
native stale-write refusal are qualified in the [custody review](accreditation-native-owner-custody-20261028.md).
AC-10 remains partial for responsibility change/history and final reference
reconciliation; no operational approval or clinical assignment is fabricated.
