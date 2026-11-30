# AC-09 selected local recovery manifest — 29 October 2026

The requested local consolidation is complete. The parent AC-09 task and track
remain unfinished and archived. All checks used retained bytes and Python 3.15.1;
no authentication, native operation or new service was used.

## Accounted records and checks

| Record family | Retained coverage verified |
|---|---|
| Source | Requirement corpus receipt: 533 expected keys, zero recorded source/recovery differences; source capture identity remains pinned |
| Evidence | Core evidence-version node and selected workflow version nodes; later postflight verifies all six live/recovery version keys |
| Mapping | Two core mapping nodes and five selected workflow mappings; extra improvement fixture preserved |
| Assessment | Two core assessment nodes, with exact source/recovery key pointers |
| Request | Selected request and four event pointers, plus workflow cohort nodes |
| Narrative | Three selected version pointers, plus workflow cohort nodes |
| Improvement | Selected evidence, mapping and case pointers |
| Decision | Selected evidence, two decisions, condition and change pointers |
| Files | Ten representation pointers checked for SHA-256 and byte-count agreement with their retained readback rows |

The base manifest and all 20 extension manifests form a verified hash chain.
146 declared file hash/size checks passed (including repeated references across
manifests and the index); zero missing or mismatched inputs. All 16 selected-record
pointers and declared key values resolved. Eight core nodes resolved on both sides;
all 20 declared core edges resolved to their exact target keys. All 27 workflow
nodes resolved to matching live/recovery stable keys in captured rows. This checks
the declared selected graph, not every possible reference in every source record.

The existing strict v20 audit and offline package audit were reused as historical
cross-checks; this reconciliation independently recomputed manifest hashes and
resolved the pointers above. No helper implementation changed, so verification
used focused data assertions rather than new implementation-mirroring tests.

## Private deliverable and limits

Consolidated manifest: `.local/ac09-single-agent-20261029/manifest.json`, mode 0600.
SHA-256: `ca7d808ae6b8968b615c51fa31eee876bb5ed19a47f8661019a6da2499c6f055`.
Original base package, extensions, receipts and private binding paths remain intact.
The manifest records each checked input and its actual hash, selected coverage,
existing cohort exceptions and limitations. Private record identities stay outside Git.

The earlier audit recorded six live versus five recovery evidence versions.
The later postflight receipt's two input hashes match retained bytes. Each inventory
contains six unique keys, matching its recorded list ItemCount; the key sets are
identical with zero unmatched keys. This resolves the earlier version-key coverage
exception. It does not prove full field or historical-version parity.
Mappings are context-filtered. Broader original histories, unindexed-query scale,
all typed-workflow edges, independent native reconstruction and other-user access
remain unproved. The current local inventory does not refresh or establish current
native state. Earlier selected file/corpus readbacks and later extension observations
are sequential, not atomic. No clinical or organizational authority is inferred.

Local manifest completion does not satisfy full AC-09 native recovery acceptance.

## Evidence-version correction — 29 October 2026

Private consolidated revision: `.local/ac09-single-agent-20261029/manifest-r2.json`.
SHA-256: `c45d89c5558d5ea9a571dde8f7817078e319b1b4bb0ba59cf6e230ea0fc2217a`. Original manifest and historical receipts remain intact.
Source observation: 28 October 2026 15:03:08.787 UTC; isolated postflight:
28 October 2026 16:41:17.663 UTC. This reconciles sequential retained observations.
Receipt, input and prior-manifest hashes are pinned in revision r2.

## Six-record field comparison — 29 October 2026

All six matched source/recovery rows were compared across the union of their
captured fields, distinguishing absent fields from nulls. Both original input
hashes were reverified on Python 3.15.1. Equal substantive fields include stable
version/evidence keys, source system/item identity, ExactVersion, content hash
and observation time. No field parity is inferred for uncaptured content.

Two SourceURI differences remain unexplained on fictional improvement/decision
evidence rows. Their recovery records have null RecoveryCopyURI and do not retain
the original URI elsewhere in the compared row. They are not silently normalized
or accepted as expected recovery relocation. No records were changed.

Other differences are classified explicitly: independent item IDs/GUIDs, creation/
modification metadata, list content-type IDs and item version labels; deferred
navigation URLs rooted in the different lists; and four added RecoveryCopyURI
links and two added null optional RecoveryCopyURI fields. Deferred URLs are pointers only, not content/history readback. Classified
system differences do not prove schema, author or history equivalence.

Private per-field report: `.local/ac09-single-agent-20261029/evidence-field-comparison-r2.json`.
Report SHA-256: `0009553cf672548e827f0441aa6157a5404c5570e18bbca8fdf77842a7c01411`.
Consolidated manifest revision r4 SHA-256: `2e14ce51673d8437bf713b7f38042e0a06bce293551c04d2efa0b35d3b5ee559`.
All prior manifests and historical receipts remain intact. Local comparison is
complete with two unexplained differences; full field parity is not achieved.
Historical-version completeness and independent native recovery remain unproved.

## Fixture URI trace — 29 October 2026

This supersedes the earlier unexplained classification for both fixture SourceURI
differences. Exact decoded paths match retained source/recovery file identities.
Each pair has distinct native file IDs but matching SHA-256 and length: improvement
1,932 bytes; decision 3,822 bytes. Both local packaged blobs rehash correctly.
Source ExactVersion assertions contain those same hashes; the dedicated hash
column is null on these fixture rows. File-receipt and record-input hash pins match.

Both differences are supported recovery relocations in these retained observations.
RecoveryCopyURI remains null, while the recovery row's SourceURI names the copy.
No unexplained URI difference remains in this two-record scope. Original records,
receipts and earlier comparison classifications remain intact as history.

Private trace: `.local/ac09-single-agent-20261029/uri-relocation-trace.json`.
Trace SHA-256: `8b2e92be127b77e23f631609e652126316c7cb45b097497d09c2683bdbcaec05`.
Consolidated revision r5 SHA-256: `01e70572c852b1b71e86f317307d6d8e8042bc72728a9444679ce81cd6a7e6aa`.

Verification used Python 3.15.1 and exact path, identity, length and hash assertions.
No native operation or authentication occurred. Retained sequential observations
do not establish current access, all historical versions, identical system metadata
or independent native reconstruction.
