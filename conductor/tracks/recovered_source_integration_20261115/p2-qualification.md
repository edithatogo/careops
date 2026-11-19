# P2 Catalogue classification conformance preflight

**Status: source-only, independent preflight candidate. No recovered-source admission,
maintained mapping implementation, native deployment or P2 completion claim.**

This narrowly scoped P2 contribution belongs to the existing
`recovered_source_integration_20261115` evidence lane and does not edit either
Catalogue owner's authoritative files. The existing PR305 authority owns CKAN
conceptual semantics and compatibility; PR304 owns the physical SharePoint
configuration and bootstrap qualification. Both retain their joint single-writer
mapping decision. PR334 remains sole suite integrator.

## Exactly what the tool does

`tools/catalogue_p2_oracle.py` reads two maintained JSON design descriptors
without invoking providers, importing recovered source or creating records. It
reports the exact proposed descriptor versions, verifies the two-List/one-Library
layout and the six `DatasetKind` Choice values, detects case-insensitive duplicate
fields, checks the addition against an optional earlier physical descriptor,
and refuses to call static compatibility native or runtime acceptance.

The current maintained conceptual contract
`portfolio/careops-catalogue-contract.v1.json`, version `1.1.0-proposed`, blob
`f17c48e94d01a532d7894dc2b838931c13186102`, **does not** list
`DatasetKind` under `domain.Dataset.fields`. PR304's physical contract
`portfolio/careops-catalogue-sharepoint.v1.json`, `1.2.0-proposed`, blob
`413bf236d6ae8efe6c9e87c13debd1e647495336`, **does** define required,
indexed Choice `DatasetKind`, default `other`, with the six named values. PR305's
prior physical version `1.1.1-proposed`, blob
`47091df80c798a716654fc84dbe914593b815d71`, lacks that field. Descriptor
metadata does not establish a supported conversion version pair.

A second pure function `probe_roundtrip(encode, decode, downgrade, kinds, sample)`
provides **an independent fictional-data behavioural oracle** for an existing
owner-selected converter. The owner supplies test adapters to call its actual
entry points; this lane supplies no competing converter, new manifest schema,
new record format or authorisation to write. The oracle verifies:

- Exact round trips for all six values and preservation of unrecognised metadata.
- Preservation of missing legacy `DatasetKind` **as missing**, separately from
  an explicitly supplied `other`. A SharePoint setup default does not prove a
  legacy value was reviewed.
- Refusal of invalid null, blank, wrong-type, case-variant or future values.
- Stable domain/source/asset IDs, access class, approval status, provider and
  medallion-related fields; no caller input or intermediate evidence mutation.
- Deterministic outputs and refusal of lossy downgrade for **every** value.

The injected fictional positive adapter in the tests is deliberately not a
CareOps production converter or field/version specification. Passing these
tests with that fake proves only the oracle's observable properties. A future
owner's real adapter must be source-identified, executed at the exact selected
versions and reviewed independently before any claim of record-level mapping
qualification. The check does not prove tenant permissions, SharePoint UUID
allocation, native transactions, clinical registry approval or governance.

## Test and command contract

On an authorised checkout use the **exact repository-local Python 3.15.1** and
the parent focused runner, then invoke:

```sh
.venv-careops-ci/bin/python portfolio-scripts/run_tests.py \
  --runner unittest --mode focused \
  --tests-root conductor/tracks/recovered_source_integration_20261115/tests \
  test_catalogue_p2_oracle.py

.venv-careops-ci/bin/python \
  conductor/tracks/recovered_source_integration_20261115/tools/catalogue_p2_oracle.py \
  --conceptual portfolio/careops-catalogue-contract.v1.json \
  --physical portfolio/careops-catalogue-sharepoint.v1.json
```

A CLI exit code of `2` means unresolved structural/semantic mismatch (or
invalid input), not a successful implementation. A code `0` means **static
alignment only**; consumer mapping, rights, privacy, source admission, native
and operational qualification remain false. To compare proposed version pairs,
pass the prior physical descriptor through `--prior-physical` using an approved
local pinned file. Never fetch or publish unapproved archives for this check.

The producer first ran a failing test (missing oracle module) and then fixed
behavioural regressions under Python 3.13.5, the only locally installed runtime:
24 unittest cases passed, zero skips, plus Python compile checks. A separate
replay using v0.7.1 historical descriptor bytes correctly refused its old
physical/conceptual gap. **Those local results are not CareOps 3.15.1 hosted
qualification.** Exact new-head CI, independent review and controlled-source
readback are still required; maintain the previous historical P1 admission holds.

## What still has to be implemented by the existing owners

1. PR305 and PR304 agree the maintained version-pair representation and
   single file writer for the conceptual/physical compatibility mapping.
2. Implement the actual converter using maintained source, with explicit
   absence/default provenance and a fail-closed legacy downgrade policy.
3. Bind the above oracle to the real converter entry points and provide actual
   Python 3.15.1 positive/negative tests, owner review and exact-head CI.
4. Qualify UUID allocation, Resource/Asset binding, access-denial and rollback
   through the existing separately authorised native gates before M1 acceptance.
5. Resolve original-rights/public-content reviews separately. All **seven
   recovered Catalogue candidates** and **191 total recovered-source imports**
   remain held; the historical 32-row seed is not authorised for replay.

Do not modify the existing PR304/305 contracts from this recovery lane, transfer
PR334's green results, weaken security gates, alter repository visibility,
automatically merge, or claim native/operational completion from these tests.
