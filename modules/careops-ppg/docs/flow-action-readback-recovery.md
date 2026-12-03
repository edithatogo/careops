# Recovering a native flow action readback

Prefer the existing qualified CLI/API workload. The installed M365 CLI's
`flow run get --withActions` implementation uses the exact run endpoint with
`$expand=properties%2Factions`. This supplies a native action map and is a useful
supported alternative when an action-collection continuation fails. Use the
retained client/account/tenant/resource binding; a readback error does not justify
a new login client, callback workaround or business-operation resubmission.

The 28 October qualification retained its original partial 100-action page and
read failures, then acquired all **345** native actions through that expanded
route. Every action name matched the reviewed definition and every action was
terminal. Required signed action inputs/outputs were collected separately.
The attempted wider collection query was rejected; it did not change permissions
or establish that the ordinary route was unavailable.

Keep the full native response and its representation. If converting an expanded
map to rows, retain the native map key and the actual containing run identity;
do not fabricate native IDs, statuses or omitted actions. An absent action is
not automatically Skipped. Check the actual writer and terminating guard records.

In this case the service's later terminal observation advanced the reported
`endTime` while run ID, start, trigger, status, error and every other existing
field stayed exact. Both observations were preserved. A fresh exact run read
then matched the later observation, and the full expanded action map was retained.
Do not treat an initial terminal timestamp as an immutable identifier, silently
replace earlier evidence, or accept other changed fields under this exception.

Connection failures were diagnosed separately from run outcomes. IPv4 connect
timeouts and unreachable IPv6 were observed; process-local IPv4-first selection
was used for the retained workload with the normal resolver and TLS verification.
Client, account, tenant, resource, callback, permissions and shared credential
persistence stayed unchanged. Neither connection tuning nor a successful read
qualifies another resource or operation.

No schedule, notification, email, premium connector or Copilot capability is
needed. Preserve the original effect journal; recover readback through reads.
