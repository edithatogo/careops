# Composed replacement-evidence check — 24 October 2026

`tools/policy-editions/relationship-bundle.js` composes the existing lifecycle,
publication, purpose-specific transition and complete relationship-graph checks.
It closes a local composition gap: independent green results from unrelated
snapshots cannot be combined into a consistent replacement evidence bundle.

Load `tools/lifecycle/validate.js`, `tools/policy-editions/evidence-guard.js` and
then the new file in the same script context, as with the existing pure guards.
Call `validateReplacementEvidenceBundle(input)`. No dependency, native object,
module-loading service or runtime is installed. Direct Node ES-module import is
not the contract; the focused tests use the existing isolated script-context route.

The input contains a fictional mode, common observation time, and four evidence
objects: `lifecycle`, `publication`, `transition` and `graph`. Each retains its
existing validator contract. The lifecycle operation must be record-publication
and the transition operation replace. Withdrawal still uses its existing separate
contract; this function does not generalise it by inventing a replacement.

The composed check requires:

- All four maintained checks pass; their reasons propagate with component names.
- Lifecycle scope matches the authorised publication reference/version/hash.
- Selected lifecycle decision and publication records exactly match the complete
  publication snapshots, including actor and condition fields.
- The purpose decision is an exact record in the same lifecycle event snapshot
  and matches its case/document/version/hash scope. This does not require a new
  signatory or invent an additional operational approval.
- The transition reuses the complete publication snapshot, including route and
  actor evidence, independently of JSON object-key order.
- The graph's proposed replacement/replaced pins match the actual issued pin and
  retained subject. Self/cycle/unknown/archive-only, stale and incomplete snapshot
  refusals still come from the existing maintained graph guard.
- The observation times and fictional modes agree.

This is **after-effect evidence reconciliation**: the transition contract already
requires an effect/readback receipt. It is not a mutation preflight or permission
to perform the effect. Even a consistent result leaves nativeWriterEnabled,
controlledPublicationQualified and actorAuthorityQualified false, with zero writes.
An asserted complete snapshot or receipt reference is not native authenticity.

## Verification and remaining native work

Ten new focused cases check positive composition, unchanged inputs, cross-snapshot
route/actor splicing, mismatched events/pins, graph refusals, conditions, stale
case tokens, observation/mode mismatch and malformed envelopes. Together with the
three affected existing suites, 36 tests pass. Initial direct-module loading failed
because this repository's JavaScript guards use a shared script context; the test
was corrected to the existing documented loading route. No dependency downgrade
or weaker evidence assertion was used.

No flow, source, catalogue, case, library, permission or native binding changed.
The legacy native receipt path is unchanged and cannot acquire a general-writer
qualification from this helper. Before enabling such a writer, native orchestration
still needs a complete independently read graph and issued inventory, actual case
and document-identity bindings, stable readback, applicable authority/publication
and purpose checks, and first/replay/self/cycle/unknown/archive-only native proof.
The post-effect check does not substitute for a pre-write contract. LC-03–05 remain
partial; completed configured cycles and coordinator first/repeat proof are retained.


## Before-write proposal contract

`validateReplacementProposalBundle(input)` now composes the same bindings before
a proposed relationship write. Its transition has subject, explicit purpose
and decision, route, exact subject token and the already-issued replacement's
publication evidence, but **no effect**. Supplying an effect property refuses the
proposal. No future receipt, active-state result or history-retention claim is
fabricated to make the post-effect validator pass.

A shared internal intent check preserves existing purpose/pin/publication rules
for both phases. The proposal additionally rejects a decision later than the
observation time and operational-mode use. Both phases reject whitespace-wrapped
wildcard subject tokens; this repairs a genuine concurrency-guard gap. The existing
after-effect function continues to require actual effect/readback/history evidence.
The composed proposal remains replacement-only; standalone transition proposal
checks do not create withdrawal authority or an active-projection effect.

Six additional focused cases cover before/after separation, unexpected effects,
future decisions, stale/wildcard tokens, graph holds, prerequisites, snapshot
splicing and malformed inputs. All 42 affected tests pass. Both proposal and
post-effect results retain false nativeWriterEnabled and zero writes. No native
flow is repointed, and neither result proves actual graph completeness or native
read authenticity. Native integration and first/replay/refusal execution remain
required before any general relationship writer is qualified.


## Fresh read-only native input checkpoint

