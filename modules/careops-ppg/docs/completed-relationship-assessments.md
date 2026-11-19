# Validate and save a completed relationship assessment

The supported developer route now prepares a validated completion packet and saves
one existing SharePoint assessment with an exact ETag, readback and zero-write
replay. It supports **Assessed with candidates** and **Assessed with no finding**.
Both were natively qualified using clearly labelled fictional cases in the isolated
recovery list. The 987 real progress records and 12 real Proposed links remain
unchanged. This is workflow qualification, not real-catalogue assessment completion.

## Required review evidence

Keep the source packet, original/derived bytes, snapshots and native receipts in
private repository storage. The existing source/capture records remain authoritative.

- A full native preimage including Id and all managed assessment fields. Only an
  evidence-ready **Needs relationship review** row can be promoted. Evidence/source
  holds and an already completed or changed record stop preparation.
- Subject identity, exact retained source version, SHA-256 of actual original bytes
  and UTF-8 inspection bytes. These must match one unambiguous, non-held source in
  the native EvidenceManifest. Source edition and native item/file version differ.
- A pinned comparison-catalogue snapshot containing every UID exactly once, plus
  the relationship snapshot. Record exclusions and limitations explicitly.
- Attributable technical reviewer/method, UTC review date, contiguous inspection
  ranges covering the supplied text, and source passages with exact offsets for
  references, operative dependencies, governance/handoffs and contradictions.
- One rationale/disposition for every recomputed literal lead and every existing
  active exact-edition relationship. Unresolved leads/identities prevent completion.
  A zero-result literal scan alone never qualifies.
- Positive findings must reference saved Proposed/Accepted exact-edition links;
  linked retrieval leads must resolve to their actual endpoint identities. Both
  endpoint source records must bind a unique catalogue UID and `sourceDocumentId`,
  retained edition token `retained-sha256:<original SHA-256>`, verified original
  and UTF-8 inspection-text hashes, and cited passages. The subject endpoint must
  be the exact source already pinned in the native preimage. Other edition-token
  schemes remain held until a qualified adapter maps them to retained bytes; a
  nonempty relationship version or caller-supplied identity flag is not proof.
  This route does not accept, reject, supersede or delete relationship decisions.
- A negative result uses `no_relationship_identified_within_scope`, a conclusion
  and explicit limitations. Existing active exact-edition links prevent that result.
  It never means universal absence of dependencies or current clinical assurance.

The validator checks evidence integrity and completeness of the recorded review;
it cannot independently establish the correctness of a reviewer's substantive
judgement. Its result is limited to the pinned text, edition, snapshots and scope.
Visual/OCR gaps, unknown current authority and excluded external material retain
their actual limitations. Later changes require reassessment; old completions remain
in version history. CurrentAuthorityVerified stays false and clinical acceptance is
not inferred or assigned by this route.

## CLI preparation

Use the actual qualified repo-local Python 3.15.1. Input JSON shapes are demonstrated
with synthetic source data in `tests/test_completed_relationship_assessment.py`.
The original/text paths are local inputs only, not fields to copy into public source
or the saved review packet.

```sh
.venv/bin/python -m scripts.ppg_completed_relationship_assessment \
  --base .local/assessment/base.json \
  --packet .local/assessment/review-packet.json \
  --catalogue .local/assessment/catalogue-snapshot.json \
  --relationships .local/assessment/relationship-snapshot.json \
  --original .local/assessment/source-original.pdf \
  --text .local/assessment/source-inspection.txt \
  --output .local/assessment/validated-transition.json
```

Review the schema-version 2 proposed transition before applying it. Positive
transitions carry the endpoint-edition validation result, and the native writer
rejects older schema-version 1 transitions; rebuild them with the qualified
endpoint inputs before any save. Its patch changes only the
completion state/flag, evidence receipt and snapshot relationship counts. It keeps
identity, source membership, title, source count and current-authority flag intact.
The completion key and hashes make identical output replayable. The audit receipt
retains the original evidence-manifest hash, review method, scope and evidence.

## CLI save and recovery

```sh
node tools/review-intelligence/complete-assessment-cli.mjs \
  --binding .local/catalogue-relationships-20261024/assessment-binding.json \
  --transition .local/assessment/validated-transition.json \
  --receipts .local/assessment/new-save-receipts
```

