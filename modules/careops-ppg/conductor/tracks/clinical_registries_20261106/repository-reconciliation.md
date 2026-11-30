# Repository and contract reconciliation

Completed 6 November 2026 for the user-selected repository-design task. [Open the detailed private reconciliation](../../../.local/clinical-registries-20261106/repo-reconciliation/reconciliation.md), [interface matrix](../../../.local/clinical-registries-20261106/repo-reconciliation/integration-contracts.csv) or [field crosswalk](../../../.local/clinical-registries-20261106/repo-reconciliation/field-crosswalk.csv). This source/design result does not establish native cross-module acceptance.

## 15 November — local portable-reference disposition

The two native schema/expectation files absent at the historical pinned revision are present as tracked files in the current local CareOps checkout: [native schema v3](../../../config/accreditation-native-schema-v3.json) and [expectations v2](../../../config/accreditation-native-expectations-v2.json). The referenced [native schema v4](../../../config/accreditation-native-schema-v4.json) is also present locally. The local v2 contract references both schema versions. These are source contracts, not private deployment bindings or proof of current hosted publication or deployed-field parity. The earlier 404 observations remain valid for their exact historical revision.

## Sources checked

Hosted CareOps was pinned at `ca32ca5704870996219daf703bdbc897a617cdb8`; PPG and Clinical Hub are ordinary source trees within it. RIMS is an optional gitlink pinned to `8fdc68f09a2bdbb9dc1ab0bc39743e810fef6714`, also checked directly in its repository. Nineteen selected hosted files were verified against their Git blob identities. Two referenced native PPG paths returned 404 at that revision; their absence was checked against the tree rather than treated as tenant access failure.

Twenty-eight selected local source snapshots from five working trees distinguish current working bytes, HEAD and dirty/untracked status. Twenty-two homologous local/hosted comparisons yielded 13 byte matches and nine differences. Other writers' files, checkouts, module pins, authentication and native journals were preserved. No fetch/reset/merge or write to another checkout occurred.

## Integration decisions

| Capability | Register integration and boundary |
| --- | --- |
| CareOps | Portfolio/source control plane; deployment bindings remain private. Current tree/repos/.gitmodules establish PPG/Hub integrated source and optional RIMS gitlink. Older local topology and stale PPG catalogue-table wording are historical, not source-routing authority. |
| PPG | Reuse publication/edition/capture, framework/requirement, evidence/version, expectation/responsibility, scope/context/mapping/assessment identities. Producer-v1 remains selected; graph-v2 is not implicit native promotion. RegistryKey/ParticipationKey are new domain identities, never DocumentUID. |
| Research/RIMS | Typed references to CanonicalKey publications, resource-qualified DoRA activities, OpportunityKey opportunities and actual relationships. Keep source observations, deduplicated publications, activities, awards and organisational attribution distinct. Private source/schema/privacy/automatic-intake refinements are not overwritten by older portable source. |
| Clinical Hub | Retain actual meeting/occurrence/paper/minute/action identities and exact revision/source tuple. The action helper preserves opaque-ID case; candidate metadata/proposals are not issued decisions, accepted assignments, task creation or closure. |
| Optional catalogue | A proposed data-product discovery layer may later point to a permitted artefact; it is not the clinical registry authority, a deployed replacement or a runtime prerequisite. |

The register owns only its registry/participation metadata, explicit scope bridge and typed source relationships. Originals stay with their producer; shared evidence versions have per-scope mappings/rationales. Protected links remain subject to source access. Provider absence, restriction or stale revision stays explicit without retiring a registry, inventing approval or changing a finding. No duplicate research/meeting/standards register or common runtime is introduced.

## Compatibility differences retained

- Native PPG contexts have a singular ScopeKey while graph-v2 uses plural scope/framework keys. Any conversion needs an explicit checked projection; do not flatten multiple scopes or infer a direct assessment ScopeKey.
- Retained private native schema/expectation files are not bundled hosted evidence. Logical SHA256 versus native internal name, mandatory expectation/responsibility fields, evidence-review/reuse storage and actual CQR scheme choices still need exact binding.
- Attachment 1's repeated B36 code is a future graph/native-import compatibility issue. Distinct local keys preserve source fidelity but do not prove acceptance; no silent renumbering, code removal, node-kind workaround or weakened uniqueness is allowed.
- Local research DoRA native metadata, grants-v3 deadline fields, relationship field/choice metadata, organisational effectivity and operating/privacy documents differ from portable source. Equal version labels alone do not establish byte/semantic equivalence or native parity. Hosted grant RelationshipType does not enumerate choices; local choices are not proof of deployed native values.
- RIMS CanonicalKey is not PPG PublicationKey. DoRA Project ID is not unique; authority/consent source fields do not authorise reuse. Research attribution aliases are not an authoritative current service directory or a role assignment.

The detailed matrix resolves every baseline field and supplementary logical entry: 186 field dispositions and 18 interface/source pointers. Five fictional consumer-side reference kinds preserve namespaces/version/scope; they are explicitly unverified and non-authoritative, not installed adapters or native import payloads.

## Review and verification

Reviewed and corrected source-topology assumptions, local-versus-hosted metadata/choice distinctions and consumer reference key restrictions. Focused Python 3.15.1 verification passed for hosted blob identities, local snapshot hashes, comparison counts, complete field/interface coverage, retained source invariants, five fictional reference kinds, six rejected mixed-namespace/authority/extra-field cases, final links and unchanged prior design packs. Detailed receipts, source snapshots and review remain ignored/private. No production source code or dependency changed; unrelated application/native tests were not repeated.

This completes repository-design reconciliation. Native source registration, actual registry/participation fields, operation-specific permission/effects, source access, current deployed configuration and end-to-end readback remain separate work. No native call, authentication renewal, source promotion, upload, notification or claim of operational/clinical acceptance occurred in this increment.