Fresh same-client before/after reads captured all four existing case, assurance,
consultation and readiness collections without continuation links. Their complete
row maps were unchanged across the bracket. Two explicitly fictional historical
publication records were selected; their exact issued TXT copies were downloaded
between native metadata reads and matched recorded native versions, hashes and
byte lengths. This does not choose a real policy edition or merge any identities.

This qualifies the selected input reads only, not completeness of an edition
relationship graph: event rows still require the explicit graph/identity/issued-
receipt contract and native execution. No proposal, mutation, flow, permission or
schema change occurred. The first private collector stopped on a missing local
import path before native collection reads; a corrected invocation used the
existing helper module path and preserved that failure. Private proof:
`.local/edition-native-proposal-20261024/inventory-read-audit.json`.

## Isolated native fixture preparation

The two historical fictional issued copies have actual blank PPGDocumentUID,
PPGPolicyEdition and PPGCurrency fields; both native file versions are1.0. Those
file versions were not interpreted as policy editions, and the originals were
not relabelled. Their existing replacement/withdrawal purpose records bind exact
source references/versions/hashes but do not fill this policy-edition identity gap.

One new isolated folder now contains two create-only fictional TXT copies. The
copies retain exact source bytes and provenance, with one explicit new test-only
document identity, two declared fixture-edition labels and Unconfirmed currency.
These labels are simulation inputs, not recovered facts about the older sources.
Actual item ETags guarded metadata changes limited to the three selected fields
on the new items. Exactly five guarded mutation sends occurred:one folder create,
two file creates and two conditional metadata updates. No new schema, connector,
permission or premium entitlement was introduced.

The first collector stopped after the first upload because the default item
response omitted FileRef. A fresh explicit path/identity read and exact bytes
reconciled that created file; the upload was not repeated. The final summary also
collided with the raw assurance-collection filename. The raw response remains
intact and a separate offline finalizer wrote the verified summary; no native
operation was repeated to repair that filename. Failures and all snapshots remain
private.

Final native readbacks preserve original source pins and complete metadata,
including their blank policy fields, and all four existing event collections.
The namespace contains exactly the two planned files. These are fixture copies,
with no new issued receipt, policy authority, currency conclusion, proposal run
or general relationship writer qualification. Further native execution remains
open; fixture preparation is not its acceptance.

A separate read-only current-user alert check found two alerts on the DMS web.
Expanded native List IDs prove neither belongs to the fixture/source library.
Both existing alerts and their settings remain unchanged. Their delivery-channel
meaning, third-party subscriptions and historical delivery were not inferred.
This scoped check does not supersede the source lane's personal-library alert hold.

Private proof: `.local/edition-native-proposal-20261024/`, especially
`fixture-preparation-final-audit.json`, `fixture-copies-audit.json`,
`edition-identity-observation.json`, `fictional-fixture-plan.json` and
`fixture-current-user-alert-scope.json`. `fixture-final-assurance.json` is the
preserved raw native assurance collection, not the final summary.

### Source-field correction and graph candidate

The initial fixture metadata above required correction: `PPGPolicyEdition` is a
source-stated edition field, and neither copied text prints its synthetic label.
Two additional conditional metadata updates cleared only that field on the two
new copies. Their current native file versions are 3.0, both source-edition
fields are null, and downloaded bytes remain exact. Earlier 2.0 pins and metadata
snapshots remain historical evidence. Synthetic edition labels remain exclusively
in the separate private test plan. Original source fields were not changed.
Private proof: `source-field-correction-audit.json` in the same evidence folder.

`tools/policy-editions/build_native_graph_qualification.py` now emits a bounded,
manual, built-in-only fictional graph evaluator. Native preflight returned ready,
with no validation errors, warnings or connection references. This is preflight
acceptance only: no flow has been created or run for this candidate. Its outputs
explicitly deny writer, snapshot/source/issued-receipt authenticity and actor
authority qualification. Manual model assertions cannot establish those facts.
Four focused structural tests cover connector exclusion, false authority flags,
bounded iteration, pin requirements and refusal-path presence; they do not prove
native expression behavior. Native execution and integrated complete-graph reads,
conditional mutation, readback and replay remain open.

Subsequent native save/readback: the isolated experiment was created Stopped;
the returned definition is semantically exact and connection references are empty.
Owner failure alerts defaulted to On. No run was invoked. Before any refusal
exercise, disable those owner alerts through the supported native route and
verify their actual state. Private creation and readback responses are retained
as `flow-create-result.json` and `flow-initial-readback.json`.

