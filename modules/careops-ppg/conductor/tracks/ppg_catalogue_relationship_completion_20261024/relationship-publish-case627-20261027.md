# Case 627 relationship publication and assessment completion — 27 October 2026

## Verified relationship

The retained source `CHHHS-Clin-Pro-Infec-1499-V1-07/28`, capture 3928, explicitly directs staff to “Counting of Accountable items used during Surgery” when a nonconformance concerns a missing or incomplete instrument. Its bytes and extracted text match SHA-256 `6e33b75b67430fbcaf65ad02d9b2eb0b029dd7eb1f573422c79ec780d356a747` and `300bebaae433de84d5a95d3eb33dd3ec5942404be1c346d1626514cb853a3332`.

The active target identity is catalogue item 721, UID `PRIVATE-NATIVE-BINDING-0140`, source ID `CHHHS-Clin-Proc-Periop-OT-518-V5-10/28`. Exact native capture 3994 reports printed version 5.0, exact-register identity and no edition conflict. Its 755,433 bytes and extracted text match SHA-256 `39a82a5e6b580e93e09b04918e92e2b805728f2215ba8abffbc10749a06244c7` and `ca80b691f3e47e6fc368528768de9cce325e808c2057a27372d9c1e693c83fe0`; file metadata was stable across readback.

The central writer published relationship key `47697aedd6115f38013cd5de0a8f4d50e342f2dbdcd56af2899e11919f602bf1` as item 47, `references`, state `Proposed`. The existing related item 629 lead was retained as not-a-relationship because the source names storage expiry only as a possible nonconformance trigger and does not direct the separate storage procedure. External standards remain external. This does not establish current authority, clinical applicability, compliance or acceptance.

## Native writes and replay

The relationship-list effects check qualified at 11:52:59 UTC; assessment-list effects qualified at 11:53:00 UTC. Each check found 11 expected event receivers, no list rules, two alerts on other lists, and 65 parsed accessible Default-environment flow definitions (32 active). No relevant non-manual trigger was found. These checks cover the accessible environment only. Three conditional native writes created the Proposed row and updated only relationship counts and evidence-manifest membership on assessment rows 627 and 721.

Two read-only replay passes returned 47 unique relationship rows, this key exactly once, 987 catalogue identities and stable relationship/catalogue digests. Assessment item 627 remained incomplete pending its updated technical review; item 721 remained incomplete. The completion packet was then centrally compiled against the exact full native snapshots, exact source and target bytes, and the exact-edition Proposed relationship. The refreshed assessment effects check qualified at 11:54:36 UTC; the independent CLI check passed with zero writes. A conditional update changed assessment item 627 at ETag `"3"` to `Assessed with candidates`, complete, while retaining `CurrentAuthorityVerified=false`. It sent one mutation. Replaying the completion key returned `replay=true` with zero mutation sends.

## Coverage after this batch

The exact full-list read at 11:55:05 UTC returned 987 catalogue rows, 987 assessment rows and 47 unique Proposed relationship rows. Membership remains 987/987; no current-authority flag is true. There are 35 complete assessments (11 with candidates, 24 scoped no-finding), 830 needing relationship review, 100 needing evidence and 22 on source or extraction hold. Relationship and assessment replay are verified separately. Clinical acceptance and recovery remain open.

Private preimages, captures, qualification receipts, transitions, native readbacks and two-pass replay evidence are under `.local/relationship-assessment-central-case627-20261027-r1/`, `...-r2/`, `...-r3/`, `.local/relationship-writehold-current-20261027-r11/`, and `.local/relationship-current-native-reconciliation-20261027-r16/`.
