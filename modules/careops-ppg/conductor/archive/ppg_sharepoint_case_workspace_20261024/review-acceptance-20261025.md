# CW-05 acceptance and reconciliation — 25 October 2026

## Result

Current-account interactive behaviour is qualified after fixing a real web-part
path defect. By later user direction, non-admin access was removed from this
track's acceptance scope; no non-admin access result is asserted. Full-track
acceptance remains open for the native restore/reapply recovery check, which was
not run.

## Browser acceptance

| Check | Observed result |
|---|---|
| Initial page render | Failed: encoded list-root properties caused the selector to report that the item was unavailable. Source/server metadata alone had not detected this. |
| Corrected render | Native root-folder paths match decoded web-part properties. All four List panels render. Published path correction retained at page version 2.0. |
| Practical selector layout | Separate compact three-column selector added; original case-card view/defaults preserved. Saved at page version 3.0. Native web parts may fetch/virtualise beyond the view's row limit; the configured limit is not claimed as a hard visible-row cap. |
| First fictional case | Visible readiness/assurance/consultation IDs exactly match complete native exports: 1/1/4 records. |
| Switch to second fictional case | Visible IDs and CaseUIDs change to the second case: 1/7/4 records, with no first-case rows retained. |
| Empty-history case | All three histories show zero rows and native empty-state guidance. No approval/no-finding assertion follows. |
| Clear selection | Histories return to multiple-case results: 22/50/50 visible rows spanning 16/8/11 keys. Each visible ID/key pair exists in the native exports; paged/virtualised results are not represented as complete exports. |
| Native form | All three section headings, recorded values, unresolved target, required labels, draft link and case-bound history links render. Opened and closed without editing records. |
| Keyboard/semantics smoke | Enter opens the case title; native Tab focus visits Title, CaseUID, Next action and unresolved target with accessible names. Space toggles a focused case selection; keyboard Enter activates Close. Arbitrary arrow-navigation, full WCAG or actual screen-reader certification are not claimed. |
| Latest notice | Removed obsolete implementation-status prose from the page in favour of useful case-detail navigation and fictional-record guidance. Final page version 4.0, published. |

Browser automation initially encountered native focus/selection changes and a
form overlay. The actual selected rows were read back before accepting results;
checkbox/UI actions were corrected without modifying case data. Early selection
attempts are not counted as passing evidence. Escape did not dismiss the form;
the native Close command was keyboard-activated instead.

## Preservation, replay and scope

Fresh complete native exports account for all 254 case/history records: no added,
removed or changed rows against this session's preimages. Existing fields, form
formatter, original views, defaults and settings remain exact. Changes are limited
to the owned companion page and one additive selector view. Existing three
case-history indexes/paged views are retained. No document bytes, case values,
source catalogue, flow, permissions, licences, consent, email or notifications
were changed.

All 72 selected field contracts and eight view contracts pass. The scoped builder
reconciliation plans zero further page changes. Source tests pass: six Python
unittest cases on the verified repo-local Python 3.15.1 and five Node cases,
including encoded-path/native-root mismatch protection. The underlying content-type
restoration planner remains tested; native restore/reapply was not performed.

Detailed browser snapshots, screenshots, exact IDs, native exports/preimages,
query comparisons and mutation receipts stay private in
`.local/case-workspace-acceptance-20261025/`. Earlier 24 October evidence remains
preserved. The useful companion tab is retained; the auxiliary List tab is closed.
There is no owned native operation or flow left running.

## Conductor and repository reconciliation

The current registry/index audit found 23 structured registry entries, no missing
entry targets, no marker/metadata mismatch, and no missing core-index links.
This track's missing follow-on metadata is now supplied: phase, eligibility,
next action, scoped native qualification and explicit full-track acceptance state.
The registry, plan, specification, execution and handoff distinguish current
browser proof from the remaining recovery check. No completed QW scope
is reopened or another owner's track promoted.

The broader repository setup check also found pre-existing issues outside this
lane: oversized plans and missing phase/eligibility metadata in active accreditation,
relationship, external-catalogue and standards-sourcing tracks, plus an oversized
core-context total. They are retained in the final local setup report and are not
hidden by weakening checks, truncating plans or editing another active owner's
files. The repository as a whole is therefore not reported fully reconciled/green.
Other lanes' uncommitted source, plans, private evidence, runtimes and worktrees
are preserved; cleanup applies to this session's owned changes and browser tabs.

## Remaining full-track acceptance action

Run the native restore/reapply recovery check using the existing guarded
preimage. Confirm the preconditions still match immediately before restore,
read back the restored native state, reapply the current intended state, and
verify exact post-write state plus absence of unrelated record/field changes.
Retain private before/after receipts. The offline restoration planner tests are
not a substitute for this native drill. After that evidence is recorded, reassess
full-track acceptance against the remaining functional criteria and the bounded
browser/keyboard checks already in this report.


## Bounded implementation close-out — 25 October 2026

At the user's direction, the implementation track is closed and non-admin access
is removed from this track's acceptance scope. Historical notes that the check
was not performed are retained for audit accuracy; they are not an acceptance
result or a pending action. Full-track acceptance remains false pending the
native restore/reapply recovery evidence described above.

The repository-wide setup audit was rerun after reconciliation: 4348 checks passed,
12 failed, 0 pending. Failures remain in four other active tracks (bounded plans
and missing phase/eligibility metadata) and the core-context size check. None is
owned by this lane; they remain visible and were not weakened or edited here.


## Acceptance scope correction — 25 October 2026

The user directed that the non-admin access requirement/result be removed from
this lane. It is excluded from the acceptance contract; this is not a successful
access check, an ordinary-user acceptance, or a statement about permissions. No
future non-admin access action is pending in this lane. Full-track acceptance
remains false until the native restore/reapply recovery check is evidenced.
