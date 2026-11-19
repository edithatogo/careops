# Relationship-list effects revalidation — 25 October 2026

At 11:45 UTC, CLI for Microsoft 365 read the existing `PPG Document
Relationships` list and confirmed the list identity and 31-row count. A separate
read of that exact list's existing webhook returned one subscription bound to
the same list, with the SharePoint first-party realtime endpoint. Its native
expiry was `2026-10-25T11:23:41.5399306Z`, already elapsed at observation time.
No webhook or list changes were made.

The prior exact-effects qualification in the item 708 receipt is no longer
reusable for new writes: the subscription is expired and its current socket and
side-effect bindings have not been requalified. No further relationship row is
published until the existing lifecycle is freshly qualified for this exact
list and scope. This hold concerns technical effects only; it makes no clinical
or authority determination. Assessment-row writes remain separately governed
by the assessment-list hold.

The on-demand item 725 candidate's exact direct endpoint pair was read against
the current relationship list and returned no existing row. This does not
override the effects hold or authorize publication. No assessment row,
relationship, subscription, schedule, or notification was changed in this
revalidation.
