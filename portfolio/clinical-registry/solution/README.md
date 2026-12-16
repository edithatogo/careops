# Clinical Registries in CareOps Catalogue

Clinical Registries extends the Catalogue participation model. Its Power Platform
components have their own solution, `CareOpsClinicalRegistries`, and their own
version. The first build is an unmanaged development candidate. It has no
dependency on another application's solution, tables or flows.

## Who owns each change

| Boundary | Owns | Excludes |
| --- | --- | --- |
| Public CareOps | [Participation contract](../../registry-participation.contract.v1.json), [source overlay](../../registry-participation.arcr-overlay.v1.json), review and link descriptors, code, fictional tests and portable component identities | Native exports, private values, deployment evidence and operational records |
| Private deployment repository | Reviewed upstream revision and digests, explicit module selection, fictional binding shapes, validation | Credentials, records, actual site and list identities, active deployment settings |
| Controlled commissioning storage outside Git | Exact site and list identities, source captures, release settings, before images, journals and readback under existing controls | Public artefacts, CI inputs or implied authority to change the service |
| SharePoint | One participation relationship per registry, facility and applicable service. Separate request, history and research-link Lists. Existing site page and views | Patient data, inferred membership and automatic changes to relationships |
| Power Platform solution | Manual reference checks over the standard SharePoint connector. No table, page, list or row provisioning | Connector creation, scheduled work, notifications, write access or production promotion |
| RIMS and PPG | RIMS owns research records. PPG owns governing documents and their lifecycle. Keep stable references under their existing access controls | Mirroring content, granting access, deciding site authorisation or changing either solution |

A deployment can omit the automation and continue using the SharePoint register.
The [ARCR overlay](../../registry-participation.arcr-overlay.v1.json) compares
15 source fields. It never establishes participation, a local owner, service,
site role or approval. A blank service in a qualified site-level pilot stays
blank. The base contract still requires a service. Do not migrate keys or use
the site placeholder as a service code.

## What the first version checks

All three workflows are stopped. Each takes explicit positive item numbers and
expected keys. It uses single-item reads only, hides trigger outputs and read
inputs and outputs, disables connector retries and emits a fixed match message
or fails. A successful match establishes only the comparisons below.

| Manual check | Required match | Outside this check |
| --- | --- | --- |
| Participation | Item, participation key, external registry ID and exact returned ETag | Fetching ARCR, updating the row, or locking the next write |
| Review | Request, history event and participation identities, registry, facility and optional service | Whether a response is due or valid, writing history, or sending a request |
| ResearchLink | Reviewed link key, RIMS key and shared registry ID with the selected participation | Following the link, testing its destination or inferring site authorisation |

The review check covers linked history only. A missing required column, ambiguous
connector shape or failed read cannot count as a match. Verify the ETag and
choice shapes and run-history redaction on fictional data before use. The earlier
[preview definitions](../flows/) are separate source examples.

[Review staging](../../../portfolio-scripts/registry_review_rows.py) maps
explicit participation rows, verified groups and validated event history to
draft request fields and linked response fields in memory. Supply complete
observations. A response needs an open request with the matching scope and
chronology. Manual adjudication retains any extra fields. Nothing is persisted.
[Review rules](../../../docs/clinical-data-catalogue/registry-review-workflow.md)
use annual minor and three-year major dates independently. Unknown dates remain
exceptions. Identical replay adds nothing and changed keys are held for review.

## Build and verify locally

Use the repository Python pin and hash-locked dependencies from
`requirements-ci.lock`. Set `PY` to that virtual environment's interpreter,
`OUT` to an existing private, empty directory outside Git and `WDL` to the
pinned offline Microsoft workflow schema. Use Power Platform CLI 2.16.1.
From the repository root run

```sh
set -eu
: "${PY:?}" "${OUT:?}" "${WDL:?}"
src=portfolio/clinical-registry/solution
"$PY" -I -B "$src/build.py" "$OUT/src"
pac solution pack --folder "$OUT/src" --zipfile "$OUT/dev.zip" --packagetype Unmanaged
pac solution create-settings --solution-zip "$OUT/dev.zip" --settings-file "$OUT/blank.json"
pac solution unpack --zipfile "$OUT/dev.zip" --folder "$OUT/unpacked" --packagetype Unmanaged
"$PY" -I -B "$src/verify.py" "$OUT/unpacked" "$OUT/blank.json" "$WDL"
"$PY" -I -B -m unittest discover -s portfolio-scripts/checks -p 'test_registry*.py'
```

The verifier compares the full unpacked component inventory and definitions,
allows PAC root ordering and XML formatting, and requires five blank text
settings plus one unbound SharePoint reference. `corx_RegistrySiteUrl` selects
the register site. `corx_ParticipationListId`, `corx_RequestListId`,
`corx_HistoryListId` and `corx_ResearchLinkListId` select its distinct Lists.
`corx_registry_sharepoint` is a logical reference only. A package hash identifies
the specific archive. Repacking can change archive metadata.

## Promotion and recovery

1. Qualify the exact source and fixture revisions through normal protected
   review and all applicable security checks. Do not publish generated packages
   or local settings with the source.
2. For an authorised development import, first verify the named environment,
   publisher, solution, component collisions, controlled settings, rollback
   baseline and stopped-state behaviour. Use isolated fictional Lists only.
   Stop if import would activate a flow or a required binding is unavailable.
3. Read back solution membership, versions, workflow state and connector targets.
   A separately authorised isolated run must prove expected matches, stale and
   missing IDs, mismatches, read failures, no downstream writes and redaction.
   An embedded connection must never make a check available beyond its intended
   scope. Keep the manual register available.
4. Export an independently verified managed build from development for subsequent
   environments. Promote exactly those bytes with target-specific settings and
   acceptance evidence. A local pack is insufficient. On failure stop and
   reconcile the saved version and dependencies against the baseline before
   restoring a qualified version. Preserve SharePoint records and recovery history.
5. Future ARCR writes need a reviewed source delta, exact preimage and ETag,
   one conditional request, downstream-effect qualification and authoritative
   readback. Reconcile any uncertain result before another attempt. Review
   writes need duplicate, append, interruption and recovery proof. Neither path
   is part of this package.
