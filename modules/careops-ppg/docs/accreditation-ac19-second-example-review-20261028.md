# Review Report: AC-19 second workflow example

## Summary

A reproducible local fictional quality-improvement example is implemented and reviewed; native AC-19 acceptance remains partial behind AC-18.

## Verification Checks

- [x] **Plan Compliance**: Partial — local context, separate evidence judgements, observation, change/access/snapshot/replay checks implemented; native form/save/access/recovery unqualified.
- [x] **Style Compliance**: Pass — existing shared graph, change-lead, access and snapshot helpers reused; no dependency, service or premium capability added.
- [x] **New Tests**: Yes — ten second-example regressions.
- [x] **Test Coverage**: Partial — local fictional portability only; no native or actual Stroke-source qualification inferred.
- [x] **Test Results**: Passed — Python 3.15.1, 74 affected tests across second example, shared contract and improvement. CLI execution and pinned combined snapshot restore passed.

## Implemented example

`tests/fixtures/accreditation/second-example.json` contains a clearly fictional Stroke-shaped quality statement and a separately identified NSQHS-shaped action in different framework editions. They share one fictional audit evidence version and the same explicit scope/period, with independent proposed relevance mappings and Unknown assessments. Fictional identities cannot substitute for catalogue-owned Stroke publication/edition/capture keys or normative publisher statements.

The context needs no CycleKey, accreditor or award. A versioned fictional indicator definition and observation retain exact evidence/version, source hash/locator, period, percent unit, numerator/denominator and limitations. Missing values remain null with a reason; no rate, target, readiness score or compliance rating is invented. This is a bounded percent/proportion example, not a generic indicator computation engine or a claim that a real Stroke indicator has been implemented.

The adapter adds no shared-core schema changes. It reuses `validate_graph`, `change_leads`, `freeze`, `restore` and the existing access fixture helper. A changed evidence version produces separate review leads without rewriting prior mappings or Unknown judgements. The combined local snapshot retains graph records and the observation package, checks an independently supplied snapshot hash on restore, preserves human narrative text and replays without duplicate graph keys. Restricted fixture callers receive no title/snippet or absence disclosure. This proves local behavior, not a native ACL or isolated native restore.

## Review fixes applied

- Bound the observation period to the explicit review-context period and require canonical dates; a valid date outside the context is refused.
- Require independent scoped assessments in different frameworks and exact shared evidence mappings, rather than transferring one requirement's assessment to the other.
- Reject zero/boolean/invalid denominators, definition/version/unit mismatches, missing-data substitutions and added target/rating fields.
- Export the observation package with the graph rather than claiming graph-only restoration recovers measurements. The combined payload is hash-bound and marked `nativeRecoveryQualified=false`.

## Reproduce and evidence

Run `.venv/bin/python -m scripts.ppg_accreditation_quality_example --fixture tests/fixtures/accreditation/second-example.json --output <new-private-directory>`. Existing output directories are refused; output files use mode 0600. The CLI verifies a local round trip and produces validation and combined snapshot JSON.

Private execution: `.local/ac19-second-example-20261028-r1/`. Receipt SHA-256: `253387799db8a744dfe3854fc7154da576a564f4a1c15d70854b152efec590e1`. Local graph accounting: two frameworks, four requirements, one context, two evidence versions, four mappings and two assessments. These counts describe the complete fictional fixture; they are not Stroke source-completeness or native-population denominators.

## Remaining gates

AC-18 remains incomplete: actual source lineage, assigned catalogue identity/destination binding and native population are unresolved; AC-16 acceptance is also partial. This example does not waive those gates. After qualification, use the assigned writer to verify cycle-free native forms, exact source/evidence associations, observation save/readback, unchanged replay and human-edit preservation, evidence-change handling and isolated native recovery. Preserve all earlier source editions, captures, bindings and ownership. Do not mark AC-19 accepted or advance PMAQ native work from this local fixture alone. No native writes, flow runs, external messages or permissions changes occurred.

Other-user authenticated restricted-access testing is optional roadmap work, not an active owner-only acceptance gate.
