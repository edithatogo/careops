# Relationship guard contracts

Relationship validation preserves reviewed and withdrawn states, source keys,
typed identities and duplicate/orphan checks. Award identifiers retain their
funder namespace. Namespace comparison may detect disagreement or ambiguous
aliases; it does not rewrite keys, decide funder identity or merge sources.
Multiple candidate affiliation targets are rejected rather than guessed; a
single candidate remains subject to review.

Existing event identifiers have several historical constructions. Their common
prefix does not prove that different tuples refer to the same event. Do not
replace default keys or replay live intents on the basis of local recomputation.
Any migration needs an owned, frozen inventory of identities, statuses,
attempts and provider associations, plus native key constraints. A reader must
preserve unknown and pending claims, reject ambiguous formats and avoid
inventing missing identity components.

Source validation does not establish native identity, cardinality or recovery
acceptance. Those remain separate from source preparation and tests.
