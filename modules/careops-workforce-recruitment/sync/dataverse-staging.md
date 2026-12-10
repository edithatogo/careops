# Optional isolated Dataverse shadow staging (not yet provisioned)

Do **not** use the existing `jmow_intake` or `jmow_request` tables as generic synchronisation destinations. The former includes registered Forms source UUID and response ID and the latter represents command drafts with expected edition; the existing plug-in and role constraints must be respected. Existing receipt keys are not interchangeable with local list IDs. The supplied managed package has no generic Lists staging table.

After the standard-connector Lists pilot succeeds, the source owner may create a new **separate unmanaged extension** with approved custom table `jmow_liststaging` (proposed logical name, verify naming collision before creation). Make the table user/team-owned and isolate it with dedicated staging reader/writer roles, no public app view and no direct connection to transactional commands. Use a primary name containing an opaque local key, and create the following additional columns. Exact logical names are proposals for the new table only.

| Logical name | Type | Meaning |
|---|---|---|
| `jmow_bridgekey` | Text (110), alternate key | Scope UUID + `_` + canonical local key (UUID or SHA-256 hex), unique after key activation |
| `jmow_localkey` | Text (64) | Stable Lists application key |
| `jmow_scopekey` | Text (36) | Approved scope UUID |
| `jmow_epoch` | Whole number | Authority epoch |
| `jmow_candidatekey` | Text (64) | Local candidate key, not a Dataverse worker ID |
| `jmow_facility` | Text (254) | Validated facility code |
| `jmow_service` | Text (254) | Validated service code |
| `jmow_clinicalyear` | Whole number | Clinical year |
| `jmow_localstage` | Text (254) | Local recruitment stage; no implied Dataverse state |
| `jmow_sourceitemid` | Whole number | Source SharePoint item ID, meaningful only in bound source list |
| `jmow_sourceversion` | Text (254) | Original source ETag, exact opaque value |
| `jmow_sourcemodifiedutc` | Date/time | Source modification time in UTC, verify Dataverse behaviour |
| `jmow_sourcesiteref` | Text (254) | Approved source site binding |
| `jmow_sourcelistref` | Text (36) | Source list GUID |

Staging does not include candidate name, contact, evidence, contractual terms, assessment or command payloads. Still handle as personal information. The Dataverse connector generally requires premium entitlements; confirm the deploying organisation environment and flow licensing, data residency and DLP before implementing. Keep staging independent of the production app until approved. Do not make all staging rows visible to general app users.

Build a separate one-way solution-aware flow from `JMO Migration Queue` to this new table **only after it exists and the alternate key is Active**. Use the same control pattern with separately approved target binding, cap, exact scope and preflight; read queue source versions and current staging values; create or conditional update by active alternate key with exact row version where supported (otherwise hold for reviewed manual update). Compare source modification time and all fields; no blind upsert, no automatic deletes, no authoritative API calls. Use a verified service identity with staging rights only and no authority over case, worker, offer, release or assignment. Gate independently on Off/Observe/Publish, duplicate/retry, moved records, scope revocation and readback tests. Neither this table nor its connector flow is generated as a deployed Dataverse component in this release, because the new table, connection and source project are not present.

During actual migration, reconcile the complete approved source-to-destination mapping, identities, multiple appointments, document history, state mappings, local activity notes, establishment and FTE independently. Retain deployment-specific mappings and reconciliation evidence privately; they are not included in this source package. Staging is not equivalent to a complete migration. For authorised actions use existing source-owner-approved import/command workflows and verify receipt outcomes. Avoid treating staged snapshots as evidence of accepted employment, decisions or roster release. Freeze Lists authoring for the cohort before the final delta, record sign-off, then enable Dataverse-authoritative read-only projections on new dedicated lists. Reconcile before any rollback; do not simply flip the direction of a live flow.

## Offline proposal planner

`sync.plan_staging` implements the proposed isolated field mapping, bridge key, complete bounded snapshot checks, identity and source-version conflicts, and conditional write proposals without any native calls. See the [standard workflow guide](../reference/standard-workflows.md) for input and acceptance boundaries. No native schema, alternate key, connector or protected command is enabled.
