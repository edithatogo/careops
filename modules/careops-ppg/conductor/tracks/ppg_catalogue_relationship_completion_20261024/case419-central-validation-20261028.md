# Case 419 central relationship validation — 28 October 2026

## Result

The central review validated one Proposed `references` candidate for assessment
item 419 against the current exact native lists and the retained source/target
captures. It remains a relationship-only candidate: assessment items 419 and
509 are both `Needs relationship review`, incomplete, and
`CurrentAuthorityVerified=false`. The source names the target document but does
not specify its edition. The proposal is pinned to retained target edition 3.0
and makes no current-authority, applicability, compliance, or clinical
acceptance claim. Other unresolved source leads remain held in the reviewer
packet.

## Evidence and native preimages

- The source capture is item 3770, UID `PRIVATE-NATIVE-BINDING-0096`,
  source ID `CHHHS-Clin-Proc-AH-606-V4-07/27`, printed edition 4.0. Its native
  capture and reviewed source PDF hashes match
  `3fb1e1aefe5384aa7330be53d20ce3ef3398b2b9a10a800b03b23c585d3a0f5d`; the
  extracted-text hash is
  `a5fa472c514c57b958105da9a245255aeca6715b114863ba85b5ad0a0c3fadeb`.
- The target capture is item 3833, UID `PRIVATE-NATIVE-BINDING-0131`,
  source ID `CHHHS-nonclin-Proc-AH-1041-V3-02/28`, printed edition 3.0. Its
  native PDF and text hashes match
  `c9c92e267c1b43b3186c53578ea2e9d218a6b3fc9d065cb0bf2a7041e4307f76` and
  `9ede7cfa6f4eff9cd3d36dff9c570355482455c1afb82c55bf05945d83c44d9e`.
  Both capture file metadata reads were stable; both metadata edition
  associations match their exact catalogue source IDs; both cited passages are
  present in the byte-verified text.
- The fresh R39 catalogue contains each endpoint UID once and its source ID
  matches the corresponding capture association. The current assessment
  preimages for source item 419 and target item 509 have exact ETags, their
  outgoing/incoming counts and manifest key sets match the 48 current unique
  Proposed relationship rows, and the candidate key is absent.
- The exact candidate key and duplicate check remain in the private preimage
  receipt; the tracked report does not reproduce the key-like value.

Private exact receipts:

- Capture/source validation:
  `.local/central-candidate-r39-case419/validation.json`, SHA-256
  `6099827ea30b8616bafbb7d080df8fa821e14fa051abfc7388da9699cb1eafb0`.
- Exact native item preimages and membership:
  `.local/central-candidate-r39-case419/native-preimage.json`, SHA-256
  `752caf6cdc24c5f702f140aa6f44ed0fe589c34490fe0a1029d6d978a8deac85`.
- Delegated candidate packet:
  `.local/relationship-assessment-delegation-20261025/agent-02/case-419-review/central-relationship-candidates-r26-screened.json`,
  SHA-256
  `794481388b8e2420009ce158de22887344fb12f832d844de2dc6374d5ddbb110`.

## Publication gate

This content and current-preimage validation does not authorize an immediate
write. The exact assessment-list webhook-effects qualification expired at
01:05:17 UTC, and the accessible PAC flow inventory could not be refreshed
because the retained PAC token expired. Before publishing the Proposed row,
refresh exact-list effects, reread the candidate key and both assessment
preimages, then use the existing guarded writer. Require exact after-image
readback and separate duplicate-free replay. No native writes were made by this
central review; clinical acceptance remains unset.
