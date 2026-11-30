# Review Report: lifecycle binary-copy preparation boundaries

## Summary
The local copy-fragment helper now refuses misleading source paths and credential-bearing site URLs before constructing an action. This is a local preparation fix, not native publication qualification or full lifecycle acceptance.

## Verification Checks
- [x] Plan compliance: advances LC-Q05/LC-A07 publication-refusal preparation; native wrong-destination/missing-receipt and replay evidence remain pending.
- [x] Style compliance: existing small explicit validation helpers and synthetic fixtures retained.
- [x] New tests: source traversal, source backslash and site credentials reproduce three previously accepted invalid cases.
- [x] Test results: 25 focused tests passed on actual repo-local Python 3.15.1 across binary publication, emitted publication graph and remaining purpose adverse predicates.
- [x] Preservation: valid existing copy preparation, no-overwrite, disabled retries, stopped-target requirement, exact source pins and reference preservation checks still pass.

## Findings and fix
The destination validator already rejected traversal and backslashes, but the source validator only checked a URL prefix and percent-decoding parity. A source such as the synthetic `/sites/test/../other/prepared.docx` or a backslash-bearing path could pass that check. The site parser also accepted user information when the source matched it. These inputs do not demonstrate an actual native escape: the helper remains non-deployable and the copy action addresses the pinned file UID. They do violate the declared canonical same-site source contract and can produce misleading preparation evidence.

The helper now rejects traversal/percent/backslash site and source paths and site credentials, retaining its original no-query/no-fragment and source origin/site-prefix checks. The new tests failed before the fix and pass after it. Review checked the complete small diff, existing valid fixtures and emitted-graph regressions. No native flow definition, binding, activation, run, record, source byte, notification or access setting changed.

## Completion disposition
This corrective increment is complete in the existing partial technical archive. The broader lifecycle remains partial: native adverse combinations, ordinary-user and operational authority requirements are not satisfied by these tests. No active track was archived or marked accepted. The other catalogue/source chats were confirmed still running; their work was not taken over.
