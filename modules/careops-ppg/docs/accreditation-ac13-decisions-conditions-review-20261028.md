# AC-13 decisions and conditions review — 28 October 2026

Disposition: owner-only native technical AC-13 is now qualified; earlier partial observations below are retained chronologically. See [native acceptance](accreditation-ac13-native-acceptance-20261028.md).

## Review findings and fixes

1. Supersession previously checked issuer/framework/scope but permitted authority and review-context drift. Both now remain stable. External clearance also requires the original authority in addition to the existing later-decision/source/context/scope checks. Supersession traversal rejects unresolved ancestors as contract errors.
2. A change could use another context sharing the same scope. Changes now retain their source decision's exact review context. Impact review cannot precede the proposal, including within-day UTC ordering.
3. A condition response could predate the source decision. Such histories are rejected. Internal action completion still cannot clear an external condition, and fictional validation cannot submit or enable notifications.
4. False, zero and blank effective end dates were silently treated as open intervals. Only null/absent is open; explicit ends are parsed and compared, including timestamp order. Malformed collections/events and unsupported/boolean contract versions fail with contract errors.

Existing keys, fixtures, earlier decisions and source editions are retained. No external rating vocabulary was inferred from local readiness. Local validation is nonmutating and proves no publisher/issuer authority by itself.

## Validation and native readback

Python 3.15.1: 29 focused decision tests and 159 tests across the seven accreditation modules passed. Scoped diff checks passed. Two historical timestamp-order tests were corrected to place their response after the moved decision date; assertions remain active.

Fresh saved-client CLI readback at 2026-10-28T09:04:05.760Z verified the exact External Decisions and Decision Events list IDs/titles, current owner identity, fields, versioning, inherited permissions and terminal item pagination. Both lists contain zero records. This is a successful read of empty qualified targets, not a completed decision workflow or an access failure. No native writes, submissions, messages or permission changes occurred.

Private receipt: `.local/ac13-decisions-review-20261028-r1/verification-receipt.json` (SHA-256 `f497440701200a06922f2778b33b06cf1b7f201825dacb46c2f7f701bd847e2b`). The directory also retains the exact read script, schema/item receipt and test output.

## Remaining acceptance gates

A bounded authorized source decision is still needed, with exact evidence version/locator, issuer and authority, scope/context, outcome and effective dates. Only that source can establish conditions, clearance or external responses. Preserve an internal action's ownership and history independently of external clearance.

Then qualify exact native decision/condition/change population, unchanged replay, preservation of human edits, conditional conflict and isolated recovery. Native alert paths must meet the retained no-email requirement before item mutations. No actual decision or external response was fabricated to populate the empty lists. No organisation-wide readiness or accreditation outcome is claimed.

## CLI continuation — effective-date validation

A further review found that change `EffectiveAt` used a truthiness check, accepting
false, zero, blank strings and empty collections as an absent date. It now accepts
only absent/null or a parsed date/timestamp. Regression tests cover malformed
values, explicit null, absence and valid offset timestamps. Existing source
records, dates, keys and fixture content are unchanged.

The repo-local Python 3.15.1 runner passed 31 decision tests and 79 tests across
decisions, improvement and the quality-example consumer. Scoped whitespace checks
passed. A fresh retained-client CLI read at 12:43:59 UTC verified the same exact
owner and both native target identities, terminal pagination, enabled versioning
and inherited permissions. Both targets remain empty. This is readback evidence,
not proof of native save, conflict or recovery.

Private receipt: `.local/ac13-decisions-cli-20261028-r2/verification-receipt.json`.
No native writes, messages, runs, authentication recovery or permission changes
were made. Next: qualify an explicitly fictional source-backed native case and
its authority classification, then save/replay/conflict/isolated recovery.

## Native projection and schema qualification

The pure `project_native_case` adapter maps complete validated decision, condition
and change contracts to the existing fields. It preserves raw source assertions,
response history, internal action ownership and notification/impact decisions in
contract JSON. Lookup references remain stable keys until the transport resolves
exact destination IDs. The adapter declares source capture and native lookup
resolution unverified, performs no writes, and explicitly denies verified real
issuer authority or human review for the fictional example. Conditions and changes
share DecisionEventKey; collisions across these collections now fail before write.

