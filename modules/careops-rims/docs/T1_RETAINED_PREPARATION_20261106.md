# T1 retained preparation — 6 November 2026

Completed bounded offline preparation under existing T11/G9 and G5 ownership.
The [resource plan](REMAINING_WORK_RESOURCE_ALIGNMENT_20261106.md) now dispatches
by readiness, then tool. This packet is not native admission or recovery closure.
No network call, credential change, native mutation, send or schedule change.
**RMD-05 remains pending the natural 1 December occurrence.**

## WHO / Studies preparation

Reused the accepted WHO admission plans and retained native item readback, using
repo-local Python 3.15.1 and the existing WHO validator. The independently
retained CSV hash, manifest, all 13 distinct primary keys and all 58 fields agree.
Native empty RelatedID is null in the receipt; only that established empty-value
representation is normalised. The initial strict comparison exposed this and
was corrected to the existing accepted contract, not a changed source value.

Prepared a private 13-row source-key crosswalk and complete 58-field inventory:

| Source data | Existing destination / preparation | Remaining dependency |
|---|---|---|
| 11 ACTRN primary identifiers | WHO-scoped observations; candidate `anzctr:` keys derived by exact identifier | Verify existence and exact retained ANZCTR target payload before admission. |
| Two NCT primary identifiers | WHO-scoped observations; candidate `clinicaltrials.gov:` keys derived by exact identifier | Verify existence and exact retained ClinicalTrials target payload before admission. |
| All 58 CSV fields | Existing SourceProjectionJSON.record, with field-level nonempty counts | No automatic canonical overwrite; preserve source values and dates. |
| Secondary ID, other records and bridge flags/type | Raw values retained alongside candidate keys | All 13 rows contain secondary text, but none yields an exact ACTRN/NCT token under the bounded recogniser. This is not evidence of absent secondary registrations. |
| Portal coverage | 13 primary representatives / 14 reported registrations | Complete secondary-registration/bridge material and custom-query forwarding remain unqualified. |

The crosswalk verifies namespace derivation, not target identity or canonical
membership. Zero confirmed matches, merges or relationships are claimed. Existing
study reader contracts route ANZCTR and ClinicalTrials separately; WHO observation
rows must not be passed to the ClinicalTrials JSON parser. No title/fuzzy matching
was used. Preserve default display, existing exclusions and candidate/confirmed
separation when later admission is selected.

Private outputs: `private/ops/t1-preparation-20261106/` contains `prepare.py`,
`input-manifest.json`, `who-study-crosswalk.json`, `who-field-inventory.json` and
`summary.json`. The manifest hashes every consumed plan/receipt and relevant
source contract. These files contain source evidence and remain ignored. No
unnecessary new application helper or permanent platform resource was created.

## G5 recovery dependency packet

| Scope | Reused accepted evidence | Exact missing evidence / next executable packet |
|---|---|---|
| Original publication writer | [Original recovery reconciliation](../conductor/tracks/E01_flow_automation/writer-runtime-recovery-20261022.md): controlled mid-write replay, protected rows/exports and restored definition | Do not repeat it. Original SharePoint connector ACL denial still needs an authorised exact target/fault scope and its actual connector response; policy denial is not a substitute. |
| Historical grant removal | [G03 review](../conductor/tracks/G03_grants_sharepoint/reconciliation-review-20261103.md): item creation and later absence, bounded fixture restoration | Retained authorised audit/deletion evidence identifying actor, time, method and recoverability. Do not recreate item 8 or repeat the unchanged audit probe. |
| H04 isolated durable replay | [G8/G5 receipts](G8_G5_RECEIPT_RECONCILIATION_20261105.md): four-row replay and intentional duplicate refusal | Exact isolated baseline, controlled interruption point and restored full row/field comparison. Controlled_stop was skipped; existing successes cannot close this. |
| H04 isolated storage | Same retained receipt: eleven fixture rows and last action GET | Owner-bound fixture inventory/preimage and selected cleanup/inverse with native readback. No deletion in T1. |
| Whole-engine/import handover | [Full GrantConnect reconciliation](GRANTCONNECT_FULL_RECONCILIATION_20261105.md) and [reader refresh](GRANTCONNECT_HISTORY_READER_REFRESH_20261105.md) | Reuse accepted key/field/hash coverage. Broader engine/removal/restoration outcomes remain separate; avoid reopening completed import/reader reconciliation. |

