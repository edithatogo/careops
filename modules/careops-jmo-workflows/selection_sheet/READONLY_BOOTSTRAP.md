# Version-bound selection-sheet bootstrap

This is a one-time, create-only path for an approved workbook edition. It reads
the source file through SharePoint file APIs, without opening or saving it with
the Excel connector. It does not activate a flow, modify notification settings,
send messages, or update existing List items.

`readonly_bootstrap.py` accepts a frozen workbook, completed review, existing
reference mapping, approval, source metadata and target binding. It verifies the
source and mapping hashes, approved and held counts, and one-to-one assignments,
then creates a private plan with source-owned List fields only. Keep the source,
review, identity mapping, plan, binding and receipts in their authorised private
locations. A reference mapping belongs to the exact reviewed workbook edition;
worksheet row numbers are not stable identifiers after a subsequent change.

`readonly_import_native.mjs` takes `preview` or `apply`, a private binding, a
new private receipt path and an optional batch size (1–25). Preview performs no
List-item writes. Apply requires an unchanged source ETag, a versioned target
with a required indexed unique reference and indexed scope, complete target and
effect reads, and no active or unknown subscription. It verifies List rules,
direct principals, eligible-user alerts and the known Microsoft webhook
receivers. An expired subscription must have passed a five-minute grace period.
Any new or unknown effect stops Apply. No setting is changed to make this pass.

Each create has an fsynced intent before a single send and an exact reference
readback afterward. A lost response stops the batch. The journal binds to the
source, List and plan; an unresolved send is never resent automatically. It may
be reconciled only if the exact reference is already present with all expected
source fields. A missing or conflicting uncertain reference requires review.
Existing staff-owned fields are never written by this path. A changed source,
an unexpected List row or a new active subscription stops further creates.
The client obtains any required request digest before journaling an item intent
and stops before another intent if the current sign-in is near expiry.

Run a single-item batch first and inspect the receipt and exact readback before
continuing with bounded batches. Recheck source metadata, scope counts and
replay after the final batch. An interrupted import can be partial; retain its
journal and report the verified count. Do not replace or delete existing items as
a recovery shortcut.

This bootstrap does **not** establish recurring synchronisation. The existing
flow still needs a stable application reference in the workbook or another
qualified durable mapping, a safe source-read path, and native qualification of
version-checked updates and notification effects. A local row-to-reference index
can help the authorised operator identify this edition's cases, but it is not a
durable cross-edition key or a shared operational interface.

`readonly_reconcile.py` can compare a later workbook with the approved frozen
edition for review. It finds a previously approved row only when all its other
table cells are identical and that signature is unique in both editions. A
marker change, any other changed cell, an absent row, a duplicate, or an
incompatible table remains a review item. The result excludes names and source
cell values. It does not approve new cases, update the List, or establish that
an unchanged row signature is a durable application identity.
