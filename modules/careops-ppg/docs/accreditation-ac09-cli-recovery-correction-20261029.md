# AC-09 CLI access and requirement recovery correction — 29 October 2026

Disposition: owner CLI missing/changed-artifact behavior and the current 533-node
requirement recovery are qualified. AC-09 remains partial pending the consolidated
selected typed-workflow/file manifest and final reference coverage.

## Review Report: qualified CLI reader and recovery summaries

### Summary

Replaced the evidence CLI's implicit-authentication probe and corrected a genuine
missing-summary recovery defect, retaining native source records, permissions,
histories and explicit Unknown/Proposed business states.

### Verification Checks

- [x] **Plan Compliance**: owner-facing native missing/changed checks and current requirement recovery corrected; complete selected-workflow manifest still open.
- [x] **Style Compliance**: existing saved Microsoft CLI workload, private bindings and scoped native objects retained; no new client, service, premium dependency or permission change.
- [x] **New Tests**: silent-only identity/target guards, no retry/redirect behavior, sanitized errors and scope-limited recovery schema extension.
- [x] **Test Coverage**: 40 focused Python tests across evidence CLI, source preparation and citation checks; nine Node reader/schema-effect tests. Native cases below supply actual service proof.
- [x] **Test Results**: focused tests pass on repo-local Python 3.15.1; scoped whitespace checks pass. No remote CI result is claimed.

## Findings and fixes

### Implicit authentication during an evidence read

The old Client invoked bare `m365 status` before its read. The installed CLI can
start its stock authentication route from that path. Client now calls the maintained
`tools/cited-evidence/cli-read.mjs` adapter with the verified private workload binding.
The adapter pins SDK version 12.0.0-beta.f682e10, restores the same named browser-auth
connection, checks client/account/object/tenant, acquires silently, validates SDK
identity/expiry and reads the exact site's current user. It exposes only bounded
GET requests, with redirects and automatic retries disabled. Tokens remain within
the CLI SDK/process; no cache or credential transfer, sign-in or profile reset occurs.

Private configs now include the retained sdkDirectory and account objectId. Existing
incomplete configs fail closed rather than using an older authentication fallback.
The operator guide is updated. Native error bodies, protected titles/snippets,
headers and tokens are not returned in error receipts; only closed status/reason
classifications reach the CLI. The two-million-byte evidence response bound remains.

### Recovery schema omitted human-editable summaries

A fresh source/recovery audit matched all 533 expected keys and their codes, kinds,
parents, publication/edition/capture/hash, source URL and locator values. Titles and
source-page link fragments also matched. It found that the isolated target lacked
RequirementText entirely: 159 populated source summaries were absent, while 374
source values were null. Matching counts and hierarchy alone did not prove recovery.

After fresh exact-owner/operation permissions, schema absence and automation-effect
checks, one nullable plain-text Note field was added only to the existing isolated
requirement register. Its type matches the source; no source schema, ACL or existing
column was modified. The schema guard permits field creation on this exact existing
recovery target and refuses list creation, sharing, deletion or other templates.
The existing first-party real-time subscription/11 handlers were qualified through
the retained strict helper, and a fresh read inspected 95 accessible flow definitions.
No run, activation, notification setting change or message was requested.

The 159 non-null source values were copied in batches of at most 20, using a fresh
source check, exact destination ETag, one-send journal and metadata-only MERGE for
each row. Existing non-null conflicting recovery text would hold for reconciliation;
no human value is overwritten by default. All 159 updates returned 204. Every update
was read back, all other stored non-system fields were compared, and every earlier
native history entry was preserved alongside one appended version. The established
history projector checks current flags and separately validates shared storage
metrics. The 374 null values remain null; no summary was invented.

Replay sent zero writes. A fresh six-page source and six-page recovery read matched
all expected keys and values with **zero differences**, including RequirementText.
Source ETags and list modification time remain unchanged. The three pre-existing
non-target source rows remain outside this 533-key cohort and were not modified.
These are human-editable summaries, kept distinct from normative prose in the
rights-qualified capture; no source text or summary bodies are published here.

## Native owner-facing artifact checks

The normal product CLI lookup retrieved the selected synthetic current file through
the new adapter. Its captured/current version 2.0 passed online validation. A
selected nonexistent synthetic path produced `missing` and an owner response of
`unknown`, with no claims, source text, native pin, native file identity or raw file.
No protected native error body or snippet was exposed.

A coherent historical capture was reconstructed from the retained original native
1.0 metadata pin and fresh native historical 1.0 bytes already hash-verified in
AC-06. This is explicitly not represented as a new current-head lookup. The same
product validator passed its offline capture consistency, then refused to treat it
as current against actual native 2.0 with `native_version_changed`. No live file
was edited to produce this test and both versions remain retained. Mechanical
validity does not establish source authority, sufficiency, clinical approval or
readiness; policyApproved remains false and no paid AI runtime is used.

One initial current-head validation returned a generic native_read_failed result.
It is retained privately; a separate read after diagnostic hardening passed. No
automatic retry was introduced, no credential/profile changed and no root cause
for that first failure is asserted. A test-selection import error was resolved by
using the consumer tests' existing tests-path context; the coherent focused run
passed all 40 tests. These observations are not hidden as a first-attempt clean run.

## Evidence and remaining scope

Private evidence root: `.local/accreditation-ac09-owner-artifacts-20261028-r1/`.
`verification-receipt.json` hashes the field/schema readback, conditional/restoration
and replay receipts, complete post-restoration corpus, owner missing response,
current/historical validations and historical reconstruction provenance. Per-row
preimages, exact source values, transport journals and full version histories remain
private. The field addition and 159 updates affected only the isolated recovery
register; source requirements, permissions and live workflow records are unchanged.

The complete selected source/evidence/mapping/assessment/request/narrative/improvement/
decision/file manifest and final reference reconciliation remain to be consolidated.
Do not substitute this corpus correction for that full selected-case gate or infer
whole-library/all-history/tenant recovery. Other-user access remains on the roadmap;
no authenticated restricted-user or native UI rendering proof is claimed here.
Existing recurring-service owner-alert limitations remain unchanged and do not gain
unattended no-email acceptance from these manual checks.