This table is the recovery packet: accepted anchor, unresolved outcome and exact
unblock condition per target. No tenant permissions are newly asserted and no
mutation-ready historical deletion or ACL-change command is generated.

## CareOps source/contract preparation

Reuse the retained catalogue inspection in the resource plan; no repeat live
catalogue discovery or parent pin changes. The mapping is explicit:

| Existing RIMS authority | CareOps contract concept | Treatment |
|---|---|---|
| SourceKey, source payload hash and archive pointer | Source/provenance reference | Preserve namespaces; keep raw/private records in existing governed storage. |
| Existing operation/run and occurrence IDs | Correlation / activity identity | Reference retained IDs; do not generate a duplicate event store. |
| Native result and observation timestamp | Outcome / timestamp | Preserve event versus observation time; local preparation is not native success. |
| Existing actor/policy/review record | Actor role / decision reference | No identity or approval inference from source presence. |
| Existing document revision and chosen template version | Template/output version | Bind when document scope is selected; no new template now. |
| Existing unresolved status and dependency | Escalation state | Record once; reopen only on changed input or explicit selection. |

CareOps RIMS source promotion and optional Approve/Process adapters remain
separate from private implementation/native evidence. Existing RIMS registers
remain authoritative; no new approval list, event store, flow or adapter.

## Completion boundary

T1's currently available bounded preparation is complete. G9 still requires
exact target-study evidence and missing source coverage; G5 retains the specific
native/input dependencies above. The 15 primary / 11 additional open rows are
unchanged. Further work selects a genuinely ready packet rather than treating
common tooling as permission or repeating unchanged blocked checks.

## Focused validation

Frozen input hashes, 13 unique unconfirmed candidate keys, all 58 inventory
fields and packet links pass. Project validation passes 446 checks; Git whitespace
checks pass. Runtime suites and accepted native recovery were not repeated for
this offline/documentation packet. An output hash manifest is retained privately.

## T1 completion audit

The selected T1 tranche requires offline G9 WHO/Studies preparation, CareOps
source/contract mapping and dependency-ready G5 recovery packet preparation,
finishing with explicit source/target mappings and unresolved gaps. These are
preparation deliverables; subsequent native acceptance belongs to other packets.

| Requirement | Inspected evidence | Result |
|---|---|---|
| Retained G9 source/target mapping | Private 13-row WHO crosswalk, 58-field inventory and existing source reader contract; namespace-only candidates explicitly labelled | Complete; missing target/secondary evidence recorded, no canonical match inferred. |
| G5 recovery preparation | Five-scope dependency table above with accepted receipt links and exact missing evidence | Complete; native fault/removal/restoration work remains in T2. |
| CareOps source/contract mapping | Six-field/concept table above and retained catalogue mapping in the resource plan | Complete; live adapter remains unselected. |
| Input/output integrity | All 19 input-manifest entries and six output-manifest entries independently rehashed during closeout | Pass; source and retained output bytes unchanged. |
| Repository/Conductor reconciliation | Current index, tracks, remaining register, workflow, handoff and resource plan point to this packet; T1 dispatch marked complete | Complete within this isolated lane; main integration retains its existing owner. |
| Permissions and operating invariants | Offline-only preparation script and owned Git diff; no native commands or schedule mutations | Preserved; RMD-05 pending 1 December. |

The previous implementation turn produced the committed preparation artefacts
(progress). This closeout verifies their current bytes and resolves stale T1
dispatch wording. The defined T1 preparation tranche is complete; no open G9/G5
runtime requirement is closed by this audit.
