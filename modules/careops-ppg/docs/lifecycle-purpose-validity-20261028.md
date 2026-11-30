# Recorded purpose cancellation and expiry — 28 October 2026

Explicit fictional cancellation and expiry holds are qualified through the
existing native assurance schema and purpose workflow. Earlier assertions stay
intact. The selected requirement LC-Q04 is complete for this recorded-hold route;
automatic deadline expiry, real delegation and real approval decisions are not
introduced or qualified.

## Existing-permission implementation

The live assurance schema has Recorded decisions with Rejected/Deferred outcomes
and superseding links. It has no Cancelled/Expired state or expiry field. The
route therefore appends a supported recorded Rejected decision for cancellation,
or a recorded Deferred decision for an explicitly evidenced expiry. Both retain
an open condition and exact ParentEventUID/SupersedesEventUID links. The native
consumer reads the complete history and holds progression; no prior assertion,
readiness finding, policy status or relationship is rewritten.

The offline [disposition helper](../scripts/ppg_purpose_disposition.py) accepts
only complete recorded fictional purpose targets and a bounded explicit request.
It preserves case/document/version/hash, drops native audit/identity fields,
uses the existing assurance validator and refuses self-identities, malformed
inputs, future target/expiry instants relative to recording time and overlong
native Text values. Expiry requires an explicit
timezone-qualified instant after the target assertion and reached as of recording.
The helper normalizes recorded business time to UTC and compares native 100 ns
precision without silently truncating the seventh fractional digit.

These dates are declared technical fixture inputs. A person must determine a
real assertion's validity period and record any actual decision through the
existing authorised route. The helper is not a scheduler or automatic expiry
service, and the runtime does not invent a policy interval from these examples.

## Native qualification

Two isolated Lists inherit existing site permissions and each copy 26 relevant
field definitions. Native types, choices/content attributes and unique indexed
required EventUID/Text255 are independently verified. Four source-backed
fictional assertions are retained in each test history without copying native
Created/Modified/author stamps. Their source identities and business occurrence
dates are preserved; native audit records the actual test-copy creation.
Original cases, histories, schemas and completed fixtures remain untouched.

Each scenario first proves that its copied four-purpose chain is consistent
with current native preparation/readiness. A versioned JSON evidence file is
then stored create-only in the existing evidence library and independently
byte/pin/permission verified. Only after this positive control is one explicit
superseding hold appended. The exact unchanged native authorisation input is
resubmitted first/replay against that same definition.

| Scenario | Positive control | Hold first/replay | Complete actions | Observed result |
|---|---:|---:|---:|---|
| Recorded cancellation | 1 | 2 | 615 | Rejected superseder found; history false; creator Skipped |
| Recorded expiry | 1 | 2 | 615 | Deferred superseder and explicit expiry evidence retained; history false; creator Skipped |
| **Total** | **2** | **4** | **1,230** | **Six terminal native runs; zero purpose creates** |

Preparation and readiness remain current and consistent on all six runs. Each
negative run reaches the actual purpose-history guard, identifies exactly its
one new problem/superseder and skips the purpose receipt/creator. Succeeded run
status means an expected held outcome, not an accepted authorisation. Identical
replay preserves all five rows of each isolated history. Separate targets ensure
the cancellation cannot account for the expiry hold.

All 88 earlier run identities/statuses remain, with six new runs and 94 total.
All 283 original case/history rows preserve every business/audit field apart
from response-only odata.id. Eight earlier assertion copies, both new hold
records and both JSON evidence files remain intact; final native downloads are
byte-exact with stable pins. Original flow definition/connections are restored,
Stopped, owner alerts Off and zero live runs. No contact, premium connector,
Copilot, licence, consent, permission or scheduling change was used.

## Review and assurance

Twenty-six focused Python 3.15.1 tests pass. Review corrected UTC normalization
and exact native fractional timestamp handling; the current reviewed helper
reproduces both stored native payloads exactly. Native audit is never backdated.
The cancellation replay initially remained Running after observation ended. Its
same native handle was polled to Succeeded and complete action evidence acquired;
no additional submission or business retry was sent.

See [review](../conductor/archive/ppg_policy_lifecycle_20261017/review-purpose-validity-20261028.md)
and [remaining qualification](lifecycle-remaining-qualification-20261028.md).
Publication refusals, remaining closure/review-rule and entry/ownership guards,
other concrete recovery windows and final cross-document assurance remain open.
Broader lifecycle/clinical acceptance remains false; deferred third-party work
stays outside this lane.

Private authoritative evidence:
`.local/lifecycle-purpose-validity-20261028/final-assurance.json`, native fields,
source/seed/hold/evidence snapshots, exact inputs and complete run/action maps,
one-send intents/readbacks and the same directory's final verification files.
