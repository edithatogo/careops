# Native accreditation narrative pilot — 26 October 2026

This is a technical test against the existing synthetic NSQHS pilot in the
existing workbench site. It uses no patient, staff, care, audit, or
compliance data and makes no substantive assessment or readiness claim.

The assigned CLI writer was confirmed through the site owner membership route. The existing synthetic context, assessment, mapping,
evidence-version, and requirement identities were freshly read before writing.
The two assessment outcomes were `Unknown`; no request item existed.

One narrative item was created for
`narrative:nsqhs-tech-pilot-20261025:action-1.01`. Native Lookup fields resolve
to `review-context:nsqhs-tech-pilot-20261025`,
`assessment:nsqhs-tech-pilot-20261025:action-1.01`, and
`nsqhs-2-2021-1.01`. An expanded SharePoint REST read returned those exact
related stable keys. A reverse query by requirement returned exactly this one
item. Its citations preserve the May 2021 second-edition capture key and page
locator, plus the synthetic evidence-version key, fixture locator, and SHA-256;
no normative text is copied into the narrative.

The original logical version 1.0 remains in SharePoint history. A controlled
edit added a clearly labeled manual-edit preservation sentinel; logical version
2.0 now supersedes 1.0, and native SharePoint history retains versions 1.0,
2.0, and 3.0. At the time of this read the record had ETag `"3"`. A stale conditional update
using ETag `"2"` was rejected with HTTP 412. Subsequent exact-identity replay
read one matching item, kept the sentinel and version history, and performed no
create or update. The rejected payload is absent. The linked assessments still
read `Unknown` for applicability and outcome.

At this 26 October checkpoint, this did not prove a real review. No request
or response record was created because the source-backed local accreditation
expectation required by AC-10 has not been qualified. Notification paths,
restricted-principal access, and isolated recovery remained open at that checkpoint; later technical request and recovery evidence is recorded in the owner track. Other-user testing is roadmap work. Receipts are
retained privately under
`.local/accreditation-native-links-v1-20261026/`.