Review: 35 decision/projection tests pass; 86 tests pass including improvement,
native improvement and quality consumers. Tests verify lossless contract retention,
nonmutation, deterministic replay planning, namespace conflicts and submitted-state
rejection. Every projected scalar/lookup field exists in the fresh exact native
schema. Both targets have zero rules/subscriptions/event receivers and unchanged
empty item inventories. This does not qualify scheduled-flow effects or saves.

The first fields query with top=100 returned 100 rows and no continuation; a top=5000
read reconciled 102 decision and 101 event fields to the earlier exact schema. The
100-row observation is retained as incomplete and is not the schema proof. No
existing recovery decision/event target appeared in the 31 recovery-list candidates;
provisioning requires an assigned exact-target plan before the isolated save.
Private evidence is retained in `.local/ac13-decisions-cli-20261028-r2/`, including
`native-preflight-full-fields.json` and `projection-schema-check.json`. AC-13 stays
partial pending exact source capture, qualified writes and isolated recovery.

## Fictional source capture — CLI

Created `NSQHS-SYNTHETIC-DECISIONS-CLI-20261028.json` once in the existing evidence
library and once in the isolated recovery-artifact library, with overwrite=false,
one-send journals and fresh exact library/effects checks. Native version 1.0 in
each contains 3,822 matching bytes, SHA-256
`ffdaf17b782a18fc36bebcbd273661b7975545dbc4083c0d2df8347b3984a320`.
Both decision JSON Pointers resolve to their captured source objects. The original
source and isolated representation have separate native file identities. The
retained-client flow read inspected all 95 accessible definitions; no active
SharePoint trigger was found by the operation guard. Existing recurring owner-alert
limitations remain unchanged; no flow run, activation or setting change occurred.

The source explicitly contains two fictional technical dispositions, one condition
and one change. No accreditation award is recorded. Impact review is pending,
notification determination unknown, submission not-submitted and external response
not-received. These are constructed source assertions, not real issuer authority.
The exact-file allowlist was extended only for this named JSON artifact and tested
to reject arbitrary filenames. Current checks: 87 Python tests and four library
effects tests passed. Native decision/event records are still unwritten. Isolated
file capture does not qualify record-graph recovery. Private exact receipts, bytes,
source locator proof and staged/captured plans remain under the r2 evidence folder.

Both exact source-file replays completed with zero sends, unchanged native file
GUID/item/version/Modified identities and identical captured hashes. Native histories
remain one version each. Source-capture acceptance receipt retains both exact
representations and the explicit absence of record-level recovery proof.

## Live decision and event register — CLI continuation

Registered the exact captured source as one new evidence version, then created
two fictional decisions, one condition event and one change event. Every create
returned 201 with one journaled send; exact payload readback passed and each new
record has native history 1.0. Five subsequent replay stages sent zero mutations,
retaining the native item IDs, ETags and full payloads. All preexisting evidence
records and records from earlier stages were preserved. No assessment, permission,
flow or notification setting was changed.

Lookup schemas were checked against their exact target GUID and showField before
resolving each stable key. Forward links from events to decision and from decisions
to synthetic review context and exact evidence version were read back. Indexed
reverse queries from context, source and decision each reconciled the exact expected
keys over two one-row pages, with terminal pagination. The current context's exact
synthetic scope matches both decisions. Native source bytes still match the pinned
hash and version 1.0. This proves the selected owner's saved technical path only.

`selected-native-export.json` retains the five records, native histories, source
bytes and metadata, context, exact list/item bindings and navigation receipts. Its
SHA-256 is `9264c4e5cb48baea3cee75cf6df1c51c924e5bed12cc3f874d88eb61e5a68cc9`. Private
`live-record-acceptance.json` and `native-navigation-export-receipt.json` retain
the exact results. The restore plan for the two isolated decision/event targets
is prepared from the existing 15-field contracts; no recovery lists or records
have yet been created. AC-13 remains partial until isolated restore, preservation
of an intervening edit and conditional conflict handling are proven. Source-only
isolated file copying is not substituted for that record-level qualification.
