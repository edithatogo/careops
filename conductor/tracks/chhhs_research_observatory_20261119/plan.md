# Research Observatory tiered implementation plan

**Goal:** External-source research discovery, reproducible scientometrics and annotated visualisation, independent of RIMS.
**Architecture:** Shared source-observation contracts, conflict-aware identity layer, typed analytical outputs, gated optional sources and explicit release evidence.
**Tech stack:** Python standard library; repository runtime 3.15.1; JSON Schema 2020-12; offline HTML/SVG.
**Spec:** ../../../docs/research-observatory/DESIGN.md

## Global constraints
No private RIMS inputs. No automatic institutional inclusion. No provider-additive citation counts. No credentials in receipts. No simulated research findings. No claim of native Conductor or Searchright execution. No downgrade of the parent runtime pin or security gates.

## Review focus
Identity collisions and transitive bad joins; missing data versus zero; cursor loops or partial harvesting incorrectly called complete; same-name hospitals outside Queensland; vintage/window-dependent metrics; offline content injection; absent clinical-need data incorrectly scored.

## Tasks
- [ ] Tier 1: write failing assertion/identifier/reconciliation/transport tests, implement, run tests, commit.
- [ ] Tier 2: write failing metric/graph/forecast tests, implement, run tests, commit.
- [ ] Tier 3: write failing view-contract/HTML-safety tests, implement annotated renderer and fixture demonstration, commit.
- [ ] Tier 4: write failing typed-relationship and trial/grant tests, implement and test; retain live-data/licence gates, commit.
- [ ] Tier 5: write failing comparability/denominator/need tests, implement and test with explicitly synthetic fixtures, commit.
- [ ] Tier 6: write failing release/inventory/integration tests, implement guards and integration installer, test complete package, review/fix, commit.
- [ ] Production acceptance: parent 3.15.1 CI, source rights, complete live harvest, independent scientific review, dataset attribution, authorised integration and release.

## Source implementation outcome
All six bounded tier components have code and tests. CLI and additive installer are present. Native/independent/operational gates remain open; no whole-tier archive is justified. See metadata and review files rather than treating checkboxes as production certification.
