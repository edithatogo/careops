# Phase 1 — binding confirmation and remaining blockers

6 November 2026. Read-only confirmation and agent review completed for the targets below. Phase 1 remains partial: current bindings are established, but source integration admission and the catalogue write route are not qualified. No standard upload, record/schema change, permission change or flow action occurred.

## Confirmed live bindings

The internal browser loaded the original Clinical Leadership workspace after selection of the retained Queensland Health account. No password, MFA, new consent, alternate identity, token transfer or CLI authentication renewal was used. Exact native IDs, URLs, internal-name/type observations and limitations are retained privately in [the binding receipt](../../../.local/clinical-registries-20261106/bindings/native-bindings.json).

| Original target | Confirmed current binding / consequence |
| --- | --- |
| PPG External Publications | 3,278 records; 16 non-audit columns; RecordKey is required/unique. Versioning enabled, 50 retained versions, content approval disabled. Inherits parent permissions. Reuse PublicationKey/EditionKey and existing RecordJSON/capture convention. |
| PPG Framework Editions | Nine non-audit columns including actual `Scheme_x0020_configuration` Note field. Reuse existing framework identity; no need to invent a new scheme store. |
| PPG Standard Requirements | Sixteen non-audit columns including publisher/source keys, capture/hash and `SourceCaptureLink`. RequirementCode is optional. Actual `RequirementNodeKind` supports Standard, Criterion, Action group, Action, Subclause, Qualifier, Note, Quality statement and Nested list item; fill-in disabled. Reuse these fields rather than reprovisioning a stale proposed schema. |
| PPG Standards Mappings | Ten non-audit columns including ReviewContextKey and EvidenceVersionKey already exist. Preserve legacy DocumentUID/DocumentVersion and confirm their constraints before writing non-document mappings. |
| PPG Review Contexts | Eight non-audit columns, including ScopeKey, description, purpose and period/state. Use this explicit scope bridge. |
| PPG Evidence Versions | Nine non-audit columns; actual hash internal name is `_x0053_HA256`. Source-system/key/exact-version/URI and ObservedAt exist. Do not query the display name as an assumed internal name. |
| PPG Requirement Assessments | Eight non-audit columns; scope resolves through ReviewContextKey, not a direct ScopeKey column. List inherits parent permissions. |
| PPG Review Evidence | Original library visible in live site contents, with 5,974 items. Exact original URL retained privately; upload permissions, library field metadata and changed-file behavior were not qualified. |

Column types/internal names came from live List Settings and field-edit link parameters; selected constraints came from unchanged field/version settings. Blank required-column indicators were not interpreted as optional. Uninspected constraints, defaults and field IDs remain unknown. Read access and visible editing controls are not proof of operation-specific write authority.

## Inventory and compatible addition decision

Site Contents was reconciled across virtualised segments: all indices 0–192, 193 distinct entries, no missing index. This is a permission-trimmed inventory of one site only. It does not establish absence of registry data elsewhere in CHHHS, within documents or under a different name.

The PPG Dataset Catalogue has 166 entries and columns describing DatasetScope, DatasetKind, DatasetUrl, ProductKey and VersionHistory. Its observed entries include installed PPG artefacts. It can supply navigation/reference metadata; it is not established as the authority for registry identity and local participation episodes.

The compatible proposal remains two domain entities, Registry and Participation, with explicit RegistryKey/ParticipationKey and a context-to-ScopeKey bridge. Exact list creation/name/schema remains Phase 4 work after a selected pre-create existence check. Reuse the seven original targets above for standards/evidence; no new generic graph, duplicate standards catalogue or registry-as-DocumentUID mapping is proposed.

Original lists and suffixed Product install copies coexist in the same site. Bind the unsuffixed originals; do not infer that a same-site installation copy is the operational destination. Keep installation/recovery datasets distinct.

## Source and native ownership

CareOps source HEAD is `59790792356c57e9d9e1eb3ab76e4d13d9bab9eb`; private PPG operational-context HEAD is `d7695525bb146fafdb8354cd907562df49ad3fda`. Their shared checkouts contain unrelated work. The existing PPG source/assessment chat remains active; no shared index/source integration or native writing scope was taken over.

This chat owns only its isolated planning track, handoff/registry appendices and private binding evidence. The existing integrator must admit source changes into current CareOps module paths. Private source bindings, journals and authentication stay in their current stores. No change to module pins, source remotes or native assignment was made.

## Actual blocker and next operation

Continuation: [selected create-only operation and integrator response](phase1-qualification.md). Canonical routing is now confirmed; admission is deferred to a post-PR 276 branch. Native effects inspection is partial and does not clear the write hold.

The existing external-catalogue CLI accepts only plan/export. Its native transport rejects non-GET calls. A local persist-mode guard check returned `NATIVE_WRITE_QUALIFICATION_REQUIRED` before configuration, authentication or journal access, with zero native requests and no output/journal created. The hold explicitly concerns notification effects and conditional formatter/preimage behavior. It remains intact.

This is an operation-specific adapter qualification hold, not evidence that the account lacks all SharePoint write permissions. Browser read success does not clear it. No different client, direct helper invocation or UI write was used to bypass the hold.

Before Phase 2 persistence, the existing owner/integrator must resolve the exact selected catalogue operation's guard through a scoped implementation/effects review with conditional preimages and native readback, or explicitly select another reviewed operation consistent with the hold. Do not disable the hold merely to proceed. Independently, catalogue matching for this CQR source and exact capture-library operation qualification remain unperformed; no new source identity or uploaded capture is claimed.

## Review result

[Phase 1 review](phase1-review.md). Fixes applied: original-versus-installation target disambiguation; actual native field names and optional publisher-code/node-kind reuse; honest separation of readable bindings from write qualification and shared source admission. Overall track remains in progress; later phases remain unstarted.

## Current continuation after canonical admission and storage recovery

The earlier source-base/admission observations above are historical. Canonical plan admission completed through protected PR 278 at `bab06fb6`; main candidate run `42163026074` and all required checks passed. System storage now has 13 GiB free, so ENOSPC is no longer the current blocker. The PPG owner recorded an exact original catalogue GET confirming its configured identity/title, versioning and 3,278 items. This establishes readable binding only.

Independent review found that canonical `native.mjs` lacked the private adapter's CLI/transport holds. Local fix `fafae9d` restores only those holds while preserving canonical metadata/official-host behavior; 13 catalogue tests pass. The patch is frozen with the source integrator for admission. No native create was attempted and no source/capture identity was registered. Exact operation-effects qualification, create-only/recovery proof and the owner's catalogue-specific disposition remain open.
