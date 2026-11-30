# Assessment-list production write hold — 25 October 2026

The assessment-list effects were refreshed read-only at
`2026-10-25T10:58:16Z` against the exact versioned native list
`PPG Relationship Assessments` (`PRIVATE-NATIVE-BINDING-0080`). The
current native snapshot had 987 assessment rows. The effect inventory returned
one system-managed subscription, 11 system SharePoint webhook event receivers,
zero list rules and two alerts whose targets are another list. All 11 receivers
use the same first-party push-service endpoint and cover event types 10001–10011.
The list subscription's resource matches this assessment list and its
`clientState` is the system-managed marker.

The existing list subscription expired at `2026-10-25T09:55:01Z`, before this
observation. The live socket route returned the same subscription ID and marker
but a later expiry (`11:28:15Z`) and no `applicationId`; its binding therefore
does not match the persisted subscription. The qualification code refused the
assessment-write gate with `UNQUALIFIED_SUBSCRIPTION`. The earlier 09:25
qualification is stale and cannot authorize a write. No assessment row has been
written under this refresh.

Current Power Platform CLI discovery returned 65 accessible flow definitions,
33 published. No definition referenced the assessment list and no relevant
file-trigger route was found. This is the recorded Default-environment CLI
scope, not tenant-wide coverage. The separate manual standards/relationship
flow references only the relationship register; it is not an assessment-list
trigger. Its manual Excel script action was not invoked by this qualification.

The precise persisted subscription, live socket and receiver state are now
known, but the live notification binding is expired/mismatched. The hold remains
in force: do not update assessment rows or repair/register/renew the subscription
under this lane. Requalify after the native system binding changes through an
authorized existing lifecycle, then require a new exact preimage and
field-preserving assessment readback/replay. No schedule, subscription,
notification or alert was enabled or changed.

Private discovery and qualification output is under
`.local/relationship-effects-assessment-refresh-20261025-r1/`; the flow list is
under `.local/relationship-effects-relationship-refresh-20261025-r1/`.

## Read-only revalidation — 25 October 2026, 11:54 UTC

The assigned assessment-effects CLI check was rerun in `check` mode with a new
private receipt path. It stopped with `SOCKET_REGISTRATION_CHANGED_REQUALIFY`
because the subscription collection changed between its pre-socket and
post-socket reads. It therefore produced no qualification receipt and cannot
authorize an assessment save. The command uses native GETs and the rules-query
POST only; it does not enter the row-merge path.

A subsequent read-only CLI lookup found the same exact assessment list with 987
rows and one subscription bound to that list. The persisted expiry observed was
`2026-10-25T12:23:56.3649677Z`; `LastItemModifiedDate` and
`LastItemUserModifiedDate` read as `2026-10-25T09:31:25Z`. This does not resolve
the socket mismatch or explain subscription changes observed during the check.
Keep assessment-row writes held until the existing native lifecycle stabilizes
and a complete exact-target effects check qualifies. No assessment row,
subscription, schedule, notification setting, permission, or connection binding
was changed in this revalidation.

## Fresh effects qualification — 27 October 2026

The prior hold was rechecked against the current native lists and current
accessible PAC flow definitions. A first read-only attempt using the 25 October
qualification stopped at `SOCKET_REGISTRATION_CHANGED_REQUALIFY`; that stale
receipt remains unusable. A fresh paired read then found one assessment-list
subscription bound to this exact list, the system-managed marker, 11 matching
first-party receivers for event types 10001–10011, zero list rules, and two
alerts whose targets are other lists. The socket response matched the current
subscription ID, endpoint host/path, application ID, and expiry. The persisted
subscription expires at `2026-10-27T05:00:27.176911Z`.

The current PAC read returned 65 cloud-flow definitions and all 65 were parsed.
No definition referenced the assessment list and no relevant file trigger was
found. The accessible flow listing remains incomplete relative to a prior ARM
inventory (77 rows, with 26 IDs not present in an earlier CLI response); this
qualification is limited to the current accessible Default personal/team
solution and non-solution flow scope and is not tenant-wide. The exact effects
qualification passed at `2026-10-27T04:32:27.792Z`, and the existing
`complete-assessment-cli.mjs --mode check` independently passed at
`2026-10-27T04:32:41.306Z` with zero item writes. The private snapshot and
receipts are under `.local/relationship-writehold-current-20261027-r2/`,
`...-r3/` and `...-r4/`.

The assessment-list technical hold is cleared only for a fresh conditional
transition while that exact subscription remains unexpired and all immediately
rechecked effects still match. This does not authorize a transition without a
fully reviewed packet and exact item preimage; current-authority or clinical
acceptance is not implied. Requalify if the subscription expires or any effect
changes. No row, subscription, schedule, notification, permission, or connection
was changed by this qualification.

The separate relationship-list effects were also freshly qualified at
`2026-10-27T04:33:59.288Z` against its exact list. It had one matching
subscription, 11 receivers, zero rules, two alerts on other lists, and the same
bounded 65-flow inventory. One manual on-demand flow references that list; its
observed SharePoint actions read/recheck the register. Relationship-list
publication must still recheck that separate qualification and exact list
preimage before each additive Proposed row. Its private snapshot is under
`.local/relationship-effects-current-20261027-r2/` and `...-r3/`.
