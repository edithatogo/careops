# Dataset field guide

This guide describes reusable data meanings. Native bindings, row-level records,
current operational observations and historical acceptance evidence remain with
their private owners and in the reconciliation archive.

## Identity and counting

| Dataset | Identity and unit | Boundary |
| --- | --- | --- |
| Publication register | `SourceKey` identifies an intake source; `CanonicalKey` identifies an accepted publication. | Register rows, aliases and blank-key placeholders are not a canonical publication count. |
| Researcher projection | `MentionKey` identifies a publication-scoped author position; `NameGroupKey` groups an exact label. | A name group does not establish a person, employment or contribution. |
| Source activities | Retain source-scoped identity, original fields and raw dates. | A source activity does not establish current project status or consent. |
| Award context | Preserve the source-scoped award identifier and original source. | An award-context row is not necessarily funded, active or an open opportunity. |
| Funding relationship | `RelationshipKey` identifies a typed relationship with exact endpoints and evidence. | A candidate identifier match does not establish confirmed funding or institutional attribution. |
| Opportunity candidate | Retain complete source identities and observations before selection. | A candidate is not an admitted opportunity, eligible round or verified open call. |

Count only the appropriate unit in the selected generation and filter context.
Do not add publication, author, source, award and relationship counts together.
A source-stated ORCID or institution identifier does not by itself authenticate
identity or establish employment, a partnership or a funding decision.

## Publication and relationship fields

Retain source title, author labels, raw publication date and date precision. A
month or year without a supported day stays partial; unknown is not zero. Preserve
`FirstObservedUTC` and `LastObservedUTC` as registry processing history, distinct
from provider change time. Human `ReviewStatus` and `ReviewNotes` remain separate
from source-owned fields and cannot be silently overwritten on replay.

The typed funding relationship contract retains `RelationshipKey`,
`RelationshipType`, `FromKey`, `ToKey`, `AwardID`, `EvidenceURL`, `Confidence`
and `ReviewStatus`. Candidate and confirmed-reviewed states require their own
positive evidence and review conditions. Preserve unresolved, rejected and
withdrawn records; do not infer funding from names, titles or a missing status.

## Originals, dates and provenance

Retain original payloads, pages and workbook cell evidence before filtering.
Keep source URL, generation, content hash, transformation version and observation
context with each projection. A content hash identifies bytes; it does not prove
provider completeness, currentness or business acceptance. Source modification,
retrieval, register update and model processing are different events.

Application and grant identifiers are distinct. Preserve source formats, leading
zeros and identifier namespaces; numeric workbook conversion requires its
independently pinned policy. Keep amount meaning, date uncertainty and source
provenance rather than inferring a currency or combining incompatible amounts.

## Output and recovery

For a structured report retain its period, included records, source and template
versions, generation and output revision. Preserve edited or issued outputs;
reconcile a partial write before selecting a new revision. Report generation does
not approve content or authorize circulation.

For a correction or replay, coordinate with the existing owner, retain exact
preimages and review fields, use the selected guarded operation, and reconcile an
uncertain outcome before any retry. Verify native readback and the affected
consumer separately. See the [retention contract](SHAREPOINT_RETENTION.md).
