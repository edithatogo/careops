# NSQHS native requirement register population

> Historical technical evidence: observations, test results, permissions and task-state language below refer to their dated checkpoints. Later owner-only technical results supersede earlier partial-status statements; current delivery status is recorded in the [accreditation plan](../conductor/tracks/ppg_accreditation_evidence_20261024/plan.md). Other-person testing belongs to the roadmap. These records do not establish current clinical authority or production acceptance. Exact original text and operational bindings are preserved in owner-local evidence.

**Status:** AC-05 requirement storage, links and query qualification complete for the pinned May 2021 second edition. This is a native register milestone, not an accreditation or evidence-assessment acceptance.

## Target and source

The exact target was the SharePoint list **PPG Standard Requirements** on the existing workbench site. Fresh ownership reads confirmed the assigned owner and current signed-in account before writes; exact account, list, site and field identities remain in the private prewrite/readback receipts.

The source ledger was `OWNER_LOCAL_EVIDENCE` (SHA-256 `038a30e410435262d4e80e2705dd6c3e50201c0dab65c0adb5f8ac6d38f91622`). The retained SharePoint PDF capture was re-read as 2,794,382 bytes and SHA-256 `f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`. Normative prose remains in that retained PDF; this migration writes identifiers, publisher codes, source locators and summaries already present in the register, not copied source text.

The expected register contains 533 source-verified nodes: 8 standards, 29 criteria, 151 actions, 336 lettered subclauses and 9 nested list items. The three other pre-existing list items are outside this edition and were retained unchanged.

## Preserved state and native changes

Before register-row writes, the complete 162-item list export was saved at `OWNER_LOCAL_EVIDENCE`. Its canonical row SHA-256 is `59221a6c04213f042191244f96878b876538614015c6e5dbd8a435646c7a8c2b`; it matches the earlier exact schema preimage. A second direct REST snapshot captured the item ETags. Immediately before population, the list still had 162 rows and every pre-existing key, title, summary, code, kind, framework binding, source value, creator and GUID matched the pre-change export.

The additive schema now has:

- `SourceCaptureLink`, optional URL column, internal name `SourceCaptureLink` (field ID `[private native identifier; see the .local receipt]`), on the requirement list;
- `RequirementRegisterLink`, optional URL column, internal name `RequirementRegisterLink` (field ID `[private native identifier; see the .local receipt]`), on the evidence library;
- `Nested list item` added to the existing `RequirementNodeKind` choices; and
- indexes on `ParentRequirementKey`, `EditionKey`, `CaptureKey` and `RequirementNodeKind`.

No default views or permissions were changed. The two URL columns are available on their default content types. The source capture item links back to the existing **All Items** view filtered by the exact `CaptureKey`.

The first attempt to add `SourceCaptureLink` produced a generated internal name based on its display title. Before any register rows were changed, the exact field was checked as deletable and blank on all 162 rows, removed, and recreated with SharePoint's internal-name-hint option. Exact field readback then confirmed `InternalName=SourceCaptureLink`. This correction left no row data behind.

## Population and replay

The 374 new criterion, subclause and nested-item rows were written in 15 bounded M365 CLI batches (14 batches of 25 and one of 24). Each batch was create-only: its requirement keys were checked absent before posting, the single `$batch` request was guarded against repeat transport, and all submitted rows were read back before proceeding. The 159 existing standard/action rows were enriched and actions reparented using one exact fresh item ETag and `If-Match` per row. Writes did not change `Title`, `RequirementText`, `RequirementKey`, `RequirementCode`, `RequirementKind`, `FrameworkKey`, creator, creation time or GUID. A changed preimage would have stopped that row.

The post-write full REST comparison has 536 total list rows, all 533 expected keys present, 536 unique keys, zero duplicate keys and zero field mismatches. For all 533 expected rows it compared title, key, framework, code, kind, parent, publisher code, node kind, publication, edition, capture, PDF hash, source URL, exact source locator and URL/description for `SourceCaptureLink`. All 159 pre-existing NSQHS records retained their protected values; the three non-target rows retained their original values and versions.

