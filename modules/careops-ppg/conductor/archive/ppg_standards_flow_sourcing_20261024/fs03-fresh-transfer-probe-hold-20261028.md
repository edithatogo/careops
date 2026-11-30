# FS-03 fresh transfer guard correction and route hold — 28 October 2026

Two separate isolated one-invocation qualifications were used; neither may be
reused.

## First qualification: guard diagnosis

Run `PRIVATE-NATIVE-RUN-0002` copied and polled the page, copied and
hashed the PDF, then failed at `Context_initial`. M365 CLI action query showed
the native guard dereferenced
`outputs('Report_integrated_candidate')?['transport']?['metadataAfterHash']`,
while the Compose action exposes `metadataAfterHash` at the top level. The four
stage metadata fields (Id, ETag, Size and IsFolder) match the report. The
incorrect nested path made the four comparisons false. Association persistence
was skipped; no catalogue row changed, no original capture was created and no
checkpoint advanced. The first qualification lease is consumed. Its private
[sanitized run summary](../../../.local/fs03-fresh-transfer-20261028-v1/failed-run-sanitized-summary.json)
and raw readbacks remain available.

The local producer now uses the correct top-level path. The focused command
`.venv/bin/python -m unittest tests.test_cloud_observation tests.test_ppg_page_integrated_acquisition -q`
passed 20 tests on repo-local Python 3.15.1.

## Corrected native save and second qualification

A new unique folder was created and verified empty by M365 CLI. The corrected
producer candidate was saved to the exact unmanaged source flow by a reviewed
45-path FlowAgent edit. M365 CLI readback confirms the new profile/path, all
five initial and association context guards use the top-level metadata path,
the original manual trigger and three Standard connection references remain,
and failure alerts are Off. The edit temporarily returned the flow to Started;
M365 CLI `flow disable` restored Stopped before invocation. An exact filtered
M365 CLI run list showed zero runs after this definition save before its one
manual invocation.

Run `PRIVATE-NATIVE-RUN-0003` failed earlier at the page transfer.
The initial OneDrive metadata probe returned 404 for the expected absent
pre-copy stage. The subsequent OneDrive `CopyFile` returned HTTP 502
`BadGateway` with inner status 500, “Failed to download file from source URL.”
No page readiness poll, PDF acquisition/hash or association persistence was
reached. Exact M365 CLI run-action readback confirms association actions were
skipped and the run ended `PageTransferNotVerified`. No stage file was created,
no catalogue row changed, no original capture was created and no checkpoint
advanced. Exact post-run flow readback confirms Stopped, alerts Off and owner
unchanged. The second qualification lease is consumed.

Private [sanitized second-run summary](../../../.local/fs03-native-context-fix-20261028-v1/native-run-sanitized-summary.json)
records the run evidence. Do not reuse either qualification ID or blindly retry
the 502. FS-03.3 and FS-04.3 remain partial. Continue only after a materially
justified Standard source-transfer route requalification and a new unique
folder/preflight. Source final URL/redirect provenance, owner field-boundary
confirmation, native human-edit preservation and replay acceptance remain
separate open criteria.


## Environment-scoped Standard route recheck — 28 October 2026, 23:22Z

A read-only FlowAgent connector-catalog query against the exact source environment found OneDrive for Business, SharePoint and RSS as Standard connectors; HTTP with Microsoft Entra ID is Premium. Operation search returned OneDrive `CopyFile` as the existing URL-to-OneDrive action. It also found Plumsail Forms `DownloadAttachment` (`GET /{connectionId}/api/attachments`, required `fileUrl`), but the exact environment has zero Plumsail Forms connections. No action was invoked and no connection was created. The full unfiltered connector inventory exceeded the catalog response limit (142,038 characters) and returned no partial result, so this is a targeted route check, not proof that no other connector exists. The only newly surfaced Standard candidate is unconnected and unqualified; do not create a third-party connection or retry consumed OneDrive routes unchanged. FS-03.3/FS-04.3 remain partial. Private [route-audit receipt](../../../.local/fs03-connector-route-audit-20261028-v1/summary.json).


### Plumsail Actions candidate direction check — 28 October 2026

A further exact-environment operation-index read found Plumsail Actions URL operations `CopyAttachmentsToUrl` and `MoveAttachmentsToUrl`. They export/move SharePoint item attachments to a URL, not fetch arbitrary public URLs into the flow. The exact environment has zero Plumsail Actions connections. They are not replacement source-transfer routes. No operation was invoked and no connection was created. The consolidated [route-audit receipt](../../../.local/fs03-connector-route-audit-20261028-v1/summary.json) records both Plumsail connector checks.
