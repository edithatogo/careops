# Artefact inventory and recovery instructions

> Current native recovery/reporting increment: [21 October qualification and restart procedure](recovery-qualification-20261021.md). Earlier sections retain their dated scope.

> Current workflow baseline: [versioned register and status reconciliation](workflow-documentation.md). Dated qualification sections below retain their original scope; read the current baseline before treating an earlier limitation as current.

Use the existing `config/workspace-manifest.json`. Its optional `management`
section adds capability-shared source paths, implementation lane, environment
alias, existing deployment route, private receipt roots, connection dependencies
and recovery section. It does not create a second operational registry, assign
business roles or replace private native bindings. The schema remains compatible
with older hosted manifests; this increment updates local source only.

The manifest now also registers previously implicit importer, monthly/status,
lifecycle and package-qualification flows, plus the delivered follow-up views,
document navigation, observation kit and publication controls. Current source
is distinct from the earlier hosted bundle/definition. No native manifest or
component was uploaded, redeployed or accepted from this inventory.

## Selected continuity review — 27 October 2026

The [completed RC-01–05 archive](../conductor/archive/ppg_records_continuity_20261018/index.md) and [review](../conductor/archive/ppg_records_continuity_20261018/review-20261027.md) retain the bounded technical recovery scope. Fifteen focused tests, actual local recovery/inventory and28 native GETs pass. Two case records and three recovery files preserve their evidence; both navigation views fully verify. All nine definitions/physical bindings remain exact; complete current references match the retained ALM post-inclusion snapshots, including logical names. Preserve that complete metadata during recovery. Do not drop it to force equality with an earlier receipt. No native restore was repeated; operational custody/support, tenant retention and universal recovery remain separate.

## Generate The Inventory

```sh
.venv/bin/python scripts/ppg_artefact_inventory.py \
  --output .local/recovery/inventory-1
```

The directory must be new. `inventory.json` contains every registered artefact's
owner lane, source/dependency/deployment/recovery references, source-file hashes,
private identity reference, runtime-state qualification and solution status.
Hashes describe current local capability-shared source, not deployed definitions,
record data, native versions or acceptance. Missing declared source paths fail;
unmanaged/new capabilities cannot silently inherit coverage. Source hashes are
rechecked before accepting the snapshot. Explicit files can be newly maintained;
directory coverage includes only Git-tracked files, excluding ignored builds.

Receipt scans are presence/hash samples of at most 200 JSON files per declared
private root, with truncation and missing roots explicit. Samples do not establish
receipt validity, completeness, freshness or native acceptance. Detailed reports
and native identifiers remain private. Do not upload the inventory as a public
manifest or copy credential-bearing exports into Git.

Native-flow solution membership remains **unknown** until the native owner reads
back the exact environment/solution/components. Other current resources are
SharePoint, Teams, documents, configuration or local tools and need separate
provisioning/recovery rather than inclusion in a solution. Connection references
are not credentials. The environment aliases and owner lanes are navigation to
existing private bindings; they do not establish a current principal or grant.
Local inventory does not require Dataverse renewal, a premium licence or a native
pipeline. Exact solution reconciliation remains ALM-03/ALM-05 native work.

## Recovery Preconditions

Use the affected manifest capability and recovery section. Preserve one native
writer per object. Record exact target, intended account/client, current definition,
state/version/ETag, output identity/hash, latest operation handle and available
recovery copy before any write. Existing source and receipt references are dated;
refresh the affected target through its qualified route. Do not copy tokens or
change app IDs around a denial. Renew only the authorised route when necessary
and coordinated; human password/MFA/consent stays with the user.

Ordinary supported recovery reads can use the existing M365 CLI raw-response route:

```sh
m365 request --method get --url "<exact authorised GET URL>" \
  --output json --filePath .local/recovery/current-readback.json
```

Keep detailed exports private and separately identify source configuration, native
definition, connection bindings/owners, records/attachments, output files and
operational acceptance. A source hash, flow export or Git bundle does not back up
all of them. There is no claimed backup service, RPO/RTO, Purview/retention guarantee
or automatic production rollback. A solution export does not contain operational
records or SharePoint files. Missing private exports/support ownership are specific
recovery gaps, not reasons to stop unrelated development.

