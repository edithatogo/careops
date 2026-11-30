# Completed evidence offload — 6 November 2026

This chat's completed evidence is archived in a generation-specific child of the
existing private QH OneDrive source archive. No sharing, source-flow, model,
subscription or schedule setting changes. RMD-05 remains pending 1 December.

The selected 11 owned evidence directories contain 6,975 eligible files totalling
1,878,967,809 original bytes. Hash-based deduplication retains 5,325 unique
payloads; repeated file identities remain fully mapped in the restoration index.
The 77 explicitly identified existing native archive files are skipped, with their
local copies retained. Credentials, bindings, authentication material and mutation
journals are excluded and retained. A further bounded credential-pattern scan
finds no credential patterns in the selected payloads; no credential values are
written to scan output.

## Native archive and restoration proof

The retained guarded QH Toolkit route creates one immutable child under the
existing 01 Source archive. Thirty-three native files contain the compressed
parts, complete restoration index, standalone restore tool, instructions and final
completion marker. Uploaded and independently downloaded/hash-verified bytes:
**425,524,902**. Every file uses overwrite=false and a durable exclusive send
intent, with zero native write retries. The exact private target is in
private/ops/completed-evidence-offload-20261106/archive-plan.json.

Before any local removal, the restoration tool checks every compressed-part hash,
streams every unique tar member, verifies its original hash/length and validates
all duplicate mappings. This verifies restoration for all 6,975 selected files.
The native full-byte hash readbacks bind those exact validated parts to OneDrive.
The completion marker is uploaded and verified last. A focused fictional test
also exercises actual extraction, duplicate restoration and existing-destination
refusal; corrupted input stops before destination creation.

To restore, download the complete generation preserving filenames, then use the
qualified Python 3.15.1 interpreter with the downloaded restore.py:

```
.venv/bin/python restore.py --artifacts /path/to/downloaded/generation
.venv/bin/python restore.py --artifacts /path/to/downloaded/generation --destination /path/to/new/private/directory
```

The first command verifies; the second restores into a new destination without
overwriting existing files. The index retains original absolute roots, relative
paths, timestamps, sizes and hashes. Restore credentials/bindings through their
existing owner; they were not transferred into this archive.

## Verified local cleanup

Only the frozen 687-file cleanup selection is removed. An exact-path open-file
check reports none in use. Every selected local size, timestamp and SHA-256 is
rechecked before a durable removal intent. Each successful unlink is recorded.
The cleanup covers completed GrantConnect source/native comparison payloads and
reader query pages, plus superseded discovery model copies. It preserves current
G4 inputs, latest protected-admission recovery definitions, all credentials and
mutation journals, screenshots, source code and small acceptance receipts.

| Volume | Original files removed | Original bytes removed | Allocated bytes removed |
|---|---:|---:|---:|
| Internal drive | 677 | 922,336,666 | 923,840,512 |
| PortableSSD | 10 | 118,815,554 | 118,824,960 |

This is approximately 881 MiB and 113 MiB of allocated original file storage.
Another 420,925,951 bytes of newly created upload-part scratch are cleared;
those temporary bytes are not counted as reclaimed original evidence. Observed
free space immediately around source cleanup increases from 2,508,718,080 to
3,513,872,384 bytes internally and from 8,586,014,720 to 8,704,909,312 bytes on
PortableSSD. Concurrent work can also affect free-space observations. After
scratch cleanup, recorded free space is approximately 3.3 GiB and 8.5 GiB.

Each affected original root retains OFFLOADED_EVIDENCE_20261106.json identifying
the verified destination, restoration index and removed paths. Post-removal
checks prove every selected path absent and all 6,288 other archived originals
plus all 909 excluded files still present. No other chat's files or worktree is
selected. The original shared QH auth lock/profile remains in place; no renewal,
credential transfer or connection switch was needed.

## Ownership and checks

Chat 01a1a944-3a20-75a1-b8a1-7da8910be886 owns this operation in the existing
flow-conductor-reconciliation-20261105 source worktree. Internal evidence remains
under the existing rims-grantconnect-reconciliation-20261105 worktree. Sole
integration ownership for main is unchanged. All native and local cleanup
operations are terminal; no background offload or scheduled job is created.

Python 3.15.1 passes the two focused restore tests and one integration milestone:
2,557 tests, 22 unchanged capability skips. Nineteen retained archive/guard tests,
446 project checks, web-first contracts and whitespace checks pass. Native
upload/readback, whole-archive restoration verification and source preservation
are separate receipts, retained privately under
private/ops/completed-evidence-offload-20261106. Principal receipts are
native-upload-01/acceptance.json, restoration-verification.json,
offload-acceptance.json and retention-check.json. The proposed OpenCitations
implementation tranche has not been started by this storage operation.
