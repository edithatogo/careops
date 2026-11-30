# Local-first outcomes source contract

This source edition describes reusable preparation and validation behavior.
Native targets, operational histories, receipts, authentication and recovery
packets remain with their existing private owners. Local preparation is not a
native save, runtime result or operational acceptance.

## Prepare and review

Use the repository-local Python 3.15.1 environment and verify its actual version.
Select the affected `outcomes`, `relationships`, `projections` or `reader`
harness task during development; retain the full integration gate at the
integration milestone. Inspect each tool's `--help` for its current contract.

- `scripts/outcome_persistence.py` replays exact source records and reference
  snapshots through revision rules, retaining human edits and historical versions.
- `scripts/outcome_intake.py` prepares a paired journal and projection update from
  explicit records, references and reporting context. Preparation is the default;
  a separately authorised apply requires the already qualified private target.
- The bounded item adapter requires the exact schema, item and ETag. It commits
  the journal and projection together, uses a durable send intent, disables
  automatic retries and reconciles uncertain outcomes through readback. Each
  field is limited to 60,000 UTF-16 code units; exceeding the limit fails closed.
- `scripts/project_output_links.py` keeps candidate or withdrawn relationships
  separate from reviewed links and deduplicates at project/output grain. Caller
  assertions are not independent proof of review or source admission.

Missing schema, identity, source records or current preimages are blockers, not
empty records or permission to provision a replacement. Preserve unknown values;
do not truncate journals, overwrite human decisions or infer relationships.

## Model and report preparation

`scripts/prepare_outcome_binding.py`, `scripts/prepare_outcome_reader.py` and
`scripts/prepare_funding_capacity_reader.py` prepare additive candidates from
explicit, hash-bound definitions and reviewed expressions. Preserve existing
parts, identities and bindings. Distinct bridge keys prevent duplicate counting;
unknown periods and mixed currency, unit, indicator or population remain
explicit rather than being pooled into misleading totals.

Native source binding, M/DAX execution, filter propagation, rendering, keyboard
access and scoped recovery each require their own evidence. A generated packet or
successful source test is not proof of any of those outcomes.

## Private ownership

Use the existing qualified client and exact target; do not copy authentication
caches or expand a retained allowlist. The native owner retains private bindings,
in-flight journals, preimages and readback. If a required route or entitlement
is unavailable, record that specific result and use only an authorised supported
fallback. Do not enable schedules, send messages or broaden sharing as part of
source preparation.
