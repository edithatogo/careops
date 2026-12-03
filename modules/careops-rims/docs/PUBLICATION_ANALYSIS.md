# RIMS publication networks and themes

[Analysis contract](../contracts/publication-analysis.json) ·
[Conductor delivery and verification](../conductor/tracks/T18_outcomes_powerbi_20261021/plan.md#publication-networks-and-themes)

## Cohort and source evidence

The initial edition uses all 1,355 nonblank canonical works in the accepted
RIMS model. It includes all publication years and keeps every work in the
coverage denominator and directed network node set. The overall reference-list
measure counts each work once if at least one eligible source retained an
identifiable reference.

OpenAlex supplies exact work IDs and reference lists. PubMed supplies its typed
article bibliography and exact identifiers when present. The network keeps
exact external endpoints in private evidence and holds ambiguous, unidentified,
duplicate and self references separately. OpenCitations supplies observed
incoming links for uniquely bound DOI targets. Eligible edges with two
canonical endpoints are deduplicated across sources.

Each source's co-citation weights count distinct in-register citing works that
list both exact in-register targets. Bibliographic coupling counts shared
references between register works, including exact external targets. These
projections use separate retained lists per source. The scorecard's repeated
co-citation measure counts a pair once when at least two works co-cite it
within either eligible source. The result describes the observed reference
network of the selected register and source editions.

Europe PMC reference flags and Semantic Scholar reference counts provide
coverage context. The selected Crossref and OpenCitations counts and links
describe incoming evidence. DoRA contributes canonical register metadata.
DataCite supplies candidate dataset or software relations. The source coverage
table states which publication reference lists are available in these retained
inputs and gives every source the same denominator.

## Title themes

Apply every rule in the [analysis contract](../contracts/publication-analysis.json)
to the normalised title. Overlapping tags remain visible. Annual counts and
shares use all works with the displayed year and keep zero observations
explicit. The most recent publication year can be incomplete.

Review a deterministic sample across assigned, overlapping and unclassified
titles. Fold general vocabulary and context fixes into the versioned rules.
Store exact title-level decisions in the private edition. A changed title or
initial rule assignment reopens that decision. The first edition uses title
tags for descriptive analysis. A scientific taxonomy or qualitative synthesis
has its own question, source text and review requirements.

## Replay from retained inputs

Use the repository's pinned Python 3.15.1 environment. Use the existing
qualified model read route to freeze one private set of inputs. Validate
all paged row counts, ordered chunks and exact corpus membership before
pinning the manifest. The first capture checks the membership before and
after reading the archive.

| Manifest input | Expected shape and source |
| --- | --- |
| `cohort` | Array of `key`, `doi`, `pmid`, `title` and `year` from `Publication`. Exclude the blank canonical key. |
| `index` | Array of `source`, `key` and `status` from `PublicationSourceEvidence`. Preserve all three providers' dispositions. |
| `archive` | Complete JSON pages reconstructed from `PublicationSourceArchiveChunks` by file and chunk index. Each entry has `source`, `key`, `status` and `versions` with `observed` and `record`. |
| `pubmed` | Object keyed by exact eligible PMID, with typed records from `FreshPubMedMetadataChunks`. Use the existing metadata chunk reconstruction helper. |
| `other` | Array with `key`, `source`, `crossref_doi` and `crossref_incoming_count` from `Publication` for the same canonical keys. |
| `opencitations` | Array of selected `key`, `doi`, `status`, `count` and `observed` from `OpenCitationsObservations`. |
| `oc_edges` | Array of selected `key`, `status`, `oci`, `from`, `to` and `observed` from `OpenCitationsIncoming`. The two direction fields are the retained DOI JSON arrays. |
| `datacite` | Array of `data_from`, `pub_to` and `state` from the DataCite relation slice of `PortfolioConnection`. |
| `review` | Array of `key`, `title_sha256`, `initial_labels`, reviewed `labels` and `reason`. Use an empty array for the initial rule review. |

The manifest has `cohort_count`, `cohort_keys_sha256`, an `inputs` object keyed
by the table above except `archive`, which is a top-level array. Every input value and
archive member supplies a snapshot-relative `path` and `sha256`. Use the
analysis script's `digest` function on the sorted list of cohort keys. Use
the independently recorded SHA-256 of the manifest bytes for replay.

From the repository root, with paths to the private snapshot and a new output
directory outside Git:

```sh
<repo-python> portfolio-scripts/rims_publication_analysis.py \
  --manifest <private-manifest> --manifest-sha256 <manifest-sha256> \
  --output <private-analysis-output>
```

The summary contains aggregate metrics for the model. The evidence contains
keys, exact source edges, pair weights, review decisions and diagnostics.
Replaying the same input manifest and implementation reproduces both files
byte for byte. Keep both within the existing private evidence scope.

## Prepare the existing Power BI items

Capture the three existing item definition preimages. Record their full
definition fingerprints by `model`, `dashboard` and `paginated` using
`deploy_report_definition.fingerprint`. Use the aggregate summary from the
accepted edition and its independently recorded file SHA-256.

```sh
PYTHONPATH=modules/careops-rims <repo-python> -m scripts.prepare_publication_analysis \
  --summary <private-summary> --summary-sha256 <summary-sha256> \
  --preimages <private-definition-fingerprints> \
  --model <tmdl-definition> --dashboard <pbir-definition> \
  --paginated <rdl-definition> --output <private-candidates>
```

The preparer adds one import table to the model. The dashboard binds
directly to it. Its four headline measures supply the supporting scorecard
connections with targets, owners and status rules blank. The paginated
appendix reads the same table through the existing model binding. These
are whole-register metrics, with annual denominators displayed separately
from the existing monthly indicators.

For the next edition, capture fresh preimages. The preparer checks the
existing report bindings, refreshes the owned analysis table and updates
the model revision on the paginated report. Verify aggregate and
definition deltas before promotion. Native acceptance requires the
model import and DAX readback, interactive rendering, saved scorecard
values and an A4 export of the same edition.
