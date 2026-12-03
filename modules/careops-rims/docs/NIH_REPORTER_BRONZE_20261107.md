# NIH RePORTER committed raw generation — 7 November 2026

The accepted1,351-key publication snapshot supplies1,293 valid exact PMIDs.
All were queried through six complete publication-search batches.18 PMIDs have
34 returned publication/core-project references involving25 distinct core projects.
The other1,275 have no returned reference in this captured source query; that is
not proof of no research funding. All25 explicitly named latest application IDs
were then retrieved as complete project objects, without field selection.

The official [publication API](https://api.reporter.nih.gov/#publication-data-io)
was checked through the internal browser. Multiple exact PMID values are supported;
250-ID batches, limit500, sorted offset paging and complete count/identity checks
avoid1,293 separate requests. Requests were paced below one/second. The first
successful complete batch was reused; five new publication requests and one exact
application search followed. No retry or new authentication was needed. The
previous official-example sample is not repository coverage and was not substituted.

All original JSON, unknown fields, exact requests, response headers, source dates
and per-batch completeness remain private. Manifest file hashes and projection
hashes reconcile. The existing create-only SharePoint archive route stored four
objects with exact native byte readback. Full isolated restoration verifies all14
original files. Existing last-good archives and source/native owners remain.

Private resume: `private/ops/nih-reporter-bronze-20261107/final-acceptance.json`;
includes scope.json, generation/manifest.json, raw publication pages, full project
response/request/metadata, project-acceptance.json, archive binding/plan,
local-restore.json and archive-native-01/acceptance.json. Reuse those exact source
outcomes; no new collector or scheduled check is needed to prove this generation.
The reusable bounded capture is [nih_reporter_source.py](../scripts/nih_reporter_source.py).

## Boundaries and next work

This is B1/B2 source completion for the selected PMID snapshot and named latest
applications. RePORTER includes non-NIH agencies. Core projects, fiscal/application
records, institutional attribution, awards and open opportunities are different
grains. No CHHHS award identity, funded output, eligibility or employment is inferred.
Full award history beyond the named latest applications is outside this generation.
58 canonical keys have no usable PMID in the selected snapshot; no identifier is
invented for them. Counts do not change the canonical publication register.

The existing offline single-PMID relationship projector remains unchanged. This
new declared batched raw profile needs its own silver integration before that
projector or any live model can consume it; no compatibility or native consumer
adoption is claimed.15 focused capture/existing-projector tests and446 project
checks pass. Conductor validation passes; no full-suite pass is claimed over the
existing unrelated Word dependency gap.

Next actionable expansion is selected Grants.gov opportunity coverage, reusing
accepted single-opportunity/archive evidence. Wider OpenAIRE, conditional sources
and held Semantic Scholar remain explicitly outstanding. Overall B2 is not complete.
Emails, notifications and scheduled verification remain in the final track, last.