Native runtime increment: owner alerts were disabled and read back false before
activation. Three manual runs against the same exact definition completed:
the acyclic positive returned consistent true, the self-link returned only
`graph:self-link`, and the two-node directed cycle returned only `graph:cycle`.
All outputs retain zero writes and false writer/authenticity/authority flags.
Complete action responses (32 actions per run), terminal history and exact final
definition are retained in `three-case-native-proof.json`. Final readback is
Stopped, owner alerts false, empty connection references and exactly three
terminal successful runs. A successful run here includes correctly reported
refusal; it is not acceptance of the refused relationship. Unknown-target,
archive-only, duplicate/incomplete-input and replay cases remain to qualify.
The issued/snapshot labels supplied in these inputs are explicitly declared
algorithm fixtures, not authentic issued receipts or native inventory proof.

The subsequent five native runs complete the selected eight-case engine slice:
unknown target, archive-only endpoint, exact positive replay, duplicate edge and
incomplete/paginated snapshot. Each refusal returned its specific expected reason;
the positive replay's recorded parsed input and result equal the first positive
run. All eight runs are terminal successful executions of the evaluator, including
its intended refusals. All five additional action inventories contain32 actions,
each Succeeded or Skipped. The final definition remains semantically exact, with
no connection references, Stopped state and owner alerts false. Private proof:
`eight-case-native-increment.json` and independently checked `eight-case-audit.json`.
This supersedes the earlier pending labels for those selected engine cases only.
Native source/issued-inventory authenticity, full proposal-context integration,
conditional mutation/readback and mutation replay/recovery remain open.

### Actual native input acquisition

A fresh read-only CLI acquisition brackets the exact two-file fixture folder and
all119 assurance rows. Both collection reads are unpaginated and unchanged across
the bracket; both downloads match their actual file lengths and retained hashes.
Both current files are native3.0 with null source-stated policy editions and zero
matching recorded fictional publication receipts for their exact URL/version/hash.
The adapter therefore holds both as ineligible for an issued-edition proposal.
It does not substitute the declared algorithm inputs for these native facts.
The read proves the stated folder/history scope only, not full-library graph
completeness. No writes, inferred policy editions or invented receipts occurred.
Private raw before/after reads, collector and `current-graph-inputs-audit.json`
remain in the same evidence directory. A positive integrated test still needs
separate fictional documents with source-printed editions and actual qualified
fictional publication/context evidence; the preserved copies stay unchanged.

### Separate source-printed technical fixtures

Two new fictional text inputs now state their document identity and distinct
edition values in their actual content. Their source-edition metadata matches
those printed strings, with Unconfirmed currency. Each is308 bytes, independently
downloaded between stable native metadata reads; native file version2.0 remains
separate from the printed edition. Both explicitly remain unissued technical
sources, not clinical policies, approvals or issued graph nodes. No existing
document was relabelled or overwritten.

The maintained SharePoint template route was evaluated first: its qualified
seven-field cover requires manual body refresh and does not produce this test
source's edition content automatically. These plain text algorithm inputs use
the established create-only file transport instead; this does not replace or
extend the maintained document-generation route. Any prepared/issued document
must still use its separately qualified context and publication path.

Five single-send guarded effects created one isolated folder, two files and two
conditional metadata updates. Fresh current-user alert associations exclude the
target library. Independent final reads preserve complete metadata for both older
issued examples and both earlier blank-edition copies, plus all four event
collections (26 cases,119 assurance,81 consultation,22 readiness). No approval,
issue, relationship, source-register or case event was created. Private evidence:
`.local/edition-printed-source-20261024/`, especially `preparation-audit.json`,
`preservation-audit.json`, the printed source/download bytes and five guarded
transport receipts. Authentic publication/context qualification remains open;
these source fixtures cannot substitute for an issued receipt.

### Initiation binding preparation

Two local initiation candidates now bind those actual source bytes, native UIDs,
opaque tokens and hashes through the maintained initiation builder. Each has28
actions and depth6, with only the request-file and fictional-case creates as
writers. A review found that the builder omitted an explicit mutation retry
policy; it now emits `retryPolicy: none` for those writes. All27 focused operator
entry tests pass, including preservation of this policy through composition.
This source fix does not update the active initiation flow.

Both candidates passed native preflight with zero errors/warnings and the existing
connected Standard SharePoint reference. They remain local: no new flow, request,
case, ownership or approval record has been created. The active composite flow
could not serve as the older constructor's literal-case reference; the retained
qualified reference was reused instead. Every retained connection-reference
field matches the fresh current flow; additional descriptive API metadata was not
mistaken for a new connection. The large current definition was captured through
the supported read-only CLI after FlowAgent returned ResponseTooLarge, without
changing the flow, connection or authentication. Private evidence includes
`initiation-local-build-audit.json`, both candidate/binding/preflight files and
`initiation-current-reference.json` under the printed-source evidence folder.
Stopped deployment, native alert/readback checks and actual initiation/context
qualification remain pending.

