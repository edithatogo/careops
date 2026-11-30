# Optional PDF output qualification — 26 October 2026

## Track reconciliation

This closeout belongs to the existing canonical archived track,
`ppg_unattended_package_20261016` (Unattended package generation). No standalone
PDF track was present in the active registry, and no duplicate PDF track was
created. The CareOps parent track `suite_ppg_migration_20261018` is public-source
composition and remains a separate in-progress lane; this child native-output
qualification does not complete or replace it. Other PPG tracks cover distinct
capabilities and remain untouched.

## Disposition

The existing manual Standard optional-PDF route is qualified **for its original
frozen fictional snapshot**.
The current r3 PDF remains the correct output for that snapshot. No refreshed
PDF is required by current evidence, so the changed r3 DOCX was not replayed and
no flow or conversion was run.

The current DOCX is preserved unchanged. Its `word/document.xml` hash exactly
matches the generation-time DOCX body. Three custom XML parts differ from the
compiled template pin; current `item1.xml` and `item3.xml` match the maintained
template. This is consistent with metadata drift, but the initiating cause is
unknown. The existing PDF receipt remains linked to the original generation-time
DOCX and frozen inputs, not the current DOCX revision.

The current PDF readback is one unencrypted A4 page, text extraction succeeds,
and no URI annotations were found. Current exact item metadata and local byte
copies for the DOCX, PDF, package, and both receipts are retained in
`../../../../.local/ppg-pdf-final-verification-20261025-v1/final-readback-20261026/`.
The package contains the generation-time DOCX and source material but no PDF.

The current native definition and optional-PDF guards were inspected. The
existing-output guard refuses changed cover/package bytes; the PDF reuse path
checks input pins and exact PDF identity/metadata and routes changed values to
`PPG_PDF_EDITED_OR_INPUT_CHANGED`. The changed revision was not replayed.
Historical replay and edited-output-refusal results are retained only within
their previously demonstrated scope. Fictional-copy CLI editing and version
restoration passed; SharePoint version restoration for the production r3 files
remains unqualified because their current native version collections are empty.
Exact native IDs, ETags, sizes, hashes, and receipts are documented only in the
private evidence folder linked above.

Per user instruction, administrator rights, Purview policy/hold applicability,
and intended-reader permission checks are deferred and are not completion gates
for this closeout. Circulation, email, sharing, permissions, files, flows, and
settings were not changed. The output remains DRAFT; manual Word/DOCX remains the
fallback.

## Explicit limits

- The cause of the DOCX custom-XML/ETag change is unknown.
- Native SharePoint restore is not demonstrated; local exact-byte recovery
  copies are retained privately.
- Runtime same-PDF replay of the changed revision is intentionally unqualified
  and was not attempted.
- This qualification covers the existing manual optional-PDF route and original
  frozen snapshot. It does not qualify the separate saved-body profile or
  production adoption.
