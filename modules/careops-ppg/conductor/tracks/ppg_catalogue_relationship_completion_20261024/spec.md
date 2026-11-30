# Catalogue-wide PPG relationships and interdependencies

## Outcome

Every active PPG in a reconciled, dated catalogue has an accessible, version-bound
relationship assessment and a usable view of related PPGs, especially the PPGs it
depends on and those that depend on it. Reuse the existing PPG Document
Relationships list, evidence, annotation and web navigation routes. Complete the
population and verification work as well as the supporting software.

The existing standards/relationships track remains technically complete within
its pilot scope. Its recorded eight Proposed links and unresolved mental-health
reference are starting evidence to reconcile, not a current native inventory or
proof of catalogue-wide completion. Re-read them at implementation time.

## Scope and authoritative inputs

- Include the entire active PPG catalogue across portfolios, not only discharge
  summaries or the CMO portfolio. Freeze a dated identity denominator, reconcile
  additions/removals at closeout, and report the resulting delta explicitly.
- Reuse source-qualified persistent identities, edition assertions, retained
  originals, text inspections and existing review findings. Read the central
  register without changing it; missing rows do not establish retirement.
- Identify and acquire available full text through existing authorised routes.
  Keep older and newer editions with provenance. Source edition, capture date and
  native file revision remain distinct. Unassociated assets are retrieval leads,
  not extra active PPG identities.
- Record unavailable, unreadable, ambiguous and unverified-current sources by
  identity. Historical text can support historical proposals and development;
  it cannot silently establish a current relationship.

## Execution approach

Follow the [CLI-first tool allocation, dated access assessment and flow decision](execution.md).
Use M365 CLI for qualified native operations and repo-local Python for preparation
and validation. Preserve the browser-only operator route and required native
rendering checks. Reuse the existing on-demand standards/relationship flow only
where needed; no new flow or schedule is a default dependency.

## Functional requirements

### Complete assessment coverage

Maintain one accounted assessment per catalogue identity and selected edition,
including inspected source/version/hash, assessment date, method and scope,
review state, links and remaining gaps. Distinguish not assessed, blocked by
evidence, assessed with candidates, and assessed with no relationship identified
within the recorded scope. Do not equate no stored links with no dependencies.
Reuse equivalent existing states before extending the contract.

Inspect explicit reference lists, embedded citations, attachments and operative
text, including dependencies that are not named in a reference list. Review
governing policy/procedure hierarchies, prerequisite actions, handoffs, shared
implementation requirements and relevant cross-document contradictions.
Candidate generation may use identifiers, titles and subject similarity for
retrieval, but findings require passages and documented rationale. Record the
search/comparison method and its limits; no arbitrary top-N cutoff or title-only
screen may silently exclude the remainder of the catalogue.

### Typed, directional, evidenced connections

Reuse implements, governed by, local variation of, supplements, references,
supersedes and proposed consolidation with. Explicitly represent operational
dependency (depends on / required by) if existing types cannot express it;
document that bounded schema extension with the existing contract owner.
Distinguish explicit source assertions from inferred review suggestions.

Each relationship records both stable identities and exact edition assertions,
direction/type, passage locators and evidence links, rationale, proposed/reviewed
state, uncertainty, author/method/date and decision history. Dependency findings
explain what relies on what, why, and what change would require reconsideration.
Use both documents' content when asserting a substantive interdependency;
unresolved targets remain visible candidates without guessed identity bindings.

Expose reverse links from the same record rather than creating duplicate facts.
Show mutual dependencies where supported. Reject prohibited governance and
supersession cycles while allowing reciprocal references and evidenced
operational cycles; flag the latter for review. Keep supersession history and
other-edition relationships distinct from current governing context.

### Annotations usable beside every PPG

From each catalogue entry and its review context, provide an ordinary web route
to related PPGs, incoming/outgoing dependencies, evidence, status and unresolved
items. Display assessed-with-no-finding and incomplete coverage explicitly.
Maintain an aggregate coverage view and a dependency-focused view suitable for
finding documents potentially affected by a change. A graph is optional; a
readable linked table is required. Proposed edges must remain recognisable in
views and traversal, with accepted context separately identifiable.

