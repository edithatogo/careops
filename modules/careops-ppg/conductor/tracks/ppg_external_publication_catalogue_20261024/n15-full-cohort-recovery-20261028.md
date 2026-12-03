# N15 full-cohort isolated recovery — 28 October 2026

## Result

The N12-accepted T1 NSQHS cohort now has full-cohort recovery evidence in the
existing isolated `PPG External Publications Recovery` List and separate
`ECR-N15-*` file namespace. This closes N15's technical recovery check for the
frozen cohort. It does not close Milestone B, N16, the wider commissioned scope,
or clinical applicability.

The accepted package has SHA-256
`5d53287e74c9061049e32466fb2e917037e7f6718228205d6197d25b62819682`, size
12,969,989 bytes, and 105 verified payload members. It accounts for 69 selected
originals, two optional originals, retained publisher/support evidence, three
derived-text files, 879 source metadata rows, and all 81 no-retrieval decisions.
Its complete downloaded-package reconstruction is recorded in
`.local/ec09-n15-full-cohort-recovery-20261028-v1/final-package-reconstruction.json`.

## Native rows and replay

Five missing real metadata rows were created in the recovery List and read back
against the prepared payload: four Capture rows and the N12 verification
Collection. The final native readback contains 879 real rows, the one separately
counted recovery control row, and four fictional maintenance fixtures, for 884
physical rows total. All 878 rows present before this batch were preserved.

An unchanged full native replay expected 880 real/control rows, created zero,
and preserved all 880. The control row's own conditional save created one
separate technical fixture; its replay created zero and preserved one. The four
fictional maintenance fixtures remain counted separately and were not treated as
source records. Receipts are
`.local/ec09-n15-full-cohort-recovery-20261028-v1/full-native-replay-final.json`
and `control-metadata-qualified-save.json`.

## File recovery

The package and the recovery association manifest each have a verified native
readback. Exact file replay read 73 source files and 99 restored files plus the
two proof files: 174 total. It reported zero creates, missing files, or changed
bytes. Original DOCX bytes remain in opaque `.docx.bin` files; the three derived
text extracts are separate artifacts and are not presented as originals.
Evidence is in `full-file-replay.json` and its journal under the private N15
operation directory.

## Preserved limits and next gates

The package records 23 evidenced and 46 explicitly unverified edition targets;
no edition was inferred from capture time, hash, URL, or native file version.
The 81 no-retrieval dispositions remain unchanged. Current source HEAD
observations do not reconstruct the 65 historical capture-time HTTP responses.
Browser download and online Office preview remain unqualified. Recovery
readback does not establish rights beyond the retained, item-specific evidence,
all-principal access, full platform/tenant effect coverage, or clinical
applicability.

Continue with the separately scoped Milestone B evidence, N16 closure, and
wider commissioned-tranche reconciliation. Keep the track open. No schedules,
notifications, external communications, edition changes, or clinical decisions
follow from this technical recovery result.
