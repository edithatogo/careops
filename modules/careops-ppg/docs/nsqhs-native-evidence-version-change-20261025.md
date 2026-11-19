# Synthetic NSQHS evidence version impact — 25 October 2026

The version-2 current observation and initial historical-byte failure below are dated; later successful historical retrieval is separate evidence.

This AC-07 increment changes only the already-authorized, fictional
`NSQHS-SYNTHETIC-EVIDENCE-PILOT-20261025.txt` fixture. The exact file remains in
the existing versioned `PPG Review Evidence` library and keeps its SharePoint
UniqueId and list item identity. Before the change, the signed-in CLI owner read
the exact target, confirmed library versioning, matched the file's author to the
current account, and read its current v1.0 bytes. Those bytes matched the native
v1 evidence-version SHA-256.

## Native version and identity readback

| Version | Exact file version | Bytes | SHA-256 | Native status |
|---|---|---:|---|---|
| 1.0 | `[private native identifier; see the .local receipt]`, native item ID [private receipt] | 1,313 | `35c4672461aeefc14f052de6ea01a4f066a39435114769886d89baa0dff27e6f` | Retained in native version history and in `PPG Evidence Versions`, native item ID [private receipt] |
| 2.0 | Same UniqueId and list item | 1,454 | `b8d5ea151cdc1d1011b8680115a9a9c28919fbb7bfa00e4ecd234c1612d215f1` | Current native file version and `PPG Evidence Versions`, native item ID [private receipt] |

The 2.0 fixture appends a clearly marked revision-test sentence only. Its bytes
were uploaded through CLI file check-out/check-in, read back, and compared byte
for byte with the prepared local v2 file. Native file metadata reads current
version 2.0; SharePoint version history separately returns prior version 1.0
with its original 1,313-byte length. The evidence-version rows retain both exact
versions under the same `EvidenceKey` and same native file identity.

## Impact and preservation

Both existing pilot mappings remain byte-for-byte identical to the pre-change
native snapshot: they still reference evidence version 1.0 and remain `Proposed`.
The local change-lead algorithm produces two distinct leads for the two affected
mapping keys. No mapping to v2.0 was created automatically. Both assessment rows
remain `Applicability=Unknown` and `Outcome=Unknown`; the existing human-edit
preservation sentinel remains exact. The version change did not alter a judgement,
readiness score, or accreditation decision.

Private exact readbacks, the before/after comparison, and the lead identifiers are
retained under `.local/nsqhs-ac07-version-change-20261025-v1/`. The reconciliation
receipt records two native writes: one new file version and one new evidence-
version row. The prior version row and mapping/assessment history were retained.

## Limitation

The CLI's version metadata route confirms v1.0 remains in SharePoint history.
Downloading the historical v1.0 bytes through the direct `m365 request`
`_vti_history` URL returned HTTP 401, so those bytes were not re-read after the
change. The v1.0 bytes were read and hashed immediately before the change, and
the native history metadata still reports v1.0 and the original length. This
does not prove a fresh post-change hash of the historical bytes. The fixture is
synthetic and establishes no service evidence or applicability.
