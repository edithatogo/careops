# Case 83 semantic correction and central preflight — 27 October 2026

## Native state and corrected review

Case 83 is Abdominal Paracentesis Procedure, UID
`PRIVATE-NATIVE-BINDING-0077`, catalogue source ID
`CHHSD-CoC-Proc-Dist_Exe-152-V5-11/25`. The reviewer found that the frozen
“informed consent … Procedure” match is a retrieval false positive: the passage
describes a Medical Officer obtaining consent, and the external Paracentesis
Abdominus URL is the named procedure reference. The old key
`6adf234462170d56667297604fecff29ba060f4e40da0284a9547bf0a3c8ddb8` was already
saved natively as relationship item 34 in `Proposed` state. Its source UID and
retained source hash match case 83; its target is the unrelated local Informed
Consent Procedure. Preserve item 34 and its history. It needs a centrally
reviewed native disposition; no state change was made in this pass.

The corrected review identifies a distinct explicit “Authorising Policy”
reference to Comprehensive Care Policy, active catalogue item 216, UID
`PRIVATE-NATIVE-BINDING-0018`. Candidate key
`61c3759edcb63749a0f6855d7bed3e0dbb5eab371cdc7c3235854f894bef04ce` is
deterministic for the exact source/target UIDs, retained byte-hash versions and
`references` type. Current native reads found both endpoint identities exactly,
the candidate key absent, and both retained source and target capture metadata
matching their UIDs, byte hashes and printed editions. Independent local
verification matched all four source/target PDF and text hash pins. Both
catalogue status values are `OVERDUE`; the link records a retained-edition
reference only, not current authority, compliance or clinical acceptance.

The original review addendum had a future-dated `createdAtUtc`. It remains
unchanged; a superseding timestamp addendum records filesystem save time as the
best retained artifact-time evidence and explicitly does not assert when the
semantic review began. This provenance limitation remains visible.

## Publication gate and receipts

Exact native reads at 12:45–12:46 UTC confirmed catalogue items 83 and 216,
assessment preimages for both, the 48-row relationship population, absence of
the new key, presence of old key at item 34, and capture items 3540 and 3626.
Private sanitized receipts and the independent preflight evaluation are under
`.local/relationship-candidate-central-preflight-20261027-case83-r1/`.

No relationship or assessment row was written. The assessment-list effects
qualification remains invalid because its subscription expired and the socket
binding mismatched in the 12:27 UTC exact-effects read. The relationship-list
subscription expired at 12:42:03 UTC. Do not renew or alter notification
infrastructure to clear this gate. Before any future write, qualify current
exact-list effects, resolve the existing item-34 disposition with a fresh exact
preimage, and use the guarded writer with exact readback and duplicate-free
replay. Keep assessments 83 and 216 incomplete, preserve their current counts
and manifests, and leave current-authority flags false.


## R41 semantic and effects recheck — 28 October 2026

The assigned reviewer inspected all 9 printed pages (22,952 characters) against
the pinned subject text and the exact-edition endpoint for existing relationship
item 34. The retained R41 relationship remains Proposed with the original key
`6adf234462170d56667297604fecff29ba060f4e40da0284a9547bf0a3c8ddb8`; the reviewer
supports the earlier false-positive disposition. The corrected Comprehensive
Care reference key `61c3759edcb63749a0f6855d7bed3e0dbb5eab371cdc7c3235854f894bef04ce`
is still absent from R41, and target item 216 is OVERDUE. Other named supports
retain edition or byte holds. A new assessment completion would either falsely
retain the unsupported link or require an unqualified change to relationship
item 34, so case 83 remains incomplete. Preserve item 34 and its history pending
the existing relationship owner/writer path; no row was changed. Private blocker
receipt: `.local/relationship-assessment-delegation-20261025/agent-01/case-83-review/central-completion-blocker-20261028.json`
(SHA-256 `e397e0332a03e53e82412ff8da9a0ae3f572a123189dc95d3196aa87138fa0c3`).

The 27 October on-write qualification was observed at `2026-10-27T23:27:31.895Z`
with digest `c638b37783ff7051900c993558de738c6ee64ac174ab721475fd9a90ba0aaced`;
the follow-on case-687 check expired at `2026-10-28T00:36:51.283Z`. The later
R41 exact effects read at `03:51:51.923Z` is stable across two reads and identifies
one active assessment-list subscription, 11 matching event receivers, zero list
rules and zero alerts on the assessment list; two alerts target a different list.
The subscription ID and expiry match the socket, but the subscription endpoint
does not. Its PAC inventory is the stale `00:04:56.864Z` inventory, and
`fullEffectsQualification=false`. Therefore the webhook's observable exact-list
effects are now enumerated, but the write validator remains unqualified. A fresh
PAC inventory, matching socket binding and exact item preimage are required
immediately before any guarded row update. No subscription, receiver, alert,
schedule or flow was changed or enabled. The R41 effects receipt is
`.local/relationship-writehold-current-20261028-r41/effects.json`,
SHA-256 `cc0520eb915f8a941234a35e3ab6573e63998bcf19ab5f23a4ae2f914e106aa4`.
