# G4a frozen publication promotion — 6 November 2026

Source-reader processing, the seven-record canonical append and dependent-reader
processing are accepted at the bounded scope below. Native final totals and
field/key preservation are independently verified. Existing schedules remain unchanged and **RMD-05 remains
pending the natural 1 December occurrence**.

## Selected inputs and native source readers

The selected complete retained captures contain 1,284 PubMed records in 13 XML
pages and 709 DoRA publications in their saved full HTML. Existing acquisition,
archive fidelity and bounded collector recovery evidence are reused. No provider
acquisition, collector invocation, activation or source-register write occurs.

`prepare_publication_generation_reader.py` pins both complete manifests and the
existing archive site. PubMed source-file hashes and complete page/PMID membership
are checked locally. The native readers verify the saved manifests, every page's
membership, full DoRA record identities/titles and both complete output key sets.
The existing metadata projectors remain in use. Raw source payloads remain
archived; no older typed commit is relabelled as the new raw generation.

Three definition parts changed for the source reader: retained PubMed,
retained DoRA and the connection-only PubMed full-metadata expression. Every
unselected part is byte-identical. Native readback matches the saved source
apart from serializer whitespace. One transactional refresh completed in one
attempt across the two retained tables.

## Source projection reconciliation

All 7,704 selected PubMed text fields across 1,284 records are accounted for:

| Comparison | Fields |
|---|---:|
| Exact text | 7,215 |
| One HTMLParser data/entity pass on consumed display text | 483 |
| Author capitalization coalesced by the model's text dictionary | 3 |
| Explicit single terminal ASCII space in two collective-author values | 2 |
| Exact previously accepted abstract pair | 1 |
| Unexplained | 0 |

The abstract pair matches both retained sides of the 29 October receipt exactly;
its single-space distinction is preserved in the evidence. These are explicit
representation qualifications, not a claim of raw-text identity or a blanket
case/whitespace normalization. Microsoft documents [Power BI's case-insensitive
text storage](https://learn.microsoft.com/powerquery-m/m-working-with-case).
Original XML remains authoritative for capitalization, markup and whitespace.
Existing canonical PubMed metadata is protected from overwrite.

All 709 DoRA keys reconcile. Forty-one independently downloaded saved HTML
records reconcile at seven selected source fields; the declared sample profile
normalizes display whitespace and permits dictionary capitalization for journal
names. Across all 709 model rows, the only differences from the prior projection
are 17 journal capitalization values. Original complete HTML stays archived;
the retained model's 17-column projection is not a lossless HTML serialization.
The separate offline admission adapter's unsupported-full-HTML disposition is
unchanged; this batch qualifies the direct archive-bound native reader.

## Canonical append and preserved boundaries

The complete current protected registry contains exact, unique source-key,
canonical-key and PMID bindings for seven selected new source records. None has
an exact DOI overlap with the existing bibliography. The accepted append produces 1,351
canonical rows from the existing 1,344 plus these seven; no existing canonical
source field is overwritten or removed. The existing registered-enrichment
crosswalk remains in place, and outside registry rows are not admitted.

The append consumes the verified native typed source rows. It avoids another
archive scan and preserves the existing report definition, relationship
generation, ambiguous OpenCitations DOI and source review/exclusion bindings.
Candidate project links remain separate from confirmed totals. Historical
technical reporting snapshots remain historical; no issued result is invented.

The dependent Publication/DiscoveryRecords transactional refresh completed in
one attempt. Full native readback verifies all 30 canonical source fields on
each of the 1,344 existing records exactly. The seven new rows match the verified
typed source and exact registered identities and all display as Included.

| Final native result | Count |
|---|---:|
| Canonical publications | 1,351 |
| Discovery records | 76,791 |
| Current publication reporting facts | 1,351 |
| Historical technical reporting facts, unchanged | 1,341 |
| Candidate project links, unchanged | 443 |
| Confirmed project links, unchanged | 0 |
| Ambiguous OpenCitations DOI observations, unchanged | 1 |

The physical DISTINCT key sets of Publication and current reporting facts match
with zero missing/extra keys. VALUES additionally exposes one virtual unknown
member; full physical-row readback contains no blank canonical key. Broader
relationship reconciliation is outside this append.

The before/after exclusion sets match (zero currently excluded); accepted prior
controlled exclusion/undo-across-refresh evidence is reused rather than repeated.
The model refresh schedule matches its complete native preimage. The report's
exact existing model binding is verified. No source-flow/schedule, register,
review journal, report definition or sharing write occurred.

The Codex internal browser reports `Browser is not available: iab`. No external
browser was used. Accepted rendering of the unchanged report is reused; native
consumer queries qualify updated data, while no fresh visual-render proof is
claimed. These limitations do not promote new layout/Word/PDF, source identity
adjudication or broader operating-chain acceptance.

## Checks and recovery receipts

Repo-local Python 3.15.1 is verified. Six focused conversion/append tests and
446 project checks pass, as do web-first contracts. The required 2,566-test run
retains 22 capability skips and encountered 21 packaging-fixture errors after
the internal disk filled. All affected packaging cases passed in targeted
reruns: 25 in the external temporary root, then the remaining fallback case
outside Git so ancestor discovery did not change its fixture semantics. No test
was skipped or weakened to obtain a pass. Unchanged results are reused.

The first oversized model packet was rejected by the service with a
non-retriable import communication error. Exact native readback proved its
preimage unchanged. A smaller archive-bound replacement was prepared and saved;
the rejected packet was not blindly retried. Source field/display diagnostics
were resolved using retained readbacks and accepted evidence, without another
source refresh.

The canonical upload then timed out while sending its request body. Independent
complete definition readback proved the exact preimage unchanged. One explicitly
reconciled submission used a longer transport timeout, saved successfully and
was independently read back before the dependent refresh. No blind mutation
retry occurred. Each of the two refresh stages retained one original handle and
one attempt.

The full pre-batch model inverse is the rollback anchor. The intermediate
pre-canonical definition is also retained, but its older membership guard needs
the earlier source readers restored for a full data rollback. No native model
restoration was exercised in this batch; collector recovery evidence is reused.

All current inputs, full model inverses, send journals, native definitions,
refresh handles, source comparisons and readbacks remain in ignored
`private/ops/g4a-publication-20261106`. Seventy-one owned working files were copied
from the internal evidence checkout to the isolated source worktree on
PortableSSD, independently SHA-256 verified and then removed from the old
location; its symlink preserves the working path. Credentials, environments,
other owners' files and native operations were preserved. This is working-input
relocation, not a claim of new OneDrive offload.
