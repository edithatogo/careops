# Review Report: AC-10 owner technical custody — 28 October 2026

## Summary

One authorized owner-custody record for the synthetic NSQHS expectation is saved,
read back and restored in an isolated typed target through the qualified CLI SDK.
AC-10 remains partial for responsibility change/history qualification; no clinical
or service appointment, evidence sufficiency or substantive approval is inferred.

## Verification Checks

- [x] **Plan Compliance**: Partial progress against AC-10 and the selected AC-09
  recovery manifest. Uses the direct owner-only instruction as technical custody
  provenance; existing real-world approval/currentness uncertainties stay explicit.
- [x] **Style Compliance**: Pure Node validator and existing retained Microsoft
  CLI client, native lists and lookup conventions. No new dependency or runtime.
- [x] **New Tests**: Six custody tests and one alert regression, alongside the
  existing expectation, effects and external-catalogue checks.
- [x] **Test Coverage**: Scoped identity, synthetic scope, source direction,
  calendar dates, schema, exact replay, duplicate refusal and edit conflicts.
- [x] **Test Results**: 38 Node tests and 27 refinement unittest tests pass.
  The Python tests ran under the actual repo-local Python 3.15.1 interpreter.
  Pytest is not installed in this environment; the selected file uses unittest
  and was verified with that native runner.

## Native execution and recovery

Fresh exact-target reads verified the current account, existing inherited ACLs,
versioning, AddListItems permission, the unique/indexed responsibility key, choice
vocabulary and both indexed lookup targets/show fields. The record identifies the
verified current owner as evidence custodian only for the synthetic technical
case. It retains the direct instruction, source identity, effective date and
explicit exclusions of clinical/service accountability and assessment approval.
The actual private identity never enters Git.

One create returned HTTP 201. Readback compared all 18 payload fields and the
exact expectation version and requirement association. Forward lookups resolved
to the intended parents; the indexed reverse query completed with page size one.
Unchanged replay made zero mutation sends. Existing parent records stayed exact.

A separate recovery list was absent on an exact-title read. After ManageLists
and parent-source checks, one list and 17 fields were created with independent
exclusive send journals and complete schema readback. The list retains versions,
inherits existing permissions, disables attachments and assignment email, and
stays off quick launch. Source stable keys and all contract values were retained;
the two native lookup IDs were remapped through stable keys to isolated parents.
The requirement's framework, code/kind, parent, publication, edition, capture,
source locator and source hash matched the live source association.

The restored record returned HTTP 201 and native version 1.0. Its exact replay
made zero mutation sends. A deliberately stale ETag conditional MERGE returned
HTTP 412; the record, current ETag and complete stored native history were
unchanged. This is native stale-write rejection, not a claim that an actual human
edited this record. Local replay also refuses supplied human edits rather than
replacing them. Original source history and platform provenance are exported;
new recovery platform timestamps and IDs are not impersonated.

Both target effects surfaces were freshly empty: no subscriptions, receivers,
rules or target alerts. All 93 current accessible Default flow definitions were
read; no active SharePoint trigger was found. This is bounded current-access
coverage, not a tenant-wide or all-environment notification guarantee. Flows,
permissions and existing native objects were not reconfigured; no message was sent.
Each mutation used a pinned route, no redirects or retries, and an exclusive send
journal. Partial or uncertain writes stop for reconciliation.

## Review fixes applied

The effects validator previously returned `empty-effects` before checking alerts.
It now validates alert shape and exact target first, including case-insensitive
list identity, and refuses target alerts even when the other surfaces are empty.
The opt-in v2 digest still excludes only volatile OData response identity
annotations; v1/default digest behavior and all material effect fields remain
pinned. Tests cover both paths. The custody planner also rejects absent parent
keys and a non-Text or non-unique stable key.

The recovery script initially failed local parsing before any native request;
corrected variable naming and a dry run preceded all schema mutations. Failed
local observations remain private; no mutation was retried to hide a failure.

## Retained evidence and remaining work

Private evidence is under `.local/accreditation-cli-accountability-20261028-r1/`
and `.local/accreditation-cli-accountability-recovery-20261028-r1/`. The selected
export SHA-256 is
`b7f262296890727b011f2643a2a50ded00c7da254a8f517abf60014ce5d95758`.
The verification receipt hashes the native preimages, exact schema, source and
recovered records/history, replay and conflict receipts. Counts are corroboration;
contract-field, relationship and source-identity comparisons provide the proof.

Remaining AC-10 technical work is a compatible responsibility change with retained
history and selected recovery of that change, plus final reference reconciliation.
Actual service-owner appointment and a substantive local evidence obligation
remain unasserted business facts, not technical completion requirements. Field
schema operations expose no usable ETag, so atomic competing-schema rejection is
still unqualified. Request/narrative lifecycle, remaining selected-case checks and
Stroke/PMAQ source-qualified examples remain active. Other-person tests, recurring
operation and optional reporting retain their roadmap dispositions. The full goal
is not complete.

The later [AC-10 acceptance review](accreditation-ac10-native-history-acceptance-20261028.md)
supersedes the remaining change/history/reference work above: those technical checks
are now qualified. Earlier raw receipts remain historical and are not overwritten.
