# CR-03 identity reconciliation — 27 October 2026

The user authorised addressing the retained identity conflicts locally and in the
existing QH deployment. Exact read-only native checks cover all 17 cases; this
reconciliation is complete. Identity resolution remains open for all 17.

| Conflict | Cases | Supported disposition |
| --- | ---: | --- |
| Same source identifier repeated across different requested identities | 8 | Preserve separate identities; require authoritative linkage/correction |
| Requested and captured identifiers differ | 7 | Require authoritative correction or matching original |
| Identifier matches but catalogue and source titles contradict | 2 | Require authoritative identity/title reconciliation |

Fresh QH catalogue and assessment metadata matched the retained case identities.
All 17 assessment items remain Needs evidence, incomplete and not
current-authority-verified. A separate exact evidence-library GET returned 18
matching capture records. None provides an authority link or a completed currency
check; retained edition-evidence metadata still records identity conflict/association
limitations. Source editions, native file versions, catalogue membership and title
similarity do not establish an authoritative identity correction.

No evidence-backed identifier, title or binding correction was established. No
native mutation was justified: the existing QH evidence holds already express the
correct disposition. Do not alias these cases merely to clear coverage, alter the
centrally owned source register, or classify an uncertain identity as resolved.
The importer alias workflow addresses source membership and is not proof that a
mismatched captured document has the requested identity.

Private evidence: `.local/cr03-identity-resolution-20261027/`. The case matrix and
17 individual decisions retain exact identities, candidate identifiers, conflict
classes and required evidence. Native read receipts, metadata responses and SHA256
manifest preserve the observations. Local reconciliation assertions passed using
actual repo-local Python 3.15.1. This was a metadata investigation, not new runtime,
clinical or current-policy acceptance.

To close each identity item, obtain an authoritative correction linking its
catalogue identity/title to the retained original, or an authoritative matching
original. Apply any supported existing-item correction through the guarded writer
only after fresh ownership/effects qualification, conditional update and independent
readback. General implementation authority cannot supply those missing facts.
Until then CR-03 and its identity-resolution subtask remain open. This report does
not change other reviewers' counts, packets, checkpoints or global track metadata.

Five native GETs total; zero native writes, new native objects, communications,
flow operations or denied-operation retries. Existing files, bindings and meeting
identities were preserved. F06/F08 were untouched; their Stopped state was not
re-read by this PPG investigation. No Premium, Copilot or real-meeting work.
