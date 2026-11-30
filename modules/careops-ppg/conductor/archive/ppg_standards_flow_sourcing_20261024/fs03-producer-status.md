# FS-03.2–4 producer integration status — 27 October 2026

## Scope

This status records the requested selected, reuse-only FS-04 capture as the
bounded cohort for implementation work. It does not assert that the catalogue
owner has approved the exact key/representation/destination boundary; the
track's `fs02_cohort_owner_confirmed` flag remains false. No catalogue rows,
source originals, earlier occurrences or commits are changed by this status.

## Existing implementation and evidence

- `scripts/ppg_cloud_observation.py` composes the selected transport/hash graph
  with one create-only `ppg-native-acquisition-observation-v1` receipt. Its
  exact validator permits only that graph and its assigned SharePoint binding.
- The native flow evidence in [`cloud-source-observation.md`](../../../docs/cloud-source-observation.md)
  records exact definition/reference readback, stopped state and alerts Off,
  one observation receipt, explicit resume and missing-resume hold. The latest
  acquisition replay reused the staged original; the upload action was skipped.
- `tools/source-integrity/association.mjs` independently implements guarded,
  append-only replay-claim, run-occurrence and commit files. Native CLI evidence
  in [`acquisition-association-persistence.md`](../../../docs/acquisition-association-persistence.md)
  proves its own creation/readback/replay and source guards. It is not called by
  the Power Automate producer; no cloud association commit or checkpoint is
  qualified.
- The official selected resource page and linked documents have bounded CLI
  discovery/capture evidence. The current flow does not fetch or parse that HTML
  page, extract its edition/link assertions, or acquire the linked PDF as part
  of one run. Existing PDF transport/hash evidence and a reused staging file do
  not prove a new end-to-end page/document acquisition.
