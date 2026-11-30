# Exact-UID retained capture check for selected evidence gaps — 28 October 2026

## Method and result

Using the existing saved M365 CLI SDK connection, five exact `PPGDocumentUID` GETs per slice were made against the current **PPG Review Evidence** library (ID `PRIVATE-NATIVE-BINDING-0010`). The library readback reported 4,923 items, versioning enabled, last modified `2026-10-28T12:28:53Z`. Twenty exact UIDs returned zero capture rows. No public content was fetched and no native or tracked data was written.

The 20 inspected cases remain `Needs evidence`, incomplete, with empty evidence manifests and no exact-UID capture ID, hash, or edition metadata. The October 2023 no-upload audit is historical only and does not prove present absence.

| Item | DocumentUID | Requested source identifier | Exact capture row |
|---:|---|---|---|
| 6 | `PRIVATE-NATIVE-BINDING-0002` | `CHHHS-Nonclin-Guide-Exec-1281-V1-10/23` | None |
| 9 | `PRIVATE-NATIVE-BINDING-0011` | `CHHHS-Nonclin-Proc-HSW-1384-V1-08/24` | None |
| 19 | `PRIVATE-NATIVE-BINDING-0041` | `CHHHS-Nonclin-Proc-BEMS-1006-V2-12/24` | None |
| 41 | `PRIVATE-NATIVE-BINDING-0039` | `CHHHS-Clin-Proc-Cardiac-1032-V2-06/25` | None |
| 54 | `PRIVATE-NATIVE-BINDING-0138` | `CHHHS-Clin-Proc-Pharm-1444-V1-08/25` | None |
| 55 | `PRIVATE-NATIVE-BINDING-0128` | `CHHHS-Clin-Proc-Pharm-1446-V1-08/25` | None |
| 56 | `PRIVATE-NATIVE-BINDING-0056` | `CHHHS-Clin-Proc-Pharm-1447-V1-08/25` | None |
| 61 | `PRIVATE-NATIVE-BINDING-0144` | `CHHHS-Clin-Proc-Pharm-1445-V1-08/25` | None |
| 85 | `PRIVATE-NATIVE-BINDING-0078` | `CHHHS-Clin-SO-Paed-1324-V2-11/25` | None |
| 89 | `PRIVATE-NATIVE-BINDING-0020` | `CHHHS-Clin-SO-Paed-1325-V3-11/25` | None |
| 95 | `PRIVATE-NATIVE-BINDING-0094` | `CHHHS-STD-nonclin-ICT-58-V3-11/28` | None |
| 96 | `PRIVATE-NATIVE-BINDING-0012` | `CHHSD-CoC-Proc-Dist-Exe-176-V3-09/25` | None; see unqualified candidate below |
| 146 | `PRIVATE-NATIVE-BINDING-0061` | `CHHHS-Clin-Proc-Anae-1450-V1-05/26` | None |
| 147 | `PRIVATE-NATIVE-BINDING-0032` | `CHHHS 619/004 - V4.4` | None |
| 160 | `PRIVATE-NATIVE-BINDING-0066` | `CHHSD 395/002 - V7.1` | None; unrelated candidate held |
| 172 | `PRIVATE-NATIVE-BINDING-0069` | `CHHSD 395/026 - V7.1` | None |
| 173 | `PRIVATE-NATIVE-BINDING-0065` | `CHHSD 395/027 - V7` | None |
| 174 | `PRIVATE-NATIVE-BINDING-0075` | `CHHSD 395/033 - V7.1` | None |
| 178 | `PRIVATE-NATIVE-BINDING-0067` | `CHHHS 395/054 - V4` | None |
| 179 | `PRIVATE-NATIVE-BINDING-0097` | `CHHHS 395/070 - V5.1` | None |

Item 96 has a retained 19-page PDF/text candidate, 532,721 bytes with SHA-256 `af3da1a613b7d7f749e795ef4c99f2b2c68e5358eb7c41f78980d3a409fdcae3`; extracted text is 62,188 characters with SHA-256 `a24fdbad1aa06acd81d83917dc220ba7598f2f0602402ca9ac2106c7309d7531`. It prints identifier `CHHSD-CoC-Proc-Dist-Exe-176-V3.0-09/25`, while the requested source identifier uses `...V3-09/25`; the historical capture had null PPGDocumentUID and PPGPolicyEdition. Treat it as a candidate only, not a source recovery or current native readback.

Item 160's local Adrenaline document candidate matched none of exact identity, family, title, or body-family checks. Other committee/search hits for items 172, 173, 174, and 178 likewise do not establish the requested source. The cases remain unresolved; no identity or assessment state was changed. These checks cover 20 of the 100 current `Needs evidence` cases; 80 remain unchecked here.
