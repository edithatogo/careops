# Case 868 relationship publication — 27 October 2026

## Verified relationship

Agent 03's retained full-text packet for active catalogue item 868 identifies a supporting-documents table that names the local Recognising & Responding to Acute Deterioration procedure. The central writer independently checked the active catalogue identities and native capture bytes, metadata, printed editions and extracted text. Source item 868 is UID `PRIVATE-NATIVE-BINDING-0026`, source ID `CHHHS-Clin-Proc-Paeds-1541-V1-06/26`, capture 4110, printed body 1.0, PDF SHA-256 `57ce1027a3774f222805974395157f65c49c61dcd03ab8a956c73cf86de4074a`, text SHA-256 `9561401e67e6f78185905445c0f1dd331db943d7b436d7970053e35bc04f271c`. Target item 331 is UID `PRIVATE-NATIVE-BINDING-0106`, source ID `CHHHS-Clin-Proc-CHHHS-820-V4-04/27`, capture 3712, printed version 4, PDF SHA-256 `b17cc9d620ab635fcaa74b588bb60fe26ae72f7d3c87ef90da0a1b9096006902`, text SHA-256 `32ed7e4bd5f80cd14d89ae4cc73498a323c9be99fdaeaf2fee9d86c61ddea110`.

Relationship key `76b1b4794b1cbc91177c437a93f00d21f17d8d7577d4b6905ebdaab9006a3d2c` was published as item 48, type `references`, review state `Proposed`. Other neonatal procedure and form/chart cues remain unresolved; therefore neither assessment was completed. Both remain `Needs relationship review`, incomplete, and `CurrentAuthorityVerified=false`. This relationship establishes no current authority, clinical applicability, compliance or clinical acceptance.

## Native writes and replay

The conditional publisher performed three native writes: create the Proposed relationship and refresh exact count/manifest membership for assessment rows 868 and 331. Its effects checks were run before writes. Exact row readback returned item 48 with the expected key and fields. Two read-only replay passes each returned 48 rows and 48 unique keys, the new key exactly once, 987 catalogue rows, 987 assessment rows, and identical relationship and catalogue digests. Both source and target catalogue identities were present exactly once. Replay issued zero native writes.

## Coverage after this batch

The exact full-list read at 11:58:59 UTC returned 987 catalogue rows, 987 assessment rows and 48 unique relationships. Catalogue-to-assessment membership is 987/987 with no extra assessment members. Assessments: 35 complete (11 with candidates, 24 scoped no-finding), 830 needing relationship review, 100 needing evidence, 22 on source or extraction hold; zero current-authority flags. Clinical acceptance, the remaining relationship reviews, and independent recovery reconciliation remain open.

Private preimages, capture evidence, effects receipts, native readbacks, replay receipt and current full-list reconciliation are retained under `.local/relationship-assessment-central-case868-20261027-r1/`, `...-r2/`, `...-r3/`, and `.local/relationship-current-native-reconciliation-20261027-r17/`.
