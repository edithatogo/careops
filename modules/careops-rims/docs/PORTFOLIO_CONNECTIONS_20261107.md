# Portfolio connections and ROR — 7 November 2026

The current increment reuses the accepted project-link journal, retained research
relationship projection, NHMRC award projection and complete official ROR release.
It implements a read-only combined consumer in
[scripts/connect_research_portfolio.py](../scripts/connect_research_portfolio.py),
not a new relationship store, identity registry, report or approval queue.

## Retained portfolio outcome

One local source portfolio contains1,205 evidence-preserving connections:

| Connection | Source assertion rows |
|---|---:|
| DoRA project → activity | 442 |
| Investigator ORCID → NHMRC award | 209 |
| ROR organisation → administering award | 302 |
| Publication → award crosswalk | 21 |
| Award → repository output reference | 25 |
| Award lead-author identifier intersection | 16 |
| Publication → trial reference | 44 |
| DataCite dataset → publication reference | 122 |
| Crossref publication update/version relation | 19 |
| CRIS basket project → activity-project reference candidate | 5 |

All556 retained evidence-file hashes match their source references. The source
project set reconciles to all375 resource-qualified DoRA projects. The older
unqualified project IDs are retained as evidence and checked against their explicit
resource assertions; they never become a numeric-ID join across resources. The
legacy fictional qualification record is excluded from the real portfolio.

All1,351 accepted canonical publication keys reconcile to the latest retained
native key receipt. Existing metadata is available for1,344; the seven later PMID
keys retain only explicit identifier metadata, with missing DOI/title left null.
Forty external/unmatched publication identities remain separate. The retained172-row
study register is included alongside ten external trial-reference identities.
The portfolio includes573 project identities (375 resource-qualified activity
projects and198 separate CRIS basket projects),2,236 award identities,114 datasets,
204 source-supported ORCID person identities,32 ROR organisations and442 activities.
These different source dates/scopes are not a current CHHHS census, staff totals
or proof that every entity belongs to CHHHS.

Publication DOI/PMID aliases resolve only to a unique supplied canonical key.
Ambiguity remains explicit. Every edge retains its original assertion/evidence,
review state and source identity. No source candidate becomes a reviewed bridge,
a funded-output assertion or employment claim. Version/update edges are not all
retractions. Dataset, publication, trial and award grains remain separate.

## Exact unresolved boundary

The older retained review had no project→award/publication/trial chain. The
subsequent qualified SharePoint CLI search located a198-row DoRA CRIS project
basket in Documents/Downloads. It includes198 unique pj IDs/DoRA URLs,185 HREC
references,197 SSA references,190 investigator labels and164 sponsor labels.
Native file length equals all86,542 downloaded bytes. SharePoint modified time is
28August2026; original source observation date remains unknown.

Comparing its literal references with the retained442 activities yields two
literal SSA/Review Reference matches and three HREC matches differing only in
letter case/outer whitespace. Five candidate assertion edges cover three project pairs and retain both raw
reference values and row hashes. A shared ethics/site reference does not merge
project identities or prove that the same project received an award. Investigator
and sponsor labels stay on their source records; names do not create person or
organisation identity matches. Existing93 missing/invalid award-investigator
identifier dispositions remain visible.

## SharePoint source locations — native CLI readback

The user directed discovery through SharePoint CLI rather than requesting the
locations again. The installed M365 CLI12.0.0 route was qualified through the
existing same-client/account/resource guards, with exact GETs and the retained
workload lock. No source list, pointer, native model, account or schedule changed.
All39 lists in the selected personal site were inventoried without a next link.
Targeted search returned eight filename matches; broad search returned only its
first100 of8,404 hits and is not a complete tenant search.

| Role | Existing native source / disposition |
|---|---|
| Additional projects | Documents/Downloads/projectbasket('Cairns+and+Hinterland+Hospital+and+Health+Service').csv;198 source projects, now consumed locally. |
| Activity/project/investigator observations | DORA Activity Registry;442 items. Exact native field schema captured. |
| Project relationship journal | RIMS Outcome Evidence; one item holds archive pointers for442 real source links. The separate OutcomeProject entries are two fictional qualification keys and remain excluded. |
| Awards | CHHHS RIMS Funding Award context DEV;2,217 items. |
| Trials | CHHHS RIMS Studies Registry DEV;172 items. |
| Outputs | Publication Registry;1,661 physical list items. These are not1,661 canonical publications; latest accepted model key inventory is1,351. |
| Funding relationship bridge | Grant Relationships; three stored source/revision rows, not proof of three confirmed project links. |
| Additive records | RIMS E09 additive records DEV; all11 read items QualificationOnly=true, excluded as an authoritative project/investigator register. |

Exact tenant/site URLs, list GUIDs, native item/pointer/file identifiers, paths,
field schema, metadata and response hashes are documented in the existing private
packet: `private/ops/portfolio-ror-20261107/sharepoint-source-locations.json`.
This is the resume entry point for these sources; do not repeat the broad search
or ask the user to locate them again. No unrelated project/mail content was read.
The similarly named project.yaml search hit belongs to AegisArchive and was
excluded after metadata inspection; its body was not acquired.

