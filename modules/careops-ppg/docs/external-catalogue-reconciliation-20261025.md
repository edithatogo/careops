# External catalogue continuation — 25 October 2026

This is a dated 25 October evidence snapshot, not current native-state or full-track acceptance.

**Superseding local-reference continuation:** the later [local-reference and
navigation receipt](external-catalogue-local-references-20261025.md) records 311
Reference rows and 103 Proposed Resolution rows subsequently persisted and read
back. The remaining T1 source, reference, visual-navigation, recovery and
acceptance gaps remain open.

**Source-reconciliation continuation:** see the additive
[source reconciliation receipt](external-catalogue-source-reconciliation-20261025.md)
and its private row-level ledger at
`.local/external-catalogue-continuation-20261025/source-reconciliation-v1.json`.
It corrects one CMO 25/03 heading binding, resolves nine legacy inventory reasons,
and classifies the 43 edition and 21 representation targets without promoting
publisher headings to applicability or declaring the wider representation scope
complete. No native records were changed.

NSQHS remains first. This increment reconciles retained sources and local reference
scope, refreshes unresolved publisher metadata, and extends actual native recovery
and conditional-maintenance evidence. The track and both full milestones remain
in progress; no applicability, current-policy or clinical acceptance is inferred.

## Results and denominators

| Measure | Verified result | Limit |
| --- | --- | --- |
| Production external catalogue | 134 rows, complete fresh pagination; final managed fields equal initial readback | Existing 53 publications / 3 editions / 67 captures / 11 collection chunks preserved |
| Local catalogue | 987 identities freshly read; UID/source identifier/title roster equals retained extraction input | Catalogue roster parity is not current document authority |
| Retained local source scope | 834 hash-bound original/text associations across 832 identities inspected | 155 identities have no retained source in this snapshot |
| Literal NSQHS names / Commission URLs | 299 exact-span occurrences, 274 publication-only matches, 25 unresolved | Retrieval scope, not every external citation or adjudicated dependency; no exact edition inferred |
| Original citation provenance | Original/text hashes, source version, literal span, page, line, context and version-conflict flag retained | Derived-text page/line coordinates, not a visual-layout acceptance claim |
| Selected representation candidates | 21 PDF occurrences / 21 publication-URL pairs from all selected required-publication HTML captures; all retained | Does not declare the wider required representation denominator or fix 43 edition gaps |
| Fresh unresolved-source acquisition | 77 literal official URLs attempted; 75 HTML pages retained with title, metadata, time, exact URL, size and hash | Two topic-search endpoints returned 403; no retry or bypass |
| Classification evidence | 37 of the 81 unresolved source occurrences sit under explicitly other-framework headings; 44 remain NSQHS/cross-scope review leads | Proposals only; existing included/excluded/unresolved assertions remain unchanged |
| Native original download | All 68 stored files freshly downloaded and size/hash verified | 67 capture rows plus the existing additional retained source file |
| Native recovery download | All 68 existing restored files freshly downloaded and size/hash verified | Reuses the previously reconstructed target; no new full restore of references is asserted |
| Conditional metadata maintenance | One fictional recovery row; two assertions retained; stale ETag update refused with 412; fictional human correction preserved | Isolated recovery List, not production correction or all maintenance scenarios |
| Interrupted producer checkpoint | Created fictional row before checkpoint; read by indexed key recovered the exact row with zero additional creates | Native create happened; interruption is the deliberate local producer-checkpoint gap |
| Native preservation | All 134 pre-existing recovery records unchanged; source catalogue also unchanged | Recovery List now contains 134 retained records plus one explicitly fictional fixture |
| Private package | ZIP CRC and every manifest member SHA-256 verified; native and reference receipts retained | Local package verification does not establish native reference ingestion |

The 180 original inventory dispositions remain 76 included, 23 excluded and
81 unresolved. The nine legacy unlinked entries now have evidence-bound,
inventory-only selection reasons in native metadata; they remain unresolved as
to publication URL and applicability.
Forty-four selected publication/edition identities have associated captures;
43 still lack verified exact-edition binding. These historical assertions are
preserved alongside the new observations, not silently replaced by a narrower
cohort or an inferred edition. Two denied search endpoints are held observations,
not evidence of source withdrawal. Other-framework heading proposals do not
establish clinical applicability or remove their wider-catalogue backlog.

## Reference method and operator command

`scripts/ppg_external_reconciliation.py` adds read-only reconciliation. It checks
original/text SHA-256 and exact retained text, rejects duplicate identities/source
associations, accounts for missing sources and retains ambiguous results. Literal
NSQHS names resolve only to the existing publication family. Exact official URLs
resolve only when the retained publication assertions supply a unique candidate.
Broken/wrapped/historical URLs remain unresolved; text is never silently repaired.
No reference is assigned to a latest edition, and no native writes are performed.

The CLI creates a new private output directory with two reports and a hash-bound
input/output manifest. Output files are mode 0600; replay uses a separate new
directory and yields identical reports. Retained sources outside the explicitly
selected source root are held. Use the existing qualified Python 3.15.1 profile:

```sh
.local/external-catalogue-20261024/profile-v2/bin/python -m scripts.ppg_external_reconciliation --bundle /absolute/private/contract.json --local-inputs /absolute/private/local-inputs.json --capture-root /absolute/private/captures --source-root /absolute/approved/repository --output-dir /absolute/private/new-audit
```

