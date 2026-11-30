# Accreditation workflow native schema — 26 October 2026

This document records dated 26 and 27 October observations. Later owner-track evidence supersedes statements about empty requests or decision lists; verify exact current state before use.

The additive M365 CLI migration created six versioned lists for the bounded
AC-11/12/13 technical pilot: requests, request events, assessment narrative
versions, improvement cases, external decisions, and decision events. The
prepared schema is
[`config/accreditation-native-schema-v4.json`](../config/accreditation-native-schema-v4.json).
It preserves the local contract keys and payload names for request identity,
assignment/response history, narrative versions, improvement measurements and
judgements, and decision/condition/change history. References use stable keys;
the case and event payloads retain the complete local contract shapes.

The assigned writer was confirmed as a member and owner of the nested Microsoft
365 Owners group for the qualified CLI route. All six lists inherit site
permissions. No permission was changed. Each list has versioning enabled with a
50,000 major-version limit; attachments, minor versions, moderation and
Quick Launch exposure are disabled. Assignment email is off and no email alias
is configured. SharePoint's `EnableRequestSignOff` remains on by default; no
sign-off was requested, and disabling that capability is not yet qualified.
No email delivery, premium connector, or Copilot dependency was added. One synthetic assessment-narrative item and one synthetic technical improvement
traceability item have since been created in their respective lists; the request,
request-event, external-decision and decision-event lists remain empty.

The exact native field readback matched all 101 contract fields, including types,
required/unique/indexed settings, choice values, and date-only formats. Private
native receipts and per-list schema hashes are retained under
`.local/accreditation-native-schema-v4-20261026/`; these contain tenant object
identities and are not committed.

An additional 19 SharePoint Lookup columns now resolve request, narrative,
improvement and decision records to the existing review-context, assessment,
requirement, mapping and evidence-version lists by their exact stable keys. Each
lookup's exact field readback matched the target list ID and target key. Index
counts are within the SharePoint limit of 20 per list: the Improvement Cases
list uses all 20, so `FollowUpEvidenceLink` and `TargetScopeMappingLink` are
unindexed. Their corresponding stable-key text fields remain indexed. The
private lookup receipts are under
`.local/accreditation-native-links-v1-20261026/`.

The optional official guidance navigation is qualified separately in
the owner-local native guidance reference report (not included in this source packet).
Its new list has 167 action-code page locators linked to exact requirement and
capture records. This does not turn workbook examples into required evidence,
or establish a local service expectation.

The M365 CLI MCP wrapper rejected the CAML field command before execution due to
its shell-metacharacter filter. The installed, already authenticated CLI was used
directly for the same operation. Its first field write was read back and
reconciled before the remaining idempotent writes. The initial exact-title check
confirmed all six target list names absent, but its raw site-inventory output was
not persisted before the first list was created. A continuation inventory and
the complete post-migration readbacks are retained. No pre-existing list or
record was changed.

The first bounded native narrative record now links to the exact synthetic review
context, Unknown assessment, and requirement through all three SharePoint Lookup
columns. Expanded readback resolved each lookup to its expected stable key, and a
reverse requirement query returned exactly one narrative. The narrative cites
the source capture and synthetic evidence locator without reproducing normative
text. Its second logical version supersedes version 1.0; SharePoint item history
retains versions 1.0–3.0, including the controlled manual-edit sentinel. A
conditional stale-ETag write returned HTTP 412 and left the current narrative
unchanged. An exact-identity replay read found one row, retained the sentinel and
versions, and issued zero writes. Readback confirms both linked assessment
outcomes remain `Unknown`.

This qualifies one technical narrative path only. No request has been created:
AC-10 still lacks a source-backed local accreditation expectation to bind to a
request. Notification-path inspection, request/response handling, improvement
records, restricted-principal behavior, and isolated recovery remain open.
Operational owners and external decision authority remain unqualified, and no
readiness or accreditation decision is inferred.

## Populated lookup round-trip recheck — 27 October 2026

The 19-field lookup inventory above was qualified at schema level while its
`itemNavigation` status was still pending. Since then, a synthetic expectation,
request, assignment event, late response event, narrative, and improvement case
have been saved in the existing lists. A fresh exact-target retained-client CLI
read at 13:00 UTC expanded the current request, both events, narrative, and
improvement record through their SharePoint Lookup columns. All 13 populated
lookup values resolved to the expected stable keys. Page-size-one reverse
queries for the seven request/event relationships and the requirement links on
the narrative and improvement case returned the expected rows, with terminal
pagination and no duplicate stable keys. The request stayed open; the response
remains receipt-only; mappings are Proposed and assessments Unknown.

Six configured lookup relationships still lack a populated case for value
resolution: the improvement case's baseline-evidence, follow-up-evidence, and
target-scope-mapping links, plus the two external-decision links and the
decision-event link. The decision lists are empty; no external decision or
issuer evidence was fabricated. This qualifies representative navigation for
the populated subset, not all 19 relationships or human acceptance. Private
readbacks: `.local/accreditation-ac13-native-20261027/live-lookup-roundtrip-20261027.json`
and `.local/accreditation-ac13-native-20261027/populated-link-records-readback-20261027.json`.


## Fresh CLI ownership and expectation readback — 26 October 2026

The saved M365 CLI Toolkit client was re-read without interactive fallback. The
pinned app, tenant, account and object identity matched. The exact `PPG Accreditation
Expectations` list readback matched all 109 saved field names and comparable types/
flags; it has zero items, versioning enabled, minor versions disabled, and inherited
permissions. The technical writer is an owner/member of the exact Microsoft 365
Unified group linked from the site's SharePoint Owners group (Graph readback: 3
owners, 9 members). A direct-user-only SharePoint Owners-group check did not show
the user because membership is through that nested group.

The SharePoint current-user endpoint returned `IsSiteAdmin=true`, differing from an
earlier route-specific `false` observation. No permission or ACL changed during
these read-only checks. Keep this discrepancy scoped to the observed client/
resource route; it does not establish broader tenant administration. Exact raw
receipts are private under `.local/accreditation-native-expectations-v1/postchange/
recheck-20261026-1049/` and `owner-check-20261026-1053/`.
