# N12 — accepted T1-NSQHS cohort, 28 October 2026

**N12 acquisition is complete for the accepted 69-target cohort through the qualified CLI operator route.** N15, Milestone B, N16 and the wider multi-tranche track remain open. The earlier [N12 save hold](external-catalogue-n12-acquisition-20261028.md) is preserved as historical evidence; this report supersedes that hold for the completed run.

## Coverage and native results

| Evidence unit | Completed result |
| --- | --- |
| Frozen N11 targets | 69/69: 44 HTML, 22 PDF, three DOCX |
| Previously retained originals | 65/65 fresh native byte/hash and stable-pin checks |
| New originals | Four saved and individually read back; unchanged replay creates zero |
| Final full file replay | 69 originals plus one verification manifest; zero missing, changed or created files |
| New native metadata | Four Capture rows and one provenance Collection; all individually read back and replayed |
| Full metadata replay | 879 rows; zero creates, all 874 pre-existing rows unchanged |
| Edition associations | 23 evidenced; 46 explicitly null/unverified with reason and checked-source provenance |
| Publisher-route observations | 69 current HEAD observations return HTTP 200; separate from original capture clocks |
| Protected decisions | All 81 no-retrieval decisions preserved; no originals from that set requested |

The resulting native population is 53 Publications, 25 Editions, 71 Captures, 16 Collections, 611 References and 103 Resolutions. The 69-target denominator comes from the accepted N11 matrix, not Capture flags or these population counts. Existing optional captures remain outside this selected denominator.

The versioned verification manifest provides one structured association per target: publication and Capture keys, exact edition or typed uncertainty, original hash/size/type, source URL, capture timestamp, current final route/headers, native identifier/version/ETag, readback timestamp and retained rights conditions. The additive native Collection links that manifest and records its hash plus all 69 association endpoints. Historical Capture assertions were preserved, including earlier null edition fields; the current provenance association does not silently relabel those old assertions. No placeholder Edition was created.

## Handler qualification and safeguards

`tools/external-catalogue/library-effects.mjs` qualifies the six exact Taxonomy, OneNote and Content Following definitions observed in the pinned versioned document library. It checks assembly, class, name, event type, synchronisation, sequence, null receiver URL and unique native receiver IDs. Library identity, template and root must match. It binds the complete 17-handler digest before delegating the 11 realtime handlers to the unchanged List guard.

Unknown/extra/missing definitions, remote destinations, changed effects, stale qualifications, Rules, same-library alerts, relevant accessible flow triggers or socket drift refuse qualification. The review fix also rejects same-library alert GUIDs with different casing. This is exact native-definition qualification, not an audit of Microsoft platform internals or a tenant-wide guarantee. The fresh accessible Default personal/team solution/non-solution inspection covered 91 flows, 34 active definitions and no relevant file triggers; no observed alert targeted this library and Rules were empty.

All file writes used the existing binary-safe create-only owner with server-side `overwrite=false`, no transport retry or redirect replay. Metadata used the existing `records.persist` and native adapter, unique keys, durable intent/readback journals and zero-create replay. There were no updates to existing records/files, so no wildcard or conditional-update ETag was used; current file ETags/versions were pinned and verified. No login reset, new client, permission change, handler/subscription removal, flow activation, mail action or premium/Copilot capability was introduced. Qualifying receipts are short-lived: future operations must refresh their own preconditions.

## Original-byte preservation fix

The first ordinary DOCX upload was changed by SharePoint: content-type custom XML and package relationships were added. The main document XML was unchanged, but the package hash and byte count differed. The guard stopped immediately; that native artifact was re-read, reconciled, preserved and explicitly excluded from accepted capture coverage. No uncertain create was retried or overwritten.

The three DOCX originals were then stored intact as opaque `.docx.bin` originals in the same authorised library. Their representation remains **DOCX**, verified from the source package rather than inferred from the storage suffix. Publisher filenames, MIME, rights, original sizes and hashes are retained. Download through the existing qualified file owner and restore the recorded publisher filename to open a working copy; the bytes must retain the recorded hash. Native online Office preview is not qualified. No library parser, content type, security policy or setting was disabled.

