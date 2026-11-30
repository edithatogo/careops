# FS-03 stage reuse and duplicate-free replay — 28 October 2026

## Result

With the user selecting the recommended page-linked double-slash URL, the
existing manual flow was given one on-demand invocation under isolated
qualification `PRIVATE-NATIVE-BINDING-0137`. The run succeeded at
`PRIVATE-NATIVE-RUN-0012`. The stage folder contained copies of the
already retained bytes from qualification `0556`; this run did not fetch from
the public source. M365 CLI native readback matched the pinned PDF bytes
(2,794,382; SHA-256
`f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`) and page
bytes (324,072; SHA-256
`667f2fa21a0f5086fc6c276a31859cadabf8518e51b90b9f4375679b7e19e024`).

The run persisted observation UID `PRIVATE-NATIVE-BINDING-0049` and a
verified association occurrence/commit. A separate same-key run
`PRIVATE-NATIVE-RUN-0011` read back `replayed`, verified the existing
commit and reported zero writes. Exact reads of the three bound catalogue rows
matched their saved RecordJSON/PayloadSHA256 values; all remain Proposed, with
zero catalogue changes, capture creations or checkpoint advancement. The flow
is Stopped, retains its Request/Button trigger and the same three Standard
connection references. No schedule or notification changes were made.

Private sanitized exact receipt:
`.local/fs03-recovery-replay-20261028-v1/native-run-status.json`.

## Limits

The run validates persisted-byte reuse, byte parity, observation/association
readback and same-key duplicate-free replay. It does not prove fresh public
acquisition: `uploadAttempted=false`, `finalSourceURL=null`, redirects are
unverified, provenance is unauthenticated, and both native and full acquisition
qualification remain false. Native human-edit preservation and controlled
interruption recovery remain separate acceptance items. Do not describe the
source route as fully qualified or promote the Proposed publication, edition or
capture from this evidence.

## Follow-up exact-source GET and existing native capture parity — 28 October

A bounded CLI GET of the selected URL returned HTTP 200 with zero redirects,
`application/pdf`, and 2,794,382 bytes. The response ETag was
`69b2ca1a-2aa38e`; Last-Modified was 12 March 2026. Its SHA-256 was
`f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`.

M365 CLI then read the exact existing native Capture item (item PRIVATE-SELECTED-CAPTURE-ROW, key
`capture:f943...`, still Proposed) and downloaded its linked file from
the private linked-file location. The native file
is 2,794,382 bytes, version 2.0. Exact UniqueId and ETag are retained in the
private native acquisition/replay receipts; its SHA-256 and byte-for-byte
comparison match the fresh public response. The Publication and
Edition records were also read by exact item ID; their existing keys and
payloads remain unchanged and Proposed. The native related-records URL rendered
the filtered `acsqhc:nsqhs` view, including the Publication, 2021 Edition,
Capture, retained original link and reference rows; the retained PDF URL opened
in the internal browser.

This qualifies a bounded direct-source GET plus exact native-capture
readback/byte-parity sample and ties it to the existing persisted observation,
association commit and zero-write same-key replay above. The producer run itself
reused its staged bytes (`publicSourceRefetch=false`); its
`nativeAcquisitionQualified` and `fullAcquisitionQualified` flags remain false.
Keep that limitation visible. No Capture record was created or overwritten,
catalogue row changed, checkpoint advanced, schedule enabled or notification
changed. Private exact receipt:
`.local/nsqhs-selected-url-fetch-20261028-r1/source-native-parity-receipt.json`.

## URL binding decision — 28 October

Following the selected NSQHS page link is the recommended binding for this
on-demand acquisition. Use the exact double-slash URL observed on that page:
`https://www.safetyandquality.gov.au/sites/default/files/resources/additional//national_safety_and_quality_health_service_nsqhs_standards_second_edition_-_updated_may_2021.pdf`.
Keep the URL byte-for-byte in the request and replay key. The earlier fixed
single-slash URL is a distinct request identity; equal retained GET bytes do
not establish redirect or URL equivalence. The bounded GET and existing native
capture parity for the double-slash URL are evidenced above. The live flow and
run readback below supersede the earlier snapshot wording.

## Current flow binding and run reconciliation — 28 October 2026

The exact current `m365 flow get` and bounded FlowAgent reads returned the
source-owned flow Stopped, with its Request/Button trigger, the existing three
Standard connection references, and the selected double-slash URL in the fixed
profile and `CopyFile` source. Its isolated folder is
`PRIVATE-NATIVE-BINDING-0137`. The exact current run history and
sanitized run receipt confirm manual run
`PRIVATE-NATIVE-RUN-0012` succeeded and a separate same-key replay
`PRIVATE-NATIVE-RUN-0011` verified its commit with zero writes.

The 27 October fresh-transfer run `PRIVATE-NATIVE-RUN-0004`
completed page/PDF copies and hash checks against the double-slash profile,
but then failed at `Context_initial`. It wrote no observation, occurrence or
commit. Subsequent successful runs persisted the observation/association using
the already staged bytes; the 28 October run above also reused that stage. The
separate same-key replay was duplicate-free. A separate fresh-transfer
qualification returned OneDrive `CopyFile` HTTP 502/inner 500; that attempt is
consumed and must not be retried unchanged.

The evidence is a multi-run sequence: fresh transfer plus hash readback in a
failed-context run, persisted association in a stage-reuse run, direct official
GET/native-capture byte parity, and a zero-write replay. No single successful
run combined fresh transfer with persisted association. Final URL,
redirects, authenticated source provenance, human-edit preservation, full
acquisition, interruption recovery and clinical applicability remain
unqualified. Publication, edition and capture remain Proposed. No schedules or
notifications were enabled.
