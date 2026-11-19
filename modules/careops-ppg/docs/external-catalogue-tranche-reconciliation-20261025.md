# Complete frozen T1 selected-tranche reconciliation — 25 October 2026

This is a dated 25 October evidence snapshot, not current native-state or full-track acceptance.

The accounting for the complete **frozen contract v4 selected tranche** now reconciles. This does not mean the wider NSQHS source collection is complete or that either tranche milestone passes. The frozen contract is an initial bounded cohort; later reference and resolution records extend the current native population.

## Reconciled denominators

| Scope | Denominator and result | Acceptance meaning |
| --- | --- | --- |
| Frozen catalogue contract | 134 records: 53 Publications, 3 Editions, 67 Captures, 11 Collection chunks | All 134 rows match the frozen contract in the initial native readback. |
| Native catalogue at the dated read | 548 rows: 53 Publications, 3 Editions, 67 Captures, 11 Collections, 311 References, 103 Resolutions | All 548 current rows are accounted in the source export and isolated recovery payload; the isolated recovery list separately retains one fictional maintenance fixture (549 physical rows). |
| Collection inventory | 180 occurrences = 76 included + 23 excluded + 81 unresolved | Counts balance; official collection completeness is false and the 81 unresolved dispositions remain open. |
| Local citation occurrence set | 299 literal occurrences = 274 publication-only matches + 25 unresolved | This is the examined local occurrence set, not the complete set of references in all 987 catalogue identities. 155 identities have no retained source/text. |
| Native reference work | 311 Reference rows + 103 Proposed Resolution rows | The 25 direct NSQHS occurrences remain unlinked; 308 broader lexical candidates remain unreviewed. A publication-only candidate is not an exact-edition or applicability decision. |
| Required identity targets | 44 = 43 Publication targets + 1 Edition target; captures associated with 44/44; missing association 0 | Association is complete for the frozen identity list. It does not establish edition correctness. |
| Contract-required captures | 65/67 Capture rows explicitly flagged `requiredCapture`: 43 HTML + 22 PDF. Both the historical 2017 PDF and third-edition development-page snapshot are the two unflagged captures. | All 67 contract capture files are present and validate against contract size/hash. The two counts (44 identity targets and 65 capture rows) describe different objects and must not be combined. |
| Native file bytes at the dated read | 68/68 receipt files match recorded names, lengths and SHA-256; includes the 67 contract captures plus one additional retained source file | Byte integrity passed for the observed native storage. |
| Isolated recovery file bytes | 68/68 receipt files match recorded names, lengths and SHA-256 | Byte integrity passes for the existing isolated recovery target. Recovery readback contains the 548 expected payload rows plus its one separately counted fictional fixture. |
| Linked PDF candidates | 21/21 selected-page PDF link pairs map to retained, hash-verified PDF captures | This observed set is smaller than the contract’s 22 required PDF Capture rows and is not the complete normative/mandatory representation denominator. |

The coverage audit finds **43 of the 44 required identity targets without verified exact-edition binding**. The May 2021 standards Edition target is bound to its source-asserted capture; the remaining 43 Publication targets stay held. Capture timestamps and SharePoint file-history labels do not resolve publisher edition identity.

## Milestone reconciliation

| Milestone | Status | Evidence and remaining criteria |
| --- | --- | --- |
| A — metadata | **Open / not accepted** | Frozen 134-row contract readback and current 548-row native export/recovery accounting reconcile. The 180-item inventory still has 81 unresolved entries and incomplete official collection coverage. Among 299 inspected local occurrences, 25 are unresolved; 308 broader lexical candidates, 155 identities without retained text, visual/browser navigation acceptance, and remaining maintenance cases are open. |
| B — acquisition | **Open / not accepted** | All 44 identity targets have an associated capture; all 65 contract-flagged required capture rows are included among the 67 validated capture rows; all 68 current and 68 recovery file receipts pass byte/hash checks. However, 43 target edition bindings remain unresolved, the authoritative required-representation denominator for the full normative/mandatory scope is still undeclared, and rights/reuse, operator/browser access, extraction-failure handling and full-scope maintenance/recovery acceptance remain open. The four-document fresh acquisition cohort passed its bounded checks only. |

The explicit `requiredCapture` flags therefore provide a **frozen manifest denominator of 65 capture records**, while the project’s broader required representation scope remains **unknown**. These are compatible statements: all marked captures can be accounted for while the tranche acquisition milestone remains open because the manifest’s normative/mandatory representation set has not been authoritatively settled.

## Evidence and limits

The private row-level receipt is `.local/ec11-full-tranche-reconciliation-20261025-v1/reconciliation.json` (directory mode 0700, file mode 0600). It binds the calculation to SHA-256 hashes of the frozen contract, framework keys, initial native readback, both file receipts, the 548-row native export and recovery verification, and lists all 65 required Capture rows. The audit was run with the qualified repo-local Python 3.15.1 profile, using the existing coverage and catalogue validators. It performed no native writes.

This reconciles the selected contract and current evidence; it does not declare all NSQHS sources, representations, references, or editions complete, accept clinical applicability, or close either milestone or parent task.

The separately retained maintenance verification records 548 expected rows, 549 recovery rows and one fictional recovery fixture; this is dated isolated-recovery evidence.
