# Publication history in SharePoint

This source describes a retained-publication design. Exact native bindings,
operational observations and recovery records are maintained privately by the
native owner. This document does not establish a current deployment or acceptance.

## Current implementation route

The manual source and commit package builders use an existing, qualified
connector template. Supply `--binding-profile` pointing to a private JSON file
whose `archiveFolder` value is the exact approved server-relative folder. The
builders refuse a missing, unsafe or mismatched binding and preserve existing
output revisions. The profile must stay outside source control. Package
construction alone does not authorize import, activation or any native write.
The manual commit builder also requires a `commitQualification` object in the
private profile: a positive `testCount` and ordered PubMed and DORA source
entries, each with positive `records`, `metadataCharacters`, `metadataPages`
and `publicationPages`. The owner supplies those qualified values; source code
does not supply a tenant's historical counts.

The guarded archive and study-admission clients also require an independently
selected `archiveFolder` in the private profile. It must exactly match the
parent in the pinned target and satisfy the literal library-path checks. The
monthly document uploader separately requires `reportingSite` and
`reportingFolder` to match its pinned target. Existing profiles must be updated
privately by their owner before these clients can be used; missing or changed
bindings fail before authentication or a write. Native folder identity, immutable
file checks and readback remain required.
The retained model-reader builders also require a private profile containing
`archiveSite` and `archiveFolder`, independently matching the selected target.
They reject malformed sites, unsafe paths and changed generation identifiers.

Staged files are identified by batch, table and page. Each write requires exact
readback before the next cursor, and source key sets and row counts require
independent validation. Staging alone does not create a committed manifest or
promote a registry.

## SharePoint retention design

Maintain stable source identities separately from reviewed canonical identities.
Preserve first and last observation times, complete metadata, publication-date
precision, attribution and human review decisions. Treat feed absence as an
unavailable or bounded observation, never as an automatic deletion signal.

## Dataset operating contract — 15 October 2026

The dataset owner retains the selected model, source and refresh scope. Generated
packages require independently qualified bindings, exact readback and recovery;
they do not authorize a change to a native object.

## Required live acceptance

Validate permissions, retention and versioning for the selected target. Reconcile
complete key sets and payloads; test same-batch replay, a smaller subsequent feed
and interruption without exposing a partial batch. Confirm that source updates
preserve human review and attribution. Use only appropriately isolated fictional
fixtures for tests. Local source tests do not establish tenant acceptance.

## Retained reporting projections

The retained projection templates are source artifacts. Their native owner
qualifies the selected model, archive parity and recovery before any deployment
or replacement of a working reporting route.
