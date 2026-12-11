# RIMS Ownership Boundary

## Module-internal (`modules/careops-rims/`)
- `modules/careops-rims/contracts/`, `schemas/`, `scripts/`, `tools/`, `powerquery/`, and `fixtures/` own all RIMS-internal data processing, publication deduplication, registry exports, and local runtime verification.
- `modules/careops-rims/handoff/POWERBI_PLUGIN_START_HERE.md` is the canonical module handoff entrypoint; redundant root handover files (`AGY_HANDOVER.md`, `CODEX_HANDOVER.md`, `START_HERE.md`) are retired.
- `modules/careops-rims/SOURCE_PROVENANCE.json` remains the authoritative file-level provenance manifest for the portable module snapshot.

## Cross-module portfolio contracts (`portfolio/`)
- `portfolio/rims/existing-source-adoption.json`, `portfolio/rims/contracts/`, `portfolio/rims/maps/`, `portfolio/rims/flows/`, `portfolio/rims/sharepoint/`, `portfolio/rims/powerbi/`, and `portfolio/rims/public-sources/` own cross-module portfolio adoption metadata.
- `portfolio/rims-field-aliases.json`, `portfolio/rims-public-api-samples.json`, `portfolio/rims-review-lists.schema.json`, and `portfolio/typed-definitions/rims-*.definition.json` own shared portfolio-level definitions.
- `portfolio/rims/cross-module-links.schema.v1.json` defines optional, read-only links to `clinical-hub-core`/`careops-decisions` (research governance committee items) and `careops-workforce` (affiliation lookups).