## Local Tools

1. Preserve the exact source revision, required runtime and private inputs/outputs.
   A Git bundle contains committed refs; it excludes ignored `.local/`, untracked
   files, uncommitted edits and external records. Preserve those separately in
   approved private storage. Original pre-sanitisation history bundles are private
   recovery material and must not be published or restored into release refs.
2. Verify a clean recovery bundle and clone into a new directory. Do not reset or
   restore over the working checkout or someone else's edits:

```sh
mkdir -p .local/recovery
git bundle create .local/recovery/source.bundle --all
git bundle verify .local/recovery/source.bundle
git clone .local/recovery/source.bundle .local/recovery/recovered-source
```

The recovered clone's origin points to the local bundle; it is not a publication
destination. Keep actual publication under its existing private-destination gate.

3. Recreate/qualify the project runtime from the pin and run affected tests and
   repository checks. Reinstall local publication hooks through the existing
   installer; retain custom hooks. Restore private bindings by reference from
   approved storage, not through Git or a copied credential cache.
4. Re-run the selected manual tool with frozen input into a **new** output path.
   Compare input identity/period/version and actual output hashes. Preserve prior
   reports, edited packages and unapproved status. Source files alone do not prove
   parity with hosted tool ZIPs; reconcile current hosted bytes separately.

## Navigation

1. Export current page/view/form metadata, exact IDs and any human edits. Use the
   maintained guide/compiler for follow-up/document navigation, and the existing
   page owner for Start Here. Do not republish the entire page from an old snapshot.
2. Read before apply. Adopt exact matching titles/IDs; stop on duplicate titles or
   unexpected query/format/field drift. Restore only the affected owned presentation
   after comparing its source, original snapshot and current native state.
3. Preserve default views, unrelated controls/tabs, item history and permissions.
   Use the retained default view as the immediate navigation fallback. Reconcile
   an uncertain create/save with GET before retry; suppress unsafe mutation retries
   and redirects. Do not delete/recreate Lists to recover a view.
4. Verify exact metadata, query results, targets and repeat without duplicates.
   Rendering, filtered navigation and ordinary-user access remain separate checks.
   The two recent navigation guides include reusable CLI readback commands.

## SharePoint Records

1. Read current item/file identity, native versions, fields, attachments, access,
   checkout owner and document links. A current export does not reconstruct all
   historical versions/attachments. Retain source/local/decision field ownership.
2. Select an evidenced native version/export for a **copied fictional target**
   first. Never restore an issued or human-edited original to test recovery.
   A supported native restore can create another version and may trigger consumers;
   enumerate those effects and required permissions for that exact operation.
3. Recover into a distinct target, verify stable identity mapping, actual bytes,
   hashes, recorded version and links. Preserve original history and ambiguous
   evidence. Do not infer approval/currency from a recovered file or restore date.
4. Only the existing writer may perform later authorised live recovery with its
   qualified ETag/checkout/no-overwrite route. A successful local fixture does not
   establish SharePoint native restore behaviour or site-wide disaster recovery.

## Source Sync

1. Retain source/committed baseline identities, raw snapshot and contract hashes,
   checkpoint, latest attempt/run handle and actual target readback. The central
   register stays read-only; never edit it or rewrite identity history for recovery.
2. Classify failure/expiry/uncertain effects once. Inspect the same running operation
   before restarting. The sole importer reconciles actual source-only changes and
   resumes its guarded package; preserve case fields, human edits and retained
   absences. Do not reset a checkpoint to hide partial writes or force a full import.
3. An identity conflict remains an evidenced operator decision, recorded through
   the existing contract. Do not invent identities or retire missing records.
4. Verify source/local separation, complete readback, replay behaviour and committed
   checkpoint before success. Retain the previous accepted schedule/state and
   connection owner; no new auth profile/service account is a recovery prerequisite.

## Scheduled Reports

1. Identify the accepted monthly/status flow, trigger/timezone, definition,
   connection references/owners and current runtime/last occurrence. Local code or
   a prior manual run does not prove an unattended occurrence.
2. Reconcile a failed run's exact input period/baseline and output/receipt before
   retry. Do not duplicate schedules, notifications or same-period output. A newer
   source-check receipt does not imply a successful source reconciliation.
