# Native supplied-byte hash qualification — 24 October 2026

The source lane qualified the existing pure SHA-256 helper through the Standard
Excel Online (Business) RunScriptProdV2 operation, on bytes read by the Standard
OneDrive for Business connector. This removes the missing native hash computation
for the selected retained public PDF. It does not complete FS-03/04 acquisition.

## Direct evidence

Private evidence root: `.local/native-supplied-byte-hash-20261024/`.

- Fresh account/client and 99-row connection inventory verified the existing
  OneDrive and Excel bindings, account, tenant, environment and Connected status.
  No connection, consent, licence or permission was created or changed.
- The accessible Default personal/team flow inventory covered 71 flows and 30
  active definitions through 32 GETs; no relevant file trigger was found. This is
  scoped visibility, not a tenant-wide effects audit. Native library settings,
  zero rules/subscriptions, 13 first-party receivers and the corroborated existing
  WNS registration were read before the isolated runtime upload and unchanged
  afterward. The earlier ordinary-alert UI observation was reused as historical
  corroboration; no fresh UI claim was inferred from it.
- A uniquely allocated folder holds one immutable hosted script and one new empty
  runtime workbook. Byte readback, ETags, UIDs, drive parent paths and native links
  are verified in `runtime-binding.json`. Upload-verifier interruptions were
  reconciled by reading actual saved files, without uploading a second copy.
  OneDrive omitted sharepointIds in its default item response and returned the
  workbook's Doc.aspx link; exact parent path, ETag/UID and sourcedoc binding
  supplied the identity proof. These are response-shape differences, not denials.
- A new stopped manual flow was saved and read back with exact graph, two existing
  connection references and zero prior runs. Creation returned owner alerts On
  despite the requested false value. They were disabled through the native UI;
  exact API readback and strict email preflight preceded enabling/invocation.
  The checker reported zero errors and the expected Off warning.
- One manual invocation succeeded in about 18 seconds. All relevant source,
  metadata-stability, script and integrity actions succeeded; hold branches were
  skipped. Native connector retry policy is None. The flow was stopped after the
  single terminal run and final readback proves Off, actual alerts false, one
  Succeeded run and unchanged definition/connections/creator.
- Eight native input/output artifacts have verified native size and MD5 framing;
  raw HTTP bytes are retained. Where the content endpoint omitted a UTF-8 BOM,
  adding exactly those three JSON framing bytes reproduces both recorded values.
  This framing rule is confined to JSON artifacts and never changes PDF bytes.
  Artifact reads sent no Microsoft OAuth bearer to the signed content host.
- `verify-native-hash.py` binds the actual source-content envelope, composed hash
  request, evaluated RunScript inputs and native result to the same run. Decoded
  content equals the independent original byte-for-byte. The actual native digest
  equals independent SHA-256 over 2,794,382 bytes. The comparison does not merely
  repeat the expected hash.
- `final-runtime-original-audit.json` proves the existing original's identity,
  ETag, native version and bytes unchanged. The script remains native version 1.0
  with exact original bytes. Excel normalised its new runtime workbook to 2.0;
  version 1.0 remains in native history. `workbook-history-proof.json` records a
  direct download and hash match of that older 1,513-byte workbook. Both local
  originals and post-run bytes are retained. The normalised workbook still has
  zero cells, external-link parts or macros.

`native-hash-qualification.json` is the combined receipt; `final-proof.json` is
terminal state, and `terminal-stopped-success.jpg` shows Off and the single
successful run. The prior completed URL-download flow was read Stopped and never
modified or invoked. Existing captures were read only. No catalogue/source-register,
permission/schema, checkpoint, schedule, email or clinical-status change occurred.

## Remaining work

The source helper is reusable in public PR #53. Exact-head source CI remains
separate from this private native proof. Negative-case source tests remain local;
no new native corruption/boundary matrix is claimed. The full acquisition still
needs final-URL/redirect observability, the shared consumer/promotion contract,
durable replay/concurrency claims, conditional persistence and recovery. Broader
source catalogue coverage and clinical applicability remain separate outcomes.

Reference: [Standard Excel connector and RunScriptProdV2 parameters](https://learn.microsoft.com/en-us/connectors/excelonlinebusiness/#run-script-from-sharepoint-library).