Use companion annotations and existing review-pack integration without rewriting
issued PPG bodies. If a maintained Word relationship section or report is useful,
evaluate SharePoint structured document generation first against the actual
shape and prerequisites. Verify variable-length/repeating and optional content,
links, editing, access, output revision and recovery; document a specific gap
before selecting the simplest supported fallback. A document export is optional
and does not replace the required web annotations.

### Persistence and ongoing maintenance

Populate real proposed relationships and assessment records in bounded batches
through the existing owner and qualified native route. Preserve the pilot's
identities, decisions, annotations and history. Use stable replay keys,
conditional updates, exact readback and checkpoints only after verified writes.
Uncertain writes are reconciled before retry; changed human decisions stop an
overwrite. Keep detailed operational records and tenant bindings out of Git.

On a changed source edition, mark affected relationship assessments for recheck,
preserve prior links as history, and present incoming/outgoing review leads.
Qualify an on-demand update route; scheduled execution and notifications are not
required. Export and reconstruct the records and evidence associations into an
isolated recovery target without duplicating or changing the live originals.

## Acceptance criteria

1. A dated reconciled denominator accounts for every active PPG exactly once.
   Counts for assessed, missing-text, unresolved identity/edition and unassessed
   items reconcile to it, with additions/removals accounted separately.
2. Every in-scope PPG has a completed relationship assessment based on available
   full text and a documented comparison method, or an explicit outstanding gap.
   **Outstanding gaps are progress accounting, not fulfilment of full coverage.**
   Full catalogue completion requires zero unassessed or evidence-blocked PPGs;
   any user-agreed scope reduction must be recorded and described as reduced scope.
3. Every recorded substantive dependency has supporting passages, resolved
   endpoint identities/editions, direction and rationale. Explicit references,
   historical assertions, inferred proposals and accepted relationships remain
   distinguishable. No current-edition assertion rests only on historical text.
4. Every PPG's native web context is reachable and shows its assessment, outgoing
   and incoming links or an explicit no-finding result. Automated link/accounting
   checks cover all entries; native browser checks cover representative shapes,
   including no links, many links, reciprocal links, unresolved targets and
   historical/current editions. Verify access with the available authorised
   operator context and state exactly which access scope was tested.
5. Native stored records and displayed counts match the full population manifest.
   Replay creates no duplicates; a changed source and a changed human record
   preserve history and require appropriate recheck; partial failure resumes
   without losing records or repeating an uncertain mutation.
6. A downloaded recovery export reconstructs all relationship/assessment records,
   evidence associations and counts in an isolated target. Working navigation,
   operator instructions and known limitations are read back and recorded.
7. Closeout separately states technical deployment, full catalogue assessment
   coverage, current-source verification and human acceptance of applicability.
   The first two are required for this track's completion. Clinical acceptance
   stays unperformed unless an authorised human actually records it; a complete
   set of evidenced Proposed annotations is a valid annotation deliverable.

## Constraints and exclusions

Implementation and review were explicitly authorised on 24 October 2026; technical/source and acceptance boundaries below remain in effect.
The commissioned implementation includes evidence-backed relationship assessment
and annotation, not wholesale substantive policy revision or clinical approval.
Do not retire, consolidate, publish, change permissions, contact people or send
email. Existing source, lifecycle, template and native-object owners retain their
assignments. Reuse the web-only operator workflow; developer implementation uses CLI to the
maximum extent supported and qualified, following the execution approach above.
Use repo-local Python 3.15 at the newest qualified patch (currently 3.15.1) for
any Python implementation and verify the runtime. Follow targeted-test/cache
guidance; adopt no new runtime, AI service or common framework merely for this
track. Missing optional capabilities block only that route; missing evidence
blocks the corresponding coverage claim.
