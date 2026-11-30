# Review Report: Surveillance direct CLI acquisition

## Summary

The bounded manual CLI producer is implemented and qualified; SV-05's useful-change
and scheduled-runtime acceptance remain incomplete.

## Verification Checks

- [x] **Plan Compliance**: Partial overall; direct acquisition now works for the
  selected pair, without substituting a manual run for scheduled execution.
- [x] **Style Compliance**: Pass; existing capture/compare consumer, source registry,
  private evidence, immutable baselines and browser fallback retained.
- [x] **New Tests**: Six targeted Node tests; no native mutation or send tests.
- [x] **Test Coverage**: Exact scope, complete observations, no-body denial/missing/
  redirect failures, format/challenge/size refusal, transport failure without retry,
  notification/promotion refusal and preservation of existing output.
- [x] **Test Results**: All six pass on Node26.12.1. Both actual selected GETs pass;
  ingestion and copied-snapshot report equality pass on repo-local Python3.15.1.
  All26 existing focused capture/comparison/annotation tests also pass.

## Applied review fixes

Explicitly require a known source key before URL comparison; otherwise two
undefined values could pass a missing-key equality check. The regression proves
refusal before network/output. Retain only relevant response headers, excluding
cookies, and label captured bytes as decoded HTTP response bodies. Preserve actual
opaque ETags. Keep raw HTML changes visible even when selected article text/links
are equal. Source-family scope remains the maintained NSQHS pair, not the older
QH two-page pilot.

## Disposition

Accept the manual producer in the existing partial archive. Hosted CI is configured
but not claimed executed for this increment. No useful real change, applicability,
schedule/native-flow runtime, notification or baseline promotion is inferred.
Overall status remains `in_progress`, full acceptance false.

[Current operating route](../../../tools/source-surveillance/README.md).