Supply the correct existing binding for the selected target. The CLI reuses the
established same-client M365 transport; the optional `--transport-module` must point
to an existing separately qualified private adapter. It performs no login/profile
switch, permission change, premium connector operation or Copilot call. Receipt
directories must be new and private. Actual native versioning and absence of list
notification/effects paths are checked; changed effects hold the operation for
reconciliation rather than being disabled automatically.

The assessment-list effects check binds the one native subscription and its
event receivers to the current `subscriptions/socketIo` response. Microsoft
documents that response as a generated socket notification URL; its service host
and opaque token may rotate, so qualification compares the current URL/token pair
and exact subscription ID, client state, expiry, receiver URLs, and application
ID instead of relying on a fixed token prefix. The accepted service host remains
restricted to `*.pushnp.svc.ms` over HTTPS at `/notifications`; extra parameters,
unknown rules/receivers, selected-list alerts, a changed native digest, or stale
qualification still stop the writer. See [Microsoft Graph get websocket
endpoint](https://learn.microsoft.com/en-us/graph/api/subscriptions-socketio?view=graph-rest-1.0).

The writer requires exact native identity and the reviewed preimage. A concurrent
change stops before overwrite, and the server independently enforces IF-MATCH.
One native merge is permitted, with no mutation retry. The complete after-image
must read back exactly before a verified journal entry. If acknowledgement or
readback is uncertain, retain the intent and read/reconcile first. Applying the
same validated transition with a fresh receipt directory returns replay with zero
writes when the complete after-image already exists; a different current record is
preserved and requires a new review/preimage. Never reset a real completed record
to make an old transition pass.

## Batch checkpoint integrity and resume

The batch preparer writes schema-version 2 checkpoints. Every row has a digest
over its state and state-specific content, and the enclosing batch digest covers
all rows, counts and comparison pins. Resume verifies the envelope and every
row, including unselected rows, before carrying anything forward. Altered input
pins, reasons, row states or transitions stop resume. A selected prepared case
must match its current input pin and its transition is recomputed and compared
with the saved transition. An unselected prepared case is preserved verbatim as
`previousPreparedCheckpoint` inside a sealed blocked row until it is reselected.
Unsealed schema-version 1 checkpoints are rejected; start a new batch and
reselect cases rather than trusting or silently migrating those old packets.
These digests detect checkpoint drift; they are not a signature or authentication
mechanism.

Native raw forms remain preparation interfaces; this increment qualifies the CLI
validation/save route, not arbitrary form/API writes or the later browser-only
reassessment workflow. No new flow, schedule, notification or permissions were added.

## Evidence and remaining lane work

Private native evidence: `.local/catalogue-assessment-completion-20261024/`.
Both fictional cases completed and replayed; a stale completion returned HTTP 412,
an edited record was refused, and a simulated lost acknowledgement resumed by read
without a second save. The reusable CLI also performed a native no-finding save
and then a zero-write replay. Fixture resets were isolated and retained in native
history; production assessment/relationship payloads remained exact.

CR-02's completion workflow/fixture gap is closed. Real per-PPG review, source gaps,
representative web navigation, changed-edition recheck and full relationship-history
recovery remain in their existing CR-03–08 tasks.

## Append-only evidence amendment route — 25 October 2026

When a completed assessment's supporting review packet needs a factual scope
correction, do not reset the completed state or replace the original evidence.
Prepare a schema-version 1 `assessment_evidence_amendment` pinned to the exact
current `EvidenceManifest` hash, stable assessment key and document UID. The
amendment carries the original completion key/hash, corrected completion evidence,
review packet and replay hashes, and catalogue/relationship snapshot pins. The
guarded writer checks the exact native identity and manifest preimage, appends one
`assessmentReviewAddenda` entry, submits one conditional merge, and reads back the
exact result. It rejects changed preimages, duplicate amendment keys, authority or
clinical-acceptance claims, and incorrect snapshot digests. Replaying the same
amendment after an uncertain response is read-only when its exact addendum already
exists. Other manifest keys and every assessment field stay unchanged; SharePoint's
Modified/version fields advance normally.

The route was used for five r4 scope corrections (items 389, 513, 515, 628 and
662) after repeating the full source review and independent packet replay. The five
old completion objects remain byte-equivalent as parsed JSON; each corrected
evidence object is additive. Native readback and separate replay passed, and the
five rows advanced from native version 3.0 to 4.0. Focused coverage:
`node --test tests/test_complete_assessment.cjs`.
