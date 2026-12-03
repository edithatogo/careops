# Native synthetic workflow and isolated recovery extension — 26 October 2026

This is a dated technical checkpoint. Later owner-track evidence supersedes its then-open preflight and authentication status; other-user testing is roadmap work. Verify current state before any operation.

This extension recovers two records from the bounded synthetic NSQHS technical pilot into additive, versioned lists on the same existing workbench SharePoint site. It is technical recovery evidence only; the target inherits the site's access boundary and is not an independent security boundary.

## Recovered narrative

The isolated recovery list `PPG NSQHS Recovery Narratives 20261026` (GUID `[private native identifier; see the .local receipt]`) contains one row for `narrative:nsqhs-tech-pilot-20261025:action-1.01`. Native item history reads back versions 1.0, 2.0, and 3.0. The latest logical version is 2.0, supersedes logical 1.0, and retains the controlled human-edit sentinel. Its exact lookups resolve to the recovered context, assessment, and requirement keys. Its citations preserve source capture `capture:f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`, source file UniqueId `[private native identifier; see the .local receipt]`, native item ID [private receipt], PDF page 10/printed page 6, and synthetic evidence version/hash. No normative quotation was copied. A stale `If-Match: "2"` update returned HTTP 412; a fresh read still shows native version 3.0, logical version 2.0, the sentinel, and both linked assessment outcomes `Unknown`.

## Recovered improvement traceability record

The isolated list `PPG NSQHS Recovery Improvement Cases 20261026` (GUID `[private native identifier; see the .local receipt]`) contains one row for `techcase:nsqhs-20261026:action-1.01`. Lookup readback resolves context, assessment, requirement, and observation evidence version to their exact recovered keys. Reverse queries by requirement and evidence version each returned exactly this row. A page-size-one traversal returned one record and terminated; no duplicate was found.

This record is explicitly a synthetic identity-and-locator test. `EffectivenessOutcome` remains `unknown`; there is no action owner, baseline, follow-up, measurement, human judgement, or claim about actual service practice. The assessment outcome is not inferred from evidence presence or the mapping.

## Recovered PPG identity/version extension

The same versioned recovery lists now also contain the exact PPG identity extension. Two recovered source-version files preserve the SharePoint file-history identities 1.0 and 2.0 as separate records and separate artifact files. Each source version is 325,080 bytes with SHA-256 `6e3c62522994a04389fa4b058449c9224fa66873eddfc696db21bb5261dda01d`; each recovery-library file has its own native storage version 1.0. Equal bytes do not collapse the two source-version identities, and the publisher edition remains unconfirmed.

The recovered requirement slice contains the exact Standard 6 node, criteria 19 and 20, and actions 6.02 and 6.05, with code, kind, parent, edition, source capture, locator and link readback. Two optional text fields (`RequirementCode` and `ParentRequirementKey`) were added to the recovery requirements list because its prior schema could not preserve those source fields. The existing native requirement register was not changed. Two mappings remain `Proposed`; the corresponding applicability and outcome states remain `Unknown`. Forward traversal from Standard 6 to each criterion/action and reverse traversal from the PPG version 2.0 evidence row to both action keys were verified.

The first bounded record batch created the five requirement rows, then SharePoint rejected the first evidence-version row with HTTP 400. A fresh key/count reconciliation found exactly those five new rows and no evidence-version, mapping or assessment rows; nothing was blindly retried. After correcting the REST entity-property mapping for the hash field, six remaining rows were created and read back. The final state contains 11 newly created metadata rows plus the two file artifacts; no existing row was updated.

Page-size-one pagination reached the terminal page for all recovery collections: 7 requirement rows, 1 context, 3 evidence-version rows, 4 mappings, 4 assessments, 2 capture-version references and 5 artifact files. Stable keys were unique; exact source hashes and links read back; the pre-existing rows and human-edit sentinel were unchanged; unchanged replay performed zero create/update/delete requests. Anonymous requests to both recovered PPG files returned HTTP 403 with response bodies unread. This is not an authenticated restricted-principal test.

## Recovery limits and receipts