Subsequent isolated deployment: both candidates are saved Stopped, with actual
owner failure alerts disabled and zero run histories. Native save injected the
documented `@parameters('$authentication')` reference into exactly ten connector
inputs per flow. An independent comparison permits precisely those additions;
all other definition leaves and every retained connection-reference field match.
The exact expected native definitions and actual readbacks remain private under
`initiation-native-deployment-audit.json` and the two stopped-proof files. Neither
copy has been invoked; the existing active initiation flow was not changed.
An additional21 affected next-review tests pass on repo-local Python3.15.1 after
using the existing tools/lifecycle import path; the initial import failure and
the earlier test's incorrect optional-action assumption were resolved without
changing native state or weakening the no-retry requirement. Actual first/replay,
context and publication qualification remain open.

### Native source-bound initiation and replay

Fresh current-user alert associations excluded both affected native Lists/library;
complete before snapshots retained the cases and all three event collections.
Both reserved case and request-file identities were absent. The actual native
definitions/references, Stopped state, disabled owner alerts and empty histories
were rechecked before activation.

Edition A first-run and identical replay, followed by edition B first-run, each
completed successfully. Native receipts and all28 action statuses per run confirm
exactly two request creates and two case creates in total; both replay writers
were Skipped. Independent readbacks bind each request/case to its actual source
UID, opaque version token, reference and byte hash. A replay preserves all four
complete row maps and the request's exact bytes/native pin. Final readback retains
every older case and all three event histories, both source pins/bytes, and both
exact flow definitions/connections. Both isolated flows finish Stopped with owner
alerts false and exactly two/one terminal runs respectively.

Browser run-dialog interactions stalled after A's terminal replay. Native history
was reconciled before any continuation; the supported management stop operation
stopped A without another invocation. The documented accessibility browser surface
recovered B's same signed-in tab, and semantic form controls then submitted its
single planned request. No credential transfer, session switch or mutation retry
was used. The native response/action/readback proof is retained even where the UI
was stale.

Private proof: `runtime-audit.json`, the three `*-native-proof.json` records,
before/after collection snapshots, request raw bytes/pins and both final native
flow readbacks in `.local/edition-printed-source-20261024/`. These remain initiated
fictional cases with an explicitly UNACCEPTED proposed role. No ownership,
readiness, approval, issue or relationship authority is inferred. Source-bound
context/preparation, actual publication receipts and integrated proposal/write
recovery remain open. The completed configured2/2 lifecycle cycles were not rerun.

### Context-source composition follow-on

The maintained `with_additional_context_sources` helper appends reviewed exact
source profiles to a stopped local copy, preserving every existing operation
restriction, reader, writer, connection and input. New profiles gain only the
existing Check context operation; projection/preparation/readiness exceptions
remain specific to their prior source identities. Duplicate sources, wrong
hashes/sites, stale definition digests and changed guards refuse.

Actual composition exposed a validation gap after the separately qualified
history binder: its exact `?$top=5000` consultation reader was rejected when
reconstructing the original role-coverage graph. The checker now verifies the
original canonical coverage hash, then restores precisely that bounded URI for
the full guard comparison. Arbitrary filters/page sizes/skip tokens and changed
coverage/continuation logic still refuse. This changes local composition checks,
not the running flow or its history-reading behavior. Fifteen multisource and
thirteen read-only preparation tests pass.

The formatted CLI flow response produced differing source-string representations
and failed the pinned-content hash check. It was retained as a failed construction
input; no bytes or expected hash were normalized to force acceptance. A fresh raw
same-client response saved with request/filePath passes the exact source hashes
and maintained context guards. The two actual new source profiles now compose
into a local candidate from that raw definition. Its native deployment and runs
remain pending. Private evidence: `context-current-reference.json`,
`context-current-reference-raw.json` and `context-candidate.json` in the same
printed-source evidence directory. The working context flow remains unchanged.

### Native context qualification for both printed sources

The isolated candidate passed native preflight with the existing connected
Standard SharePoint reference and no validation errors/warnings. Initial raw
readback matches its definition and all connection references exactly. Owner
alerts defaulted On, were disabled through native controls and read back false
before invocation; initial run history was empty.