## ROR implementation and reuse

ROR raw acquisition was already accepted, contrary to the earlier shorthand that
it was a new source to collect. The retained official v2.14 release has144,717
organisations, including2,043 Australian records. Existing raw acquisition/native
readback/replay evidence is retained; no scheduled check is repeated.

The reused [release verifier](../scripts/verify_ror_release_archive.py) checks the
publisher checksum, ZIP CRC, exact unique IDs and published record count.
[ror_source.py](../scripts/ror_source.py) now selects the32 exact ROR IDs deposited
in the retained302-row NHMRC award projection directly from that full release.
It preserves complete selected raw objects, unknown fields, status, names and
relationships, then emits the existing typed organisation reference. No per-ID recrawl, key registration or new provider request is needed.
Exact normalised label lookup against the existing versioned organisation reference
also yields one Cairns Hospital candidate (ROR029s9j634). It does not assign the
Cairns facility-group or whole HHS to that ROR ID; unmatched groups stay unmatched.

The reused [people/organisation reader](../scripts/build_people_organisation_links.py)
checks the exact award identifiers, original-workbook provenance and ORCID checksums.
Its209 investigator/award and302 organisation/award references agree with the
retained source projection. The209 person/organisation co-occurrences remain
award-context candidates, not employment assertions, and do not add invented
employment edges to the combined consumer.

## Reproduction and delivery scope

Use the repo-local Python3.15.1. The retained-input bundle is private and hash-bound:

```sh
.venv/bin/python -m scripts.connect_research_portfolio \
  --input private/ops/portfolio-ror-20261107/portfolio-sharepoint-current-input.json \
  --output private/ops/portfolio-ror-20261107/new-connected-portfolio.json
.venv/bin/python -m scripts.ror_source \
  --ids-file private/ops/portfolio-ror-20261107/ror-ids.json \
  --release-archive <existing-private-retained-release.zip> \
  --release-metadata <existing-private-official-metadata.json> \
  --local-reference config/organisation-hierarchy.json \
  --output private/ops/portfolio-ror-20261107/new-ror-reference
```

Outputs are create-only/private. The ROR manifest commits after reference output;
the complete bronze ZIP remains untouched and the selected reference is silver.
Private receipt: private/ops/portfolio-ror-20261107/final-acceptance.json, plus the
CLI-generated portfolio-final.json and ror-local-reference-generation/manifest.json.
The source increment was subsequently adopted into the existing live model and
report on7November2026 using [the additive preparer](../scripts/prepare_portfolio_live.py).
No replacement model/report or identity registry was created.

## Live adoption

The existing authenticated SharePoint archive holds one immutable consumer file,
with exact native byte readback and local restore. Three additive import tables
loaded transactionally: PortfolioEntity5,174 rows, PortfolioConnection1,205 rows,
and ROROrganisation33 rows (32 exact deposited IDs plus the separate Cairns Hospital
label candidate). All keys and evidence/JSON fields reconcile exactly. The native
string dictionary normalises case/outer whitespace in49 display observation cells;
the original source JSON remains exact. Display labels are never identity joins.

Native TMDL readback preserves83 unselected model parts byte-for-byte. The selected
parts differ only by intended additions and service formatting/property ordering;
quoted source literals remain exact. Existing publication/project relationships
connect the new source entities; incoming connections use an inactive relationship
and an explicit measure. Four new measures execute successfully. All protected
counts remain unchanged:1,351 publications,443 candidate project links,442 DoRA
activities,133 grants; confirmed links remain BLANK (the report displays zero).

The same existing report and model binding are retained. Its reviewed-project
relationships page gains two source-reference tables; the original visuals and
other15 pages remain unchanged. Supported PBIR validation reports zero errors or
warnings; native definition readback and fresh internal-browser rendering pass.
The Cairns Hospital row visibly remains label_candidate_only/unassigned. Existing
refresh settings are unchanged; this was one targeted manual transactional refresh,
not scheduled execution acceptance. Emails, notifications and scheduled verification
remain in the final track.

Private resume/receipt: `private/ops/portfolio-live-20261107/final-acceptance.json`;
that packet retains original definitions, exclusive mutation intents, terminal
operation/refresh handles, full-row reconciliation, archive receipt and one rendered
screenshot. Reuse this receipt rather than repeating unchanged native operations.
Restore original definitions from model-before.json/report-before.json only against
fresh matching adopted preimages; do not blindly overwrite later owner changes.
Institutional identity confirmation still requires actual authoritative identifiers;
source-reference matches do not establish funded outputs, employment or project identity.

The [expanded roadmap](FUTURE_SOURCE_ENRICHMENT.md) includes Trove, the ARDC service
API families and future licensed Dimensions/Web of Science/Scopus. All email,
notification and scheduled verification stays in the final Conductor track.
