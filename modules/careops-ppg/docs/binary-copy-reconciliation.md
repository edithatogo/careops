# Explicit copied-file token reconciliation

The independent binary proof producer normally requires the copy run's issued
pin to match the subsequent metadata/download brackets exactly. A token change
holds that path; never edit a failed capture or silently substitute a new token.

A separately reviewed binding can now include `copy.reconciliation` containing
only a distinct native replay `runId` and the original `initialIssued` metadata.
The original copy run, actual copy inputs, terminal receipt and original token
remain part of the proof. The current issued object must have exactly the same
identity, path, native version and byte length; only its opaque token may differ.

The read-only verifier then requires:

- Both actual trigger bodies are exactly `Prepare binary copy` and the same
  reserved fictional case reference.
- The later native run is terminal successful and ordered after the first run.
- The copy and publication writers are explicitly Skipped. Complete action
  pages and the actual successful copy observation must be retained.
- The replay receipt has integer zero for every effect count, the same prepared
  scope and final authorisation, and the exact current issued pins.
- Independent source/issued downloads still have equal complete bytes and
  matching hashes, with stable metadata and complete protected-history brackets.

The proof records the token transition and hashes of its retained replay receipt
and audit. It explicitly does **not** verify bytes at the earlier token. A new
object, changed version/length, different input, missing action, write, changed
purpose context or unequal bytes remains a refusal. No source or native file is
modified by this verifier; storage and publication retain their separate checks.

Use the existing `produce_binary_publication_proof.py` stage/finalize interface,
with the reviewed binding and existing qualified read-only transport. Preserve
failed stage directories and create a distinct directory for reconciliation.
Native audit/history is not reconstructed or backdated. This is fictional
technical qualification, not policy authority or human acceptance.