Two actual manual Check context runs resolved the separate new cases, baseline
request files and their source UIDs, verbatim tokens, references and hashes.
Each completed successfully with contextValid true, zero writes and no authority.
The action response exceeded FlowAgent's output limit; those errors remain
retained, and the qualified read-only CLI collector acquired all234 actions in
three complete pages per run. Every static writer (six per run) was Skipped.
No run was repeated to collect its evidence.

Independent before/after collection maps, request pins/raw bytes and fresh source
metadata/download/metadata brackets are unchanged. Final copy readback is exact,
Stopped and owner alerts false; complete retained history contains only the two
terminal successful runs. The working context definition, references, state,
name and owner-alert setting remain unchanged. Private evidence includes
`context-runtime-audit.json`, both complete action-page records, native context
outputs, source readbacks and `context-final-readback.json` under the printed-source
evidence root. This closes the two selected native context checks only: ownership,
preparation, readiness, publication and the general relationship writer remain
unqualified for these cases.

### Source-bound ownership event preparation

`build_multisource_event_context.py` composes the maintained context, event and
manual-case-reference builders for the two exact source profiles. It preserves
the complete native form, event destination/payload, parent/stage/token/replay
checks and single event writer with retries disabled. Both copied source refresh
reads now use the verified selected profile. Only the explicit request/response
operations enter the source gate; Check context cannot silently create an event.
The response validation dependency and serial trigger remain required. Context
limits declare their eligible event operations rather than retaining the earlier
case-work-only operation annotation.

The composition also requires complete event discovery, parent/response history
and readback across all four recognised continuation markers. Original guard
expressions remain conjuncts; unread pages hold before effects or leave readback
unverified after an effect, rather than granting a false complete-history result.
The response constructor now handles both selected-item schema envelopes already
accepted by the companion builders. These source changes do not update working
native flows or supply ownership acceptance themselves.

Nineteen affected tests pass on actual repo-local Python3.15.1, including both
source selections/refreshes, mode restrictions, unchanged writer/form/references,
invalid digest/source/guard/validation order, continuation refusal and schema
equivalence. Initial test assumptions about nested post-check actions were
corrected to the maintained Event_after_checks shape; no native guard was removed.

The retained native request/response targets and observed selected-item/Button
templates construct local63/70-action candidates at depth8. Both revised r3
candidates passed native preflight with zero errors/warnings and the existing
connected Standard SharePoint reference. Static scans find no email-capable
actions; new native owner-alert state remains unknown until actual deployment.
No new event flow or ownership event has been created by this preparation.
Private evidence: `event-local-build-audit-r3.json`, both r3 candidates/preflights,
retained earlier candidates and producer snapshots in the printed-source folder.
Native stopped deployment, exact readback, alert/target checks and first/replay
qualification remain open, followed by case projection and prepared publication.

## Native ownership-event increment — 24 October

The preparation above is now followed by two isolated native qualification
copies, both final Stopped with actual owner failure alerts Off. Exact deployed
r3 definitions and connection references match readback, allowing only the
recorded19/23 automatic authentication insertions. The existing working request
and response producers retain their exact definitions, references, state and
owner-alert settings. No premium connector or new connection was introduced.

A first offer, exact A replay and B first offer succeeded with63 complete actions
per run. A first response, exact A replay and B first response succeeded with70
complete actions per run. Exactly two Proposed offers and two Accepted fictional
responses were appended. Each response binds its exact parent offer, case,
source version/hash and fictional role. Native date storage retains whole-second
precision; every other supplied payload field matches independent readback.
Both exact A replays skipped the creator and preserved all four complete native
collections, including native event metadata. Earlier rows remain unchanged;
case, assurance and readiness collections have no changes. Source pins/downloads
and baseline request pins/bytes remain exact.

These are fictional technical event tests. Case ownership is still UNACCEPTED
until the separate guarded projection is qualified; no real actor authority,
assignment, preparation, readiness or publication follows from an Accepted event.
Remaining work includes that projection, maintained-template preparation and
publication, then the integrated relationship proposal/write/recovery.

Private evidence in `.local/edition-printed-source-20261024/`:
`event-runtime-audit.json`, `event-payload-readback-audit.json`, six complete action
collections and signed receipts, independent before/after collection snapshots,
source byte/pin brackets and final qualification/working producer readbacks.

## Native ownership projection increment — 24 October

