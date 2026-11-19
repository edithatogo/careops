# FS-03 resume replay readback — 27 October 2026

This receipt records the duplicate-free resume of the selected NSQHS
double-slash URL run. It supplements the live-flow status in
[`fs03-producer-status.md`](fs03-producer-status.md); it does not qualify the
source-provenance or acquisition flags in the native observation.

## Exact run and binding

- Flow: `PRIVATE-NATIVE-BINDING-0081`,
  `PPG | Fixed-source URL qualification 0664a4c6`.
- Origin run: `PRIVATE-NATIVE-RUN-0010`.
- Resume run: `PRIVATE-NATIVE-RUN-0011`, completed Succeeded at
  `2026-10-27T13:02:26.8998705Z`.
- The deterministic replay identifier matches the exact retained source-replay
  claim; its value remains in the private native receipt.
- Requested PDF URL is the exact double-slash page link. The page hash is
  324,072 bytes / `667f2fa21a0f5086fc6c276a31859cadabf8518e51b90b9f4375679b7e19e024`.
  The PDF hash is 2,794,382 bytes /
  `f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`.

## Native replay evidence

The resumed run returned `created=false`, `resumed=true`, and the origin run ID
above. It read the same observation receipt (UID
`PRIVATE-NATIVE-BINDING-0087`, ETag version 1) and verified the same
association occurrence key `241c52b03c217953bc8fe778219322406be71b174ba83378b1e7c8deb26307ff`
and commit. The receipt hash matched the expected byte count and SHA-256.
Replay changed zero catalogue rows, created zero original captures and advanced
no checkpoint.

The flow was temporarily Started for this single manual resume, then returned
to Stopped. Its trigger remains Request/Button. No schedule or notification was
enabled.

## Acceptance limits

The native observation still references the pre-existing stage file and retains
`finalSourceURL=null`, `redirectsVerified=false`,
`sourceProvenanceAuthenticated=false`, `nativeAcquisitionQualified=false`,
`fullAcquisitionQualified=false`, and `clinicalApplicabilityAccepted=false`.
Byte parity, native observation readback and duplicate-free resume are proven
for this binding. End-to-end source provenance and native acquisition remain
unqualified. No catalogue promotion, checkpoint advancement or clinical
acceptance is evidenced. Keep the historical single-slash claim distinct.
