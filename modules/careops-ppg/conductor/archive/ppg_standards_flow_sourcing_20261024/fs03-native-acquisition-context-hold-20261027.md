# One-time NSQHS native acquisition and context hold — 27 October 2026

The one-time manual run used the exact double-slash PDF `href` on the selected
NSQHS page. The single-slash source claim remains separate; no redirect or URL
equivalence is inferred. The flow remained manual-only and was returned to
Stopped with its owner failure alert off. No schedule or notification was
enabled.

Run `PRIVATE-NATIVE-RUN-0004` copied the selected page and PDF into
the dedicated qualification staging paths after both initial stage probes
returned `NotFound`. The PDF upload and page copy actions succeeded. The flow
then read the staged content, checked stable metadata, and ran the supplied-byte
hash action. The PDF was 2,794,382 bytes with SHA-256
`f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`; the page
was 324,072 bytes with SHA-256
`667f2fa21a0f5086fc6c276a31859cadabf8518e51b90b9f4375679b7e19e024`. A separate
read through the retained SharePoint SDK binding read each staged file between
stable before/after metadata snapshots and reproduced both byte counts and
hashes. The sanitized native readback is
[`.local/fs03-one-time-acquisition-20261027-r1/native-stage-readback.json`](../../../.local/fs03-one-time-acquisition-20261027-r1/native-stage-readback.json).

The flow failed closed at `Context_initial` before creating or resuming an
observation, claim, occurrence, or commit. The guard still pins the previous
staged PDF identity (`PRIVATE-NATIVE-DRIVE-ITEM-0001`, ETag version 1), while
the fresh qualification path now contains a different file identity
(`PRIVATE-NATIVE-DRIVE-ITEM-0002`, ETag version 1). The new Profile path and
the persisted association precondition were therefore not reconciled as one
binding. This is a specific contract defect, not evidence of changed catalogue
rows or of an incorrect PDF hash.

No catalogue or relationship record was written, no new observation or
association replay was completed in this run, and the acquisition remains
`nativeAcquisitionQualified=false` / `fullAcquisitionQualified=false`. Earlier
replay evidence concerns the existing association claim and its prior staged
file; it is not reported as replay of this fresh acquisition. Preserve both
stage identities and the failed run history. Do not repeat this qualification
ID: its lease allows one invocation and its first invocation has now acquired
and retained the new bytes.

The flow is Stopped after the terminal run. Its trigger remains Request/Button;
owner failure alerts are Off. The captured native run is a fresh technical
acquisition/readback result, not source-provenance authentication, catalogue
promotion, policy approval, or clinical acceptance.

## Related write hold

A fresh exact SharePoint effects read at 12:27Z found the relationship-list
subscription active until 13:27Z and the assessment-list subscription expired
at 12:21:57Z. The latest exact list snapshot at 12:29Z remains 987 catalogue,
987 assessment, and 48 unique Proposed relationship rows. Assessment states
remain 11 candidates, 25 no-finding, 829 needing relationship review, 100
needing evidence, and 22 source/extraction holds; 36 are complete and no current
authority is verified. All 987 assessment memberships match the catalogue.
The expired assessment subscription leaves the assessment-row writer on hold;
no assessment row was written in this checkpoint.
