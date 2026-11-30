# Native NSQHS official guidance references — 26 October 2026

## Scope and target

Added a new standard SharePoint list, **PPG Accreditation Guidance References**
(`[private native identifier; see the .local receipt]`), to connect the already captured
official guidance PDFs to the pinned May 2021 NSQHS action register. This list
stores navigation identities and page locators only. It adds no normative
requirement, local evidence expectation, applicability judgement, sufficiency
decision, or accreditation outcome.

The list inherits the existing workbench site's existing permissions
(`HasUniqueRoleAssignments=false`). No role, permission, or sharing change was
made. The assigned CLI writer was freshly confirmed as an Owner of the site's
nested Microsoft 365 Owners group. The source requirements and publication
records were read before writing and left unchanged.

The additive list has versioning enabled, a 50,000 major-version limit, no
attachments, no moderation, and no Quick Launch entry. Its default
`EnableRequestSignOff=true` setting remains enabled; no sign-off was requested
or run. Custom fields use indexed unique `GuidanceReferenceKey`, indexed
`RequirementKey`, `PublicationKey`, and `CaptureKey`, and native lookups to
`PPG Standard Requirements.RequirementKey` and
`PPG External Publications.RecordKey`. The row also stores the exact capture
SHA-256, source PDF page/printed-page locator, `publisher-code-only` relation
basis, and `EvidenceIsMandatory=false`. Fresh field readback confirmed required
and index settings, lookup target IDs and key fields, the one allowed relation
choice, and the false Boolean default.

## Population and checks

The list contains 167 unique references: 148 to the workbook capture (native
source native IDs in the private receipt) and 19 to the addendum capture (native
source native IDs in the private receipt). The two source captures each retain
version 1.0 and their separately recorded SHA-256. Sixteen action codes have
both references. The 151 requirement lookup keys, two capture lookup keys,
hashes, source identities, and page locators were checked against fresh CLI
reads before the writes.

Writes used bounded M365 CLI batches with a fresh read-before-create check on
the stable key, followed by exact field and lookup readback. One initial
comparison exposed a representation difference: the CLI form takes the Boolean
as text while SharePoint returns `false` as a JSON Boolean. The saved data was
re-read and verified after normalizing that representation; there were no
conflicting values or duplicate keys. Subsequent batches used that normalized
comparison. Final pagination returned 25 rows on each of pages 0–5, 17 on page
6, and an empty page 7. All 167 expected stable keys were present exactly once;
all expected fields, both lookup IDs, hashes, and locators matched.

Indexed reverse queries returned 148 rows from the workbook capture key and
19 from the addendum capture key. Requirement-key queries returned 1 row for
1.01, 2 for 3.01, and 1 each for 3.17, 7.01, and 8.13. Each row's requirement
lookup identifies the exact May 2021 requirement record; its capture lookup
identifies the exact captured source record, while the stored page locator
opens the relevant PDF location. This qualifies native record navigation and
indexed queries at the 167-row pilot scale.

An unchanged replay compared every planned stable key and field against a
fresh list read. It created 0 rows, skipped 167 exact existing rows, found no
duplicates or conflicts, and preserved each item's ID and Modified timestamp.
The replay did not update existing items. Source PDFs and existing source,
requirement, narrative, and improvement records were not rewritten.

## Boundaries and private receipts

The links are available under the site's inherited permissions. No restricted
principal was used, so denial behavior and protected-title/snippet suppression
were not independently exercised. This is a native navigation pilot, not proof
of access isolation for a restricted identity, recovery in a separate security
boundary, or organisation-wide acceptance. The official workbook's examples
remain optional; a source-backed local service expectation and accountable
operational owner are still missing, so AC-10 remains partial.

Exact list, field, owner, source, per-batch, pagination, reverse-query, and
replay receipts are retained in the ignored private directory
`.local/accreditation-guidance-native-20261026/`. The generated locator contract
is [`config/accreditation-guidance-locators-v1.json`](../config/accreditation-guidance-locators-v1.json);
the additive list schema is
[`config/accreditation-native-guidance-references-v1.json`](../config/accreditation-native-guidance-references-v1.json).

## Build-tool review fix — 27 October 2026

Review of `scripts/build_accreditation_guidance_locator_map.py` found that
duplicate action-code rows in an extracted guidance table of contents or
normative input could be silently reduced to one row, the normative input was
not pinned to the expected edition/hash/completeness state, and the output
write could replace an existing reviewed map. The builder now validates the
exact May 2021 source identity and completeness flags, all 151 expected action
codes, forward/reverse key and segment-hash agreement, rejects duplicate
guidance pointers, and creates output files exclusively. Seven focused
regression tests cover these boundaries. The retained 151-action source audit
passed the new checks. The saved 167-reference native map was not regenerated
or rewritten by this change; native records and source captures remain as
qualified above.

## Later scope update — 28 October 2026

AC-10 subsequently achieved the recorded owner-only fictional technical scope. The local service expectation and institutional authority described above remain unresolved; that technical acceptance does not establish either. Other-person participation is optional roadmap work.