- The exact linked URL is not the same string as the current fixed-source profile:
  the page's unique PDF `href` and native Capture `data.sourceURL` retain
  `/additional//national_...pdf`, while the flow profile and replay binding
  request `/additional/national_...pdf`. The association claim separately
  records the catalogue source URL. Both routes have matching PDF-byte/hash
  evidence, but URL equality, redirect or alias equivalence is not established.
  Preserve the two URLs and keep selected-source integration partial until the
  catalogue owner confirms the run binding and replay-key behavior; see the
  [FS-02 URL discrepancy](fs02-contract.md#exact-url-binding-discrepancy--27-october-2026).

## Fresh CLI page/document component check — 25 October 2026

An exact public GET of the selected second-edition page returned HTTP 200,
`text/html`, 324,072 bytes, and no redirect. The bytes match the retained page
capture. The existing `scripts.ppg_external_catalogue.page_inventory` parser
accepted its publisher `main`, retained 15 same-origin link occurrences,
recorded no outside-scope occurrences, and found the exact selected May 2021 PDF
URL once; every occurrence carries the page SHA-256. A second direct GET of that
exact PDF URL returned HTTP 200, `application/pdf`, without a redirect; the
2,794,382-byte response matches the selected capture's SHA-256 and length. Private
receipts and downloads are under `.local/fs03-page-live-20261025-v1/`. The
qualified external-catalogue Python 3.15.1 profile passed all 19
`tests.test_external_catalogue` cases.

These are direct CLI source-fetch and parser components, not Power Automate flow
acquisition. No native producer run, association commit, or checkpoint occurred.
The evidence does not resolve FS-02 owner confirmation or permit a native run.

## Acceptance remaining

1. Keep the exact selected record keys, human-state guards, original capture and
   destination pins bound to the existing owner contract. Do not turn this
   user-directed cohort into a claim of catalogue-owner confirmation.
2. Build the smallest changed standard-connector graph that captures the
   authoritative page, validates the expected HTML representation and extracts
   only the evidenced selected-document link. Reject changed layout, malformed
   metadata, wrong representation, unexpected URL or unbounded response. Bind
   the page and document observations separately so prior captures remain
   immutable.
3. Determine whether the assigned Power Automate standard operations can
   reliably acquire and read both representations, including bounded polling
   and byte readback. A 27 October FlowAgent connector-operation search returned
   OneDrive for Business `CopyFile` (“Upload file from URL”) as the external URL
   download operation; the available HTTP with Microsoft Entra ID connectors are
   marked Premium. The existing `CopyFile` 502 receipt is for a sitemap child,
   not the selected NSQHS page/PDF, so it does not establish the outcome for those
   exact URLs. No selected-source native attempt is qualified; FS-02 owner
   confirmation remains open. Preserve the exact operation/error and hold
   FS-03.3 if that target route fails; CLI bytes alone cannot qualify flow
   acquisition.
4. Integrate the existing three-member association semantics only if the graph
   can produce deterministic member bytes/keys, preflight every existing member,
   guard current source records before each create and before completion, use
   create-only/no-retry writes, read back every member and commit last. Preserve
   explicit resume and uncertain-write holds. Otherwise retain the CLI publisher
   as a separate component and leave FS-03.2 partial.
5. Run focused builder/parser/guard tests, inspect all direct and indirect send
   paths, save through the existing owned CLI route, and compare exact saved
   definition/references/creator/state/alerts with the candidate. Only then
   record FS-03.4 complete and begin FS-04 integrated runtime qualification.

## Review disposition

The retained components are internally bounded and preserve no-overwrite,
source-owner and human-state controls. The implementation gap is the missing
integration itself, not evidence that can be closed by relabeling the existing
observation or CLI receipts. Therefore FS-03.2 and FS-03.3 are marked partial;
FS-03.4 remains open for the final integrated candidate. Focused existing tests
are reviewed separately; no native flow save or run is claimed in this increment.

## Exact source-flow readback — 27 October 2026

The saved flow binding was used for a direct `m365 flow get` and
`m365 flow run list` read. The exact bound flow remains Stopped with owner
failure alerts Off; its seven listed runs are terminal (six Succeeded, one
Failed). Its last-modified time remains 25 October. The current identity is both
creator and sole listed owner. The definition digest is
`0140ea8f8ca8588896027e54dd03ac1fc649c158d9e944c2b2b2ffbe07ba9974`, with the
existing Excel Online, OneDrive for Business and SharePoint Online connection
slots. The private native response and bounded summary are retained under
`.local/fs03-current-readback-20261027-v2/`.

The current native definition exactly matches the output of
`ppg_cloud_observation.build(profile, runtime, checkpoint-persistence-binding-v4)`
under the documented `_native_projection` comparison. The focused
`tests.test_cloud_observation` suite passes (12 tests). A recursive action and
connector scan found no send/mail action or connector, and the trigger is the
manual Request trigger. These checks reconcile the saved cloud-observation
candidate only. Its graph does not acquire and parse the selected page, acquire
the linked PDF, or write the three-member association claim/occurrence/commit;
the exact equality therefore does not qualify the required final integrated
producer candidate. FS-03.2–3 remain partial and FS-03.4 remains open until that
candidate exists, is reviewed and passes its focused checks, and is saved and
read back through the same owned flow. No flow mutation or run occurred during
this refresh.

## Offline page-link guard refinement — 27 October 2026

`scripts/ppg_page_link_guard.py` now accepts caller-supplied literal Power
Automate action names for the HTML and hash Compose outputs. The names are
validated against the bounded WDL identifier pattern before they are inserted
into expressions. The predicate requires the pinned page byte count and
SHA-256, publisher markers, exactly one occurrence of the exact selected PDF
URL and exactly one matching double-quoted `href`; it does not normalize the URL
or mark provenance/native acquisition as qualified. A companion factory builds
the observed standard OneDrive `CopyFile` action with the exact page URL, an
owned literal `.html` destination, `overwrite=false`, no retries and a literal
succeeded predecessor. The focused `tests.test_ppg_page_link_guard` suite
passes all seven cases, including refusal of dynamic action references and
paths. This provides composable action/predicate components but does not add
page polling, file readback, hash invocation or link validation to the producer
graph. FS-03.3 remains partial; the exact URL owner decision, native source
fetch, association integration and producer checkpoint are still open.

## Native page-acquisition integration and controlled URL hold — 27 October 2026

This later increment supersedes the earlier statements above that no native
page-fetch attempt or integrated page graph existed. `scripts/ppg_page_integrated_acquisition.py`
now composes the selected page's standard OneDrive `CopyFile` into the existing
manual source producer, bounded readiness polling, stable metadata/content
readback, the retained supplied-byte hash script, and an exact HTML/link/request
guard. It writes the page observation into the existing integrated report and
durable observation receipt. It adds no connector reference or trigger and does
not write the association claim/occurrence/commit/checkpoint. The requested PDF
transport remains behind the exact link/request equality gate.

The producer candidate was checked against the actual retained
`profile.json`, `runtime.json` and `persistence-binding.json`. The focused
`tests.test_ppg_page_link_guard` and `tests.test_ppg_page_integrated_acquisition`
suite passed 12/12; FlowAgent `validate_flow` returned `valid: true`; a recursive
same-scope `runAfter` validator is part of the builder. Three native pre-save
attempts were rejected before mutation: two cross-scope `runAfter` dependencies
and one missing connection-reference alias on newly added connector actions.
After correcting all three issues, the next preview showed five new initializers,
the expected producer branch changes, unchanged trigger, and no changed
connection references.
The exact definition was then saved in place on the existing flow. A fresh
native `get_flow` passed `ppg_page_integrated_acquisition.validate` with no
projection errors. It retains the same source-owned flow identity and manual Request trigger,
Stopped with owner failure alerts Off and the original three standard connection
references. The native API's accepted `connectionReferenceName` alias is removed
by its readback projection; the validator accounts only for that known
normalization. A recursive candidate scan finds one manual trigger, only the
existing Excel Online, OneDrive for Business and SharePoint standard connectors,
no send/mail/message/SMTP operation, and no OpenAPI action without retry policy
`none`.

One authorized manual invocation qualified the selected page route. The
preexisting page stage was absent, so the flow's exact-source OneDrive `CopyFile`
returned HTTP 200 and created
`/PPG URL qualification PRIVATE-NATIVE-BINDING-0005/PRIVATE-NATIVE-BINDING-0005.page.html`.
Native metadata recorded 324,072 bytes; content readback and the existing native
hash script returned SHA-256
`667f2fa21a0f5086fc6c276a31859cadabf8518e51b90b9f4375679b7e19e024`, matching
the selected retained page pin. `Id`, `ETag`, `Size` and `IsFolder` stayed stable
across the read/hash interval. The run terminated at
`PageLinkOrRequestedURLMismatch` because the page's exact double-slash PDF href
differs from the flow's single-slash request. The PDF route and catalogue/
relationship writes were not reached. This is a qualified page copy/read/hash
and a deliberate exact-binding hold; it is not complete selected-document
acquisition, authenticated provenance, owner acceptance, association persistence
or a successful end-to-end producer run.

The strict HTML/link/hash predicate also passes when evaluated offline against
the retained page bytes with the same pinned length and SHA-256. Because the
native run read/hash result matches those exact bytes, the observed native hold
is attributable to the separate exact requested-URL equality condition; URL or
redirect equivalence is still not inferred.

The flow was stopped immediately after the manual run. Post-run exact native
readback again matched the saved candidate projection, confirms Stopped and
alerts Off, and retains all three original connection references. The run and
readback summaries are retained under
`.local/fs03-page-native-20261027/`. FS-03.3 advances but remains partial;
FS-03.2 remains partial for the missing three-member association transaction and
checkpoint; FS-03.4 remains partial until that full candidate is integrated and
reviewed. FS-02.2 owner confirmation is still false. Do not normalize either URL
or repeat the run until the owner confirms the exact run URL and replay-key
behavior.

## Source-file version readback — 27 October 2026

The retained browser-authenticated M365 CLI connection was rechecked against the
track's private connection-route receipt before a read-only `m365 spo file get`
for the exact staged PDF. SharePoint returned the same UniqueId, ETag, 2,794,382
byte length and `UIVersionLabel` 1.0 held by the selected association binding.
Private receipt: `.local/fs03-source-file-version-20261027-v1/native-source-file-version-readback.json`.
This refreshes the source-file pin and makes its current version explicit; it
does not add a flow-side version read, association transaction, checkpoint or
owner confirmation. The producer still needs to bind current source metadata to
the association write guards before FS-03.2 can pass.

## Flow-side source-file version preflight — 27 October 2026

The offline producer builder now adds a read-only SharePoint `HttpRequest` for
the staged PDF's exact `UniqueId`, ETag, length, version label, major/minor
version and decoded server-relative URL. The preflight runs before page
acquisition and holds the producer on request failure, timeout or any pin
mismatch. It uses the existing embedded SharePoint connection and adds no
connector reference or write. Its exact web/URI and expected values come from
the current native file readback receipt above.

The updated candidate passed the focused page-builder/guard tests (12/12),
FlowAgent definition validation, and native preflight (`ready`, 3/3 existing
references Connected). A preview reported exactly two actions added and one
initializer dependency changed; no trigger or connection reference changed.
The existing flow was updated in place and exact readback confirms the new
actions, pinned values, original Request trigger and connection references,
Stopped state and alerts Off. The definition projection matches after accounting
for the Flow API's known action-level authentication injection and removal of
`connectionReferenceName` on readback. Private evidence:
`.local/fs03-source-version-preflight-20261027-v1/native-readback.json` and
`.local/fs03-source-version-preflight-20261027-v1/readback-validation-review.json`.
The raw FlowAgent validator flags the Flow API-injected action-level
`authentication` property as `extra-authentication`; existing saved SharePoint
actions carry the same injected token. The builder's native projection now
normalizes that known readback-only field, and the focused check proves the
normalized projection equality. This validator diagnostic is not represented
as a clean raw-readback validation result.

This is saved guard integration, not runtime qualification: the action has not
yet run natively. The previous manual invocation predates the new guard and
remains held at the URL mismatch. Do not invoke the updated flow until the
catalogue owner confirms the exact linked/requested URL and replay-key treatment.
The association claim/occurrence/commit/checkpoint was still absent at this
entry's timestamp; the later 27 October save below supersedes that statement.

## Integrated association transaction saved — 27 October 2026

The source-owned producer now appends deterministic replay-key and occurrence
hashing, a bounded handoff object, exact URL equality hold, exact existing claim
readback, create-only occurrence/commit writes, preimage collision checks,
occurrence size cap, exact-byte/native-pin readback, current source and selected
record guards before writes, and final claim/occurrence/commit reconciliation.
The transaction does not create a new capture, modify catalogue or relationship
rows, retry mutations or advance a checkpoint. The checkpoint remains explicitly
false pending later owner-confirmed qualification.

The focused command
`./.venv/bin/python -m unittest tests.test_cloud_observation tests.test_ppg_page_link_guard tests.test_ppg_page_integrated_acquisition -q`
passed 24 tests; `py_compile` passed for both edited producer modules. FlowAgent
`validate_flow` returned `valid: true`; preflight was `ready`, with the existing
OneDrive, Excel and SharePoint Standard references all Connected. A fresh
`preview_update` showed no trigger change, no root action removal and no
connection-reference changes. One initial save attempt was rejected before
mutation for a missing `runAfter` dependency; the graph was corrected and the
preview regenerated. The subsequent exact preview-token update saved the
existing flow as Stopped.

Native `get_flow` readback confirmed Stopped, owner failure alerts Off, the same
manual Request trigger and the original three connection references. The exact
association branch readback at
`Select_fixed_source/.../Require_integrated_integrity/actions` contained 153
actions and compared equal to the generated candidate after removing only the
known Flow API readback additions (`authentication` and
`connectionReferenceName`). Private evidence is retained in
`.local/fs03-association-save-20261027-v1.json` and
`.local/fs03-association-save-20261027-v1/association-branch-native-readback.json`.

Focused review then found that the missing-member preimage checks could
reference a content-read action that is intentionally skipped on HTTP 404. Both
checks now use a conditional `if(404, true, exact-existing-bytes)` expression,
and the regression test asserts this absent-member path. The 24 focused tests
passed again, FlowAgent validation/preflight remained clean, and a new exact
preview-token update saved the corrected definition at 07:47:38Z. Fresh native
path readback again matched all 153 actions and confirms Stopped, alerts Off,
the unchanged manual trigger and original three references. Updated private
receipts reflect this final review fix. No runtime was attempted.

This completes the bounded producer association-definition integration and save
readback. It does not establish runtime behavior, create-only conflict/recovery
acceptance or checkpoint advancement. No run was submitted: the graph's exact
URL predicate compares the page's double-slash URL with the single-slash request
and is false; catalogue-owner confirmation of the URL, bounded cohort and
replay-key treatment remains absent. The native page-to-PDF route and FS-04
runtime/replay/web qualification therefore remain partial. Keep the flow Stopped
until that owner decision is recorded; do not normalize URLs or infer redirect
equivalence.

## Selected URL and replay-key preflight — 27 October 2026

The user selected the exact double-slash PDF URL linked by the authoritative
NSQHS page. The current native Publication, Edition and Capture rows were read
again through the retained CLI binding and each raw `RecordJSON` exactly matched
the selected handoff and stored payload hash. The staged source PDF is separately
pinned at 2,794,382 bytes and the prior fixed-source claim remains stable and
unchanged.

An offline candidate was rebuilt with the selected URL, preserving the prior
single-slash replay key as history. Its deterministic key is
`9c528c3f5853f0169843437d2faa119176442672555268c0b0eecb58e69d0112`. A native
same-client read found that new claim absent (404) and the historical claim
present (version 1.0). The existing producer checks the exact claim bytes before
starting the page/document acquisition. Consequently the URL choice is resolved,
but the existing guard cannot yet qualify this new replay identity. No flow
mutation or new run occurred. Candidate and exact claim readback are retained
under `.local/fs03-selected-url-20261027-r1/`; source association semantics and
any claim-first recovery route require resolution before retry.

## Selected NSQHS acquisition observation and replay — 27 October 2026

The user selected the authoritative page's exact double-slash PDF `href`; the
single-slash historical URL and its earlier replay key remain preserved. A
read-only current CLI GET of the page returned HTTP 200, 324,072 bytes, SHA-256
`667f2fa21a0f5086fc6c276a31859cadabf8518e51b90b9f4375679b7e19e024`, and one
exact occurrence of the selected PDF `href`. A separate GET of that literal
PDF URL returned HTTP 200 `application/pdf`, zero redirects, 2,794,382 bytes,
and SHA-256 `f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`.
Both final URLs equal the exact requested URLs. The PDF hash and length match
the existing staged file and retained original. Raw current responses and headers
are under `.local/fs03-live-source-verification-20261027-r1/`.

Native FlowAgent history now contains a successful manual run
`PRIVATE-NATIVE-RUN-0005` (11:13:14–11:14:58Z). It created one
6,612-byte `ppg-native-acquisition-observation-v1` file (UID
`PRIVATE-NATIVE-BINDING-0099`, ETag version 1, SHA-256
`feb26b051c15816921b108ff1f7e67e8484878fbd11e6ee0ecdd06bb608bd8f6`), one
6,498-byte occurrence (UID `PRIVATE-NATIVE-BINDING-0076`, version 1,
SHA-256 `8ca9a669807b764c67422ac3d56476ee10608f03a95626f21599226725232f93`),
and one 685-byte commit (UID `PRIVATE-NATIVE-BINDING-0013`, version 1,
SHA-256 `1435f2e95008adc543f7f3f3d0c4b08415fa3bfe571b7f85e80fc913475e0ce6`).
All three readbacks returned HTTP 200. The pinned original remained at ETag
version 2; the selected replay claim remained at ETag version 1. The flow
reported zero catalogue-row changes, zero original-capture creations and no
checkpoint advancement.

A second manual run `PRIVATE-NATIVE-RUN-0006`
(11:16:13–11:17:46Z), explicitly resuming the first run ID, completed
successfully. Observation, occurrence and commit create-if-missing expressions
were all false. Its persistence result says `created:false`, `resumed:true`, and
`originRunId` equals the first run. All three files read back with the same UIDs,
ETags, lengths and content hashes as the first run. This proves duplicate-free
replay for this pinned observation/association set. Full native run and source
GET evidence summaries are under `.local/fs03-native-acquisition-replay-20261027-r1/`
and `.local/fs03-live-source-verification-20261027-r1/`.
The manual-run tool call returned a 400 schema response, but native run history
contained exactly one successful replay and its persistence receipt verified
the requested original `originRunId`; no further trigger was submitted.

At the 27 October observation the flow's native state was Started; later readback found it Stopped with alerts Off; its only trigger is the manual
Request/Button trigger, and owner failure alerts remain Off. No schedule or
notification was enabled in this work. The first run was already present in
native history when inspected; this task did not publish or start the flow. The
second run used the existing resume input.

Keep the acceptance boundary explicit: both runs used the pre-existing staged
PDF and page; the run receipt's `pageObservation.uploadAttempted` is false and
its `sourceFile` last-modified time is 24 October. The successful current CLI
GET independently binds the exact live page link to bytes matching the pinned
native source. The native receipt still correctly records
`finalSourceURL:null`, `redirectsVerified:false`,
`sourceProvenanceAuthenticated:false`, `nativeAcquisitionQualified:false`,
`fullAcquisitionQualified:false`, and no clinical acceptance. Thus current
public-source bytes, native persistence/readback, and duplicate-free recovery
are evidenced separately; an end-to-end Power Automate PDF fetch and any
catalogue promotion/checkpoint remain unqualified. Do not normalize the URLs or
rewrite these native receipt flags.

## Final run and target-state reconciliation — 27 October 2026, 11:28 UTC

The integrated graph's in-app web replay
`PRIVATE-NATIVE-RUN-0007` completed Succeeded. Its producer output
reused the existing observation (`created=false`, `resumed=true`), verified the
existing association commit, reported zero catalogue/original-capture writes,
and kept `checkpointAdvanced=false`, `fullAcquisitionQualified=false` and
`clinicalApplicabilityAccepted=false`. The UI Run form and refreshed run list
show the successful run. The source flow was returned to Stopped with owner
failure alerts Off. Private sanitized web receipt:
`.local/fs03-selected-url-20261027-r1/web-replay-readback-20261027.json`.

The isolated Developer restore received the current-pin candidate at
11:22:25Z with its existing target connections and Stopped state. FlowAgent
validation passed; native preflight reported 3/3 Standard references
Connected. At the initial readback, eleven of twelve root action nodes,
including the version-preflight actions, were exact; the nested branch was too
large for one response. A subsequent 27 October readback decomposed that branch
into 199 bounded paths, all matching the saved candidate with zero mismatches.
All 12 root action nodes, the trigger and connection-reference projections now
match exactly. Publish was refused
with HTTP 403 `ApiPolicyConnectorActionViolation` because the Developer
environment's Advanced Connector Policy blocks SharePoint `HttpRequest`; no
run was recorded and the flow remains Stopped. Its failure-alert subscription
reads enabled. Do not enable or invoke this target while that setting and
policy remain. Private receipt:
`.local/fs09-native-restore-20261027-v1/update-and-policy-hold-20261027.json`.

The source-owned route now has bounded producer persistence/replay and web
operator evidence. Fresh page/PDF acquisition, catalogue-owner
destination/field-boundary confirmation, native human-edit comparison, native
interrupted-claim recovery and isolated-target runtime were unqualified at this checkpoint. The user later ratified the pilot field boundary and bounded interruption/recovery was qualified; human-edit work was deferred.

## No-resume source-flow run and exact page-link binding — 27 October 2026, 11:53 UTC

One manual run `PRIVATE-NATIVE-RUN-0008` was submitted with the
selected source key and no `resumeRunId`. It completed Succeeded and created a
run-specific observation receipt; the association report verified the existing
commit. The page report confirms the exact double-slash requested PDF URL equals
the page's linked URL. It also confirms the page stage was the existing
324,072-byte file last modified at 05:20Z, with `uploadAttempted=false`,
unauthenticated provenance and `nativeAcquisitionQualified=false`. PDF upload
was skipped, `finalSourceURL` is null and redirects are unverified. The
association report records zero catalogue-row changes, zero original-capture
creations and no checkpoint advancement. The source flow was returned to
Stopped with failure alerts Off. Private readback:
`.local/fs03-selected-url-20261027-r1/no-resume-run-readback-20261027.json`.

## M365 CLI resubmission after stage-identity hold — 27 October 2026

The qualified M365 CLI exposed the failed native run that the earlier FlowAgent
history did not show. Run `PRIVATE-NATIVE-RUN-0004` copied both the
selected page and PDF into unique no-overwrite stage paths; both supplied-byte
hashes matched the pinned values. It then held at `Require_context_initial`
because the newly created OneDrive stage file had a different native ID/ETag
from the previous stage object. The flow had compared that OneDrive ETag with a
separate SharePoint source-occurrence ETag, although its independent SharePoint
source-version check was still valid.

The local guard now treats these as separate resources. The targeted native
definition edit changed seven context expressions to match the exact new stage
ID/ETag; the SharePoint source-file version guard remains. The CLI readback
matched all seven expressions, the original manual trigger and three existing
connection references. The owner remains the same, the flow is Stopped, and
failure alerts are Off. The edit was limited to the exact source-owned flow.

M365 CLI `flow run resubmit` then succeeded for the prior failed run as
`PRIVATE-NATIVE-RUN-0009`. It read/hash-verified the existing staged
page (324,072 bytes; SHA-256
`667f2fa21a0f5086fc6c276a31859cadabf8518e51b90b9f4375679b7e19e024`) and PDF
(2,794,382 bytes; SHA-256
`f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`), then
persisted its run observation and association occurrence/commit. A second CLI
resubmission, `PRIVATE-NATIVE-RUN-0010`, also succeeded under the same
replay key and recorded a second run-specific observation and occurrence/commit.
The occurrence keys differ by run ID; this is the producer's per-run event
identity, not a catalogue or original-capture duplicate.

Exact CLI reads after replay confirm the Publication, Edition and Capture rows
still match their saved preimages and remain Proposed. Both observations retain
`cataloguePromotionPerformed=false`, `checkpointAdvanced=false`,
`fullAcquisitionQualified=false` and `clinicalApplicabilityAccepted=false`.
`finalSourceURL` is null, redirects are unverified, and source provenance remains
unauthenticated. The native page/PDF transfers and byte hashes are now evidenced;
end-to-end source provenance, owner-approved cohort/field boundary, human-edit
preservation and interruption recovery were not yet qualified at this checkpoint. The pilot field boundary and bounded interruption recovery were later qualified; human-edit work was deferred. Private exact CLI receipt:
`.local/fs03-fresh-transfer-20261027-v1/native-acquisition-cli-readback-20261027.json`.

The guard correction and regression case passed 13 focused checks on the actual
repo-local Python 3.15.1. No schedule, notification, catalogue row, original
capture or checkpoint was changed.

## Resumed same-observation replay — 27 October 2026, 13:00 UTC

A fresh M365 CLI read of the exact source-owned flow showed it Stopped, owned by
its existing Owner, with failure alerts Off, the manual `sourceKey` / optional
`resumeRunId` trigger, and the same three Standard connection references. The
run list showed resume `PRIVATE-NATIVE-RUN-0011` succeeded. Its
persisted observation reports `created=false`, `resumed=true`, and origin
`PRIVATE-NATIVE-RUN-0010`. The association branch reports
`state=replayed`, `associationCommitVerified=true`, zero catalogue-row changes,
zero original captures and no checkpoint advancement.

Exact post-run M365 CLI reads of Publication, Edition and Capture items PRIVATE-SOURCING-PILOT-ROWS (three items)
recomputed each RecordJSON SHA-256 and matched the bound preimages and native
PayloadSHA256 values. All remain Proposed. The resumed transport report still
has `finalSourceURL=null`, `redirectsVerified=false`, no actual hash in that
resume observation, `nativeAcquisitionQualified=false` and
`fullAcquisitionQualified=false`; this is replay/resume proof, not fresh source
acquisition or authenticated provenance. No interruption was induced, and no
human edit was modified or tested. Sanitized exact evidence:
`.local/fs04-cli-resume-replay-20261027-v1/native-run-replay-cli-readback.json`.

## Exact stage reuse recheck — 28 October 2026

M365 CLI read the qualification's exact PDF stage path again. The existing file
was present at 2,794,382 bytes and ETag version 1, with its exact identity retained privately; the source flow was Stopped and
failure alerts Off. The existing lease is single-invocation and the one run has
already occurred. Do not rerun or repurpose the qualification ID. This confirms
why replay skips transfer; it does not advance acquisition qualification. See
[task-level stage hold](fs03-stage-reuse-hold-20261028.md) and the private
[CLI readback](../../../.local/fs03-stage-reuse-recheck-20261028-v1/receipt.json).

## Corrected context guard and latest isolated run — 28 October 2026

The native `Require_context_initial` failure was traced by exact M365 CLI action
query to the nested `transport.metadataAfterHash` path. The Compose action has
`metadataAfterHash` at top level. The local builder now uses the correct path;
20 focused tests pass on repo-local Python 3.15.1. A reviewed 45-path save to a
new isolated qualification was read back with all five context guards corrected.
The new one-invocation run failed earlier at OneDrive CopyFile HTTP 502/inner
500 BadGateway (“Failed to download file from source URL”), before page polling,
PDF acquisition/hash or association persistence. The exact flow is Stopped with
alerts Off; its new stage folder is empty, and there were no catalogue writes,
original capture or checkpoint advance. The lease is consumed. The route
remains partial until a materially justified Standard transfer-route
requalification is available. See the [task-level hold](fs03-fresh-transfer-probe-hold-20261028.md)
and private [sanitized CLI receipt](../../../.local/fs03-native-context-fix-20261028-v1/native-run-sanitized-summary.json).

## Manual retained-stage run and replay — 28 October 2026

Exact M365 CLI `flow run get` read confirms run `PRIVATE-NATIVE-RUN-0012` was triggered manually and Succeeded. It reused the previously retained page/PDF bytes in its isolated stage (PDF 2,794,382 bytes; page 324,072 bytes), persisted an observation and association, and passed native byte/catalogue readback. Separate same-key run `PRIVATE-NATIVE-RUN-0011` returned `replayed`, verified the commit, and wrote zero catalogue/capture/checkpoint records. This materially strengthens the native reuse/replay evidence. It does not qualify a fresh public transfer: `uploadAttempted=false`, `finalSourceURL=null`, redirects and source provenance remain unverified. The independent corrected-guard fresh transfer run failed at OneDrive `CopyFile` HTTP 502/inner 500 before page/PDF acquisition. Keep FS-03.3 partial and do not replay the consumed lease. See [task-level exact result](fs03-stage-reuse-replay-result-20261028.md) and private sanitized [run summary](../../../.local/fs03-recovery-replay-20261028-v1/native-run-status.json).

## Exact public source URL read — 27 October 2026, 23:10 UTC (28 October 09:10 AEST)

A read-only CLI HTTP GET fetched the exact page and PDF URLs from the current
selected Capture assertion. Both returned HTTP 200 with zero redirects. The page
was 324,072 bytes with SHA-256
`667f2fa21a0f5086fc6c276a31859cadabf8518e51b90b9f4375679b7e19e024`, matching
the retained page assertion. The exact double-slash PDF was 2,794,382 bytes with
SHA-256 `f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`,
matching the selected Capture key. Bytes were streamed through repo-local Python
3.15.1 for hash/count only; none were stored or uploaded. This proves public-source reachability and byte parity at that observation through this direct CLI route; a later page observation encountered an interstitial. It does
not qualify the Power Automate OneDrive `CopyFile` route, native acquisition,
flow provenance reporting or stage persistence. The connector's separate 502
remains unresolved. See private sanitized [source-read receipt](../../../.local/fs03-direct-source-read-20261028-v1/summary.json).


## Standard connector alternative check — 28 October 2026

Exact source-environment connector discovery did not qualify a replacement URL-fetch path. OneDrive `CopyFile` remains the existing Standard action and its fresh URL transfer failed 502/inner 500; `CopyFile_Old` was previously tested and treated the external URL as a file ID. Plumsail Forms exposes a Standard `DownloadAttachment(fileUrl)` action but has zero existing connections in this environment; it was not invoked and no connection was created. HTTP with Microsoft Entra ID is Premium. A full catalog listing exceeded response limits, so only targeted candidates are reported. See private [connector route audit](../../../.local/fs03-connector-route-audit-20261028-v1/summary.json). Keep fresh Power Automate acquisition partial until a material, authorized, connected Standard route is qualified.

## Exact connected Standard route recheck — 28 October 2026, 03:10–03:11Z

The exact source-environment connection read returned 99 connections, including Connected OneDrive and SharePoint Standard connections. Targeted operation searches found no newly connected Standard URL fetch: OneDrive `CopyFile` remains the only connected Standard candidate and its fresh-source invocation failed HTTP 502/inner 500; Plumsail Forms `DownloadAttachment` is Standard but unconnected. Other surfaced URL-fetch operations were Premium and unconnected. The search was targeted, not exhaustive. No connector was added or invoked. Fresh native source acquisition remains partial; do not retry the consumed lease or substitute local staging for cloud acquisition. Private [route recheck receipt](../../../.local/fs03-connected-standard-route-recheck-20261028-v1/summary.json).

### Extended HTTP-operation search — 28 October 2026

Targeted operation discovery surfaced `HttpRequest` actions for Microsoft Graph, Teams Graph, SharePoint REST and Azure DevOps REST. Those actions target their named service APIs and do not qualify as a public publisher-URL fetch path; the SharePoint action also has the separately recorded Developer DLP block. No connector or operation was invoked. This leaves no newly qualified connected Standard source-transfer route. The search remains targeted and is not an exhaustive connector inventory. Updated private [route receipt](../../../.local/fs03-connected-standard-route-recheck-20261028-v1/summary.json).
### Historical connector-discovery limitation — 28 October 2026, 04:06Z

The exact source-environment FlowAgent connection-list request timed out after
300 seconds, and targeted operation searches returned `OperationDiscoveryUnavailable`
because the per-environment PPAPI endpoint was unavailable. CLI command help
confirms the M365 connector-list command covers custom connectors only; its
connection-list command enumerates signed-in identities, not flow connections.
Later metadata calls succeeded; this is not a current outage. This does not establish global absence of a Standard route. Retain the prior
targeted connection/operation inventory and OneDrive `CopyFile` hold; do not
retry the consumed lease. No connection or operation was created or invoked.
Fresh acquisition remains partial. See private [discovery result](../../../.local/fs10-owner-native-search-20261028-v4/summary.json).
