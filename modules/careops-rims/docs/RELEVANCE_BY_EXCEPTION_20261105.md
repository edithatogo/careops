# Relevance by exception: source contract

The source policy separates display relevance from source, review and confirmed
relationship status. An absent relevance decision means Included; unknown source
or review values remain unknown. Display inclusion does not establish identity,
confirm a relationship, authorise notifications or approve business action.

## Decision and replay

An exclusion names the exact record scope and key, reason, actor, UTC observation
time and expected history head. Undo appends an inclusion event and preserves the
prior decision. The paired relevance journal and projection update together
against the exact preimage and ETag. Malformed history, stale state or capacity
overflow stops the operation instead of discarding or overwriting history. Each
field is limited to 60,000 UTF-16 code units.

Refresh does not silently reset a decision: a disappearing record that returns
retains its previous relevance state. Candidate links and reviewed bridges remain
separate, and only independently qualified reviewed bridges contribute confirmed
relationship totals.

## Acceptance boundary

Local policy, preparation and preservation tests do not establish native model
processing, report rendering, filter behavior or operational acceptance. Native
bindings, user decisions, receipts and recovery material remain with their existing
private owner. Publication or overwrite requires the user's applicable authority
and the owner's exact target, preimage, readback and recovery checks.
