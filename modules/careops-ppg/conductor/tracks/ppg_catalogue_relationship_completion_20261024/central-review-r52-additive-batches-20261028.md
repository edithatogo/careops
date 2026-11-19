# Additive R52 packet revalidation — partitions 01 and 02 — 28 October 2026

Ten previously reviewed cases received additive R52 validation receipts while
their original R42 packets and receipts remained unchanged: items 328–332 and
668–672. Central checks verified receipt and original packet/receipt hashes,
exact R52 subject and catalogue row hashes, evidence-manifest/source pins,
subject relationship membership, local source PDF/text hashes, and retained
capture UID/hash/stable-metadata receipts.

Item 331's incoming relationship keys are the same four keys as the original
review, but their JSON array order differs; the additive receipt records key
set equality and preserves all four rows. Item 329's capture receipt has a null
native item UID field, while its UID binding is present in the retained receipt
UID bindings and source manifest. The additive receipt preserves that evidence
without claiming a separate direct capture-item UID field.

For candidate endpoints, capture/text refresh remains incomplete for 12
endpoints: item 668 (2 of 2), item 669 (2 of 3), and item 672 (8 of 9). The
other endpoint rows and all subject preimages were checked against R52. These
are retained-snapshot and local-receipt checks; no new live service reads or
substantive source reviews were made.

Private central verification is at
`.local/relationship-central-review-r52-additive-batches/validation.json`.
The unique central case count remains **651** because all ten items were
already counted. Native/tracked writes, central-count edits, transitions, and
clinical acceptance were zero.