3. Recover an affected definition/output only through its owner and qualified
   no-overwrite/replay route. Preserve previous snapshots, current edits and the
   recorded schedule. Confirm actual output links/hashes and a zero-write replay;
   separately observe the next real scheduled occurrence when required.

## Native Pilots

1. Preserve the exact accepted flow definition and state, environment, connection
   references and current private run/output receipts. Native Word, Autofill and
   package/lifecycle qualification have separate owners and bounds. Old Off/Stopped
   receipts do not prove today's state; read the exact target before recovery.
2. For an uncertain create/update/check-in, inspect the same target and handle.
   Do not blindly rerun, delete an output, discard a checkout or import an old
   solution over current work. Preserve current human edits and exact bindings.
3. Use existing guard/replay/recovery instructions in the capability's source guide.
   Stop only the failing component. Do not promote a candidate or enable a trigger
   merely to make an inventory/recovery check green. Keep the accepted Off/Stopped
   state where applicable; no production licence or real-content authority follows
   from a Developer/fictional pilot.
4. Verify definition/state/owner/bindings, native run effects and downloaded output
   bytes independently. Repeating a recovered package/receipt must not create
   duplicates. Actual solution export/import and data consequences need separate
   exact-target qualification; an older import is not a universal rollback.

## Archive

1. Preserve separately captured bytes, capture SHA-256/source occurrences,
   established DocumentUID, source edition and unresolved conflict evidence. Do not
   merge by filename/title or equate native import time/version with source edition.
2. Reuse the existing archive index, native-version receipts and original manifests.
   Earlier proof shows a disposable three-version fixture with unchanged bytes;
   later receipts preserve 657 capture hashes (637 documents/20 pages), zero real
   family histories at that dated checkpoint. The original-media gap was subsequently
   resolved by the [23October archive reconciliation](archive-reconciliation-closeout-20261023.md):659 accepted captures, with later additions retaining their own scope. These are dated retained proofs, not a new byte audit or native restore test.
3. Test export recovery into a separate copied target. Never restore over a capture,
   silently clear a conflict, overwrite a family history or repeat known recovery
   uploads. The archive/edition writer owns any later bounded native action.
4. Read back identity/hash/link/version and source authority distinctions. Original
   ZIP/WARC accounting is qualified within its23October scope; real-family recovery remains separately scoped. Captured
   source/currency fields do not establish retention compliance or operative policy.

## Copied Fictional Recovery Exercise

```sh
.venv/bin/python scripts/ppg_artefact_inventory.py --exercise-recovery \
  --output .local/recovery/fictional-exercise-1
```

The fixed `templates/recovery/` fixture contains fictional identity/source references,
a reference and two draft revisions with recorded hashes. The command exports
copies, retains an edited current original, and recovers the earlier draft into
another new directory. It reads back identity, relative links and actual hashes,
checks both original/source preservation and emits `recovery-receipt.json`.
Existing outputs and symlink/escaping fixture paths are refused. There is no input
for a native URL or an operational restore target. This qualifies local copied
export recovery only; it is not an executed native restore or a backup policy.

The selected local ALM-03 and RC-04/05 inventory/runbook slice is usable. Exact
solution membership/exports, current connection-principal qualification, native
copied-record recovery and operational support acceptance remain separate work.
No licence, permission, retention, flow state, source or document changes occur.

## Review intelligence standards records

The five versioned Lists, schema/provisioning source, seed evidence and private binding locations are inventoried in [standards register recovery](standards-registers.md). They are outside Power Platform solution packaging. Full native copied-record recovery and acceptance validation remain open under ALM-08.

The four role/assignment/appointment/handover Lists and manual dated projection are inventoried in [role succession](role-succession.md). Preserve historical actors and appointment rows; native transfer application and copied recovery remain open.

The [manual review preparation](manual-review-preparation.md) retains frozen
inputs, complete catalogue accounting, annotation history and a pack hash in a
new private directory. Retry refuses existing output, preserving human edits.
Native pack storage is now qualified through the installed M365 CLI, with four
matching downloaded hashes and unchanged identity/version on zero-create replay.
This does not establish clinical review, native copied restore or policy issuance.

