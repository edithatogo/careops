# Policy relationship changes and versioning

User clarification, 25 October 2026. This is the required behaviour for the existing
lifecycle and relationship routes, not a claim that a general native writer is
qualified. Extend existing records and journals only where the inspected schema
cannot represent the required history; do not introduce another policy catalogue.

## Preserve three distinct identities

1. **Policy identity:** existing DocumentUID survives normal revisions. A genuinely
   new consolidated policy receives its own identity; old identities remain.
2. **Policy edition:** exact policy-edition assertion, native file/version and
   downloaded hash remain distinct. A changed SharePoint version alone does not
   establish a changed policy edition.
3. **Relationship revision:** a dated assertion between exact endpoint editions.
   Changing its type, endpoint, rationale, effective interval or disposition creates
   retained revision evidence rather than erasing the previous assertion.

The existing relationship register already stores RelationshipKey,
FromDocumentUID/ToDocumentUID, FromVersion/ToVersion, RelationshipType, ReviewState,
Rationale and EvidenceRef, with native item history. Existing accepted/proposed keys
must not be re-keyed. Before introducing any logical revision identifier, inspect
how each key was formed: a key bound to endpoint editions must stay bound to them.
A new endpoint edition may need a new existing-format RelationshipKey linked to its
predecessor through an explicit supersession assertion, rather than reusing an old
key for a different fact.

## Change handling

| Policy change | Relationship handling | Human decision retained |
|---|---|---|
| Add policy | Create the justified new policy identity/edition; propose typed incoming/outgoing links with exact source passages | Relevance, applicability and acceptance of each proposed link |
| Revise existing policy | Keep identity and earlier edition; retain old links, and produce deduplicated review leads for affected endpoint editions | Reaffirm, replace or end each link for the new edition; no inherited acceptance |
| Consolidate policies | New policy may have several `supersedes` edges to exact old editions; keep the predecessor records and old graph | Which obligations/content are covered, omitted or still unresolved; `proposed_consolidation_with` is only a proposal |
| Deprecate policy | Record the evidenced status/decision and effective date, then identify all incoming/outgoing dependencies | Replacement destination, continued transitional use, or unresolved dependency |
| Remove from active catalogue | Retain identity, edition, decisions and historical relationships; remove from active projection only when the authorised disposition is evidenced | Removal from an active view is not deletion or proof of clinical retirement |
| Correct an erroneous link | Retain original assertion and append its correction/rejection/supersession and reason | Who corrected it, when and against which source/decision |

A source omission, broken URL or 404 must never trigger automatic retirement or
edge deletion. An old policy's incoming reference does not automatically become a
reference to its replacement: the replacement may cover only part of the content.
Do not infer that all content is consolidated from an identity-level supersession.

## Required revision evidence

Reuse existing EvidenceRef/event/receipt structures and native version history.
The guarded write needs to retain these facts, with field placement qualified
against the actual schema before deployment:

- Existing RelationshipKey and, if needed, explicit relationship-revision and
  predecessor-revision references; retain source/native version labels separately.
- Exact from/to policy identities, editions, file pins and relationship type.
- Original source passage/locator/hash, rationale and unresolved scope/conditions.
- When the assertion was recorded and its effective-from/effective-to interval;
  an unknown effective date stays unknown rather than being replaced by capture time.
- Proposed/reviewed disposition, decision/event reference and recorded actor/date.
  Actor-reference presence is not proof of real authority.
- Operation/request identity, before/after ETags, durable intent and exact readback
  evidence for replay and recovery. Prior human changes must cause a hold.

Do not silently widen existing native choice fields. ReviewState currently supports
Proposed/Accepted/Rejected/Superseded; any needs-review work can use the existing
review-case route until an additive field change is justified and read back.
A historical Accepted assertion remains an accurate historical fact while its
current-edition applicability is unresolved; do not rewrite that history to imply
that the new version was accepted.

## Views, snapshots and qualifications

Provide separate views of **current confirmed relationships**, **proposed/review
work**, and the **graph for a selected edition or effective date**. Show unknown
status and pending dependencies. An as-of graph must distinguish what was recorded
then from a later correction effective for that date; no universal current-policy
claim follows from a complete snapshot. Restricted evidence retains source access.
Freeze the exact relationship revisions used in an issued/submitted package.

The existing replacement guards already cover multiple predecessors, duplicate
edges, self-links, cycles, unknown/archive-only targets and stale/incomplete graphs.
Only the relationship types intended to be acyclic should use a cycle prohibition;
mutual `references` are not automatically invalid. Use
[the existing bundle contract](edition-relationship-bundle-20261024.md) and preserve
its replacement-only/native-unqualified boundary. Withdrawal is a separate purpose;
publication approval does not authorise it.

Include these cases in the remaining fictional qualification: one added policy,
one changed endpoint edition, a two-predecessor consolidation, retirement with an
unresolved incoming dependency, a correction with retained old assertion, identical
replay, stale-token refusal and interruption after an effect but before receipt.
Verify historical/as-of reconstruction and current review leads after recovery.
Exercise actual native readback and retained versions before claiming implementation.
No real policy is retired, deleted, approved or published by this design note.

## Implementation checkpoint

Dated 25 October checkpoint: the [qualification](relationship-versioning-qualification-20261025.md) delivered the bounded fictional CLI/native slice with consolidation, deprecation, historical reconstruction and recovery; source-bound integration was then open. The later [LC-RV07 continuation](lifecycle-continuation-20261027.md) qualifies current A/B source-bound fictional integration. General accepted production graph/writer and real authority remain unqualified; the original design requirements and authority boundaries above are unchanged.
