# SharePoint meeting solution

Selected default, 25 October 2026, for Clinical Hub and Decisions meeting work.
Process flows and credentialing/authority extension stores are outside this change.
Use existing SharePoint Lists and library views as the interface, with the existing
Teams entry points. A Dataverse model-driven app is not used by this profile.

`profile.json` selects seven source contracts with standard connectors. Six retain
the meeting integrations: Planner, Outlook invites, Teams summaries, optional user
hierarchy, reminders and file registration. Reviewed structured minutes replace
the AI Builder transcript path. Transcript interpretation remains human work.
External delivery stays disabled. A calendar invite may send messages and needs
the exact human send approval before execution.

These files are source contracts, not exported or deployed flows. The old
`powerplatform/src/flows` and PAC solution represent the optional enterprise
Dataverse design and retain their previous identities and checks. They are not the
default meeting deployment. No native flows, data, apps or permissions are changed
by selecting this source profile.

## Records and existing resources

`schema.json` maps 22 existing meeting entities to Lists without the two AI Builder
tables. It preserves choices, required fields, date semantics, business keys and
relationship targets. `dft_` names remain logical aliases for compatibility; map
each to an existing native list and its exact internal column names and types.
List creation is not implied. In Clinical Hub, reuse the existing Matters,
Decision Log, action register, meeting configuration and document library first.

Keep a source-qualified `RecordKey` separate from the numeric SharePoint `ID`.
Original source identifiers and revisions remain recorded. Text relationships
retain source identity; resolve exactly one target, validate references before
writing, and restrict deletion. SharePoint does not supply the former Dataverse
foreign-key, compound-key, transaction or row-security behavior automatically.
Validate business keys across the complete scoped snapshot and qualify native
constraints before cutover. An AccessRule record never grants native permissions.

Meeting-series defaults and occurrence overrides select site/List/library,
template/form, Team/channel and optional Planner bindings. Do not select records
by title or infer an occurrence from the channel. An operation key includes the
source identity, revision and target scope. Resolve logical field aliases before
compiling native expressions; the retained flow scaffolds are not runnable JSON.
In particular, legacy `dft_*` trigger-body paths and OData filters must be rebound
to discovered fields. A missing, ambiguous or incompatible binding stops that flow.

## Documents and columns

Use SharePoint's `SubmitDocGenForm` (Generate a document from a form) with a
maintained Word template and reviewed List inputs. Verify creator entitlement,
feature availability and library permissions. Standard connector classification
does not prove the document feature's licence or availability. The retained
manual Word route stays usable when a required behavior is unavailable.

Reuse library columns for document kind, meeting/occurrence, source-manifest
digest, template identity/version, output revision and operation key. Store full
source IDs/revisions and native template identity in the existing private
integration log/operation record, linked through the operation key; avoid copying
internal-only native bindings into properties that can travel in Office files.
Fields in the generation form must actually populate the mapped library columns.
Column updates alone do not prove Word-body rendering or refresh.

Clinical Hub's standalone `scripts/sharepoint_document_flow.py` builds an actual
stopped flow candidate using only the SharePoint connector. It reads the pinned
List items, template and published form metadata, checks ETags, form schema and
occurrence identity, checks for an
existing output/revision, then reserves a unique operation in the existing
integration log before submitting the form. It reads back generated metadata.
An existing edited output is reused without changes. A held/uncertain reservation,
source drift, revision collision or duplicate output prevents another generation.
Mutation retries are disabled. The reservation field must have native uniqueness
enforced. Bind the existing log's required fields through `request_defaults`;
do not assume the four provenance fields alone satisfy its schema. Source reads
select only mapped fields, and connector inputs/outputs are marked secure in
run history. This is not an atomic transaction across source/form reads, the log
and document library:
reconcile partial or uncertain results through exact saved-state readback before
any manual continuation. Never delete the reservation to force a retry.

Qualify 0/1/many agenda items, long narrative, optional sections, paper links,
human corrections, new revisions and recovery against actual generated files.
Test target-user access separately. No generated minutes issue decisions/actions,
approve content or authorize circulation. Generate a distinct draft for changed
source/template revisions and retain the edited or issued original.

## Local checks and migration planning

Use an explicitly verified repo-local Python 3.15.1 environment. No additional
Python runtime dependency is needed for these checks.

```sh
.local/sharepoint-meetings-315/bin/python scripts/sharepoint_meetings.py
.local/sharepoint-meetings-315/bin/python -m unittest discover -s tests/sharepoint -p test_meeting_migration.py -v
```

The planner accepts private source records and a complete scoped destination
snapshot, never calls a tenant, never overwrites an output, and returns only
`create`, `reuse` or `needs-reconciliation` proposals. A changed destination is
held for reconciliation, preserving human edits. A proposal is not a native import
or proof of snapshot completeness. Native existing columns, permissions,
choice/date/lookup mapping, schema indexes and record counts must be reconciled
before separately executing the plan.

```sh
.local/sharepoint-meetings-315/bin/python scripts/sharepoint_meetings.py --records /private/source-records.json --existing /private/destination-snapshot.json --output /private/new-migration-plan.json
```

Each source record has `entity`, `source`, `id` and logical `fields`. A reference
value is an object containing `source`, `entity` and `id`. Existing records have
`entity`, `RecordKey`, positive numeric `ID`, exact `ETag` and logical `fields`.
No source data is deleted or relabelled. Migrate one meeting slice at a time after
field/access/output/recovery parity; preserve original data and native bindings.

References: [SharePoint connector actions](https://learn.microsoft.com/en-us/connectors/sharepointonline/),
[structured document generation](https://learn.microsoft.com/en-us/sharepoint/copilot-in-sharepoint-structured-document-generation).
