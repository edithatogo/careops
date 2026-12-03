# Grants executable source contracts

The source helpers prepare and validate bounded grant workflows from supplied
inputs. They distinguish connector failures from invalid response shapes and
reject missing identity fields, ambiguous actions, malformed data and unsafe
ordering. Generated diagnostic cases are preparation only; they do not prove
that a provider or native flow has failed or succeeded.

Historical text preparation preserves the supplied preimage and separate byte
hashes, requires an older revision and complete restore values, and keeps human
review state unresolved. A hash proves consistency with the supplied bytes, not
provider authenticity or authority to change a record.

Isolated workflow preparation confines requests to explicitly supplied stores,
preserves connection references and conditional write preconditions, and rejects
unknown or cross-scope actions. Prepared flows remain stopped; delivery and
notification remain off. Source checks and fictional fixtures do not establish
native permissions, deployment, runtime behavior or operational acceptance.
