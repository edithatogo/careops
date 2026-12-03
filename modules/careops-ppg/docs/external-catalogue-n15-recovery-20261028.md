# N15 — full T1-NSQHS recovery, 28 October 2026

**N15 is complete for the accepted 69-target cohort and its retained evidence through the qualified CLI operator route.** Milestone B, N16 and whole-track acceptance remain open. The track is not eligible for archival.

## What was restored and verified

The existing isolated Recovery List and `ECR-` file namespace were reused. No source record, source file, permission, authentication selection, flow or browser session was changed. No publisher originals were requested, including the 81 no-retrieval entries.

| Unit | Evidence-backed result |
| --- | --- |
| Selected originals | 69/69: 44 HTML, 22 PDF, three opaque DOCX originals |
| Optional originals | Two retained separately; not added to the selected denominator |
| Source-native evidence files | Two: advisory inventory HTML and the N12 verification manifest |
| N12 DOCX text derivatives | Three, separately hashed and traced to original bytes |
| Supporting retained evidence | 23: publisher rights HTML and 22 selected PDF frontmatter extracts |
| Total eligible recovery files | 99, including all units above |
| Current restore package | Saved, downloaded and reconstructed; all 105 payload-member hashes verified |
| Current recovery association manifest | Saved and read back; maps all selected endpoints and all 99 file locations |
| Final file verification | 174 stable metadata/body/metadata readbacks: 73 unchanged source files, 99 restored files and two final proof files |
| Source metadata | All 879 source rows unchanged |
| Recovery business metadata | All 879 corresponding business keys and assertions verified |
| Additional recovery rows | Four preserved fictional fixtures and one separately counted recovery-only control |
| Recovery total | 884; all 878 pre-existing recovery rows unchanged |
| Replay | Zero file creates; zero metadata creates across 880 expected business/control rows, with four fixtures separately preserved |

Publication, Capture and edition endpoints reconcile. All 23 evidenced edition associations and 46 explicit null/unverified associations retain their reasons and provenance. Older Capture assertions remain unchanged; the additive provenance manifests supply the current associations. Recovery file IDs/pins are recorded alongside source identifiers; source IDs are provenance, not fabricated restored identities or historical native versions.

The source data graph references 73 native files, rather than only the 71 Capture files. The additional catalogue evidence was discovered by checking every `data.nativeURL`, including a Collection with no `data.file`. The selected target evidence also depends on retained rights/frontmatter files. These dependencies were included before closing recovery; counts were not substituted for evidence closure.

## Package and reconstruction

`scripts/ppg_external_recovery.py` provides offline original-byte packaging, complete member/hash verification, reconstruction into a fresh local target, explicit recovery artifact bindings, artifact inventory and business-graph comparison. It performs no network, authentication or native writes. Existing qualified native adapters still own all service operations.

The ZIP includes source metadata, recovery preimages, the accepted N11 manifest, the N12 gate, source-file pins, every native original/evidence artifact, the three DOCX derivatives and 23 retained supporting files with their provenance index. Credentials, SDK configuration, effect/subscription tokens, unrelated library files and other lanes are excluded. The downloaded package was verified before reconstruction. Duplicate/missing/extra members, changed bytes, path traversal, symlinks/special files, encrypted members, excessive sizes and file/directory collisions are rejected. Reconstruction requires a new destination and never overwrites earlier evidence.

Original file hashes, keys, source assertions, rights and uncertainty survive the reconstruction. Current recovery URLs use the existing namespace and List. The two Source Collection artifacts are restored as evidence rather than silently omitted. Three `.docx.bin` originals remain exact DOCX bytes; no Office transformation, parser setting change or online-preview acceptance is claimed.

Initial packages did not include all supporting evidence and remain preserved as intermediate receipts. The current v3 package and final association manifest supersede them for full recovery coverage. Three intermediate proof artifacts remain outside the final eligible denominator. There were 36 create-only file writes in this run: 31 additions to the eligible evidence set, two final proof files and three preserved intermediate proof files. Six metadata creates comprise the five missing business records and one recovery-only control. No existing item/file was patched, so there was no wildcard or conditional-update ETag; stable current ETags and versions were verified on reads.

## Protection, access and limits

Every native mutation used the existing saved client/account/resource and existing create-only file/record owners, with exact-target preconditions, durable intent/readback journals, no mutation retries and no redirect replay. The library's exact 17-handler baseline and Recovery List's existing realtime baseline were qualified. Fresh accessible Default personal/team solution/non-solution flow inspection covered 91 flows, 34 active definitions and zero relevant file triggers. No observed alert targeted the affected library/List and no Rules were present. This is the recorded accessible scope, not a tenant-wide guarantee.

All 99 restored files, the current package and the association manifest were actually downloaded through the qualified CLI operator. New native metadata was individually read back, then the entire business/control expectation was replayed. Full source/recovery exports and business-graph comparison verify every business key, source assertion, edition state and expected link. Current recovery data differs only in explicit artifact/navigation bindings and recovery provenance.

The isolation is the existing same-site Recovery List and `ECR-` namespace, not a cross-tenant or separate-security-boundary restore. Other-principal access, browser binary download, online Office preview and reconstruction of unexported native version history are not proven. N12's historical HTTP-field gaps remain explicit; recovery did not invent missing headers, publisher editions or clinical/applicability decisions. The 155 missing-text upstream identities and wider source/reference uncertainties remain separate from this accepted recovery cohort.

## Review, receipts and next action

[Conductor review and resolved findings](../conductor/tracks/ppg_external_publication_catalogue_20261024/n15-review-20261028.md). **52 focused Python tests** pass on qualified repo-local **Python 3.15.1** (11 new recovery tests plus 41 existing catalogue/acquisition checks); **32 Node tests** pass on **26.12.1**. CI now runs the standard-library recovery tests without native credentials. Local qualification does not claim hosted CI or whole-repository acceptance.

Private run directory: `.local/ec09-n15-full-cohort-recovery-20261028-v1/`.

- `predecessor-proof.json`, source/recovery preimages and closeout exports: frozen input and preservation evidence.
- `complete-artifact-inventory.json`, `selected-supporting-evidence.json`: native and retained evidence closure, with zero unresolved supporting-file gaps.
- `package-preparation-v3.json`, `package3-files.json`, `final-package-reconstruction.json`: actual uploaded/downloaded package and complete reconstruction.
- `objectsFinal-files.json`, `support-files.json`, `association3-files.json`: every restored original/evidence/derivative and the final association manifest.
- `recovery-metadata-qualified-save.json`, `control-metadata-qualified-save.json`, `full-native-replay-final.json`: six creates, exact readbacks and full zero-create replay.
- `full-file-replay.json`, `N15-accepted-gate.json`, `evidence-manifest.json`: final 174-file verification, acceptance scope and private hashes.

**Next:** reassess every Milestone B criterion, then perform N16's final T1 coverage/maintenance reconciliation. Broader commissioned tranches remain open and no new tranche was started. Do not archive this multi-tranche track from N15 completion or interpret technical recovery as clinical/accreditation acceptance.
