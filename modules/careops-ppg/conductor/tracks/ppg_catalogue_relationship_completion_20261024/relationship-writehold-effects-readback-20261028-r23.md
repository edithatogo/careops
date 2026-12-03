# Assessment-list write-hold effects readback — 28 October 2026, R23

## Exact-target read

At `2026-10-28T10:34:36.701Z`, the retained M365 CLI SDK client read the exact
`PPG Relationship Assessments` list and its existing socket/alert routes. The
read found one subscription, 11 first-party receivers for event types
10001–10011, zero list rules and two alerts. Both alerts target the separate
`Documents` list. The native effects digest is unchanged from the prior
qualified read (`3c11d66c…f532e6bb`). No native writes, alert sends or
subscription changes occurred.

The subscription and live socket have matching ID, client state and expiry
(`2026-10-28T23:50:34.3281359Z`). Their notification URLs share origin, path and
token; the socket URL carries the additional `applicationId` parameter and it
matches the retained qualification. The full URL strings are therefore
expected to differ. This resolves the prior endpoint-string comparison as a
comparison-method issue, not a changed subscription. The exact raw values remain
in the private receipt.

## Qualification remains expired

The one-hour effects qualification observed at `08:24:49.590Z` is expired. Its
accessible Default-environment Power Automate inspection covered 65 definitions
(32 active) and is too old to authorize a write now. The current list/socket
read confirms the native effects surface, but does not refresh that flow
inventory or produce a new effects qualification. The assessment writer stays
held until the existing PAC route returns a fresh, bounded flow inventory and
the combined effects check passes. No subscription or settings changes are
needed for this read.

The private exact read is under
`.local/relationship-writehold-current-20261028-r23/`: `summary.json`
SHA-256 `f883ec39989e97c412a02dc732f836bb2dfb03e037ab05c24e6aac3947246060`;
`raw-effects.json` SHA-256
`cd775e73434a9d6399fc09544889ddbdc32749e489a1bb1a51c663589e2bdfe3`.
Both files have mode `0600` and contain service endpoint data; do not publish
them. This check is scoped to the exact list and current accessible service
binding, not tenant-wide automation coverage.
