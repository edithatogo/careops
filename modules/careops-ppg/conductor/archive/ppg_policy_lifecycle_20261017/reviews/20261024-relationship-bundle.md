# Review Report: Composed replacement evidence

## Summary
The local composition increment is reviewed and tested; native integration and general-writer qualification remain incomplete.

## Verification Checks
- [x] **Plan Compliance**: Partial — composes existing evidence contracts and binds their records; no native pre-write or runtime acceptance claimed.
- [x] **Style Compliance**: Pass — existing pure script-context pattern, synthetic fixtures, no I/O or embedded operational bindings.
- [x] **New Tests**: Yes — ten focused composition and evidence-splicing cases.
- [x] **Test Coverage**: Partial — four affected suites exercise local evidence behavior, not native orchestration or authority.
- [x] **Test Results**: Passed — 36 affected Node tests; initial module-loading failure resolved using the established script-context route.

## Applied review fixes

- Bound the entire shared publication snapshot, including route and actor evidence;
  matching file pins alone do not prevent cross-snapshot splicing.
- Bound complete selected decision/publication records and the actual purpose
  decision in the lifecycle event snapshot, retaining case/version/hash scope.
- Preserved array length and JSON key-order independence during snapshot comparison.
- Guarded malformed legacy input shapes before calling validators with stricter
  object contracts. Retained all false writer/authority/publication flags.

The existing native writer and old validators were not repointed. General native
relationship mutation remains unqualified; no new track completion or archive move.


## Proposal-phase review continuation

The before-write proposal now shares the purpose/pin/publication intent checks
with post-effect validation and explicitly rejects an effect property. Review
confirmed that future effect receipts are never manufactured and that the old
post-effect API still requires actual effect/history evidence. A whitespace-
wrapped wildcard subject token now refuses in both phases; its regression check
extends the existing token test. Six new proposal cases plus all affected prior
cases pass:42 tests. Native mutation, authority and runtime acceptance remain
unqualified. No native object or existing field/schema was changed.
