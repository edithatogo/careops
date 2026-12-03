# Relationship versioning — fictional qualification, 25 October 2026

Later result: [LC-RV07 A/B source-bound fictional integration](lifecycle-continuation-20261027.md) and [LC-Q01–09 closeout](lifecycle-qualification-closeout-20261028.md). The 25 October evidence below remains dated; general accepted production writing and full-track acceptance remain unqualified.

The bounded **CLI/native relationship-versioning slice is implemented and
qualified**. The full policy lifecycle and source-bound general relationship writer
remain incomplete. No real policy was approved, replaced, deprecated or published.

## Delivered behaviour

[The implementation](../scripts/ppg_relationship_versions.py) retains a hash-linked,
append-only fictional change journal with unique request identities. A relationship
revision retains its exact endpoint identities, editions, source hashes, evidence,
rationale, predecessor revision, effective time and recorded time. Endpoint/type
changes require a new RelationshipKey, with an explicit predecessor relationship
reference. Existing keys are never re-keyed.

Consolidation creates separate `supersedes` edges from a successor to multiple
predecessors. It does not redirect existing references, infer complete content
coverage, retire predecessors or transfer acceptance. A deprecation is a separate
source-bound fictional assertion; affected active references/dependencies become
review leads. Historical lineage edges remain rather than being treated as broken
operational references. No edge is automatically deleted or ended.

The same effective date can be reconstructed using what was known before or after
a later correction. Supersession cycles, self/unknown endpoints, conflicting
edition pins, changed request replay, stale journal heads, unknown dates,
reordered/missing/tampered events and changed native projections refuse validation.
Mutual `references` are allowed; supersession cycle rules are not imposed on every
type. The current route only accepts the reserved fictional namespace and explicitly
fictional source/decision/actor references; no operational-mode authority is supplied.

## Native qualification

The existing retained recovery register exposed a subscription. Its18 rows and
subscription were left intact. Two separately named fictional qualification/restore
Lists were created under the existing site/account, reusing the existing relationship
field schema and unique-key/version-history contract. Both were read back with
versioning enabled, hidden from Quick Launch and search, and no listed subscriptions,
receivers or rules/Quick Steps. No ACL, consent, licence or flow setting changed.

| Check | Actual observed result |
|---|---|
| Fictional cohort | Five policy-edition pins, four relationship identities, five native business versions; original reference plus two consolidation edges and a separately keyed new-edition reference |
| Interrupted first write | One row created, then deliberately stopped before the verified checkpoint; original result retained |
| Recovery | Read existing state before continuing; three remaining rows created once and one exact-token correction applied; no duplicate first create |
| Primary replay | Zero creates and zero merges; exact complete business histories retained |
| Stale native write | HTTP412; complete business fields, current ETag and native2.0 unchanged; no retry |
| Native reconstruction | The complete ten-event prefix recovered from actual native rows and reconciled to the retained manifest; all four historical/knowledge-time views reproduced |
| Isolated native restore | Four keys and all five business-version payloads reconstructed in the second List; new platform audit stamps retained rather than backdating authors/times |
| Restore replay | Zero creates and zero merges; exact history and journal reconstruction retained |
| Standalone deprecation | An eleventh policy-only event needs no artificial relationship edit. Its complete immutable journal checkpoint and independently restored copy downloaded with exact canonical bytes/hash/length and stable native pins |
| Impact review | Old references remain. The completed eleven-event fixture produces two unresolved dependency-review leads, not a retirement/acceptance decision |

Recovery reuses `tools/review-intelligence/restore-relationship-history.mjs`; native
writes used the existing M365 CLI client, one-send guard, explicit ETags and readback.
No Power Automate flow, premium connector, new app, authentication cache or permission
was changed. Current account testing does not establish ordinary-user access.

### Complete checkpoints and transport corrections

Relationship rows can carry immutable journal prefixes in EvidenceRef for this
bounded fixture. A policy-only tail is not necessarily present in those prefixes.
Recovery therefore requires the retained complete manifest head and, when needed,
the exact complete journal snapshot; it refuses a truncated prefix. This prevents
silently losing a standalone deprecation. It is not a proposal to store an unlimited
production event log repeatedly in note fields: the local limit is100 events and
native EvidenceRef limit60000 characters; larger cohorts need a separately qualified
archive/reference binding.

An isolated evidence library holds the checkpoint captures. It has no listed
subscriptions or rules, no current-user target alert, and four retained Microsoft
OneNote/content-following default receivers with no custom receiver URL. These were
classified separately from absent receivers; no handler or notification setting was
disabled. No universal third-party notification claim is made.

The first pretty-printed JSON upload lost one trailing LF through the CLI text-body
route: requested13211bytes, retained13210bytes. That observation and original file
were preserved; it was not passed as byte parity. The maintained CLI now also emits
`native-checkpoint.json` with deterministic JSON and no exterior whitespace.
Fresh canonical source/restored captures then passed independent exact-byte checks.
This qualification is for JSON journal transport, not arbitrary binary documents.

The initial history read omitted an ETag under nometadata; the updater held before
merging. A fresh verbose read supplied its actual token, after which the one
correction was conditionally applied. The stale-write comparison excluded only the
observed response-only `__metadata.id`; every business field and actual ETag/native
version remained exact. Failed local import/path checks occurred before calls and
were corrected without repeating native mutations.

## Operator route and evidence level

Use the repository's verified `.venv/bin/python`3.15.1. With an existing private
journal and explicit fictional request:

```sh
.venv/bin/python -m scripts.ppg_relationship_versions \
  --journal PRIVATE_JOURNAL.json --request PRIVATE_REQUEST.json \
  --expected-head EXACT_RETAINED_HEAD \
  --effective-at 2026-03-05T00:00:00Z --known-at 2026-03-05T00:00:00Z \
  --output NEW_PRIVATE_DIRECTORY
```

Without `--request`, the same command reconstructs/export-checks an existing journal.
Outputs: journal, snapshot, as-of graph/review leads, native history plan and canonical
native checkpoint. Existing output is refused. Exact request replay appends nothing;
changed content under the same request identity is refused. This maintained command
is local preparation/reconstruction; the native qualification adapter remains bound
to the private fictional targets and is not a general production writer.

Private receipts, complete native histories, actual file identities/ETags/hashes,
request/transport journals and recovery archive are under
`.local/relationship-versioning-20261025/`.16 focused Python checks (including the
existing recovery contract) and four existing Node recovery checks pass. This is
selected evidence, not a full repository/tenant or ordinary-user acceptance pass.

## Remaining lifecycle integration

LC-RV01–06 cover this bounded fictional slice. LC-RV07 remains open: integrate with
A/B exact-version consultation/readiness, purpose-bound issued receipts and an
authentic complete native graph/context, then qualify the actual general writer.
Do not promote the older preparation admission, declared-graph tests or this
isolated fixture into LC-A09/full-cycle acceptance.

The current VS Code workload recovery recipe was read and reused as the routing
rule. SharePoint exact-target operations worked, so no renewal was needed here.
The prior Logic Flows audience/preauthorization and runtime observations remain
scoped to their actual client/resource/operation; no generic login or client-ID
cycling was attempted. Real delegation, clinical readiness, retirement and
publication remain human decisions. Deferred third-party testing stays in its
existing final track. The lifecycle track remains in progress and is not newly archived.
