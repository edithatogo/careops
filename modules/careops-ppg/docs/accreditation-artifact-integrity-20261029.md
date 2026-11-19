# Accreditation selected-artifact integrity — 29 October 2026

## Delivered scope

The read-only artifact checker connects the existing qualified Microsoft CLI
reader to a small, independently pinned selected-artifact manifest. It produces
private JSON and an owner-readable HTML status report. It does not extract or
review policy contents, update records, repair missing evidence, or decide
applicability, sufficiency, approval or accreditation acceptance.

Fresh owner-qualified GET-only reads reconciled the existing 533-node May 2021
NSQHS hierarchy against its isolated recovery target: six terminal pages per
target, 533 distinct expected keys each and zero compared-field differences.
Thirteen existing typed workflow Lists were read and the selected source,
requirement, Proposed mapping, Unknown assessments, expectation, custody,
technical request/events, narratives, improvement and decision associations
reconciled. Existing historical normative-source receipts retain their dates;
this run did not download or inspect the normative PDF again.

Two real retained technical artifacts pass exact byte checks: the fictional
evidence file's historical version 1.0 while its current version is 2.0, and the
frozen snapshot file at native version 1.0. A second run against the same
manifest verifies unchanged replay. No native writes occurred. The snapshot's
embedded graph checksum and complete file-byte checksum are different; both
are retained separately. The intermediate v2 input used the graph checksum
incorrectly and was held. It remains preserved, superseded by v3 using the
retained original file's byte checksum. No native corruption is inferred.

Two separately labelled read-only negative probes also passed: an intentionally
absent fictional file identity returns `held/missing`; a deliberately incorrect
expected byte hash for the retained fictional evidence returns
`held/changed-or-invalid`. These are controlled input faults, not observations
of deleted or corrupt production evidence. Native denied-access presentation
was not exercised; its content-free behavior is covered by fixtures only.

## Use the existing route

From the repository root:

```sh
node tools/accreditation/artifact-status.mjs \
  PRIVATE-READ-CONFIG.json PRIVATE-ARTIFACT-MANIFEST.json \
  INDEPENDENT-MANIFEST-SHA256 NEW-PRIVATE-OUTPUT-DIRECTORY
```

Use the existing saved-client configuration and qualified SDK directory; never
replace the client/account/tenant/resource or transfer credentials. The exact
SDK version is checked by the unchanged reader. The command performs silent
same-client acquisition, verifies the target account, and permits bounded
GET-only reads with redirects disabled. It performs no retries, sends, source
writes, authentication reset, flow activation or status promotion. An unavailable
binding holds the command; no generic login is attempted. The unchanged reader
and its existing focused tests are included as the required source dependency.

The manifest has `schemaVersion: 1` and `artifacts`, with at most 20 selected
rows. Each row requires a unique opaque `key`, `fileUniqueId`, `mode`, exact
`versionLabel`, byte count `bytes`, and complete file-byte `sha256`. Historical
mode additionally requires the independently evidenced numeric `versionId`.
Current mode refuses a different current file version. Historical mode verifies
the selected history metadata and bytes; it does not substitute current bytes.
Metadata is checked again after download to hold changes during the read.
The existing reader's 2 MB bound remains; larger representations require their
already-qualified route and are outside this checker, not silently skipped.

Obtain expected identities/versions/hashes from the retained qualified export or
receipt, not a title, URL, timestamp or a new observation promoted automatically
to baseline. A SHA computed from the input itself detects corruption but does
not establish source authority. Publisher editions, native file-history labels,
capture times and graph checksums remain separate identities.

Both `receipt.json` and `status.html` are create-only private outputs. A held
row contains only the selected manifest key and generic reason, without native
titles, paths, bodies or transport errors. HTML escapes all values and displays
its observation time and unassessed applicability. Exit 0 means every selected
artifact verified; exit 2 means one or more selected rows are held; exit 1 means
manifest, binding, runtime or output setup failed. An existing output directory
is never overwritten. Preserve the manifest and frozen reference when held.

This is the CLI/manual diagnostic surface. It is not a deployed SharePoint page,
Word pack, conversational assistant or accreditation assessment. The preferred
structured-document route is not required for this small diagnostic; no premium
connector or Copilot feature was introduced. Connected SharePoint-page artifact
status, wider source-history recovery and whole-track acceptance remain open.

## Evidence and remaining sequence

Private evidence: `.local/accreditation-track-continuation-20261029-r1/`.
`verification-receipt.json` pins code, manifest, native exports, fault outcomes
and test logs. All 217 accreditation Python unittest checks passed on the actual
repo-local Python 3.15.1. Eighteen Node checks passed, including an isolated
five-file source closure. Pytest was unavailable in this environment; the failed
attempt is retained and is not counted as passing verification.

| Task | Remaining technical input or action |
|---|---|
| AC-01 | Reconcile compatible source/native adoption with the existing producer handoff; preserve the ratified bounded receipt-only contract and keys. |
| AC-02 | Finish source-qualified scheme vocabulary and its native persistence; do not turn fixture labels into publisher vocabulary. |
| AC-09 | Reconcile the selected manifest across the later workflow deltas and required source histories; integrate owner-facing missing/changed-artifact behavior into the connected native workspace. The new manual report and exact 533-node read do not prove that wider set. |
| AC-15 | Qualify current owner query-to-response presentation and remaining artifact/link behavior against current records; preserve the unpublished draft and manual snapshots. |
| AC-16 | Reconcile the above technical gates to the seven specification criteria. Unknown business judgements are valid; do not require another person or invent substantive acceptance. |
| AC-17 | Version-pin retained current/prior Stroke sources, compare supported differences and disclose unresolved item lineage. Verify remaining comparison before completion; API registration, a further disposition and item-level predecessor proof are optional follow-on, not prerequisites. Source completeness remains false. |
| AC-18 | After AC-16 and source qualification, obtain the existing catalogue-owned exact bindings and assigned destination, then qualify hierarchy/indicators, replay, owner navigation and recovery. |
| AC-19 | After AC-18, qualify the cycle-free second example natively, preserving independent evidence judgements and version history. |
| AC-08 | After AC-19, resolve PMAQ source-status conflict and sourced program/term vocabulary, then qualify the non-personal portability example. |
| AC-20 | Reconcile actual three-example reuse, remaining recovery and onboarding limits, then review for archive. |

At the time of this review ten tasks were complete for their recorded scopes and ten remained in
progress. Older five/fifteen summaries are historical and superseded by the
current task list and metadata. None of these remaining gates is waived by this
report. The track remains `in_progress`; `full_track_acceptance_achieved=false`.
All 81 no-retrieval decisions, source versions, pending business states and human
edits remain intact. No emails, notifications, ACL changes or local policy
reviews occurred. Do not archive this track yet.

The owner later reopened AC-14 after mapping-view drift; its current worktree plan records nine complete and eleven in progress. Earlier counts remain dated evidence.
