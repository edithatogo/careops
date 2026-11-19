# AC-14 indicator denominator contract

> Retained technical design and dated observations: present-tense source, native and acceptance claims below refer to the recorded checkpoints. Use current track plans for later technical dispositions; other-person testing is roadmap work. No clinical applicability or current-source authority is established. Exact originals and private operational evidence are preserved separately.

Status: **design contract only**. This defines what a later bounded SharePoint
view must count. No native view, assessment outcome, percentage, readiness score,
or organisation-wide figure is qualified by this document. AC-14 remains gated
on reliable AC-11–13 records and the AC-08 shape check.

## Reporting frame

Every result is scoped to an explicit ReviewContextKey (or an explicitly named
cycle/scope where one exists), a set of pinned FrameworkKeys, and an `asOf` UTC
time. The result records its query/read time, source list versions, indexed key
partition, pages read, terminal-page evidence, exclusions, and any restricted
rows that the caller cannot inspect. A restricted row is not silently treated as
absent. If the full scope cannot be enumerated, report the count as unavailable
and the reason; do not substitute the visible-row count.

Counts below are distinct stable keys unless stated otherwise. Display the
numerator and denominator as separate counts; do not calculate or label a
percentage, score, pass rate, or readiness state. A zero denominator is `0`
with the denominator explicitly shown as zero, not `0%` or `100%`.

## Separate indicators

| Indicator | Numerator | Denominator | Exclusions and boundary |
|---|---|---|---|
| Missing evidence candidate | Distinct assessable RequirementKeys explicitly applicable in the reporting frame with no in-scope, period-matched mapping to any exact EvidenceVersionKey | Distinct assessable RequirementKeys in the frame with applicability explicitly `Applicable` | `Unknown`, `NotApplicable`, structural-only nodes, out-of-period mappings and unenumerable/restricted records are reported separately or as a limitation; a proposed exact-version mapping is only a candidate link, never proof of review, sufficiency or completion, and remains in Pending mappings |
| Stale evidence | Distinct in-scope mappings whose exact evidence version is explicitly marked for re-review, has an explicit review-by date earlier than `asOf`, or has an exact superseding source version that leaves this mapping unresolved | Distinct in-scope mappings to exact evidence versions for which currency/re-review can be evaluated | No universal expiry interval; missing review-by metadata is unknown, not stale; a new version does not silently replace the mapped version |
| Pending mappings | Distinct in-scope RequirementKeys with one or more mappings in `Proposed`, `Unknown`, or equivalent non-reviewed state | Distinct in-scope RequirementKeys with at least one mapping record | This counts mapping workflow state, not evidence sufficiency or requirement completion; preserve the underlying mapping-row count as a diagnostic when multiple mappings exist |
| Unknown applicability | Distinct assessable RequirementKeys whose applicability is explicitly `Unknown` | All distinct assessable RequirementKeys in the pinned reporting frame | Structural headings and excluded source nodes are outside the denominator; missing assessment rows are reported as missing assessment data, not coerced to `Unknown` |
| Overdue actions | Distinct nonterminal action keys with a due date earlier than `asOf` | Distinct nonterminal action keys with a recorded due date in the frame | Undated actions are disclosed as a separate count and excluded from the denominator; action closure does not determine effectiveness or clear an external condition |
| Outstanding conditions | Distinct in-scope condition keys whose source-backed external state is explicitly unresolved at `asOf` | Distinct in-scope condition keys with a current, non-superseded external state that can be determined at `asOf` | Unknown/missing issuer or state is reported separately and cannot be treated as resolved; internal action status cannot clear an external condition |

## Query and reconciliation requirements

1. Select the requirement universe from the exact pinned edition and bounded
   review scope. Do not infer service applicability from a framework listing,
   evidence presence, scope ancestry, or a mapping.
2. Join only by stable RequirementKey, MappingKey, EvidenceVersionKey, action
   key, condition key, and explicit scope/context references. Do not join on
   titles, publisher codes alone, filenames, or current-document links.
3. Preserve unknown, missing, stale, proposed, superseded and restricted states
   distinctly. Expose why a key is excluded from a denominator.
4. Reconcile each numerator and denominator to complete paged source-key sets
   before display. Record duplicate, dangling, cross-edition and inaccessible
   references; any unresolved partition makes that indicator unavailable.
5. Refresh metadata must show the `asOf` time and read completion time. Cached
   or partial results are visibly stale and cannot be represented as current.
6. Views must not expose protected titles, snippets, locators, reverse links or
   counts that reveal restricted records to an unauthorized principal. Existing fail-closed protection is retained; this track qualifies only the
   current owner and grants no wider audience access.

## Qualification boundary

This contract completes only the semantics/design subtask of AC-14. The listed
fields and states must be reconciled to fresh exact-target native schemas before
query construction. No list schema, permission, view, page, flow, notification,
or source record was changed. AC-14 owner-view, indexed pagination and manual-count checks are now complete
under the current plan. Wider capabilities belong to the roadmap; remaining
owner workflow/recovery checks remain in their own tasks.
