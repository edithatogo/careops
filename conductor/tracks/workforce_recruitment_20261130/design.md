# Workforce recruitment — reusable design

Source-only proposed design, aligned with the [remote design and verification record](https://github.com/edithatogo/careops/issues/372#issuecomment-7273026768) and [requirements](spec.md). No native approval or operational deployment is implied.

## Architecture and authority

Optional Workforce child, physical source `modules/careops-workforce-recruitment/`, independent of the existing Workforce BI build and source lock. Standard route: restricted SharePoint Lists, a versioned document library, native grid/forms/personal views, Teams navigation, standard SharePoint Power Automate and maintained/manual Word. Offline source uses the Python standard library; no premium or sibling installation required. Dataverse, premium Word and optional cross-module integration remain separately selected. Current source registry and shared inventory changes require the existing suite integrator's review.

| Logical resource | Purpose |
| --- | --- |
| Candidates, applications | Separate stable candidate and recruitment episode identities; one-to-many relationship |
| Term allocations, establishment | Scoped term/service/grade, approved/funded establishment, reviewed hours and FTE thousandths |
| Recruitment tasks | Reviewed requirements, owner, due date, checklist edition and status |
| Activity history | Searchable full notes, source references, original author/date only if known |
| Offer clauses and drafts | Full approved versioned text, effective date and digest; application/template/edition snapshot; review evidence |
| Reference data | Reviewed codes, rules and calendars |
| Follow-up queue | Internal pending review keyed by task and local day; never a message |
| Controlled library | Restricted versioned artifacts and evidence links |
| Sync control, runs, migration queue | Scope, mode, configuration epoch, reconciled snapshots and receipts; no decision authority |
| Optional projections and local work | Read-only case/allocation/task projections plus separate editable annotations/work |

The existing contract and generated provisioning artifacts remain the physical schema authority (17 Lists and one controlled library). Start with selected standard resources. Stable domain keys differ from native row IDs. Use actual permissions, retention, evidence segregation, indexed scopes and unique keys. Personal filters are not security.

## JMO selection-sheet pilot

Keep the first pilot on its existing restricted List for one unit and round. Its durable `ApplicationRef` identifies one application, including when the same person applies twice. If a cohort later moves to the larger model, use a reviewed mapping from the pilot scope and `ApplicationRef` to the receiving application `jmow_key`. Verify the separate `CandidateKey` during that review. Hold missing and ambiguous mappings.

The workbook marker supplies source evidence. Workforce confirms the marker mapping for the selected workbook edition. The officer records the verified receipt and date together with standard List Edit and owns the assignment and due date. Keep Preview as the saved mode. The qualified Apply path creates new cases only. Hold changed, missing and unrecognised source rows in the private reconciliation receipt. An unchanged replay preserves an officer's recorded receipt and writes zero List items.

Keep candidate follow-up and projection drafts Off for the pilot. Their SharePoint REST action requires separate qualification wherever connector policy prevents its use. The pilot's create-only refresh and manual receipt remain available. Map any later handoff to the existing Approve, Process and Workforce BI contracts below.

## Standard workflow

- F01 checklist: reviewed active application and approved checklist edition -> validate keys/deadlines -> propose missing tasks -> independently reconcile. No inferred clearance or approver.
- F02 follow-up: manual SharePoint-only draft -> Off/Observe/Publish -> complete scoped application/task/queue reads -> eligible overdue items -> duplicate/conflict check -> fresh source/control/local-day/uniqueness check -> internal pending review only for accepted Publish. No send, blind retry, or reviewer-state overwrite; scheduled recurrence follows native manual acceptance.
- F03 FTE: use approved calendar and denominator, half-up round `1000 * hours / full-time hours` for like periods. Reject invalid values and hold ambiguous overlaps. Do not infer contracted/actual FTE or change establishment automatically.
- F04 offer: reviewed case and selected approved effective clauses -> complete text and template/edition digest snapshot -> generic review worksheet/manual maintained Word -> delegated human verification -> manual authorised issuance and retained final evidence. Changed source requires new review. Actual approved template/rendering unqualified.
- F05 reporting: reconciled staged/readback evidence -> restricted aggregate pipeline, point-in-time approved/funded/reviewed FTE, elapsed days and missingness -> optional Power Query receiver. No new existing BI feed or public small-cell release.

## Migration and synchronisation

1. Stabilise source privately; preserve source/version and reviewed mapping. Export normalized CSVs, validate types, relationships, completeness, long notes and clauses; maintain explicit hold/exclusion ledger. Authorised Lists import and independent receiving reconciliation precede cutover. Preserve read-only source and test restore.
2. Lists are authoritative for the selected cohort. Off by default, Observe without business writes, Publish only into accepted scoped destinations. Bound reads and require complete snapshots, keys, versions/ETags, scope and conflict/replay checks. No automatic deletion or cross-List atomicity claim.
3. Optional licensed Dataverse: isolated staging proposals, active alternate bridge key, conditional update, current scope/revision/ETag, receiving completeness, real command parity. Preserve existing transactional APIs and security. No direct protected-table write or edit to original managed binary; use approved unmanaged source and qualified ALM.
4. Freeze Lists authorship and reconcile before approved cohort cutover. Dataverse becomes authoritative only then. Project least-privilege read-only scoped cases, allocations and tasks back to Lists; keep editable local work separate. Withdraw on stale access/drift. Rollback stops writers and reconciles post-cutover deltas before restoring authority, never reopens two writers.

## Optional consumers

- Approve retains request, decision and workflow receipts. Generic current contracts do not establish onboarding revision/delegate semantics; existing owner must qualify. No competing authority.
- Process receives only qualified minimised reconciliation observations. Lifecycle semantics, deduplication and metrics require owner acceptance; no raw narrative, reason or personnel payload.
- Workforce BI may consume approved aggregate CSV/M query after actual feed, measures, access and privacy qualification. Preserve existing semantic model/feed locks. Registration, credentialing, job planning and employment owners remain unchanged.

## Acceptance and evidence

Existing v0.5 offline implementation and evidence are described in [plan](plan.md) and the [standard workflows guide](../../../modules/careops-workforce-recruitment/reference/standard-workflows.md). Detached synthetic checks are not repository or native acceptance. Required source admission: exact pinned runtime, full application and parent checks, fresh rights and privacy/secrets review, actual installed managed pre-push, ordinary protected review/merge and receiving-main readback. No direct API code upload to bypass the gate. Native acceptance: fictional schema/permissions and direct access denial, independent views, key/index/date/paging, concurrent creates, modes, changed ETags, pause, partial failure, stale/access withdrawal, full template rendering, independent restore and operator sign-off. Approve/Process/BI and Dataverse are separately accepted extensions. No real records, confidential documents, tenant bindings, private receipts or generated artifacts in Git.
