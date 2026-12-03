# Case 348 partial relationship validation — 28 October 2026

## Result

Central review passed for two of the four candidate `references` relationships
in the delegated case 348 packet. Both source/target pairs match exact retained
PDF and text bytes, capture edition associations, and current catalogue UIDs.
Their keys are absent from the exact relationship list. The other two candidates
remain held because their target capture checks did not pass; this packet is
therefore only partially validated and is not a completed assessment.

The two validated targets are catalogue items 506 and 687. Source assessment
item 348 and target item 506 remain incomplete with `Needs relationship review`;
target 687 remains `Assessed with candidates`, complete, with
`CurrentAuthorityVerified=false`. All three exact assessment ETags and their
current relationship counts/manifests were read and reconciled against the 48
existing Proposed rows. No state or authority value was changed.

## Evidence and exact preimages

- The complete read-only candidate screen covered 16 packets and 25 candidate
  relationships. It passed 16/16 source-review byte checks and 16/16 current
  source-row identity checks against the R39 exact native snapshot. Three
  candidate relationships passed every central content/identity/duplicate
  check: two in case 348 and the one in case 419. The remaining 22 candidate
  relationships have not passed central validation. This does not mark the
  other packets complete.
- For case 348, exact source and target capture metadata, original PDF hashes,
  extracted-text hashes, quoted passages, catalogue source IDs, and printed
  editions passed for the two selected candidates. The other two targets remain
  held pending capture reconciliation.
- At 03:25:59 UTC, exact native reads confirmed assessment rows 348, 506, and
  687 each had a current ETag. Their existing outgoing/incoming counts and
  manifest key sets matched the exact 48-row relationship list. Both candidate
  keys remained absent. No native writes were made.

Private receipts:

- Batch central screen:
  `.local/central-candidate-r39-agent02-batch/result.json`, SHA-256
  `73a983cfb06ec2626ab8dd830c8e919f1da2a493e25fc6c74a5e0ef4da19d30b`.
- Exact case 348 native preimages:
  `.local/central-candidate-r39-agent02-batch/preimage-348-r2.json`, SHA-256
  `7d0fcaf52d461b81b255cd4a4583d7763879290fdad47ec6ce08839e8bbae4db`.
- Delegated candidate packet:
  `.local/relationship-assessment-delegation-20261025/agent-02/case-348-review/central-relationship-candidates-r26-screened.json`,
  SHA-256
  `3200b0201fb9c9729bb9ffb2a368e6ec14d5a0df8f0ce462c9f5870d1b4b187f`.

## Publication gate

These two Proposed rows are not published. The exact assessment-list effects
qualification expired, and the PAC flow inventory is still awaiting the
documented user-authenticated refresh. Before writing, refresh exact-list
effects, reread all three assessment preimages and the relationship list, then
use the existing guarded writer with one-send journaling, exact after-image
readback, and separate duplicate-free replay. Clinical acceptance remains
unset.
