# EC-01 / EC-07 — frozen source and acquisition scope, 28 October 2026

The accepted T1-NSQHS plan now has an additional executable full-inventory gate
and a row-level acquisition-readiness matrix. All 248 source-register rows and
69 selected target records are preserved. No new capture is eligible from this
reconciliation. EC-01 and EC-07 remain partial for wider commissioned families;
the track is not archived.

## Implemented guard and review fix

The existing target-level validator could report `planningGatePassed=true` after
an excluded source row was removed: the 69 targets and 81 human holds still
matched. This was demonstrated locally on a copy, with no native mutation.

Use `scripts/ppg_external_acquisition_scope.py` for the full frozen-scope gate:

```sh
.venv/bin/python -m scripts.ppg_external_acquisition_scope \
  --matrix PRIVATE_CANDIDATE.json \
  --predecessor PRIVATE_FROZEN_MATRIX.json \
  --predecessor-sha256 TRUSTED_ACCEPTANCE_RECEIPT_HASH \
  --records PRIVATE_CURRENT_EXPORT.json \
  --output PRIVATE_NEW_RECEIPT.json
```

The predecessor/hash must come from the independently retained acceptance
receipt, not be generated from an unapproved candidate. The gate compares every
source ID and full source assertion, every target and its full recorded decisions,
and preserves all no-retrieval flags. It rejects added/dropped rows, duplicate
keys, changed decisions, target substitution, unknown source-to-target bindings
and truthy strings in permission flags. Source row order is not identity.
It then reuses the existing publication/edition/rights/storage validator.

The low-level validator now explicitly reports
`completeSourceInventoryBound=false`; its target-level pass is insufficient for
whole-inventory acceptance. The new wrapper reports true only after the complete
comparison. CLI receipts pin the exact validated predecessor, candidate and
catalogue bytes. Existing receipts cannot be overwritten. No writer, service,
authentication route or native schema was introduced.

## Row-level acquisition readiness

| Source-register disposition | Rows | Treatment |
| --- | ---: | --- |
| Frozen exclusions | 23 | Preserve exclusion and reason; no acquisition |
| Human no-retrieval holds | 81 | Preserve every decision; qualified metadata/identity input only |
| Included rows with accepted representation bindings | 67 | Already delivered; their bindings cover the accepted 69 representations, not 67 unique publications |
| Included unlinked publisher labels | 9 | Retain publisher section evidence; publication/representation binding and selection requirement are unestablished |
| Supplementary control observations | 10 | Navigation/sharing/feedback only; retain original rows, no publication target |
| Other unpromoted supplementary observations | 58 | Held until qualified identity, selection/representation, rights and access evidence exist |
| **Total source-register rows** | **248** | **180 frozen inventory entries plus 68 supplementary observations** |

The private matrix includes each row's existing owner, source evidence, frozen
state, active missing input, historical gap wording and related accepted target
details. The 69-target denominator remains independently frozen; it is not
calculated from the number of row bindings, existing captures or required flags.
There are 44 publication groups, 23 evidenced edition associations and 46 explicit
unknowns. Unknown editions are supported and are not new edition-only blockers.
Historical gap wording asking for exact editions is retained as history, not an
active requirement overriding the accepted uncertainty policy.

Current native exports remain unchanged at 879 source rows and 884 recovery rows.
The existing library identity/root, versioning and current View/Add permissions
were read through the saved qualified CLI client. Prior N12 capture receipts
still validate against the unchanged current associations. Prior byte/readback
and recovery evidence is reused; no fresh original download, mutation permission
proof or new browser access claim is made.

## Remaining scope and exact next operation

1. **EC-01, wider NSQHS:** establish the dated wider required-source membership
   and selection rules beyond the accepted cohort. Use qualified retained/newly
   supplied publisher metadata for held/unlinked entries. Preserve all 81 holds;
   index labels alone cannot supply missing publication identities or capture
   requirements. Searchable unresolved entries remain valid metadata outcomes.
2. **EC-07, any additional NSQHS cohort:** after its metadata gate passes, fix
   publication identities, required representations, conditional rights/reuse
   basis, source associations, storage/access and verification. Explicit null
   editions remain permitted with reason and checked-source provenance. The
   current reconciliation provides no new eligible target; it does not authorise
   expanding or repeating the 69-target acquisition.
3. **EC-01/07, T2–T4:** the private source-family boundary register records the
   existing Queensland Health directive, other-QH and Ahpra/Board families,
   entry points, owners and missing membership/metadata inputs. It does not
   invent their publication denominators or start another tranche. Their dated
   manifests and metadata gates precede their acquisition plans.

The existing source/catalogue integration owner retains selection and native
ownership; the accreditation source-consumer owner supplies required-source
scope input. No person, clinical applicability or accreditation acceptance is
invented. Completing this guard and planning slice cannot satisfy the separate
per-tranche metadata, acquisition, maintenance and recovery requirements for all
commissioned families. Full-track archival remains unsupported.

## Evidence and verification

Private directory: `.local/ec01-07-acquisition-scope-20261028-v1/`.
Final readiness outputs are under `reconciled-v2/`; earlier output is preserved.
Receipts include the pre-fix demonstration, fresh native/library reads,
`full-source-scope-gate-v2.json`, complete JSON/CSV readiness matrix, source-family
boundary register, input hashes, focused tests and evidence manifest.

Qualified repo-local Python 3.15.1: **43 tests pass**, including **13 new scope
regressions** in the existing acquisition suite. Its tests are already included
in the publication-check workflow; hosted CI was not run or claimed. No original
was retrieved, local policy reviewed, native record changed, auth reset, flow run,
email/notification sent or scope reduced.

[Conductor review and applied fixes](../conductor/tracks/ppg_external_publication_catalogue_20261024/ec01-07-review-20261028.md).
