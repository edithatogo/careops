# AC-15 selected artifact-status presentation — 29 October 2026

## Delivered outcome

The existing unpublished NSQHS Technical Pilot workspace now has a **Selected
artifact status** section. It is a manual, dated, owner-only result rather than
a background monitor. It displays observation time, selected artifact version,
verified/held semantics and links to the exact checked artifacts.

The unchanged CLI checker verified two retained-manifest artifacts at
2026-10-29T10:00:49.159Z (UTC): historical synthetic evidence version 1.0
(1,313 bytes; current file version 2.0) and the frozen selected-case snapshot
version 1.0 (20,278 bytes). Both expected hashes matched. The historical link
selects its checked native history ID; it does not substitute current bytes.
The snapshot link targets the same file identity checked by the CLI.

Missing, changed/invalid and unavailable states are explained without implying
absence, success, zero counts or an accreditation judgement. Prior controlled
missing/changed CLI examples are explicitly labelled fictional and dated to their
retained receipt; they are not current faults in these two artifacts. No new native
failure probe, file removal or corruption was performed. Restricted-user testing
is not claimed. The checker and qualified read adapter were reused unchanged.

## Save and bounded verification

One ETag-conditional CanvasContent1 MERGE returned HTTP 204 and advanced draft
0.28 to 0.29. One saved-page readback confirms it remains unpublished and every
byte outside the inserted section is identical to the preimage. SharePoint only
encoded colons, changed same-site hrefs to relative form and encoded apostrophes
inside those URLs. Exact local reconciliation of those allowed transformations
matches the complete saved section, preserving the checked URL targets.

The existing summary, request/response panels, links and human edits are unchanged.
One-send journal and request guard record exactly one MERGE. No schema, service,
scheduler, notification mechanism, permission or source record was added or changed.
There was no browser interaction or visual-rendering verification in this increment.
Native CLI readback establishes the saved result, not a broader rendering claim.

Private frozen packet: `.local/ac15-artifact-status-20261029/` includes the
checker receipt, before/after page readbacks, candidate, section HTML, one-send
journal, save receipt and reconciliation. Reconciliation SHA-256:
`42620a1cccd9e12e8a4546fea1ec8260b56b40eccba1b8ecb739db7caddd05b3`.
Checker receipt SHA-256: `d7633df06bcceb9817fdcc351499434e2bc48c5337e79d6392049fc5f508d828`.

The bounded owner workspace outcome (query-to-response plus selected artifact
status and links) is complete. Full accreditation, independent native recovery,
wider audiences, continuous refresh and source completeness remain separate.
The parent track and other PPG tracks remain archived unfinished; no wider
clinical approval or production acceptance is inferred.

Coordinator fallback review accepted the frozen packet after both agents stopped at usage limits. It independently checked the checker/manifest pins, saved section and parsed link targets, conditional send count, draft state and unchanged outside-section bytes. No native request was repeated and no visual review is claimed. Private review: `coordinator-review.json` in the packet.
