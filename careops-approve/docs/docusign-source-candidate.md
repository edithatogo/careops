# DocuSign source-only implementation candidate

Related: #376 and #377. This is a bounded reference implementation, not a
native flow, deployment, production-ready register or actual full backup.
All source and operational qualifications remain separate.

## Reuse and source basis

Receiving context: main `28d03a7a239fbafcd2b129ac7432705858cfeb66` on
3 December 2026. Reuse the received engineering frontier and solution-quality
gate from integration waves #381/#383 without changing their shared ownership.
Preserve the imported `sourceFiles` baseline and update Approve
`SOURCE_PROVENANCE.json` maintained-file digests and the parent exact source
inventory for any selected source change; the historical import is not rewritten.

- Existing module `reference/` and `tests/reference/` Python conventions;
  `jsonschema` is already pinned in Approve. Use the standard library for
  deterministic projection, JSON/CSV and byte digests. No new dependency.
- The standard SharePoint descriptor follows the existing catalogue bootstrap
  shape; the proposed additional bootstrap selection reuses `standard_bootstrap.py`.
  Preserve the MVP's existing exact three-list contract; no migration or native
  change. Native versioning, permissions, completed views, identity allocation,
  cross-list relationships, retention and ETag writes require their own readback.
- Reuse historical Outlook/backfill owners #171/#172/#250. The new strict scoped
  receipt is separate from the older placeholder validator; do not claim that
  the latter proves completeness or change its existing scope without owner review.
- Certified connector operation metadata inspected at the exact upstream commit
  and Git blob identities in `config/docusign-connector-profile.json`.
  Microsoft PowerPlatformConnectors repository: MIT licence; see the exact
  upstream licence. The profile is a minimal factual projection of selected
  operations, not a copy of the connector or its proxy implementation.
  The DocuSign REST and Connect source identities are recorded for later schema
  and rights qualification; their full contents are not validated here.
- In the pinned certified Swagger, `SearchListEnvelopes` is the nondeprecated
  list operation; `ListEnvelopes` is deprecated. `GetDocumentsV2` is current,
  `GetDocuments` deprecated. Account and organization subscriptions are
  mutating webhook configuration operations, not read-only actions. There is no
  approved Recipient Connect or custom webhook runtime in this slice.

## Reference semantics

The source adapter (not included) must normalize private source-qualified keys
using an approved, stable opaque-key convention with separately managed key
material. The adapter must establish the originating account before asserting
`verified-origin`; an email claim does not establish platform completion.
This code does not authenticate input or inspect real agreements. Platform
recipient events cannot complete the envelope. Contradictory terminal states,
any nonterminal event at or after the first terminal state (even if followed by
another completion), and contradictory email terminal claims are held for review;
source event re-use with different content refuses projection. Normalize UTC
timestamps to six fractional digits before comparing normalized observations,
so equivalent timestamp spellings cannot make replay order alter snapshot bytes.
The original source evidence remains separately retained. The batch projection
selects the earliest trusted observedAt for repeated identical content; the
result is independent of input order, not an instruction to replace persisted
observations. The native adapter must attest receipt clocks and prevent
untrusted backdating or modification of previously accepted evidence.
Unresolved candidates are never silently merged. Neither delegation nor filing is inferred. For an actual
production implementation preserve all accepted source events and explicitly
link unresolved candidates on human-reviewed resolution; do not overwrite
canonical identity or operator-reviewed governance and records fields on replay.

The capture validator checks closed-candidate schema, disjoint included/excluded
inventory, exact partition set and count accounting, zero read errors/dead letters,
and a distinct replay bound to the same scope and source snapshot with zero new
identities. Replay must independently enumerate the exact included partition set,
with the same candidate and exclusion counts, zero accepted identities, and
duplicate counts equal to the earlier accepted plus duplicate counts per partition.
Matching aggregate counts alone cannot prove a complete replay. This is internal
receipt consistency only; an independently verified
provider read, partition inventory, source snapshot and replay are still needed.
The snapshot reference stages only normalized observations and derived agreements
in canonical JSON and CSV, with hashes and deterministic rederivation. It does
not export SharePoint-native IDs/ETags, list item histories, tombstones, signed
PDFs, permissions or legal records. The manifest explicitly refuses a full backup
claim. Verify an approved independent manifest/copy before any native restoration;
never trust a self-consistent but untrusted replacement package.

## Focused verification (receiving checkout)

Use the exact repo-local Python pin (3.15.1 at the inspected receiving revision).
From `careops-approve/`, use the existing targeted runner and the interpreter
in that working directory, for example:

```sh
.local/ci-env/bin/python ../portfolio-scripts/run_tests.py --runner unittest --mode focused --tests-root tests/reference test_docusign_reconciliation.py test_docusign_connector_contract.py
```

From parent root, qualify the new optional bootstrap selection and existing
catalogue behavior using the existing bootstrap tests:

```sh
.local/ci-env/bin/python portfolio-scripts/run_tests.py --runner unittest --mode focused --tests-root portfolio-scripts/checks test_standard_bootstrap.py
.local/ci-env/bin/python portfolio-scripts/standard_bootstrap.py --module careops-approve-docusign --output .local/approve-docusign-setup-candidate
```

Use the exact source bytes from the pinned upstream repository through an
approved public-source acquisition route, and call `compare_swagger` against the
checked-in profile. Review the full referenced schema, properties, transform,
actual native connection and accepted sanitized export before a native WDL
change. `pinned-match` is only selected operation/source-identity evidence;
`unreviewed-blob` or `incompatible` stops promotion. `validate_intent` only
checks selected operation/parameter names and a consistent method/trigger/kind;
it grants no permission or entitlement.

Retain the required existing source, privacy, security, package and protected
review checks. No separate CI workflow is required. Verify the root and module
runner actually discover the new tests on the receiving branch. No live calls,
notifications, subscription changes, deployment, or approval decisions.

## Receiving correction

The receiving repair adds strict timezone-aware UTC canonicalization, broader
synthetic contract and recovery refusal tests, and explicit refusal of undeclared
module-local library columns. It uses the existing hash-locked defusedxml parser
for bootstrap XML tests; no scanner, threshold or release requirement is changed.
Hosted qualification remains open until actual exact-head evidence passes.
