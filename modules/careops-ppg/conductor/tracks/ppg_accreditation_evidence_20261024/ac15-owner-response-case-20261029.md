# AC-15 owner question-to-response case — 29 October 2026

## Usable outcome

The owner can answer the selected synthetic question from the existing unpublished
NSQHS Technical Pilot workspace: **Was the action 1.01 response received on time,
which evidence does it reference, and is the request closed?**

Answer: received on 3 October 2026 after the 2 October fixture due date. It refers
to exact synthetic evidence version 1.0 through the recorded mapping. The request
remains open. Receipt does not imply human review, acceptance or closure.

## Native demonstration

The qualified same-client CLI read the exact draft page successfully at version
0.27, then one selected request, two events, one requirement and one evidence
version. The in-app browser rendered the existing Requests and Request Events
panels showing the open request and received/late/receipt-only response rationale.
Initial panels load lazily on scroll; no replacement component was necessary.

The exact source-capture link resolves to a native file. The evidence file's
historical version 1.0 downloaded successfully and its SHA-256 matched the version
assertion. This is stronger than following the ordinary current-file URL: current
file content is not substituted for the referenced historical evidence version.

No native edit was necessary because the selected connection and presentation
already work. Page version 0.27, existing records and human edits were retained.
No flow, schedule, notification, permission or source file was changed.

## Evidence and scope

Private receipts/scripts: `.local/ac15-owner-response-20261029/`.
`case-result.json` pins exact page, selected-case and link-check readbacks.
Receipt SHA-256: `9d95897278329b84dd8d7a5477acaafe21c5259632f7a7ad62347f7b35ea9e46`.
Only representative exact-target reads, rendered panels and exact historical-file
hash verification were used. No broad test suite or old authentication checks
were rerun. The native route succeeded; no new login, client or service was added.

This completes one owner question-to-response case. It does not claim all AC-15
artifact/error presentation or AC-09 recovery is complete. The older AC-14 static
counts on the page remain dated; this case does not refresh them. The enclosing
track and other PPG tracks remain archived unfinished. No clinical judgement or
wider-audience acceptance is inferred.
