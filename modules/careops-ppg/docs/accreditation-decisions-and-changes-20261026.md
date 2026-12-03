# AC-13 external decision and change tracking (local fixture)

Early no-native and partial statements below describe the dated checkpoint; later owner-only technical acceptance does not establish real decision authority.

This local-only contract preserves a prior and current fictional external
decision with issuer, authority, framework, scope, issue/effective dates,
original outcome vocabulary, exact source evidence version and locator, and an
explicit supersession link. The current decision retains an outstanding,
overdue condition and its response history.

The condition points to an existing action identity/version. The referenced
internal action is completed while the external condition remains outstanding;
only a recorded external answer could clear it. A separate proposed
service-model change has a human impact review and notification determination,
but remains not submitted with no external response. Submission and
notifications are disabled. No readiness or accreditation status is inferred
or changed.

Focused verification used Python 3.15.1 and offline pytest: 71 tests and 2
subtests passed. The deterministic result is retained at
`.local/accreditation-ac13-decisions-20261026/validation.json`. AC-13 remains
partial. The native external-decision and decision-event schemas are now
qualified through exact CLI readback (15 fields each); the six-list migration
evidence is in
[`accreditation-native-schema-20261026.md`](accreditation-native-schema-20261026.md).
The focused `tests/test_accreditation_decisions.py` and
`tests/test_change_impact.py` files were rerun on 26 October under Python 3.15.1
with offline pytest 9.0.3: 14 tests passed.
No decision, condition or change items have been written. Real source/version
links, decision-issuer authority, native record/readback, conditional conflict
handling and isolated recovery remain open. The writer's nested Owners-group
role qualifies the CLI route only and does not establish issuer authority. No
external submission or notification occurred.

## Validator review fixes — 27 October 2026

Review found four local contract gaps: dates accepted arbitrary suffix text,
response-history event keys could repeat, external clearance did not require a
resolvable retained decision reference, and overdue response-prepared or
disputed conditions were not required to remain explicitly overdue. The
validator now rejects those cases while still allowing a valid ISO timestamp
and a retained decision reference. Completing an internal action remains
insufficient to clear an external condition. Response-event dates must not be
future-dated or run backwards, and an external-response reference must contain
non-whitespace text. Malformed scope collections and supersession keys now
produce contract errors rather than raw type errors. A clearance reference must
identify a distinct, later decision from the same issuer, framework, review
context and scope as the decision that imposed the condition. The imposing,
earlier, unrelated, or differently scoped decision cannot clear it.

The focused decision and change-impact suites passed 21 tests and 3 subtests
under repo-local Python 3.15.1; the changed module and tests compile, and
`git diff --check` passed. These are local fixture checks only. No native
decision, condition or change records were written. Real source/version links,
issuer authority, native record/readback, conflict handling and isolated
recovery remain open; AC-13 and the overall track remain partial.

A further 27 October review found that decision supersession and condition
clearance compared only calendar dates, so reversed timezone-aware decisions on
the same date could pass. These checks now compare UTC instants when both issue
values include timezones and retain date-level comparison for date-only or
naive values. The focused decision suite passes 22 tests on repo-local Python
3.15.1; module/test compilation and `git diff --check` pass. No native records
changed. Native source/issuer qualification, readback, conflict handling and
isolated recovery remain open.

## Owner-only native acceptance — 28 October 2026

The bounded fictional technical AC-13 workflow is now qualified: exact source
capture, live native saves, zero-write replay, indexed forward/reverse navigation,
selected isolated restore and a 412 stale conflict preserving an intervening
metadata edit and native history. The source explicitly claims no real issuer
authority or accreditation award. Earlier partial observations above retain their
dated scope. See [current acceptance](accreditation-ac13-native-acceptance-20261028.md).