The maintained context composer now supports append-only projection exceptions
for exact existing reviewed fictional sources. It preserves the earlier single
exception, source table, all other operation restrictions, writers, source/frame/
response/conditional-write guards and connection references. Only the explicit
source/mode gate and its limits declaration change in a stopped copy. Existing
preparation composition retains the appended projection scopes. Duplicate,
original, unknown and repeated source identities, wrong definition pins and guard
drift are refused. Forty-six focused tests pass on actual repo-local Python3.15.1;
the current helper reproduces the exact native-qualified candidate.

The isolated projection copy passed native preflight, deployed exact definition/
references, actual owner-alert Off and empty-history checks. Fresh case/library
current-user alert associations were excluded, reserved journals/commits were
absent, and complete case/history baselines were retained before activation.
A first projection, exact A replay and B first projection all succeeded, with234
actions across three complete native action pages per run. Each first operation
made one conditional fictional case update and created separate before-journal
and commit files; replay skipped all three writers, reported zero case writes
and an exact current snapshot, and preserved all four native collections.

Independent readback verifies exactly two cases now at Ownership accepted —
FICTIONAL/native2.0, the intended fictional role, every other business field and
unknown field preserved, and all unrelated rows/event collections unchanged.
All four journal/commit native1.0 downloads equal their emitted JSON. Source and
baseline request bytes/pins remain unchanged. The qualification copy is final
Stopped with owner alerts Off and exact definition/references; the working
context is unchanged. No real responsibility transfer or policy authority follows.
Preparation, readiness, publication and integrated relationship-write recovery
remain open; the existing2/2 configured cycles were not repeated.

Private proof: `projection-runtime-audit.json`, full three native run/action
collections, receipts and journal/commit downloads, final flow/working-context
readbacks and `projection-final.png` under the printed-source evidence folder.

## Maintained draft storage/edit increment — 24 October

The preferred SharePoint route was checked first. Its qualified seven-field
scalar cover does not populate the lifecycle draft's repeated comparison rows,
consultation row and optional section. The existing maintained-template manual
fallback was reused for that shape; no new generator/runtime was introduced.
Two separate fictional revision1 drafts bind the current case/request/source and
exact maintained template. Actual repo-local Python3.15.1 and the existing pinned
.NET10.0.402 host were used. Both outputs retain39 named controls, two comparison
rows, one consultation row, optional content and explicit unissued/fictional labels.
An initial preflight held on a collection/item OData metadata-envelope difference;
business fields and version token matched. The original read was retained and
only transient id/metadata-envelope fields were excluded from that comparison.

Each new DOCX was uploaded once, create-only, into the existing qualification
folder. SharePoint changed only the audited custom-XML metadata parts; the main
document XML and controls remained exact. Whole-file parity is correctly false.
Word web rendered the three-page documents; first/middle/last-page views were
retained. An optional-section-only technical marker was edited, saved, downloaded
and verified for each draft: all39 control identities and all other control text
remain exact. Both markers survived native reopen. A typing timeout left one
missing closing bracket; the observed partial text was reconciled before inserting
only that bracket. B's first saved-file read returned the earlier bytes; that read
was retained and a later independent read proved the new edit, without resubmitting it.

One create-only attempt against each edited destination returned HTTP400. Exact
edited bytes, identities, ETags and native versions remained unchanged. The CLI
exposed no detailed native error body, so the specific collision/lock cause and
arbitrary partial resume remain unqualified. All four case/history collections
and source/template/request pins and bytes are unchanged. No case selected either
new draft and no preparation, readiness or publication state was granted.

Visible URL text is not working-link proof: the downloaded drafts contain no
explicit hyperlink elements or external relationships. At that increment, actual document-link
creation/navigation and complete visual page coverage remained open; the following
increment resolves those two checks. Version-keyed qualification receipts, guarded
case selection and native preparation admission remain open. These component results do not close the full acceptance scenario.
Private evidence: `preparation-storage-runtime-audit.json`, both
`preparation-*-r1-current/` folders, saved/reopened Word views and retained early
reads under the printed-source evidence root. Independent local/storage/retry
reviews are retained separately in the completion-audit evidence folder.

