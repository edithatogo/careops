# CHHHS external Research Intelligence Observatory
## Six-tier implementation package — 19 November 2026

**This is source code, contracts, tests and Conductor content, published to an additive CareOps feature branch in draft [PR #354](https://github.com/edithatogo/careops/pull/354); it is not merged, deployed or independently approved.** Existing conflicted PR #319 is unmodified. Hosted jobs at the first Observatory commit failed with zero executed steps; see [hosted qualification](HOSTED-QUALIFICATION-20261119.md).

The observatory requires no private RIMS register, labels or internal performance information. Its input is public provider evidence plus separately governed cohort decisions. Source observations, source-supported attribution, human decisions and clinical/operational outcomes remain different concepts.

### What is delivered

| Tier | Implemented bounded capability | Still required for operational completion |
|---|---|---|
| 1 — Consolidate | Eleven provider parsers and read-only request routes; immutable receipts, bounded pagination, exact-ID reconciliation and conflict quarantine | Actual access/rights qualification, complete historical harvesting, incremental refresh and authoritative affiliation validation |
| 2 — Enrich | Source/vintage-specific metrics, missing denominators, exact citation graph, external reference nodes, coupling/co-citation and horizon-specific rolling forecast comparisons | Source/reference-population validation, complete references, indexing-lag assessment and independent scientific validation |
| 3 — Visualise | Annotated standalone HTML/SVG for time series, source coverage, influence distributions and citation networks | Advanced dynamic science maps, alluvial/multilayer/geographic views and controlled brand/accessibility qualification |
| 4 — Expand | Typed research relationships, ClinicalTrials.gov v2 exact-NCT/result-publication linking, ARC/NHMRC/MRFF typed award imports | Complete grant/trial discovery, reviewed policy/patent links and authorised licensed integrations |
| 5 — Health need | Aggregate-only comparability checks, topic share/gap calculations, strict geography/time/denominator crosswalk rules | Actual appropriate health-need datasets, approved mappings and stakeholder/clinical validation; no empirical CHHHS priority ranking was produced |
| 6 — Validate | Cohort decisions, hashed source manifests, exact-evidence release gates, guarded CareOps installer, six Conductor tracks and CI workflow | Python 3.15.1 qualification, parent hosted CI/security/privacy, independent review and operational acceptance |

Twelve implemented parsing/request routes (including gated Dimensions Metrics): **OpenAlex, PubMed, Crossref, Europe PMC, ORCID, ROR, DataCite, iCite, Semantic Scholar, Unpaywall ClinicalTrials.gov and Dimensions Metrics.** Each is explicitly distinguished from a qualified complete live integration.

The source register contains **29** provider/access entries, including separately gated Dimensions Metrics and Dimensions Analytics, OpenAIRE, OpenCitations, Australian funders/trial sources, policy/patent/attention services and population datasets. The visualisation registry covers **19** requested view types; only implemented families are labelled implemented. Retired Crossref Event Data is disabled.

### Files

- `overlay/`: additive repository paths, including six Conductor tiers, six JSON Schema contracts, source/view/cohort registries, Python package, tests and a CI workflow.
- `install_into_careops.py`: non-destructive integration planner/installer; dry-run default.
- `evidence/`: local test, contract, browser and source-replay evidence; not intended for public CareOps source commits.
- `preview/CHHHS_Archived_Network_Replay.html`: **real archived OpenAlex network**, 200 displayed nodes and 591 links, from 12–13 November. No new retrieval or institutional approval implied.
- `preview/synthetic_demo/index.html`: four clearly labelled synthetic figures proving the pipeline; not CHHHS findings.

### Integration on an authorised CareOps host

Use the exact runtime from `.python-version` (**3.15.1** when inspected). Do not downgrade it to the sandbox runtime. Create a clean feature branch/worktree using your normal process; do not apply to main/master or a dirty worktree.

From this extracted package, substituting your real repository and qualified Python paths:

```sh
/path/to/qualified/python3.15.1 install_into_careops.py --target /path/to/careops
```

Review the dry-run list and record its target HEAD. Only then apply on that same clean feature branch:

```sh
/path/to/qualified/python3.15.1 install_into_careops.py \
  --target /path/to/careops --apply --expected-head <HEAD_FROM_DRY_RUN>
```

The installer adds the new programme to the existing Conductor index/registry and updates `PUBLIC_SOURCE_FILES.json`. It preserves prior tracks, action/security policy and metadata. It refuses unexpected overwrite, symlink paths, changed HEAD or runtime mismatch. **It does not commit, push or merge.** Inspect the resulting diff and run the parent source/privacy/security/harness checks before publication.

### Running the pipeline after integration

Use the qualified repository-local Python and set the package search path:

```sh
export PYTHONPATH=portfolio-scripts
python -m research_observatory --help
python -m unittest discover -s portfolio-scripts/checks -p 'test_observatory*.py' -v
python -m research_observatory demo --output-dir /private/scratch/observatory-demo-new
```

Provider credentials are read from environment variables only. Do not put them in selectors, command-line URLs or Git. A selector example for a known public DOI is:

```json
{"doi":"10.1111/1742-6723.14177"}
```

Interrupted paginated source harvests may resume with `--resume` only when a prior SHA-256-verified atomic checkpoint exists and a final manifest has not been written. Resume verifies original page bytes and original selector; completed runs remain immutable.

A harvest is dry-run unless `--live` is deliberately supplied:

```sh
python -m research_observatory harvest --provider crossref \
  --selector /private/scratch/crossref-selector.json \
  --output-dir /private/scratch/crossref-new-run

python -m research_observatory harvest --provider crossref \
  --selector /private/scratch/crossref-selector.json \
  --output-dir /private/scratch/crossref-new-run --live
```

Offline processing:

```sh
python -m research_observatory normalise --provider crossref \
  --input /private/scratch/response.json \
  --observed-at 2026-11-19T03:00:00Z \
  --request-url 'https://api.crossref.org/works/10.1111%2F1742-6723.14177' \
  --output /private/scratch/crossref-observations.jsonl

python -m research_observatory reconcile \
  --inputs /private/scratch/crossref-observations.jsonl \
  --output /private/scratch/reconciled.json

python -m research_observatory analyse --input /private/scratch/reconciled.json \
  --provider crossref --snapshot 2026-11-19 --complete-through 2025 \
  --allow-candidates --output /private/scratch/figures.json

python -m research_observatory render --input /private/scratch/figures.json \
  --output /private/scratch/observatory.html
```

Use the actual retrieval timestamp and source response, not the example timestamp. `--allow-candidates` visibly labels discovery-only analysis; omitting it requires a separate cohort decision file. Authoritative review is never inferred from a source query or title match. Existing output files are not overwritten.

### Verification and limitations

**150 compatibility tests passed on Python 3.13.5** in this sandbox, including nine installer tests, seven CLI tests and ten adverse-input review regressions. Six JSON Schemas were validated, 47 synthetic observations and five annotated figures checked, and both HTML views rendered in Chromium with working filters, no JavaScript errors and no external requests. Browser host policy disallowed file navigation; authorised local HTML was passed into the browser in memory for rendering tests.

These results do **not** substitute for CareOps' exact Python 3.15.1 run or hosted CI. The CI workflow retains existing inspected action pins and runs no live APIs or secrets. Independent engineering/scientific review, complete provider qualification and institutional attribution remain open.

No native Gemini Conductor or Searchright execution was performed. Conductor implement/review criteria were applied manually, with an explicit author self-review and regression-fix pass. Tracks are **in progress**, not prematurely archived.

Project-owned source: Apache-2.0. Third-party source records, metadata and any controlled branding retain their own rights. The HTML palette is CHHHS-inspired; controlled QHEPS template currency is not asserted.

### 19 November extended implementation and release safety

- **Provider comparison:** `metrics.paired_concordance(...)` compares two specified provider snapshots on the *same* canonical works, with explicit eligible denominators. Source-specific citation counts and normalised indicators must not be summed.
- **Dimensions Metrics:** `harvest.request('dimensions_metrics', {'doi': '10.1001/jama.2016.9797'}, ...)` and the parser are now implemented for DOI GET. The API has no bearer authentication, but organisational registration and permitted use are required. The registered-use declaration `DIMENSIONS_METRICS_REGISTERED=true` must be configured *only after permission is obtained*; it is not a login credential. The Analytics API remains a separate subscription-based, unimplemented integration. See https://platform.digital-science.com/api-reference/dimensions-metrics and https://www.dimensions.ai/policies-terms-metrics/.
- **ANZCTR:** `translation.anzctr_trials(...)` accepts explicitly mapped *public* trial metadata only. This is not an automated download or a claim of trial-site participation. See https://www.anzctr.org.au/Faq.aspx.
- **Themes, health need, translation and fan figures:** contracted renderer families require actual derived inputs. They are not autogenerated from missing research data; an exploratory fan must carry uncalibrated/model status.
- **Release gate:** `release.evaluate(...)` reports `source_gate_passed` separately. `archive_eligible` remains false even with structurally valid receipts until independent acceptance is authenticated through the native approval process. No automated archive override is supplied.
- **Qualification:** repeated source-only tests on Python 3.13.5 are not acceptance on required Python 3.15.1. Protected-branch workflow and independently authorised access remain mandatory.


### Public-only provider concordance (added during completion)

`research_observatory.public_snapshot_audit` is a read-only aggregation of the already collected public OpenAlex and PubMed CSV snapshots. Its eight focused tests reject invalid/duplicated IDs, preserve DOI conflicts and publication-year disagreements, and prohibit silent record overwrites or title disclosure in reports.

```sh
PYTHONPATH=portfolio-scripts python -m research_observatory.public_snapshot_audit \
  --pubmed-publications /approved/public/pubmed/publications.csv \
  --openalex-works /approved/public/openalex/works.csv \
  --complete-through 2025 \
  --output /private/scratch/external-concordance-new.json
```

The separately calculated, pinned historical snapshot aggregate in `PUBLIC-SNAPSHOT-CONCORDANCE-20261119.json` records 1,213 exact PMID overlaps, including 14 differing DOI strings and 187 publication-year differences requiring scientific interpretation. It does not adjudicate hospital affiliation or import any private records. Run the new Python audit on approved local copies before treating it as a reproducing release receipt.
