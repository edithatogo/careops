# CR-03 retained-metadata reconciliation — 27 October 2026

The user-selected metadata-only pass is complete. CR-03 remains in progress:
retained metadata does not resolve the remaining source/identity/edition gaps.
No source, catalogue binding, policy document, clinical decision or native object
was changed. No policy content was inspected or reviewed and no copies were sought.

## Evidence vintages and denominator

This is a reconciliation of existing retained records, not a new native read.
The source-coverage ledger is dated24October2026 09:45UTC; its lead-disposition
overlay is dated25October 03:26UTC. Assessment/relationship metadata comes from
the retained27October 11:58:59UTC snapshot (21:58:59AEST). These vintages must not
be collapsed into a claim that source currency or live state was reverified.

| Retained metadata measure | Count |
|---|---:|
| Catalogue identities | 987 |
| Active-source rows / bound rows | 985 / 985 |
| Unbound active-source rows | 0 |
| Retained identities outside the active-source snapshot | 2 |
| Retained source usable for relationship review | 865 |
| Missing qualified text/identity | 100 |
| Source/edition holds | 22 |
| Original gap cohort / previously resolved / still held | 199 / 77 / 122 |

All catalogue identities, persistent item mappings, assessment keys and source
memberships reconcile. The existing snapshot-bound membership alias validates
against the retained source row and catalogue metadata. No new alias was proposed
or applied; the authoritative importer ledger and native bindings are unchanged.

## Remaining holds

The100 missing-text/identity cases remain81 unlocated originals,17 explicit source
identity conflicts and two outside-source identities. The81 cases retain the
user's stop-search direction. An active-source membership match does not resolve
an original's identity conflict. Outside-source membership does not mean retirement.

All22 held cases link to retained edition-review metadata with multiple conflicting
normalized edition assertions. Catalogue labels, identifier families, dates and
native version stamps cannot choose the correct source edition. Existing files,
conflicting assertions and decisions remain preserved. This pass clears **zero**
identity/edition holds; it does not repeat body-edition review or infer authority.

## Retrieval leads and assessment progress

All2,164 retained lead identities and source/candidate endpoints reconcile to the
987-identity denominator. Four prior dispositions remain two linked findings and
two not-a-relationship dispositions. Their linked keys still resolve in the retained
relationship snapshot. The2,160 pending leads contain2,135 unique-target candidates
and25 ambiguous two-target candidates; none has an unknown catalogue endpoint.
Uniqueness is retrieval metadata, not a substantive dependency finding. No new
lead disposition, relationship proposal or assessment was generated.

The separate retained assessment metadata marks35 complete:11 with candidates and
24 scoped no-finding;830 need relationship review,100 need evidence and22 are held.
All987 authority flags remain false. There are48 Proposed and zero Accepted
relationships. Those are saved metadata states, not assessments performed or
content quality revalidated by this pass. Other owners' progress counters/journals
were not overwritten; newer native work must retain its own exact receipts.

## Checks and boundary

Eight retained inputs were SHA256-pinned before/after. Private projections exclude
policy text, quotes, rationales, evidence manifests and native connection bindings.
The pass reuses `unique`, `digest` and existing membership-binding validation;
all19 focused evidence-gap/catalogue relationship tests pass on repo-local
Python3.15.1, with network access blocked. No tooling defect was reproduced, so
no runtime code or dependency change was needed. Aggregate arithmetic, unique
identities, endpoint membership, every edition hold and prior lead rollups were
independently recomputed without invoking text-review functions.

Private evidence is `.local/cr03-metadata-reconciliation-20261027/`, including
input pins, metadata-only projection, reconciliation script/log, per-held-case
metadata checks, summary and original working-tree preimages. Detailed identifiers
stay private. No native API, real meeting, Premium, Copilot, communication,
new native/cloud object, flow operation or denied-operation retry occurred.
F06/F08 and bindings were untouched. No publication, push, merge or new track.

Next supported step is exact authoritative retained identity/edition metadata or
an explicit user decision for the17/22 holds. Unsupported cases remain held;
there is no new search, content review or native write authorization.