The private checkout's older REST-copy probe also lagged the reviewed canonical
[PR41](https://github.com/edithatogo/careops-ppg/pull/41). Its reviewed merged
source/guide files and tests are now aligned; the test fixture uses a generated
synthetic UUID to satisfy the existing private binding guard, preserving all
seven tests/assertions and scanner rules. Seven focused tests pass, and the source
reproduces the retained native-qualified r6 candidate exactly without deployment
or another run. Preimages and equivalence proof remain private. This repairs the
scalar-cover source gap; it does not qualify native generation for the larger
lifecycle draft shape. The manual tool's current test instruction now selects the
repo-local Python interpreter explicitly.

## Working navigation and complete native rendering — 24 October

The selected inline reference control exposed a disabled Word Link command.
The supported native edit therefore adds two explicit navigation paragraphs beside
the source references, outside every bound control. Existing reference text,
all39 control identities/values and the saved optional edits remain exact. Each
link targets the already pinned captured source or baseline request. Initial
Word-created Hyperlink styling was white; explicit blue0070C0 formatting corrected
the unreadable labels, with underline resolved from the native Hyperlink style.
No template, generator, source or case field was changed by this output edit.

Each of the four links was followed through Word's native viewing-mode popup.
Both captured-source links opened the corresponding SharePoint text and displayed
its matching fictional identity/printed edition. Each baseline link opened the
expected file URL and produced a local JSON download, byte-exact to its retained
source-bound request; creation times match the observed Word click. Normal
Microsoft Safe Links routing was preserved. URI tracking parameters from Word
are retained as click evidence, not asserted as source-version information.

Word File → Export → Download as PDF exposed a ready-document dialog, followed
by its Download action. Both current native drafts exported as three-page A4
PDFs. All six complete page images were inspected: readable labels and content,
no observed clipping, both comparison rows, consultation, provenance and optional
edits visible. Extracted PDF text contains every one of the39 saved control
values after whitespace-only layout normalization, and every extracted word
bounding box lies within its page. PDF URI annotations retain both correct bound
targets; PDF link clicking itself was not separately tested. Native population,
semantic readiness and other-user acceptance remain unqualified.

Fresh metadata/download/metadata brackets after PDF export verify the exact
reviewed DOCX bytes and pins for both native3.0 files. OutputRevision remains the
separate declared revision1; source edition, source native version, template pin,
output revision and coauthoring ETag are not interchangeable. Source/template/
request bytes and pins, all four case/history collections and prior optional edits
are preserved. Native Word controls and PDF rendering have independent reviews;
the separate offline navigation fallback was not used to replace these native
files. The fallback's superseded candidates and inherited-schema limitation remain
recorded in its own review rather than being promoted as native acceptance.

Working DOCX navigation and complete visual coverage are now qualified for these
two outputs. Their exact version-keyed receipts and guarded case selections are
now retained, as recorded below. Native preparation admission remains next,
followed by consultation/readiness/publication and integrated relationship recovery.
No policy authority or publication is granted by selecting a draft.
Private proof: `navigation-output-runtime-audit.json`, both final native-navigation
DOCX/audits, click/download receipts, native PDF exports/text/bounds/full page
images and post-export native downloads under the printed-source evidence root.


### Version-specific receipts and guarded selection

Fresh CLI metadata/download/metadata readbacks confirm both current native3.0
outputs are byte-exact to the previously reviewed Word/PDF artifacts. One
create-only attempt per distinct existing draft was refused by an editing lock;
subsequent independent metadata and binary reads prove exact version3.0 pins and
bytes preserved. This qualifies preservation under the observed lock refusal,
not an independent destination-collision cause or arbitrary partial-run resume.
The earlier native2.0 refusal records remain retained separately.

Each source-bound version3.0 qualification receipt was created once beside its
draft and independently downloaded byte-exact. OutputRevision remains1. Fresh
case, source and template reads preceded receipt creation; request-specific OData
metadata is excluded from business-value comparisons, with all record fields
otherwise compared exactly. Each fictional case now selects its own draft via a
conditional ETag MERGE. Native readback and complete four-frame comparison show
only the selected draft links and SharePoint-managed case version fields changed;
all other cases, all three event histories and both baseline request bytes remain
unchanged. No content-readiness or publication state was written.

Private proof: `v3-receipt-selection-runtime-audit.json`, both current receipt
candidates/native downloaded receipts/store audits, `v3-retry-preservation-audit.json`,
conditional selection intent/transport/readback/audits and the complete
`after-v3-selection-*` frame/request snapshots. Native preparation admission still
requires the reviewed source-specific eligibility extension and actual read-only
Check preparation runs. This milestone does not close LC-03–05.


### Append-only preparation eligibility implementation

`with_additional_preparation_sources` prepares a Stopped candidate from an exact
reviewed definition hash. It appends only already-reviewed source identities to
Check preparation/Check readiness, selecting the retained explicit fictional
content-review role plan. Prior preparation/projection source scopes remain
intact. The earlier source-specific alternative artifact folder remains specific
to that source; appended sources retain the original preparation folder.

The helper verifies the canonical complete coverage graph and performs a full
shadow comparison: only the operation gate, role selectors and declared appended
identities may differ. Writers, connections, source/template checks, conditional
write guards, folder/receipt checks and continuation controls remain unchanged.
Unknown/duplicate/original identities, wrong definition pins, repeated additions
and changed evidence/coverage guards are refused. A later ownership extension
also retains appended preparation scopes.

Forty-seven focused unittest cases pass on the explicit repo-local Python3.15.1
interpreter, including four new append-only cases. The retained native-qualified
projection candidate accepts the exact two printed-source additions locally.
Private candidates: `preparation-append-candidate.json` and
`preparation-append-local-audit.json`. This is local implementation proof only;
new isolated native deployment, exact readback, owner-alert checks and actual
Check preparation runs remain open.


### Isolated preparation deployment readback

Native preflight returned ready, with the existing Standard SharePoint connection
connected and no validation warnings. One isolated copy was created Stopped. Raw
CLI readback matches the candidate definition and connection references exactly:
234 actions, all six existing non-GET SharePoint actions retained unchanged, four
reviewed source profiles. Native run history is empty.

The new copy's owner failure alerts are On. No activation or runtime submission
was attempted. The existing Power Automate browser session reported
refresh_token_expired; its supported Sign in renewal then reached
MSAL no_token_request_cache_error. No token-cache reset, alternative client,
permission or consent change was attempted. Routine browser sign-in restoration
is pending so this copy's actual owner alerts can be switched Off before testing.
CLI definition/readback remains available.

Private proof: `preparation-append-native-preflight.json`,
`preparation-append-created.json`, `preparation-append-initial-readback.json`,
`preparation-append-deployment-audit.json`, `preparation-append-zero-runs.json`
and `preparation-browser-auth-error.png`. Deployment is not preparation admission.


### Native preparation admission — 25 October 2026

The human-confirmed existing sign-in restored the original in-app browser session.
The isolated copy's native Stop flow alerts action was confirmed, and raw CLI
readback verified alerts Off while the flow was still Stopped, with exact
definition and connections. Flow checker reported zero errors; its sole warning
was that the flow was Off. Current-user target-associated SharePoint alerts were
excluded before testing. No new consent, licence or permissions were introduced.
The earlier authentication hold above is resolved for this increment.

Fresh complete four-frame/request snapshots and both current native3.0 draft
readbacks preceded activation. The two-field native form submitted exactly four
Check preparation runs: A first/replay and B first/replay. Each run reached
Native_prepared_revision with preparationQualified, preparedArtifactQualified and
consultationOpenable true, and writeCount0. All234 uniquely named actions were
retained across three complete native pages; all six definition-derived writers
were Skipped. Each replay's complete prepared-revision output equals its first
output. Actual selected file UID/opaque ETag/native3.0/SHA, source/template/request,
job and declared outputRevision1 match the stored qualification receipt.

Independent final metadata/content/metadata brackets preserve both drafts, both
qualification receipts, both captured sources and the maintained template bytes
and pins. Complete case/history comparison preserves all28 cases,119 assurance,
85 consultation and22 readiness records, plus both request bytes/pins. The copy
finished Stopped/owner alerts Off, with exact definition/connections; the existing
working context's definition, connections, state and owner alerts are unchanged.
FlowAgent's separate history connector was signed out; the existing qualified
M365 CLI retrieved complete run/action/signed-output evidence without another login.

Preparation admission is a read-only technical observation. No consultation event,
semantic readiness, approval, publication, real authority, ordinary-user acceptance
or native document population was granted. LC-03–05 and the twelve final scenario
receipts remain open for their broader requirements. Next qualify source-bound
consultation/readiness, purpose-bound fictional publication, authentic integrated
relationship/context evidence and conditional relationship-write/recovery checks.

Private proof: `preparation-runtime-audit-20261025.json`, all four terminal
run/complete-action/prepared-output packages,
`preparation-artifact-runtime-audit-20261025.json`,
`preparation-frame-preservation-20261025.json`, exact final flow/working-context
readbacks, binary/metadata brackets and `preparation-final-stopped-20261025.png`
under the existing printed-source qualification evidence root.

Independent [preparation review](../conductor/archive/ppg_policy_lifecycle_20261017/reviews/20261025-preparation-run-review.md) passes the four terminal runs, exact replay outputs, complete action pages, all six skipped writers, all254 case/history rows, eight artifact brackets and final Stopped/alerts-Off readback. It accepts this bounded increment and retains broader lifecycle gaps.
