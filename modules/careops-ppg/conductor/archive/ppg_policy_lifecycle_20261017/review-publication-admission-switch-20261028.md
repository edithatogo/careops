# Review Report: publication admission across Switch branches

## Summary
The local publisher admission checker now discovers native I/O in Switch cases and defaults, closing a bypass in its existing input-dominance check. The four qualified native candidate graphs remain exactly unchanged. Full lifecycle acceptance remains incomplete.

## Verification Checks
- [x] Plan compliance: independent review/fix of completed LC-Q05 while the native owner continues LC-Q06–09.
- [x] Style compliance: small traversal correction using the existing guard and existing synthetic fixtures.
- [x] New tests: both Switch-case and default-branch bypasses reproduced before the fix.
- [x] Results: 24 focused publication admission/versioned/binary-graph tests pass on repo-local Python 3.15.1.
- [x] Existing evidence retained: all four full publication candidates, bindings and build audits exactly reproduce from the current source after the fix; no native rerun needed for unchanged graphs.

## Finding and fix
The helper's native-I/O traversal inspected nested actions and If else branches, while its native graph auditor and flattener also support Switch cases/defaults. A root Switch with a nested copy operation and no validation dependency was therefore accepted even though input validation did not dominate that operation. The source-definition hash is still required; this finding concerns the guard's promise when assembling an explicitly reviewed modified profile, not an assertion that an unreviewed native flow was deployed.

Two synthetic regressions construct those previously accepted bypasses. The traversal now inspects cases and defaults recursively and refuses them through the existing dominance guard. No writer, trigger, connection, payload, admission rule or native definition was otherwise changed.

Independent reproduction uses the retained source/purpose/producer/checkpoint bindings, reconstructs all four complete candidates and compares the original outputs exactly: positive/wrong-destination/missing-receipt each 392 actions, copy admission 383, maximum depth seven and maximum string length 7,300. Earlier native first/replay evidence therefore remains applicable at its recorded scope. Private failure/test/reproduction evidence is `.local/lifecycle-publication-review-20261028/`.

## Ownership and completion
Current chat status confirms Workbench/integration remains active on closure/review-rule qualification. Its shared isolated flow, journals, fixtures and in-flight files were not changed; this review used the retained qualified management client for read-only observation. No new flow, native business action, activation, message, permission, licence or connection was introduced by this increment.

This review fix is complete in the existing partial technical archive. LC-Q02/06–09 and original broader acceptance requirements remain for the native owner; do not mark the whole lifecycle complete or create an accepted completion archive from this local fix.
