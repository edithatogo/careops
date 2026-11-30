# CHHHS external Research Intelligence Observatory

The observatory reconciles public provider records and produces coverage, citation and research-theme analyses. It runs directly from CareOps with the standard library. The private RIMS register and the Queensland Health reporting model are separate from these public inputs.

## Run the observatory

From the repository root, select a repo-local interpreter matching `.python-version`. The example uses `.venv/bin/python`. The demo creates an offline HTML report from labelled synthetic inputs.

```sh
export PYTHONPATH=portfolio-scripts
.venv/bin/python -m research_observatory --help
.venv/bin/python -m research_observatory demo --output-dir /private/tmp/observatory-demo-new
```

For a real provider snapshot, use `harvest` to preview the request. Use `--live` for an authorised retrieval. Provide credentials through the environment and keep raw responses outside Git. `--resume` continues an interrupted harvest from its saved checkpoint. The [source registry](SOURCES.md) describes coverage and access conditions, including registration for Dimensions Metrics.

Use `normalise` on the saved responses, `reconcile` to join exact identifiers, `analyse` to select a cohort and `render` to produce HTML. Each command has its own `--help`. Use reviewed decisions for institutional attribution, or `--allow-candidates` for an explicitly labelled discovery cohort. Conflicting identifiers and missing denominators remain visible in the output.

## Reproduce the public snapshot

The two input files are already in this repository. This command reads them locally and writes an aggregate result to a new file.

```sh
PYTHONPATH=portfolio-scripts .venv/bin/python -m research_observatory.public_snapshot_audit \
  --pubmed-publications portfolio/rims/public-sources/pubmed-chhhs-affiliations-20261112/publications.csv \
  --openalex-works portfolio/rims/public-sources/openalex-chhhs-discovery-union-20261112/works.csv \
  --complete-through 2025 --output /private/tmp/observatory-concordance-new.json
```

The November snapshots have 1,213 matching PubMed IDs, 14 DOI disagreements and 187 publication-year disagreements. The [snapshot summary](PUBLIC-SNAPSHOT-CONCORDANCE-20261119.json) gives the denominators. These are identifier matches and disagreements between two public collections.

## Check a source change

```sh
.venv/bin/python -m unittest discover -s portfolio-scripts/checks -p 'test_observatory*.py'
```

Code delivery uses the source tests, rights for the shipped material and the repository's protected checks. Cohort validation and independent review apply to releasing research findings. [Design](DESIGN.md) and [visualisations](VISUALISATIONS.md) describe the methods and available outputs.

The 21 November technical replay ran 154 source tests on the pinned
Python 3.15.1 interpreter and reproduced the retained public identifier
overlap and disagreement counts. The inputs are discovery candidates.
Recurring acquisition follows the
[RIMS source operations plan](../../modules/careops-rims/conductor/tracks/source_operations_20261121/plan.md).
