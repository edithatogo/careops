# Review Report: AC-12 owner-only technical acceptance — 28 October 2026

## Summary

AC-12 is complete for one explicitly fictional native improvement workflow:
observation, finding, versioned action reference, paired measurements, unperformed
unknown effectiveness, conditional maintenance, replay and typed isolated recovery.
No actual service activity, measured benefit, clinical judgement or readiness is
claimed. The original partial technical case and all its records are preserved.

## Verification Checks

- [x] **Plan Compliance**: Current non-personal/authorized technical scope; actual
  clinical improvement and substantive review remain outside software completion.
- [x] **Style Compliance**: Existing SharePoint libraries/lists, qualified retained
  CLI SDK and repo-local Python 3.15.1; no premium/runtime/service dependency.
- [x] **New Tests**: Unperformed unknown dispositions, explicit null actor/date,
  invalid optional dates, native source bytes/counts and create-only library effects.
- [x] **Test Coverage**: 41 improvement/projection unittest tests, 20 native-effects
  Node tests, and 10 quality-example consumer tests. Existing focused evidence is
  reused; this is not a claim that every repository test was rerun.
- [x] **Test Results**: All selected checks pass, as does shared validation of the
  exact source and saved native source/recovery packages.

## Source and contract fixes

The old validator required a human actor/date even for an effectiveness assessment
that had not happened. It now supports JudgementState=not-performed only with
Outcome=unknown and explicit null ActorIdentityRef/JudgedAt. Recorded judgements
retain their identity/date/chronology requirements; the validator does not verify
actor authority. False/blank optional completion dates no longer count as absent.
Earlier UTC chronology, scope, observation mapping, limitations, denominator and
measurement-only reverse-reference fixes are included in this coherent increment.

The maintained JSON source fixture is clearly fictional, has no patient/service
activity, and contains all ten constructed source rows. The baseline has 2/5 flags
present; follow-up has 3/5. Those values are counted from the captured rows rather
than entered as unsupported observed performance. Periods, definition/version,
units, limitations, locators and a versioned fictional action/owner reference are
explicit. That action exists inside the saved source artifact before the native
case reference is written; no new operational action service or actual assignment
is invented. A completed fictional action does not imply effectiveness.

Both observations and measurements cite the same exact source-document version,
with distinct JSON Pointer locators. This qualifies the selected single-artifact
case, not independent baseline/follow-up evidence sources or a clinical audit.

## Native execution and preservation

The live evidence library has thousands of documents. Discovery retained library
controls and used the exact new filename; it did not enumerate document content.
Installed CLI source confirmed that the stock small-upload path uses overwrite=true
following an existence check. The qualified adapter instead sent the supported
Files/Add operation with server-side overwrite=false, no redirects/retries, an
exclusive single-send journal and a pinned payload hash. Existing files were never
replaced. Live and isolated downloads both match the 1,932-byte source exactly;
each retains native 1.0, and replay preserves GUID/item/version/Modified identity
with zero mutation sends.

One evidence-version, proposed mapping and improvement-case record were created in
each target. Source identities, exact file version/hash, context, requirement,
periods, action record/version/owner, numerator/denominator, locators and rationale
read back correctly. CaseDetailsJSON retains source provenance; ContractCaseJSON
contains the complete validated chain. The effect disposition is unknown and not
performed, with null actor/date in both JSON and typed fields. The assessment stays
Unknown and mapping Proposed. No readiness calculation or inferred acceptance runs.

A compatible ETag-conditional metadata note creates native case 2.0 while preserving
1.0 and all substantive contract values. Each isolated case reconstructs those two
states, with its own lookup IDs and actual context/assessment/requirement/evidence
list targets. Original source identity and exact-version assertion are preserved;
the evidence URI and separately recorded recovery representation identify the
native byte-identical copy. Replica GUIDs/timestamps are not impersonated as source
identities. A stale proposal using the actual pre-edit isolated ETag returned 412,
leaving the saved record and complete history unchanged.

All six forward lookup destinations are verified per target. Observation, baseline
and follow-up reverse queries use their three existing indexed version-key fields
and complete page-size-one reads. The follow-up lookup itself is intentionally
unindexed at the retained 20-index limit; forward lookup access needs no index.
The initial preflight correctly stopped an unnecessarily strict all-lookups-indexed
check; the correction uses the already-indexed key route rather than altering the
schema or accepting an unindexed reverse scan. Source and recovery replay make zero
writes; all pre-existing case/evidence/mapping rows and human edits remain exact.

## Effects and known CLI limitation

The exact JSON-create route independently qualifies the live library's six native
platform handlers and the isolated library's four, with no subscriptions, rules or
target alerts. The existing document-library/realtime helper is unchanged. This new
qualification is narrowly bound to the exact libraries, filename, body hash and
create-only operation; it grants no overwrite, update, send or general library
permission. The live evidence/mapping lists retain separately qualified first-party
realtime handlers. Case and isolated record targets have empty effect surfaces.
No field, ACL or flow definition/state was changed. No run/send request was issued.

The wider full-definition reference review also identified existing recurring
library references. Three recurring definitions have no send/approval/child-send
actions, but a fresh exact-target read reports owner failure alerts enabled on:

- PPG QW3 — Source-only reconciliation.
- PPG — Monthly due and overdue report.

The quiet status projection's owner alerts read Off. These existing schedules were
not run or changed by this lane. No qualified CLI owner-alert suppression route is
established: the installed command surface exposes no dedicated control, and an
untested generic PATCH is not proof or a safe cross-owner correction. This is a
retained limitation for those services, not a claim of account-wide notification
suppression. It is distinct from the user-accepted weekly-digest exception. Do not
use this manual-case proof to authorize a new run/activation or claim unattended
no-email acceptance. Existing assignments remain intact.

A transient local keychain-persistence error affected a read-only navigation
preflight. The same-client read then succeeded; no reset, alternate login or native
mutation retry was used. Failed preflight observations remain private.

## Evidence and remaining track work

This increment created two native files and six native records, applied two
conditional metadata updates and received one refused stale proposal. Source and
isolated histories, every expected contract value, exact source bytes, actor/date
nulls, graph references and hashes are reconciled; counts alone are not proof.

Private receipts are in `.local/accreditation-improvement-cli-20261028-r1/`.
Selected export SHA-256:
`b35bf565fa071538e5864437cc91f534d1fa01ff7cdf0a0f86154bd5a42d8488`.
The export includes full pre-change record/schema/effect state, original and
recovered records/history, exact source fixture, source/replica bindings, navigation,
conflict and shared validation. Original platform provenance is retained separately.

AC-13 decisions/conditions/change saves are next, then the remaining consolidated
NSQHS/selected-recovery/workspace checks. Atomic field-schema conflict remains
unqualified; no field change was needed here. Other-user participation and recurring
or optional surfaces retain their roadmap scope. The full goal is not complete.

## Publication-review correction

The commit check flagged long fictional row identifiers and a literal dummy GUID
in public test inputs. The public example now uses compact row aliases and marks
its test representation as revision 2; unit metadata generates a plainly synthetic
UUID. No scanner exception or hook bypass was added. The already-deployed 1.0 source
and its original row identifiers remain unchanged in both native libraries and the
private exact capture. Their frozen bytes, not a mutable public test example, are
used for native replay. A further zero-write replay after this code-only correction
confirms both original file identities/version/hash/Modified values preserved.
