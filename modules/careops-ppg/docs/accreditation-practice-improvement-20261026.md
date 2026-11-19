# AC-12 practice-to-improvement traceability (local fixture)

The AC-12 partial status and native gaps below are historical. Later fictional owner-only technical acceptance is distinct from actual practice or human judgement; other-user testing is roadmap work.

This increment validates a fictional, local-only chain from a sampled practice
observation to a requirement finding, a versioned reference to an existing
action record, baseline/follow-up measurements and a dated human effectiveness
judgement. It does not create or mutate an action record. The case retains the
source system, action type, stable key and version, along with owner-role and
due-date references.

Observation and measurement records retain method/period, sample size,
limitations, access class and exact evidence-version identity. The same
indicator version is used for baseline and follow-up with explicit numerator
and denominator values. The human judgement remains `inconclusive`; completing
the referenced action does not imply effectiveness or change the linked
assessment, which remains Unknown. No readiness score is computed.

Scope reuse is represented with an explicit source mapping and a separate
target-scope mapping. Its decision is Unknown and `AutoInherited` is false.
Reverse navigation from accessible evidence returns record keys through the
observation, finding, action reference, measurement and judgement. The
restricted-principal fixture returns only a generic restricted state with null
title/snippet and no reverse links. These are local contract checks, not a
native SharePoint ACL test.

Focused verification used Python 3.15.1 and offline pytest: 61 tests and 2
subtests passed. The deterministic result is retained at
`.local/accreditation-ac12-improvement-20261026/validation.json`. AC-12 remains
partial. The native improvement-case list schema is now qualified through exact
CLI readback (21 fields); the six-list migration evidence is in
[`accreditation-native-schema-20261026.md`](accreditation-native-schema-20261026.md).
The focused `tests/test_accreditation_improvement.py` file was rerun on 26
October under Python 3.15.1 with offline pytest 9.0.3: 11 tests passed.
That initial snapshot preceded the retained synthetic native case. The current
28 October readback confirms that technical case and its exact forward/reverse
links. A real practice observation, action-owner reference, measurement pair,
human effectiveness judgement and authenticated restricted-principal readback
remain open. The writer's nested Owners-group role
qualifies the CLI route but not the restricted-user probe. No permissions were
changed.

A 27 October local security review found that a malformed string allow-list could
pass substring membership and reveal fixture title/snippet details when the view
helper was called without prior case validation. The helper now fails closed on
malformed access maps and allow-lists; restricted output contains no titles,
snippets or reverse links. The focused improvement suite passes 22 tests on
repo-local Python 3.15.1, with compilation and `git diff --check` clean. This is
local fixture behavior only; native authenticated restricted-user behavior
remains unqualified.

Current implementation and review: [28 October workflow review](accreditation-ac06-ac11-ac12-workflow-review-20261028.md).
