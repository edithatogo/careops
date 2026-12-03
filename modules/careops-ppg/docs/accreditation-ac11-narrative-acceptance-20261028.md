# Review Report: AC-11 owner-only technical acceptance — 28 October 2026

## Summary

AC-11 is complete for the selected technical scope. The separate request chain
was already saved/recovered; narrative source reconciliation, compatible native
contract save, logical append, replay, stale-write rejection and isolated recovery
are now qualified. Existing bodies, citations, keys and histories are preserved.
No clinical sufficiency, human review or organisation readiness is inferred.

## Verification Checks

- [x] **Plan Compliance**: Current owner-only technical acceptance and full selected
  narrative/request behavior. Actual substantive decisions remain unperformed.
- [x] **Style Compliance**: Existing typed native lists and CLI SDK; no dependency,
  premium feature, permission expansion or generic graph service.
- [x] **New Tests**: Complete native-history coverage, source-provenance/chain
  boundaries, citation kinds, raw citation preservation, chronology, safe successor,
  native history preservation and edit/duplicate conflicts.
- [x] **Test Coverage**: 40 focused Node tests, 30 request/narrative unittest tests
  under actual repo-local Python 3.15.1, plus shared validation of saved contracts.
- [x] **Test Results**: All selected checks pass. No full-suite or remote CI claim.

## Legacy source reconciliation

A fresh read found one native item containing three saves and two logical version
keys. Native 1.0 is an earlier representation of logical v1 with HumanEdited=false
and no edit timestamp. Native 2.0 contains the complete saved v1 edit provenance;
native 3.0 contains logical v2 and its explicit predecessor key. Every native save
remains intact. The complete latest state per logical key forms the contract;
the incomplete earlier draft remains an explicit retained representation. No edit
time or author was invented to make that draft qualify.

The legacy citation array mixes a normative requirement-source pointer with a
synthetic-evidence pointer. The bridge retains the entire original citation JSON
string verbatim, including file/item identity, edition, capture, locators and hash.
RequirementSourceReferences keeps normative provenance separate; Citations exposes
only the exact mapping/evidence-version tuple required by the shared validator.
Unknown citation kinds, missing provenance, orphan/cyclic chains, identity drift,
reversed chronology or incomplete native history fail closed.

Fresh native reads verified the cited normative file UniqueId and library item ID,
requirement edition/capture, mapping, exact evidence version/hash and Unknown/
Proposed states. A code/title match is not used as edition equivalence.

## Native saves, append and preservation

For each of the live and existing isolated lists:

1. A separate logical-v1 snapshot row was added from the complete original native
   2.0 state. Original edit provenance is retained as source data; the new row's
   SharePoint creation/author metadata is current and is not impersonated.
2. One ETag-conditional update populated only the previously empty
   ContractNarrativeJSON on the original logical-v2 item. Body, raw citation JSON,
   edit fields, keys and lookups were untouched. Its new native 4.0 records that
   metadata bridge; native 1.0/2.0/3.0 remain preserved.
3. A separate logical-v3 technical successor row proves append behavior. It retains
   the exact body/citations and inherited HumanEdited state; its actor is explicitly
   the technical migration agent and HumanReviewClaimed=false. This flag preserves
   the saved edit state, not a claim that a new human edit or review occurred.

Readback matches every planned value. All prior native stored fields are compared
exactly, with current-version flags accounted for. The two observed shared live
storage metrics are shape/value-checked separately and retained in the export;
they are not claimed immutable. Each new row retains native 1.0. Logical versions
1/2/3 are independently queryable by their unique keys, rather than inferred only
from platform history labels. Unchanged replay sends zero mutations and conflicts
refuse replacement of saved text.

The isolated rows use its own context/assessment/requirement lookup targets and
remapped IDs, verified against exact destination GUIDs and show fields. Forward
navigation and complete page-size-one indexed reverse queries resolve all three
keys. Stable original source citations remain provenance references; the isolated
requirement association remains separate. Source and recovery contracts are equal,
including body, normalized citations and the exact raw provenance string.

A proposal using the actual pre-bridge isolated ETag returned HTTP 412. Current
contract, body, ETag and complete four-version original-item history were unchanged.
The source was re-read after recovery and the saved logical records were run through
shared narrative validation and unchanged replay again. Assessment remains Unknown
and mapping Proposed; narrative save/append has no assessment promotion action.

## Execution safeguards and evidence

Each mutation used fresh exact-target Add/Edit permission, compatible schema and
key/lookup checks, full preimage, an exclusive one-send journal, no redirects or
mutation retries, and native outcome reconciliation. Both narrative targets had
empty subscriptions/receivers/rules/target-alert surfaces. The fresh accessible-flow
inspection had no active SharePoint trigger. No field/ACL/flow/source-file changes
or messages occurred. This is bounded owner-access coverage, not a tenant-wide or
other-principal access claim.

Four creates and two conditional metadata updates succeeded; one stale proposal was
refused. Native/schema keys, publisher editions, original draft/history and source
files were preserved. Atomic competing-field-schema rejection remains unqualified;
no field operation was needed for this increment.

Private evidence is under `.local/accreditation-narrative-bridge-20261028-r1/`.
The selected export SHA-256 is
`674521a78896e9d9cd854e2785be7809f1c6d6eb289f9593dd6e6ca1cef848b3`.
The verification receipt hashes the exact pre-change/export, saved source/recovery
records and histories, actual citation/navigation reads, conflict and focused tests.
The [request lifecycle review](accreditation-native-request-lifecycle-20261028.md)
retains the separate technical receipt/review/acceptance/closure and recovery proof.

The track now has seven completed tasks and thirteen in progress. AC-12's native
practice-to-improvement technical flow is next; the selected-case consolidation,
remaining source-qualified schemes and full-track acceptance remain open. Other-user
participation, recurring operation and optional surfaces keep their roadmap scope.