Local inputs contain `catalogue` and `sources`, reusing the existing retained
relationship extraction contract. The command consumes that evidence; it does not
rerun OCR, alter the relationship owner's assessments, authenticate a source from
a hash alone or send private policy text to a service.

## Maintenance and recovery qualification

The native fixture used only the existing isolated external-catalogue recovery
List. The exact saved account/site/List identity and versioning were read first.
Every mutation was journalled before a single send; none was automatically retried.
After a create/checkpoint gap, indexed-key readback adopted the existing row.
A conditional update appended a conflicting fictional observation; a subsequent
fictional human correction changed the native version. Reusing the stale ETag
returned 412 and left that correction intact. Three native versions remain.
All 134 earlier recovery records and the 134 production rows match their before
images. The additional fixture is accounted for, rather than hidden to restore
an old count. Existing capture files, flows, credentials and permissions were
preserved. At that initial checkpoint, no production correction had been applied.

## Native metadata and isolated recovery continuation (25 October 2026)

The source and recovery catalogue lists now both contain the nine evidence-bound
inventory-only selection reasons for the legacy unlinked entries. A conditional
ETag update changed only `RecordJSON` and `PayloadSHA256` on
`collection:advisories:nonlinked` in each list; both writes read back exactly and
advanced that row from version 1.0 to 2.0. The labels remain included in the
180-entry inventory count (76 included, 23 excluded, 81 unresolved); the reason
does not establish a recoverable publication URL or current clinical
applicability.

Both lists passed native readback for the six filtered record-kind views, three
link-column formatters and twelve default-view fields. The local PPG `DocumentUID`
formatter already contained the external-reference navigation, and its eight
existing children were preserved. A fresh 548-row source export had no drift
outside the one corrected collection record. The isolated recovery list now has
all 548 catalogue rows plus its one existing fictional maintenance fixture. All
548 rows matched the isolated recovery payload, including 67 retained capture
files and their hashes, 311 PPG-reference links and 103 proposed-resolution links.

The stale-ETag conflict check returned 412 and preserved the fictional human edit;
three fixture versions remain. All 414 missing recovery rows were created
serially with exact-key readback and no automatic retries. The maintenance receipt
and fresh export hashes are in the private `.local/ec07-native-maintenance-20261025-v1/`
directory. Native URL/view readback is complete; browser-level click/visual
acceptance remains open, as do the 43 exact-edition bindings and the wider
representation denominator.

Fresh downloads verify source and restored capture bytes. The private continuation
package retains downloaded originals, the 75 source pages and retrieval receipts,
reference/representation reports, native exports, source groups, fixture journal
and member manifest. It does not claim that the 299 new local occurrences have
native Reference/Resolution rows or that their original local-PPG files were newly
restored. Those remain linked to the existing retained original/text scope.

Private evidence: `.local/external-catalogue-continuation-20261025/`:
`summary.json`, `local-catalogue.json`, `native-snapshot.json`,
`metadata-observations.json`, `classification-proposals.json`,
`portable-audit/manifest.json`, both downloaded-originals receipts,
`maintenance-native-proof.json`, `native-final-export.json`, `recovery-proof.json`
and `continuation-recovery.zip`. Exact native bindings and citation contexts stay
private. The older frozen contract and recovery package remain intact.

## Remaining implementation

1. Qualify the bounded local-reference provenance extension and native forward/
   reverse navigation before ingesting the 299 occurrences. Preserve the 155
   extraction gaps and distinguish literal candidates from accepted relationships.
2. Reconcile the 75 fresh pages and source-heading proposals into versioned source
   dispositions; resolve canonical aliases and the nine legacy selection reasons
   without overwriting earlier assertions. Do not treat 403 search pages as absent.
3. Finish evidence-supported edition/representation classification. Inspect the
   43 unverified exact-edition targets; retain unknown or publisher-unversioned
   results explicitly. Declare required representations for the full selected
   normative/mandatory scope, beyond the verified 21 linked PDFs.
4. Integrate a reviewed conditional correction route using the native ETag proof,
   then qualify real URL moves, new editions, missing listings, retrieval failures
   and reference/relationship reconstruction in the full consumer contract.
5. Consume the sourcing owner's qualified outputs incrementally. Its cloud child-
   sitemap and full acquisition gates remain independent; do not duplicate that
   producer or equate the available CLI captures with cloud-flow qualification.
6. Reconcile both tranche milestones only after the full source, edition,
   representation, reference and recovery denominators pass. QH/Ahpra, further
   foundation cohorts and wider backlog are not completed by this NSQHS increment.

No schedule, notification, premium connector, licence/access change or email was
enabled. The track is not archived.

Validation:31 focused Python unittest cases and eight Node adapter tests passed.
The portable audit replay reproduced the same299 occurrences and21 representation
candidates. No whole-repository or full-tranche acceptance is implied.

**Complete selected-tranche denominator reconciliation:** see the additive
[T1 reconciliation](external-catalogue-tranche-reconciliation-20261025.md).
It distinguishes the 44 required identity targets, 65 contract-flagged required
Capture rows, the 67 Capture records, and the still-undeclared authoritative
required-representation scope. Both milestone statuses remain open.
