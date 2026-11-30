# FS-02 bounded acquisition contract — user-ratified one-Capture pilot

Current scope — 29 October 2026: the source-receipt-only one-Capture contract
remains ratified. Assistant-operated downloads and the existing CLI are the
current starting point under [FS-11](task-checklist.md#current-user-scope--assistant-operated-source-acquisition);
automated website sourcing is deferred. This decision grants no new catalogue
write or clinical authority.

This document makes the existing producer/consumer boundary executable for the
selected-capture proof already used by FS-04. The user selected the recommended
binding: request the exact double-slash PDF URL linked by the authoritative page.
Keep the prior single-slash URL as a distinct historical assertion; do not
normalize either URL or infer redirect equivalence. This resolves the one-run
URL/replay-key choice only. It does not authorize a broader cohort or close the
unresolved T1 representation denominator. Exact publication, edition and
capture keys remain in the existing private selected-capture handoff/native
receipts and must be reread from their owner before operation. The three-item
N12 cohort and broader 134-record T1 manifest are not substituted for that
selected-capture proof.

## Current ratification and technical boundary — 28 October 2026

The human user explicitly ratified the recommended existing one-Capture pilot.
The existing [EC-01/02 reconciliation](../../tracks/ppg_external_publication_catalogue_20261024/contract-reconciliation-20261025.md)
already assigns Publication/Edition/Capture identity to EC and source receipts,
run/replay and recovery to FS. This pilot creates source-side observation,
claim/occurrence/commit receipts only; it changes no catalogue field, original
Capture, relationship, clinical state or schema. Fresh exact CLI reads of the
three selected records match their saved RecordJSON bytes and PayloadSHA256,
Proposed states, exact publication/edition/capture join and requested page-linked
URL. The private [contract proof](../../../.local/fs09-default-isolated-20261028-9027ab6c-cfdb-4e4d-b142-1e8a375f90a8/contract-proof.json)
records those comparisons.

FS-02.2 is complete for this bounded technical contract. The earlier demand for
an additional catalogue-owner human approval duplicated the user's ratification;
the recorded owners describe technical writer boundaries, not an extra signatory.
The broader T1 representation denominator remains undeclared and is not approved
by this decision. Fresh page/PDF acquisition and provenance remain FS-03/04 work.
Dated approval-pending notes below are retained history and superseded for this
one-Capture contract by the [current review audit](review-implementation-audit-20261028.md).

## Scope and ownership

| Contract element | Bounded rule | Existing owner/evidence |
|---|---|---|
| Cohort | One existing publication, one source-asserted edition and its already-retained original capture from the selected FS-04 handoff. The goal permits one on-demand acquisition for this selected case after the exact URL binding is resolved; no broader cohort is implied. | FS-04 handoff and private exact-record receipts; identity keys and source assertions must match current native reads. |
| Source | The exact page-linked double-slash HTTPS PDF URL and selected source key. Keep the former single-slash request as history; use the URL as selected without normalization, redirect following, alias promotion or wider origin allowlisting. | User-selected URL binding on 27 October; source and final URL/redirect chain are not observable in the retained producer result. |
| Representations | Reused original bytes plus the already-qualified supplied-byte hash result. HTML page extraction, newly fetched publication-page bytes and a fresh PDF are outside this proof. | FS-04 transport/hash evidence; fresh page/PDF acquisition stays FS-03.3/FS-04.3. |
| Persistence destination | The existing assigned evidence-library namespace, with create-only receipt files. Do not create or replace catalogue rows or original captures. | Source association owner and `docs/acquisition-association-persistence.md`. |
| Field ownership | Source lane owns observation, run/file occurrence, replay claim and commit receipts. Catalogue owner owns Publication/Edition/Capture identity and source assertions. Relationship owner owns PPG links and applicability decisions. | EC-02 shared identity contract; AC identity-and-relationships contract. |
| Contracts | Existing `ppg-acquisition-existing-capture-handoff-v1`, `ppg-source-capture-replay-claim-v1`, `ppg-source-acquisition-occurrence-v1`, and `ppg-source-association-commit-v1`; do not introduce a parallel catalogue schema. | `scripts/ppg_acquisition_handoff.py`, `tools/source-integrity/association.mjs`. |
| Expected output | A verified replay claim, run occurrence and commit receipt bound to the existing capture and current selected-record hashes. Original bytes and catalogue rows remain unchanged; `checkpointAdvanced=false`, promotion=false and applicability=false. | Association persistence implementation and bounded native CLI proof. |

The human user's ratification and existing EC-01/02 contract resolve this
bounded cohort and source-receipt field boundary. Current selected identities
and native payload hashes match exactly. Technical writer assignments stay in
place; no catalogue promotion, original-Capture replacement or relationship
write is included. Recheck these exact preconditions before a new invocation.

## Historical catalogue scope check — 27 October 2026

The then-open bounded-pilot agreement below was resolved by the 28 October
ratification and reconciliation above; the wider denominator remains undeclared.

Re-reading the retained [T1 denominator reconciliation](../../../docs/external-catalogue-tranche-reconciliation-20261025.md)
does not resolve owner agreement: it accounts for 65 manifest-flagged required
Capture rows among 67 validated rows, 21 selected-page PDF link pairs against 22
required PDF Capture rows, and 43 unresolved exact-edition bindings. The full
normative/mandatory representation denominator remains undeclared. These broader
counts must not be used to imply that a one-capture reuse pilot is accepted or
rejected; the catalogue owner can still confirm that bounded pilot independently.
No owner response or refreshed native contract readback is present in the
retained evidence, so FS-02.2 remains partial.

## Historical exact URL binding discrepancy — 27 October 2026

The then-open bounded destination and field-boundary confirmation below was
resolved by the 28 October ratification and reconciliation above.

The selected live page parser found the retained PDF URL once in an `href`, and
the current native Capture `RecordJSON.data.sourceURL` matches that linked URL
with a double slash after `/additional/`. The retained fixed-source flow profile
and acquisition claim's `binding.requestedSourceURL` instead use the single-slash
path. The association claim separately records the double-slash
`catalogueSourceURL`; those fields have not been normalized or collapsed. The
two public GET routes each have bytes matching the retained PDF capture, but byte
parity does not establish URL equivalence or a redirect chain.

On 27 October the user selected the recommendation to bind the run to the exact
double-slash page link. This selection is not proof that the two endpoints are
equivalent. The selected profile and deterministic claim were updated to that
exact URL while retaining the historical single-slash claim. FS-02.2 remains
partial for the catalogue owner's separate destination/field-boundary
confirmation and the undeclared representation denominator.

### Native binding, claim and replay reconciliation — 27 October 2026

The user-selected one-capture reuse pilot was run against the existing retained
capture after rereading the current Publication, Edition and Capture identities,
the original PDF pin and the staged PDF pin. The original Capture file is now
SharePoint version 2.0 with the earlier version retained; both versions preserve
the selected 2,794,382-byte SHA-256. The prior single-slash claim remains
unchanged. A separate create-only claim was created for the exact selected
double-slash request URL and existing capture; the deterministic replay key is
`9c528c3f5853f0169843437d2faa119176442672555268c0b0eecb58e69d0112`.

The integrated producer created its observation and association occurrence and
commit once. A direct manual replay and a subsequent in-app Run-form replay both
reused those exact members. The web replay report records `created=false`,
`resumed=true`, `associationCommitVerified=true`, zero catalogue/original-capture
writes and `checkpointAdvanced=false`. This exercises the user-selected
reuse/replay contract and its native state guards. The producer reused the
already staged page and PDF; it did not prove a fresh PDF acquisition or
redirect behavior. The catalogue owner's destination/field-boundary decision
and the broader representation denominator remain open. Private evidence is in
`.local/fs03-selected-url-20261027-r1/`.

## Observation, claim, commit and checkpoint states

| State | Meaning and required evidence | Recovery rule |
|---|---|---|
| `observed` | One run/file result with workflow/run IDs, observation time, source-file UniqueId/version/ETag/URL/length and receipt digest. Current publication/edition/capture native JSON hashes and original-file pins/bytes are checked by the assigned guard. | Missing, changed or unauthenticated evidence holds before any receipt read/write. The original requested source URL is retained; final URL and redirects remain explicitly unknown. |
| `claim-present` | Deterministic replay key over publication, edition, capture, requested URL and content digest. Claim bytes bind the selected native record hashes and prior original URL. | Exact existing bytes and stable pin are reusable. Different bytes, current-record drift or changed original pin hold; never overwrite. |
| `occurrence-present` | Deterministic occurrence key binds workflow/run and exact source-file identity/version/ETag. It preserves the full prepared handoff, including observation provenance. | A distinct run may add an occurrence while reusing the same claim. Existing different bytes or changed pin hold. |
| `commit-present` | Written last; lists exact claim and occurrence names, byte lengths and SHA-256 values. Completion requires final readback of all three files and another source/native-record guard. | A commit with a missing/altered member is an integrity hold. Do not silently recreate a missing member. |
| `checkpoint-not-advanced` | The association commit proves only its three receipt members. It is not a producer checkpoint or full-acquisition marker. | Advance only in a later integrated producer after every required cohort representation and association has authoritative readback. No such integrated checkpoint is currently qualified. |

Before a later invocation after response loss or a create conflict, inspect the
actual namespace and source bindings. Resume only after exact member bytes/pins,
current catalogue record hashes, human state and original bytes are reread. No
automatic mutation retry is allowed. Existing partial sets without a commit may
resume after that reconciliation; a committed but incomplete set is held for
explicit recovery. Human edits or changed ETags are preserved and stop the write.

## Fixture matrix retained for FS-02.4

| Required case | Existing focused evidence |
|---|---|
| Unknown/unverified edition | `tests/test_acquisition_handoff.py::test_unknown_edition_stays_held_without_assigning_latest`; separate-edition replay identity is covered by `test_identical_bytes_in_a_different_selected_edition_keep_distinct_replay_keys`. |
| Duplicate identity | `tests/test_external_catalogue.py::test_duplicate_keys_refused`; exact-URL multi-publication conflict is covered by `tests/test_sourcing_catalogue_bridge.py::test_duplicate_publication_candidates_are_reported_as_conflict`. |
| Relative link and redirect boundary | Relative occurrence resolution and occurrence preservation are covered by `tests/test_external_catalogue.py::test_library_html_parser_keeps_occurrences_without_minting_identity`. Redirects are deliberately not inferred from equal bytes: `tests/test_acquisition_handoff.py::test_explicit_two_locator_evidence_permits_reuse_but_never_proves_redirects`. Cross-site and executable-scheme navigation is refused by `tests/test_external_catalogue.mjs` (`native links cannot redirect...`). |
| Malformed metadata / error page returned as 200 | `tests/test_url_acquisition_qualification.py::test_unknown_representation_and_malformed_or_large_encoding_refuse`; `tests/test_sourcing_discovery.py::test_failed_map_and_layout_hold_coverage_without_authorising_removal` (fixture uses an error page with HTTP-success-shaped input). |
| Conflicting human state | `tests/test_external_catalogue.mjs` (`human state conflict refuses every create`, `a human column formatter is never repaired implicitly`); selected-record hash and payload drift are covered by `tests/test_acquisition_association.mjs`. |
| Interrupted/uncertain association write | Existing association suite covers response loss, overlap, exact replay, partial set, changed pins and commit-with-missing-member; see `docs/acquisition-association-persistence.md`. These are component tests/native CLI evidence, not an integrated Power Automate producer interruption proof. |

All examples are fictional/local fixtures. Passing fixtures alone do not establish
owner agreement; the bounded agreement is separately ratified above. They do not
establish a new native acquisition, final-URL observability, an integrated
checkpoint or full T1 completeness.

## Focused review run — 25 October 2026

The repo-local Python 3.15.1 default environment passed 49 tests across the
acquisition handoff, URL qualification, discovery and catalogue bridge modules.
The hash-locked external-catalogue Python 3.15.1 profile passed all 19
`tests.test_external_catalogue` cases, including duplicate identity and relative
link fixtures. Node passed all 28 association and external-catalogue adapter
tests. The first attempt to load the optional catalogue module in the default
environment reported its expected missing `bs4` dependency; no package was
installed, and the exact locked repo-local profile was used for that selector.

## Current selected-URL native preflight — 27 October 2026, 08:11 UTC

A fresh CLI-native read of Publication `acsqhc:nsqhs` (item 1), Edition
`edition:nsqhs-2-2021` (item 2) and Capture
`capture:f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`
(item PRIVATE-SELECTED-CAPTURE-ROW) verified each unique key, RecordJSON payload hash and endpoint fields.
All three native RecordJSON strings exactly match the retained selected handoff;
all remain Proposed. No catalogue write occurred. Receipts are retained under
`.local/acquisition-capture-handoff-20261024/catalogue-row-20261027-*` and
`native-catalogue-read-proof-20261027.json`.

The selected linked-URL replay key is
`9c528c3f5853f0169843437d2faa119176442672555268c0b0eecb58e69d0112`. A stable
same-client native file read confirmed the historical single-slash claim exists
at version 1.0 (1,359 bytes, SHA-256
`de0aa204b6184a4c19b0f508abd79c375e65e75ccd84c49e438cf1bac5cc3f1b`), while
the selected double-slash claim path returns 404. The existing flow's
`Require_capture_claim` guard requires the exact claim bytes before it enters the
acquisition branch. The candidate rebuilt for the selected URL therefore cannot
run against the current namespace until the new claim lifecycle is resolved.
No flow definition or state was changed in this preflight. See the private exact
readback at `.local/fs03-selected-url-20261027-r1/claim-readback.json`.

## Reconciliation against the 28 October failed transfer — 28 October 2026

The 27 October claim/occurrence/commit and replay evidence above remains valid
for reuse of the then-staged page and PDF; it is not evidence of a fresh
page/PDF acquisition or a confirmed catalogue-owner field boundary. On 28
October a new isolated one-invocation qualification corrected and read back the
context guard, but its first OneDrive `CopyFile` returned HTTP 502/inner 500
before page transfer, PDF acquisition or persistence. Its stage folder is empty
and its lease is consumed. This later result does not invalidate the earlier
receipt replay; it narrows the current claim to replay/reuse and leaves fresh
acquisition partial. Do not rerun either consumed qualification or infer that
the catalogue owner approved the one-capture contract. See
[`fs03-fresh-transfer-probe-hold-20261028.md`](fs03-fresh-transfer-probe-hold-20261028.md)
and the exact sanitized CLI run summary at
`../../../.local/fs03-native-context-fix-20261028-v1/native-run-sanitized-summary.json`.

The owner decision remains a separate gate: confirm exact Publication/Edition/
Capture field ownership, destination boundary and any broader representation
denominator. User selection of a single on-demand case and linked URL does not
provide that owner decision. No catalogue row or checkpoint was changed by the
28 October failed run.

## Fixture matrix verification refresh — 28 October 2026

On the verified repo-local Python 3.15.1 interpreter, five exact `unittest`
selectors passed: unknown edition, distinct replay identity by edition,
non-inference of redirects, duplicate publication-candidate conflict, and
malformed/unknown/oversize representation refusal. Existing Node suites
`tests/test_external_catalogue.mjs` and
`tests/test_acquisition_association.mjs` passed 29/29 cases, including human
state conflict refusal, preservation of a human formatter, overlapping create
conflict, lost acknowledgement, changed pins and incomplete-commit hold. The
default `.venv` does not have pytest installed; no dependency was installed.
These remain fictional/component fixture results and do not replace native
human-edit preservation, owner agreement, or integrated acquisition proof.

## Plain-language owner decision needed

### User scope direction — 28 October 2026

The Workbench user confirmed that this lane should retain the existing
one-Capture pilot (Publication `acsqhc:nsqhs`, Edition
`edition:nsqhs-2-2021`, Capture item PRIVATE-SELECTED-CAPTURE-ROW) and should not expand its cohort here.
This confirms the user's implementation scope. It does not stand in for the
catalogue owner's confirmation of the exact identity/representation denominator
and destination-field boundary. FS-02.2 remains partial until that owner
decision is recorded.

The unresolved “mapping” is not a value the Workbench user should guess. It is
an existing owner decision about whether and how the selected NSQHS Capture
should navigate to a local PPG document. The latest exact read still shows the
Capture item PRIVATE-SELECTED-CAPTURE-ROW as `Proposed` with `ReferringDocumentUID` empty. Five exact-edition
resolution candidates point to local PPG `DocumentUID`s; one proposed PPG-to-PPG
`references` edge touches one candidate, but none of these records links the
Capture or has owner approval. See the [FS-07 candidate table](fs07-merge-recovery-review-20261025.md#current-relationshipcapture-owner-map-refresh--27-october-2026-1218-utc).

The owner for catalogue identity and capture fields is assigned in the [external-publication catalogue contract](../../tracks/ppg_external_publication_catalogue_20261024/contract-reconciliation-20261025.md); that owner confirms the selected Publication/Edition/Capture keys, representation and destination field boundary for the bounded cohort. Separately, the relationship owner for the [catalogue-wide PPG relationships track](../../tracks/ppg_catalogue_relationship_completion_20261024/plan.md) must either select and approve an edition-level route, specify an exact Capture-level link including its endpoint direction/version and destination field, or record that no link applies (with the reason/condition for revisit). A `Proposed` resolution or edge
is not approval. No relation or catalogue write should be inferred from title,
URL, run history or these candidates.

The 28 October 23:06Z exact readback is in the private [sanitized receipt](../../../.local/fs10-owner-map-refresh-20261028-v3/native-readback-summary.json); it preserves the same no-write state.

## FS-02.4 focused fixture recheck — 28 October 2026, 03:19–03:21Z

The exact local fixture selectors were rerun: six on the default `.venv/bin/python` 3.15.1, two on the hash-locked external-catalogue Python 3.15.1 profile, and eleven selected Node cases. All 19 passed with no skips or failures. Coverage includes unknown editions, distinct edition replay identity, redirect non-inference, duplicate catalogue keys and publication candidates, malformed representations, error-shaped discovery input, cross-site/executable links, human-state conflict, preservation of human formatting, overlapping claims, lost acknowledgements, changed guards, uncertain writes and missing-commit recovery. No native calls or writes. FS-02.4 remains complete; this does not close catalogue-owner cohort/field-boundary agreement or native human-edit acceptance. Private [exact selector receipt](../../../.local/fs02-fixture-recheck-20261028-v1/summary.json).

## FS-02.4 latest local recheck — 28 October 2026, 03:36Z

The latest rerun passed six default-profile Python selectors, two locked
external-catalogue Python selectors, and all 29 tests in the two focused Node
suites. Both Python interpreters were read back as 3.15.1; Node was v26.12.1.
The existing bootstrap also passed its eight focused checks. There were no
failures or skips and no packages, login, native access or writes. The detail
receipt is `../../../.local/fs02-fixture-recheck-20261028-v2/summary.json`.
This strengthens only the local fixture evidence; owner contract, native
human-edit and fresh-acquisition gates remain distinct.

## Owner decision search — 28 October 2026, 03:42Z

The repository search found no recorded catalogue-owner confirmation of the
bounded cohort/destination-field boundary and no relationship-owner approval of
a Capture-to-PPG mapping. Two read-only M365 CLI SharePoint searches constrained
to the exact workbench site returned no indexed matches for `NSQHS` with
`cohort`/`destination` or with `ReferringDocumentUID`. The direct Capture item
and relationship-list reads still show the Capture Proposed/unlinked and 48
unique Proposed relationship rows with no selected-Capture key/hash in the
evidence fields. These bounded searches do not establish that no decision
exists outside the indexed site queries. Keep FS-02.2 partial; do not infer
owner agreement. See private [exact receipt](../../../.local/fs10-owner-native-search-20261028-v1/summary.json).
## Exact owner-decision refresh — 28 October 2026, 04:04Z

The current exact M365 CLI Capture read remains `Proposed` with an empty
`ReferringDocumentUID`; the relationship list has 48 unique rows, all Proposed,
with zero selected-Capture key/hash matches in `Rationale`/`EvidenceRef`. Both
Path-constrained searches for the bounded cohort/destination decision and
`ReferringDocumentUID` returned zero indexed matches. Current repository search
found no new catalogue-owner cohort/field boundary or relationship-owner
Capture-to-PPG DocumentUID/edge approval. These bounded searches do not prove
absence outside the indexed site. No mapping is inferred, no owner was contacted,
and no native data changed. FS-02.2 remains partial. See private [current exact
receipt](../../../.local/fs10-owner-native-search-20261028-v3/summary.json).
## Cross-track contract and owner decision check — 28 October 2026, 04:08Z

The current external-catalogue contract defines the source identity tuple and
assigns Publication/Edition identity and selection to EC, acquisition/run/replay
to FS, and substantive local PPG relationships to CR. It does not record the
owner's approval of this lane's bounded Capture cohort or destination-field
boundary. The separate EC metadata flag `native_cohort_qualified=true` covers
874 source metadata records and isolated reconstructions plus four fictional
records/22 editions, and explicitly excludes Capture rebinding and acquisition/
recovery qualification. It does not approve this FS-02 contract. The T1
authoritative representation denominator remains null. Exact site searches
again returned zero indexed decision matches; no broader absence is inferred.
FS-02.2 remains partial pending its existing owner decision. See private [exact
reconciliation](../../../.local/fs10-owner-native-search-20261028-v5/summary.json).
