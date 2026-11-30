# Explicitly unknown editions and N11 acceptance — 28 October 2026

**N11 now passes for the unchanged 69-target T1-NSQHS cohort.** The user authorised
this criteria amendment on 28 October. Acquisition, full capture recovery,
Milestone B and N16 closure remain separate, unfinished work.

## Approved rule

Every selected capture must have a qualified publication identity and an evidenced
publisher relationship to its file/page. An exact edition is associated only
where supported. Otherwise retain `EditionKey=null`, `editionResolution=unverified`,
a specific uncertainty reason and the source URLs, locators, observation times
and hashes checked. Do not invent a placeholder Unknown Edition or infer a
publisher edition from a date, URL, ISBN, content hash or native file version.

The specification's N11/Milestone B rule now permits this state. Rights, authorised
routes/storage, access, byte verification, native readback, replay and full eligible
recovery remain mandatory. Unknown editions do not permit unknown publication
identities, failed acquisitions or unsupported applicability decisions. Later
edition evidence adds a provenance-bearing association through the existing owner
with applicable conditional-write/readback/history protection; original captures
and prior uncertainty remain preserved.

## Reconciled cohort

| State | Targets |
|---|---:|
| Exact edition evidenced | 23 |
| Edition explicitly unverified | 46 |
| **Selected representations** | **69** |

The cohort is still 44 HTML provenance pages, 22 PDFs and three DOCX downloads
across 44 publications. The 46 unverified targets include the 45 previously held
representations plus the multi-edition landing page, correctly treated as
publication provenance rather than assigned exclusively to 2021. The original
22 advisory-owned Edition identities remain delivered; no native edition/capture
binding or human decision was changed by this policy amendment.

All 248 source rows reconcile. **All 81 no-retrieval decisions are unchanged**,
with no retrieval, target promotion or scope reduction. Supplementary/discovery
items remain separately accounted; no next tranche begins.

## N11 qualification

The accepted matrix is validated against its exact predecessor membership and
no-retrieval IDs. Checks enforce qualified publications, source relationships,
known/unknown edition rules, rights basis and storage/access expectations.
Current library metadata, root, versioning and View/Add permissions passed; the
unchanged file client proved stable native PDF bytes/hash and ETag readback.
All 65 existing capture metadata associations match current native records.
Four targets still lack native captures and belong to N12, alongside revalidation
of the existing set. No originals were downloaded/imported in this amendment.

- [Accepted matrix v10](../.local/ec07-n11-unknown-edition-policy-20261028-v1/accepted-acquisition-matrix-v10.json)
- [N11 acceptance receipt](../.local/ec07-n11-unknown-edition-policy-20261028-v1/N11-accepted-gate-v10.json)
- [Detailed evidence and limitations](../.local/ec07-n11-unknown-edition-policy-20261028-v1/README.md)

Validation: verified Python 3.15.1; 27 focused tests passed, including eight new
uncertainty/identity/scope/rights/storage guards. The eight also passed in the
base repo environment and are wired into the existing publication workflow;
no hosted CI result is claimed. No new runtime, authentication client, writer,
premium connector, Copilot, email, schedule or permission change was introduced.

**Next: N12** must save/reconcile capture provenance and explicit unknown states,
verify each original/representation, bytes and native readback/access/replay,
then hand the full eligible set to N15. Capture import success will not establish
clinical applicability or accreditation acceptance.
