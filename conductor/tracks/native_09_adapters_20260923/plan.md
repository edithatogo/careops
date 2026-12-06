# N09 plan: independent modules, optional composition

Owner: Integration architect, to be named. All tasks planned.

- [ ] N09.01 Publish module manifests listing platform prerequisites, owned data and optional adapters; accept no sibling core or parent/live-Atlas runtime requirement.
- [ ] N09.02 Version source-qualified IDs, packets/results/events and error contracts; accept backward-compatibility and unsupported-version rejection fixtures.
- [ ] N09.03 Build Approve-to-Decisions optional adapter and verified external-provider route; accept no duplicated governance act and Decisions standalone local intake.
- [ ] N09.04 Qualify supported CGov/Ahpra/workforce interfaces through approved access; accept read/write ownership, permissions, terms and stale-source handling before connection.
- [ ] N09.05 Implement Process standalone event/file ingestion and optional case-event adapters; accept privacy-minimised conformance reporting without operational write dependency.
- [ ] N09.06 Implement Costing standalone parameters/activity import and Finance optional aggregate interface; accept independent reproducible calculations and no ledger authority transfer.
- [ ] N09.07 Qualify Incidents standalone purpose and optional controlled safety-reference interface; accept no raw narrative default and no agentic adverse credentialing action.
- [ ] N09.08 Qualify Legacy Migration standalone mapping/reconciliation and optional destination adapters; accept retirement of the migration runtime after reconciled cutover.
- [ ] N09.09 Test each module alone and enabled adapter pairs across supported versions; accept timeout, duplicate, replay, stale and provider-absent cases with preserved core service.
- [ ] N09.10 Remove/upgrade adapters and recover a shared/separate environment; accept no silent record deletion, duplicate authority, cascade failure or false infrastructure-isolation claim.

Each optional adapter can remain explicitly deferred with an accepted absence
path. Do not require the whole portfolio for an Approve/Decisions deployment.

## DocuSign integration elaboration — 3 December 2026

[Approve DocuSign reconciliation track](../../../careops-approve/conductor/tracks/docusign_reconciliation_20261203/index.md)
elaborates the planned optional N09.02/03/04/05/09/10 interfaces without transferring
native authority or closing any N09 task. See #376 and #377. No native activation
or premium dependency is implied.

## N09.04 AHPRA registration-monitoring elaboration — 13 November 2026

The optional [registration assurance Conductor track](../registration_assurance_20261113/index.md) provides the detailed source qualification, typed observation, state/identity, standalone adapter, native review, privacy, testing and staged commissioning contract for N09.04. Its prototype source and public autocomplete endpoint are *not* accepted as an authoritative registration-status feed. Existing N03 Decisions register and native CGov authority remain unchanged. The 26 RA work tasks are **planned**, not completed by this N09 link, and the existing N09.04 item stays unchecked.
