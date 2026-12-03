# Assessment-list effects refresh — 27 October 2026

This is a read-only refresh of the existing effects qualification for the
`PPG Relationship Assessments` list. Its private native receipt is
`.local/relationship-writehold-current-20261027-r9/effects-diagnosis.json`.

At `2026-10-27T13:10:06Z`, the supported retained Microsoft 365 CLI adapter
read the exact list subscription collection twice, event receivers, list rules,
socket registration, alerts and a freshly retrieved PAC flow inventory. No
native writes or email sends occurred.

- One system-managed list subscription remained present, but its expiry was
  `2026-10-27T12:57:24Z`; it was inactive at observation time. Its socket
  registration carried a different expiry, so the socket did not match the
  subscription. The validator rejected qualification with
  `UNQUALIFIED_SUBSCRIPTION`.
- Eleven SharePoint webhook receivers were present for event types 10001–10011;
  each endpoint matched the subscription notification endpoint.
- The exact list returned zero rules. Two SharePoint alerts targeted the
  separate `Documents` list, not the assessment list.
- The current accessible Default-environment PAC inventory returned 65 flows;
  all 65 definitions were parsed. It contained 32 active flows and no
  assessment-list references. The scope is that accessible environment, not a
  tenant-wide absence claim.

The previous short-lived effects qualification cannot authorize another
assessment-row write. Keep the production write hold in place until the exact
subscription/socket registration is current and the guarded validator returns
qualified. Do not renew or replace the subscription, alter alerts, or change
flow settings as part of this read-only refresh.