The 159 existing NSQHS records advanced from 1.0 to 2.0 under list versioning; the 374 new records are 1.0. The standard-1 item history readback shows both 1.0 and 2.0. The capture-file history retains its 1.0 binary version; its current metadata item is 2.0 after adding the reverse link. The file remains 2,794,382 bytes and its post-link downloaded SHA-256 still equals the pinned capture hash.

An exact replay of all 15 create slices read each submitted key and reported all 374 rows already exact: **zero POSTs, zero new items, zero duplicate keys**; the list count remained 536. The per-row ETag updates each have a successful post-write readback receipt in `OWNER_LOCAL_EVIDENCE`.

## Navigation, query and access checks

All 533 rows now have the same exact publication, edition, capture key and source SHA-256 and a precise source locator. Their capture links point to the retained same-site PDF with the source page fragment and a short page label. The standard-1 sample was checked through the hierarchy: standard → criterion → action 1.01 → its subclause; a nested-list sample was also checked. The SharePoint item details exposed the standard's capture-link field, and the direct same-site capture URL opened in the signed-in browser at `#page=8`. The PDF preview surface in that browser rendered blank; the authenticated CLI file readback independently verified the complete bytes and hash.

The reverse URL stored on capture native item ID [private receipt] is the existing All Items view filtered by `CaptureKey`. In the signed-in browser, the exact URL rendered **PPG Standard Requirements** and showed the applied capture-key filter. The CLI's direct request to the rendered HTML page returned 401, so browser session readback was used for that UI check. The underlying indexed REST `CaptureKey` query returned the complete expected node set.

Indexed query results were paginated at 100 rows and reconciled by complete key sets, not just counts:

| Query | Rows | Pages | Exact expected key set |
|---|---:|---:|---|
| `EditionKey` | 533 | 6 | Yes |
| `CaptureKey` | 533 | 6 | Yes |
| Standard | 8 | 1 | Yes |
| Criterion | 29 | 1 | Yes |
| Action | 151 | 2 | Yes |
| Subclause | 336 | 4 | Yes |
| Nested list item | 9 | 1 | Yes |
| Parent of standard 1 | 4 | 1 | Yes |
| Parent of criterion 01 | 6 | 1 | Yes |
| Parent of action 1.01 | 7 | 1 | Yes |
| Parent of a nested-list sample | 7 | 1 | Yes |

Every capture link and the reverse register link stays on the same Queensland Health SharePoint site; no anonymous link, sharing token, or permission change was introduced. The retained capture's role assignments were identical before and after the reverse-link write. The list and evidence library retain their existing versioning and inherited access settings.

The evidence library's `ItemCount` moved from 4,564 at the pre-change read to 4,567 at final read. A fresh recent-items query identified the three intervening entries as a separate QW3 run's `qw3-run-…json`, `qw3-raw-…json` and `qw3-working-…xlsb` outputs (items 4687–4689, created 08:18:32–34Z); their names, IDs and timestamps do not match this register migration. They and the concurrently modified `qw3-source-state.json` item were left untouched. The target capture remained native item ID [private receipt] with the same file GUID and bytes.

## Evidence files and scope boundary

Private, exact-target exports, field readbacks, conditional diff, CSV batches, update receipts, replay log, paginated query receipts, capture bytes, file history and permission readbacks are in `OWNER_LOCAL_EVIDENCE`. The conditional diff is `conditional-diff-v1.json`; its original 162-item preimage remains preserved.

AC-05 is complete for the NSQHS requirement register and its source navigation. The scoped review-context, evidence-version and assessment workflow remains AC-06 work; no review or assessment records, human acceptance, clinical applicability decision, or accreditation readiness claim is made here.
