# EC-03–EC-06 — QH directive metadata preflight, 28 October 2026

Prepared the next recorded source family's index metadata after the accepted
bounded T1 delivery. This is a local T2 preflight, not accepted native T2 delivery.
The T1 manifests, 81 no-retrieval decisions and accepted 69-target delivery remain
unchanged. Parent EC-03–EC-06 and the multi-tranche track remain in progress.

## EC-03: real official-index metadata

One exact GET of the [QH HHS-directive index](https://www.health.qld.gov.au/system-governance/policies-standards/health-service-directives)
returned HTTP 200 on 28 October at 10:24 UTC. The retained page is 118,524 bytes;
its URL, retrieval time, content type and SHA-256 are recorded. ETag and
Last-Modified were not supplied and remain absent. No linked document was opened.

The complete captured table contains **47 entries**: 23 Health Service Directives,
12 Guidelines, two Standards, one Fees and charges register and nine Protocols.
All 47 are included as metadata candidates in the versioned preflight manifest;
none is silently skipped. There are no duplicate document numbers or exposed
pagination leads in this captured table. This is not a complete QH publication
universe claim or evidence that every linked implementation resource is listed.

The new offline parser, `scripts/ppg_qh_directive_metadata.py`, records **235 field
observations**: title, document type, document number, publisher-stated “Applies
to” text and topic. Each has its source URL/hash, retrieval time and table-cell
locator. Forty-seven link-evidence records preserve the exact offered URLs.
Issuer identity, editions, dates, status, required representations and rights
remain unestablished. Publisher-stated scope does not become local applicability.
Page update dates and filenames are not interpreted as editions/publication dates.

Run against retained bytes with the qualified catalogue profile:

```sh
.local/external-catalogue-20261024/profile-v2/bin/python -m scripts.ppg_qh_directive_metadata \
  --html PRIVATE_INDEX.html --receipt PRIVATE_HTTP_RECEIPT.json \
  --output PRIVATE_NEW_CANDIDATES.json
```

## EC-04: reference and identity boundaries

The 47 candidates have a complete native metadata crosswalk. None has an exact
official-identifier assertion or exact publication-URL candidate in the current
catalogue. These checks do not infer identities from titles, URL shapes or dates.
No PublicationKey, EditionKey, accepted resolution or dependency was invented.

The retained 611 native References belong to the qualified T1 extraction scope.
They do not establish a QH reference denominator. The preflight explicitly records
that no qualified T2 occurrence ledger was supplied/selected; it does not claim
zero QH references. The next input is an existing extracted QH ledger bound to
source identity/version, hashes and offsets, or an explicitly bounded uninspected
reference scope. No local policy document was read or reviewed to fill this gap.

## EC-05: exact native-route blocker and tested proposal

Both existing guards refuse QH URLs: Python `official_url` in
`scripts/ppg_external_catalogue.py` and Node `checkRows` in
`tools/external-catalogue/records.mjs` admit only the Commission host. The Node
result is `OFFICIAL_SOURCE_URL_REQUIRED`; the same fictional payload with the
existing Commission host passes. This is a source-contract boundary, not a
SharePoint permission denial or a reason to change authentication clients.

A [minimal two-location source-boundary proposal](../conductor/tracks/ppg_external_publication_catalogue_20261024/qh-source-boundary-proposal.patch)
was tested in isolated copies: the existing Commission and exact QH hosts pass;
foreign, HTTP and credentialed URLs are refused. Original shared, pre-existing
untracked implementation files remain unchanged and are not incorporated wholesale
into this commit. The proposal is not an integrated or native-qualified writer.

**Next:** the existing catalogue implementation/native owner integrates the
bounded change against its recorded preimage hashes, qualifies it through the
existing writer and current notification/effects protections, then saves only
the evidenced candidate scope with native readback/replay and representative
QH views. No alternate writer, spoofed Commission URL, host-guard bypass or
native save was used. The QH browser/presentation acceptance remains unperformed.

## EC-06: isolated local recovery, with limits

The existing bounded recovery helper packaged the index HTML, HTTP receipt,
47-row candidate metadata and scope manifest. All four payloads and the separate
package manifest verify by exact size/hash. A fresh isolated local restore
reconstructs all 47 candidates identically, including provenance and unknowns.
Unchanged replay produces identical package bytes. An altered package is refused;
restoring over an existing target is refused and a separately labelled fictional
preservation note survives.

This is **local preparation evidence**, not native metadata reconstruction,
exact-ETag conflict proof, native uncertain-write recovery or Milestone A acceptance
for QH. Those checks follow the qualified save. Fresh CLI exports still match the
prior 879 source / 884 recovery records; T1 native data and presentation definitions
remain unchanged. No new QH record was written or restored natively.

## Gate and next sequence

| Criterion | T2 preflight outcome |
| --- | --- |
| A1: dated bounded scope | Captured 47-row table fully accounted; wider QH universe and QH reference scope explicitly unproven |
| A2: native dispositions | Open: local candidates only; no QH native save |
| A3: identity/provenance | Field provenance prepared; no accepted catalogue identity/edition or mapping changes |
| A4: native usability | Open: QH representative native routes not yet present/verified |
| A5: maintenance/recovery | Local deterministic restore/replay demonstrated; native conflict/recovery remains open |

Continue with the qualified source-boundary integration, then the existing
writer/readback and bounded reference scope, QH visual acceptance and native
maintenance/recovery. Do not acquire documents before that scope's metadata and
acquisition gates. T3 other-QH, T4 Ahpra/Boards and wider NSQHS remain separately
recorded scope; this preflight does not close or remove them. **Do not archive
the full track**: its all-commissioned-tranche acceptance rule remains unmet.

## Evidence and review

Private directory: `.local/ec03-06-qh-directives-preflight-20261028-v1/`.
It contains the HTTP/raw snapshot, 47-row manifest/candidates, JSON/CSV native
crosswalk, explicit reference-boundary receipt, guard refusals and isolated
candidate proofs, source preimage hashes, current native snapshots, local package
and recovery receipt, tests and evidence manifest.

Thirteen focused parser tests pass under verified repo-local Python 3.15.1 with
the existing catalogue dependency profile. Tests cover provenance, unknowns,
duplicates, missing identifiers/links, disallowed links, pagination, changed/truncated
structure and byte-receipt mismatch. Review fixes preserve duplicate observations
as separate held rows and refuse silently ignored additional table bodies.
Hosted CI and whole-repository acceptance are not claimed.

Original-policy requests: zero. Local policy documents read/reviewed: zero. Native
writes, authentication resets/transfers, browser-session changes, flow runs,
notifications, subscriptions and permissions changes: none.

[Conductor review and open gates](../conductor/tracks/ppg_external_publication_catalogue_20261024/ec03-06-qh-review-20261028.md).

## Superseding native implementation — 28 October 2026

The preflight above remains historical. The [current T2 follow-up](external-catalogue-t2-native-metadata-20261028.md)
integrates/qualifies the source-host boundary and saves, reads back and reconstructs
48 native source-observation Collections per target. The previous source-guard
hold and local-only state are resolved; full metadata/reference and acquisition
gates remain open. No original or policy-content review was performed.