Observed added parts match SharePoint content-type property demotion; Microsoft documents that this can write library properties into a document's custom XML. This interpretation is corroboration of the measured package difference, not proof about every modern platform behavior. [Microsoft document property promotion and demotion](https://learn.microsoft.com/en-us/previous-versions/office/developer/sharepoint-2010/aa543341%28v%3Doffice.14%29), [content-type document information panel schema](https://learn.microsoft.com/en-us/previous-versions/office/developer/sharepoint-2010/ms581199%28v%3Doffice.14%29).

There were six explicit file creates: four accepted originals, one accepted provenance manifest and one excluded transformed trial. There were five metadata creates. The trial is not a second successful original or an extra denominator entry.

## Access, provenance and interpretation boundaries

All 69 originals and the manifest were downloaded again through the exact saved CLI operator/client; bytes, hashes and native pins match. All 22 selected PDFs additionally pass `pdfinfo`; HTML headings and DOCX containers pass focused format/error checks. Three separately hashed, nonempty DOCX paragraph extractions are retained locally and traced to original bytes; they are not native uploads or proofs of layout/table fidelity or clinical meaning.

An isolated authenticated in-app browser tab rendered the new DOCX Capture as **Unknown / Proposed**, with blank EditionKey and the correct original and publication links. The browser download event timed out; direct file navigation reported `net::ERR_ABORTED`. No rendered access-denial page was observed. Browser download completion and online preview remain unverified, and are not claimed from CLI evidence. The accepted N11 access expectation was the same qualified operator/client route, which is demonstrated; other-principal access and broader web-download acceptance remain separate.

For 65 legacy captures, historical response headers/final-redirect fields were not retained. These remain explicitly unknown. Current dated HEAD observations supply current final URLs/content types and redirect evidence; they are not backdated or asserted to describe the historical response or establish identical current source bytes. No changed-byte, redirect, status, edition, applicability or accreditation decision is inferred. Publication identities and original hashes continue to rely on their qualified retained evidence.

## Evidence, review and next gate

Private run directory: `.local/ec08-n12-accepted-cohort-20261028-v2/`.

- `library-effects-current/qualification.json`, `source-effects-final/`, `flow-current/`: exact qualification observations and scope; keep private.
- `office-transformation-reconciliation.json`: measured DOCX change and excluded trial.
- `originals-accepted-save.json`, `capture-metadata-qualified-save.json`, `manifest-accepted-save.json`, `manifest-metadata-qualified-save.json`: create/readback and replay receipts.
- `publisher-route-observations.json`, `manifest-preparation-receipt.json`: full selected coverage and independent route observations.
- `full-file-replay.json`, `native-final.json`, `final-native-receipt.json`: 69 originals/one manifest and 879-row reconciliation.
- `capture-web.png`, `capture-web.txt`, `browser-access-limits.json`: bounded native display proof and explicit download limitation.
- `N12-accepted-gate.json`, `evidence-manifest.json`: final evidence decision and hashes.

[Conductor review and resolved findings](../conductor/tracks/ppg_external_publication_catalogue_20261024/n12-review-20261028.md): **41 focused Python tests** pass under the qualified repo-local Python **3.15.1** profile; **32 Node tests** pass under **26.12.1**, including the unchanged List guard and human-edit/replay refusals. The publication workflow now runs the library guard regressions without native credentials. Local checks do not claim hosted CI execution or whole-repository acceptance.

**Next:** N15 must restore the full eligible 69-original/evidence cohort into the isolated target, preserving `.docx.bin` originals, null-edition associations, manifests, hashes and keys, and prove access/replay. Then reassess Milestone B and N16. The track cannot be archived from N12 completion; wider commissioned tranches and parent-task coverage also remain open. Clinical applicability, obligation strength and accreditation acceptance remain unassessed human decisions.
