# NSQHS consumer reconciliation — 24 October 2026

Continued EC-01/02/05/08 against the existing fixed `contract-v4.json` rather
than replacing it, its 134 identities or another lane's source/native objects.
The track and both full milestones remain in progress.

## Actual verification

The existing SDK's `export` command performed fresh complete native pagination.
All 134 current rows matched every prepared managed field through `snapshot`.
The retained downloaded originals passed their capture size/hash bindings. The
downloaded recovery ZIP still has SHA-256
`0846edfd54b5b110b0b3c700b1eb1ac57163f9c7a41feff33d142899d2fb902d`.
This rechecks saved evidence; no fresh browser, publisher acquisition, recovery
write or flow invocation is claimed.

`scripts/ppg_external_coverage.py` now derives the inventory denominator from
the actual pinned occurrence ledgers. It rejects duplicate occurrences, altered
source pins, missing link dispositions/reasons and summary disagreement. Unlinked
legacy included entries without reasons are exposed separately, preserving the
saved assertions. It also reports required identity associations separately from
exact-edition and required-representation coverage. It never accepts a milestone.

| Measure | Reconciled result |
|---|---:|
| Native records | 134 |
| Publications / editions / captures / collection chunks | 53 / 3 / 67 / 11 |
| Inventory occurrences | 180 |
| Included / excluded / unresolved | 76 / 23 / 81 |
| Legacy unlinked entries lacking a selection reason | 9 |
| Selected required publication/edition identities with a capture | 44 / 44 |
| Those identities without a verified exact-edition capture | 43 |
| Required representation denominator | Not yet declared |
| Local citations inspected / recorded | 0 / 0 |
| Local extraction gap denominator | Not yet quantified |

The 44 identity targets are **not** 44 verified required documents. Publication
association alone does not establish edition or representation completeness.
The initial cohort remains frozen; unresolved entries are retained for follow-up.

## Verified sourcing outputs consumed

`scripts/ppg_external_source_handoff.py` binds the source lane's retained terminal
transport and native supplied-byte hash receipts to exactly one existing
`acsqhc:nsqhs` / `edition:nsqhs-2-2021` capture. It verifies its retained bytes,
checks that both producer receipts refer to the same size/hash and terminal proof
states, and writes a separate consumer receipt with hashes of all inputs. It
refuses another edition even when bytes match. This first adapter deliberately
supports only the observed NSQHS proof shape.

The matched original is 2,794,382 bytes with SHA-256
`f9432f4b52e8465d36f4ec5ff9c7bbc849d98f2877df05b3f6a37b16784d0f97`.
No capture or publication duplicate was created. The transport and hash runs are
separate proofs, not one end-to-end acquisition run. Their final-URL, durable
claims/replay, conditional persistence and producer-recovery gaps remain open.
No native flow or checkpoint was changed.

## Commands and evidence

Run from the repository root with the existing qualified profile:

```sh
.local/external-catalogue-20261024/profile-v2/bin/python -VV
.local/external-catalogue-20261024/profile-v2/bin/python -m scripts.ppg_external_coverage --help
.local/external-catalogue-20261024/profile-v2/bin/python -m scripts.ppg_external_source_handoff --help
.local/external-catalogue-20261024/profile-v2/bin/python -m unittest -q tests.test_external_catalogue tests.test_external_coverage tests.test_external_source_handoff
node --test tests/test_external_catalogue.mjs
```

Actual Python was 3.15.1; 24 focused Python tests and eight existing native-adapter
fixture tests passed. The workflow's affected paths, focused selector and lint
scope include the new modules; hosted execution of this increment is unperformed.
All CLI outputs use create-only paths. No automatic test retry or native mutation
was introduced.

Exact private evidence remains under `.local/external-catalogue-20261024/`:
`resume-native-export.json`, its journal, `resume-coverage-audit-v2.json` and
`native-producer-consumption-v1.json`. Source receipts remain in their existing
source-owned directories. The sanitised original implementation and web/recovery
qualification remain in [the implementation report](../conductor/tracks/ppg_external_publication_catalogue_20261024/implementation.md).

Next: resolve the dated normative/mandatory inventory classification and required
representations, consume producer continuation only after its handoff, then inspect
the local citation scope and qualify conflict-preserving metadata correction.
Existing five web views and isolated-recovery evidence are reused within their
recorded scope; other-principal access and full native-history restore remain open.
