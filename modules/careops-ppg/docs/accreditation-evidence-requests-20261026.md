# AC-11 request lifecycle contract (local fixture)

The AC-11 partial, empty-list and open-check statements below describe the dated checkpoint. Later fictional owner-only request and narrative technical acceptance is separate.

## Validator review fix — 27 October 2026

The local validator previously parsed only the first ten characters of date
fields, allowing a valid date followed by malformed text to pass. It now accepts
only an exact ISO calendar date or a parseable ISO timestamp and rejects
trailing garbage. The focused request suite passes 18 tests on repo-local
Python 3.15.1. This local fixture check does not qualify native event ordering,
operational identity, notification paths, or request/response persistence.

This increment defines and tests a local-only request-to-reviewed-evidence
lifecycle. It is not a native SharePoint write or a real operational assignment.
The fixture is entirely fictional; `nativeWrites` is false and delivery,
email, direct alerts and indirect alerts are disabled.

Each request is keyed to one review context, assessment, exact expectation
version, requirement, scope and due date. Its stable identity is fingerprinted
for conditional replay. Owner and delegate changes append dated assignment
events with a previous-event link. A scoped work view exposes only the request,
assessment and expectation keys, due date and state to the named owner or
delegate.

The narrative fixture keeps an editable body, exact mapping/evidence-version/
locator citations, explicit gap and improvement references, editor identity and
date. Its second version supersedes the first without replacing it. Replaying a
stale version against a changed human edit conflicts; an unchanged version is a
no-op, and a new version appends only after the current version.

Response events retain the exact mapping and evidence-version keys. A mapping
must belong to the linked assessment and match the request's requirement,
scope and context. Review cannot silently change the evidence version. Received,
reviewed, accepted and rejected remain separate states; closure requires a
human decision reference, identity and rationale plus an accepted response.
The acceptance is only request-response handling: it leaves assessment
applicability and outcome Unknown.

Unchanged replay is idempotent and retains later human-edited fields. A changed
stable identity or identity drift produces a conditional conflict rather than
overwriting data. The test fixture includes both a completed request with a
three-event response history and a separate overdue open request; the fixture
retains a prior owner assignment and explicitly records reassignment.

Focused verification used repository Python 3.15.1 with offline pytest: 50
tests and 2 subtests passed. The deterministic validator receipt is at
`.local/accreditation-ac11-requests-20261026/validation.json`. AC-11 remains
partial. The native request, request-event and assessment-narrative list schemas
are now qualified through exact CLI readback (14, 21 and 15 fields respectively);
the six-list migration evidence is in
[`accreditation-native-schema-20261026.md`](accreditation-native-schema-20261026.md).
No request or narrative items have been written. Item save/readback, user-facing
links, version-history preservation, notification-path inspection, conflict and
replay behavior, and live response handling remain open.