The additive recovery lists and artifact library inherit the same existing workbench site permissions. No access was broadened or changed, and this target is not an independent security boundary. Narrative history is a recreated native item history; SharePoint-assigned item IDs, timestamps, and version IDs naturally differ from the source row. Recovered content, stable identities, native version labels, links, and edit preservation were checked. The original NSQHS source capture and the PPG source versions were byte-verified in the recovery library. No authenticated restricted-principal probe was made. Full-corpus recovery, restricted-user recovery, and AC-16 human acceptance remain open.

Private exact-target prewrite, field/list schema, write response, item/version readback, reverse-query, pagination, byte-hash, and conflict receipts are under `.local/accreditation-native-links-v1-20261026/`, including `ppg-recovery-prewrite-snapshot-20261026.json`, `recovery-requirement-schema-addition-20261026.json`, `ppg-recovery-file-write-receipt-20261026.json`, `ppg-recovery-record-write-receipt-20261026.json`, and `ppg-recovery-final-verification-v2-20261026.json`. They contain tenant object identifiers and source metadata and are not committed.

## Full NSQHS corpus recovery preparation — 26 October

The retained source-verified manifest contains 533 nodes: 8 standards, 29
criteria, 151 actions, 336 lettered subclauses, and 9 nested list items. The
recovery target already contains 7 requirement keys from the bounded workflow;
an offline plan accounts for those and prepares 526 candidate rows while
preserving the original source locators and using the byte-verified recovered
capture for navigation. The recovery list schema does not yet carry six source
register fields (`FrameworkKey`, `PublisherCode`, `RequirementNodeKind`,
`PublicationKey`, `SourceSHA256`, and `SourceURL`), so those optional fields
are included in the conditional recovery-only schema proposal. Its
`RequirementNodeKind` choice retains all nine source-register values, including
`Nested list item`.

The exact-target preflight query returned HTTP 400 because it requested source
register fields absent from the recovery-list schema. This was a read-only
request; no recovery rows or fields were written. The offline candidate manifest
is not a native preflight or recovery receipt. Re-read the exact recovery schema,
rows, owner and permissions through the retained client before applying the
conditional schema diff or any batches. Detailed preparation is private in
`.local/accreditation-native-links-v1-20261026/nsqhs-full-corpus-recovery-plan-20261026.json`.

## Preflight renewal preparation — 26 October, 23:28 Brisbane

A read-only preflight script is prepared at
`.local/accreditation-native-links-v1-20261026/preflight-owned-full-nsqhs-recovery.mjs`.
It requires the pinned M365 CLI Toolkit connection and account, forces fresh
silent tokens for the exact SharePoint host and Graph, and checks the live
SharePoint Owners role, its nested Microsoft 365 group, and the pinned writer's
membership before reconciling the 533 source keys, recovery rows, schema,
versioning, and inherited permissions. The schema preflight checks compatibility
of any already-present proposed fields before permitting an additive diff. Review
found that recovery readback also needs to compare each pre-existing row's
recovered capture URL, source file version label, capture hash, and recovery-copy
URI, confirm that the indexed stable key is unique, and freshly verify the
recovered source PDF's bytes. The preflight now checks the copied PDF's native
storage version `1.0` separately from source version `2.0`, its length, PDF
signature, and SHA-256 before any schema or row writes. SharePoint URL fields
read back as `FieldUrlValue` objects, so the preflight normalizes their `Url`
before comparison. Any source or recovery field mismatch
makes it exit nonzero. Node syntax validation passed. Local checks confirm all
533 expected capture links have page anchors (48 distinct pages), candidate
rows partition the source manifest without duplicates, the pinned manifest
hash matches, and the recovery choice set matches the nine native
source-register options. The native preflight has not been executed. A guarded
writer is prepared at
`.local/accreditation-native-links-v1-20261026/restore-full-nsqhs-recovery.mjs`;
pass it the timestamped receipt path printed by the preflight. It requires a
fresh owner-qualified preflight and exact seven-key preimage, adds only the six
compatible optional fields, writes sequential 25-row batches, stops on
partial/uncertain writes, and includes exact final readback plus a zero-write
replay check. It has passed Node syntax validation only and has not been run
against SharePoint.

At the 26 October checkpoint, the browser authorization tab was requesting the correct
`[private tenant domain; see local receipt]` resource for the recovery site. Both sign-in handoff
requests timed out without a completion signal. The then-existing renewal process was
still live, and the tab remained at the account-selection page. Its callback has
not been verified in the CLI. No
exact-target Microsoft request or native write has been made during this renewal
attempt.