Preparation revision2 adds historical source-candidate provenance and original/derivative inventories. Preserve the containing message and attachment stream identities/hashes; recover derivatives only into new locations. Never replace the requested catalogue edition with an older candidate during restore. Native revision1 remains preserved.

The two [review criteria and decision-option registers](review-criteria-register.md) have versioned unique keys, native history, schemas and draft definition seeds. Preserve definition versions/hashes; native copied restore remains open. They are not Power Platform solution components.

The [retained-text comparison screen](review-comparison-screen.md) adds a frozen catalogue ledger, original/text hashes, passage offsets, extraction coverage and historical-edition reference leads. Preserve source originals and existing preparation revisions. Restore to a new output directory and compare hash receipts before selecting a recovered revision. Full semantic review remains open.

The [structured content register](structured-content-capture.md) adds source-element/reviewer-field separation, a proposed module dictionary and exact-byte ZIP preservation after native Word upload changed bytes. Preserve all source/reviewer history and section lineage. SharePoint List/library artefacts remain outside Power Platform solution packaging; bindings and detailed native proofs stay private.

### Historical passage-findings companion

`scripts/ppg_passage_findings.py` and [recovery instructions](passage-backed-review-findings.md)
produce a new, held companion containing the complete preparation and draft
suggestions bound to inspected-source hashes and exact quotations. Private inputs,
source archive, generated pack and native download receipts remain together in the
review-intelligence evidence area. Regenerate into a new directory; reconcile
human edits and current-edition differences before incorporation. This adds no
flow, solution component, clinical decision or notification. Native storage and
restoration require their own receipts.

The standards action supplement and payload builder are inventoried in
[standards register recovery](standards-registers.md). Retain the checked official
PDF and private mapping passages with seed/readback/replay receipts. Preserve
native reviewed/rejected decisions on replay: differing rows stop, never overwrite.

Passage-finding annotation payloads are prepared by
`scripts/ppg_findings_annotations.py`; native item identities, complete version
exports and carry-forward proof remain private. [Annotation recovery](review-annotations.md)
describes create-only reconciliation and preservation of human dispositions.
The successor historical pack includes the three unresolved annotations and
proposed standards mappings without replacing earlier evidence.

`ppg_relationship_context.py`, native relationship payloads/exports and the
version-bound reference ledger are covered by
[relationship recovery](document-relationship-review.md). Keep unresolved target
leads with the graph context. Supersession history and governing dependencies
remain distinct; proposed links never become accepted through regeneration.

**PPG Responsibility Snapshots** is an integration-owned, versioned derived List
with twelve fields, two views and deterministic per-run/assignment keys.
`config/responsibility-snapshots-register.json` and
`scripts/ppg_responsibility_snapshots.py` define the portable contract. Private
`reviewIntelligence.roleSnapshots` bindings, complete source exports, manifests,
native readback/replay and source-preservation receipts support
[role snapshot recovery](role-succession.md). It does not replace role/appointment
records or apply transfers; copied restoration remains open.

The responsibility bundle's selective property adoption reuses existing Title,
Description and Capture SHA-256 only. The portable mapping helper is
`scripts/ppg_projection_library_metadata.py`. Exact schema/entity-name readback,
encoded Description reconciliation, native-version preimage, body identity and
zero-write replay are retained privately. Follow [role recovery](role-succession.md);
restore metadata only with a freshly checked item ETag and original values.

The NSQHS surveillance extension stores the selected source register, comparison,
quiet proposal report and original source-capture archive in the existing evidence
library. `config/review-intelligence/surveillance-sources-v1.json` and
`scripts/ppg_surveillance_annotations.py` are the portable definitions. Keep actual
mappings/annotation keys, HTTP receipts, raw bytes, snapshot receipts and native
readback/replay private. [Surveillance recovery](source-surveillance.md) preserves
failed/redirected attempts and does not promote baselines or notify owners.

Use the retained deployment edition for the dated conversion, rendering, output recovery and native rollout receipts. Select a supported recovery route from the inventory above. Verify original and restored hashes, independently inspect generated output and record any feature loss before returning it to use.


## Retained deployment evidence

<a id="read-only-alm-inventory-qualification--22-october-2026"></a>

The dated installation record and exact selected-row receipts are retained with the deployment evidence. Follow this plan for the reusable contract and task sequence.
