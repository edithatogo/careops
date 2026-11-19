# CR-06 relationship publication — 25 October 2026

The central writer published the reviewed item 708 reference as native
relationship item 31, state `Proposed`, under deterministic key
`56afa6a3da91787006b1909bdda7fe709909b2a001a13d85f6dd60b0368dee10`. The key
is SHA-256 over the canonical JSON array `[FromDocumentUID, FromVersion,
ToDocumentUID, ToVersion, RelationshipType]`; the helper is
`relationship_key()` in `scripts/ppg_catalogue_relationships.py`. Exact endpoint
versions are part of the identity, so an edition change produces a new key.

Before publication, fresh native readback confirmed a 987-row catalogue, 987
assessments and a 30-row versioned relationship list. Source item 708 and target
item 21 each had one catalogue and assessment identity. Their current manifests
identified captures 565 and 3495 respectively, exact register identities and no
version conflict. Retained bytes matched their original SHA-256 values
(`0e389ded57cba0a2b4819a1fa310ef0ed7863958707db40bdc5afaa268cec429` and
`cda702a071069ca17872f6d2846851f03188530f49c5206310fea16285e0f79b`); extracted
text matched its pinned hash for each endpoint. Both source passages matched
their exact text offsets and pages. The target retained text identifies
“Employees Engaging in Other Employment Procedure”; no external copy was
acquired.

The stale relationship-list effects qualification failed closed with
`EFFECTS_CHANGED_REQUALIFY`; an exact reread showed the attempted key absent and
the list unchanged at 30 rows. A new qualification at
`2026-10-25T10:56:10Z` passed for the exact versioned relationship list: one
system-managed subscription, 11 system receivers, zero list rules and two alert
targets on other lists. Current accessible CLI flow scope contained 65
definitions (33 published); one published manual request flow references the
relationship list. It reads the lists and invokes an Excel `RunScriptProdV2`
action only when manually run. It is not a list-change or recurrence trigger.
This is the accessible CLI scope only, not tenant-wide coverage. The
subscription, receiver set, alerts, schedules and notifications were not
changed or enabled.

The guarded writer then created one row, read back its exact ten-field payload,
and replayed with zero creates. A separate native reread confirmed 31 rows,
exactly one row for the key, native ID 31, all 30 prior rows unchanged, no
missing prior row, and zero `Accepted` relationships. The row explicitly keeps
`currentAuthorityVerified=false` and `establishesCompliance=false`. Assessment
item 708 remains incomplete; no assessment row was written. Clinical acceptance
remains separate and unset.

Private evidence is under `.local/relationship-assessment-item708-publish-20261025-r3/`
and `.local/relationship-effects-relationship-refresh-20261025-r2/`. Focused
verification passed with the repo-qualified Python 3.15.1 interpreter:
`python -m unittest tests.test_catalogue_relationships` (11 tests).
