"""Analyse exact retained RIMS publications and emit one reporting generation.

SPDX-License-Identifier: Apache-2.0
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
from hashlib import sha256
from html import unescape
from itertools import combinations
import json
from pathlib import Path
import re

from research_observatory import graph
import rims_rapid_analysis as rapid

CONTRACT = Path(__file__).resolve().parents[1] / "modules/careops-rims/contracts/publication-analysis.json"
PROVIDERS = ("OpenAlex", "Europe PMC", "Semantic Scholar")
LISTS = ("OpenAlex", "PubMed")
STATES = ("usable", "empty", "unresolved", "unavailable")
SCHEMA = "careops.rims.publication-analysis/1"


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":"), allow_nan=False) + "\n").encode()


def digest(value):
    return sha256(encode(value)).hexdigest()


def unique(rows, key):
    result = {key(row): row for row in rows}
    if len(result) != len(rows):
        raise ValueError("Duplicate source or cohort key")
    return result


def typed_id(scheme, raw):
    if scheme == "doi":
        value = rapid.normalize_doi(raw)
    elif scheme == "pmid":
        value = rapid.normalize_pmid(raw)
    else:
        text = str(raw or "").removeprefix("https://openalex.org/")
        value = text if re.fullmatch(r"W[1-9][0-9]*", text) else ""
    return f"{scheme}:{value}" if value else None


def observed_at(raw):
    timestamp = datetime.fromisoformat(raw)
    if timestamp.utcoffset() != timezone.utc.utcoffset(None):
        raise ValueError("Dated UTC source evidence required")
    return timestamp


def select_provider_records(entries, index, keys):
    indexed = unique(entries, lambda row: (row["source"], row["key"]))
    if set(indexed) != {(provider, key) for provider in PROVIDERS for key in keys}:
        raise ValueError("Provider archive does not cover the exact provider/key inventory")
    expected = unique(index, lambda row: (row["source"], row["key"]))
    if expected.keys() != indexed.keys() or any(
        expected[pair]["status"] != row["status"] for pair, row in indexed.items()
    ):
        raise ValueError("Provider archive status drift from the admitted index")
    records, dates = {p: {} for p in PROVIDERS}, {p: Counter() for p in PROVIDERS}
    for (source, key), row in indexed.items():
        if row["status"] != "matched":
            continue
        versions = [(observed_at(v["observed"]), v["record"]) for v in row["versions"]]
        if not versions or any(not isinstance(record, dict) or not record for _, record in versions):
            raise ValueError("Matched source evidence lacks a retained version")
        latest = max(day for day, _ in versions)
        selected = [record for day, record in versions if day == latest]
        if any(record != selected[0] for record in selected):
            raise ValueError("Conflicting current versions for an exact source match")
        records[source][key] = selected[0]
        dates[source][latest.date().isoformat()] += 1
    return records, dates


def metadata_children(nodes, name):
    return [node["Value"] for node in nodes if node["Name"] == name]


def pubmed_references(metadata, pmid):
    """Read only PubMed's own publication bibliography, including nested lists."""
    citations = metadata_children(metadata, "MedlineCitation")
    if len(citations) != 1 or metadata_children(citations[0], "PMID") != [pmid]:
        raise ValueError("Retained PubMed record does not identify the selected PMID")

    def refs(nodes):
        for node in nodes:
            if node["Name"] == "ReferenceList":
                yield from refs(node["Value"])
            elif node["Name"] == "Reference":
                yield [
                    typed_id("pmid" if attr["Value"] == "pubmed" else "doi", reference["Value"])
                    for identifiers in metadata_children(node["Value"], "ArticleIdList")
                    for reference in identifiers if reference["Name"] == "ArticleId"
                    for attr in reference.get("Attributes", [])
                    if attr["Name"] == "IdType" and attr["Value"] in {"doi", "pubmed"}
                ]

    containers = [container for data in metadata_children(metadata, "PubmedData")
                  for container in data if container["Name"] == "ReferenceList"]
    return list(refs(containers)) if containers else None


def aliases_for(cohort, openalex):
    aliases = defaultdict(set)
    for key, row in cohort.items():
        ids = (typed_id("doi", row["doi"]), typed_id("pmid", row["pmid"]),
               typed_id("openalex", openalex.get(key, {}).get("id")))
        for identity in filter(None, ids):
            aliases[identity].add(key)
    return aliases


def resolve(identities, aliases):
    identities = {item for item in identities if item}
    candidates = set().union(*(aliases[x] for x in identities if x in aliases))
    if len(candidates) > 1:
        return None
    if candidates:
        return next(iter(candidates))
    # Prefer an exact DOI when a PubMed reference supplies both identifiers.
    return "external:" + min(identities) if identities else None


def coverage(source, count, matched, states, signal="", supported=None):
    if sum(states.values()) != matched or matched > count:
        raise ValueError("Source coverage does not reconcile to the fixed cohort")
    return {
        "source": source, "cohort": count, "linked": matched,
        **{name: states[name] for name in STATES},
        "unlinked": count - matched, "signal": signal, "signal_works": supported,
    }


def outgoing(source, listings, keys, aliases, operation_limit):
    states, issues = Counter(), Counter()
    edges, work_checks = [], []
    for key, listing in sorted(listings.items()):
        targets, excluded = set(), Counter()
        for identities in listing or ():
            target = resolve(identities, aliases)
            if target is None:
                excluded["ambiguous_or_unidentified"] += 1
            elif target == key:
                excluded["self_reference"] += 1
            elif target in targets:
                excluded["duplicate_reference"] += 1
            else:
                targets.add(target)
        state = ("unavailable" if listing is None else "empty" if not listing
                 else "usable" if targets else "unresolved")
        states[state] += 1
        issues.update(excluded)
        edges.extend((key, target) for target in sorted(targets))
        work_checks.append({"key": key, "state": state, "retained_references": len(listing or ()),
                            "usable_references": len(targets), "excluded": dict(excluded)})
    internal = [(a, b) for a, b in edges if b in keys]
    topology = graph.audit(sorted(keys), internal)
    cocitation = graph.projection(internal, "cocitation", max_pair_operations=operation_limit)
    coupling = graph.projection(edges, "coupling", max_pair_operations=operation_limit)
    coupling["scope"] = "cohort_citing_works_all_exact_reference_targets"
    return (
        coverage(source, len(keys), len(listings), states),
        {"edges": edges, "internal_topology": topology, "co_citation": cocitation,
         "bibliographic_coupling": coupling, "exclusions": dict(issues), "lists": work_checks},
    )


def oc_edges(rows, keys, aliases):
    edges, issues = set(), Counter()
    for row in rows:
        if row["status"] != "Unique exact DOI" or row["key"] not in keys:
            raise ValueError("OpenCitations row lacks an exact selected target")
        observed_at(row["observed"])
        citing, cited = (resolve([typed_id("doi", value) for value in json.loads(row[field])], aliases)
                         for field in ("from", "to"))
        edge = (citing, cited)
        if cited != row["key"] or citing is None:
            issues["ambiguous_or_unidentified"] += 1
        elif citing == cited:
            issues["self_reference"] += 1
        elif edge in edges:
            issues["duplicate_reference"] += 1
        else:
            edges.add(edge)
    return sorted(edges), dict(issues)


def theme_analysis(cohort, spec, reviews):
    patterns = {name: re.compile(expression, re.I) for name, expression in spec["rules"].items()}
    exclusions = {name: re.compile(expression, re.I)
                  for name, expression in spec.get("context_exclusions", {}).items()}
    overrides = unique(reviews, lambda row: row["key"])
    if not overrides.keys() <= cohort.keys():
        raise ValueError("Theme review outside the selected cohort")
    decisions, counts, annual, overlaps = [], Counter(), Counter(), Counter()
    dispositions, reviewed = Counter(), Counter()
    for key, row in sorted(cohort.items()):
        title = " ".join(unescape(unescape(row["title"] or "")).split())
        year = row["year"]
        if year is not None and (type(year) is not int or not 1600 <= year <= 2200):
            raise ValueError("Invalid publication year")
        hits = {}
        for name, pattern in patterns.items():
            evidence = exclusions[name].sub(" ", title) if name in exclusions else title
            if match := pattern.search(evidence):
                hits[name] = match.group().strip()
        labels = sorted(hits)
        review = overrides.get(key)
        state = "missing_title" if not title else "unclassified" if not labels else "multi_label" if len(labels) > 1 else "one_label"
        if review is not None:
            if (review["title_sha256"] != sha256(title.encode()).hexdigest()
                    or review["initial_labels"] != labels or not review["reason"].strip()):
                raise ValueError("Theme review no longer matches the title and initial assignment")
            if not title or not set(review["labels"]) <= patterns.keys() or len(set(review["labels"])) != len(review["labels"]):
                raise ValueError("Invalid exact theme review result")
            reviewed["changed" if sorted(review["labels"]) != labels else "retained"] += 1
            labels = sorted(review["labels"])
        decisions.append({"key": key, "title_sha256": sha256(title.encode()).hexdigest(),
                          "year": year, "initial_state": state, "rule_matches": hits,
                          "labels": labels, "review": review})
        disposition = "missing_title" if not title else "unclassified" if not labels else "multi_label" if len(labels) > 1 else "one_label"
        dispositions[disposition] += 1
        overlap_labels = labels or ["Missing title" if not title else "Unclassified"]
        counts.update(overlap_labels)
        annual.update((year, name) for name in overlap_labels)
        overlaps.update(combinations(labels, 2))
    years = Counter(row["year"] for row in cohort.values())
    annual_rows = [
        {"year": year, "theme": name, "works": annual[year, name], "cohort": years[year]}
        for year in sorted(years, key=lambda year: (year is None, -(year or 0)))
        for name in sorted(set(patterns) | {"Unclassified", "Missing title"})
    ]
    return {
        "theme_counts": dict(counts), "years": annual_rows, "dispositions": dict(dispositions),
        "review": dict(reviewed), "overlaps": [{"a": a, "b": b, "works": n}
                                               for (a, b), n in sorted(overlaps.items())],
    }, decisions


def network_summary(source, edges, keys, topology, *, co_citation=None, coupling=None):
    internal = sum(a in keys and b in keys for a, b in edges)
    return {
        "source": source, "internal_edges": internal,
        "external_targets": len({b for _, b in edges if b not in keys}),
        "external_citing_works": len({a for a, _ in edges if a not in keys}),
        "weak_components": topology["weak_components"],
        "largest_component": topology["largest_weak_component"],
        "isolates": topology["isolated_nodes"],
        "co_cited_pairs": co_citation["all_pairs"] if co_citation is not None else None,
        "repeated_co_cited_pairs": sum(r["weight"] >= 2 for r in co_citation["pairs"])
        if co_citation is not None else None,
        "coupled_pairs": coupling["all_pairs"] if coupling is not None else None,
    }


def analyse(snapshot, contract, *, generation):
    cohort = unique(snapshot["cohort"], lambda row: row["key"])
    keys = set(cohort)
    if not keys or any(not isinstance(key, str) or not key.strip() for key in keys):
        raise ValueError("A complete canonical key population is required")
    count = len(keys)
    records, dates = select_provider_records(snapshot["archive"], snapshot["index"], keys)
    aliases = aliases_for(cohort, records["OpenAlex"])
    pubmed_ids = {typed_id("pmid", row["pmid"]): key for key, row in cohort.items()
                  if typed_id("pmid", row["pmid"]) is not None
                  and len(aliases[typed_id("pmid", row["pmid"])]) == 1}
    raw_pubmed = snapshot["pubmed"]
    if any(typed_id("pmid", pmid) not in pubmed_ids for pmid in raw_pubmed):
        raise ValueError("PubMed metadata is outside the uniquely bound cohort")
    pubmed = {pubmed_ids[typed_id("pmid", pmid)]: pubmed_references(data, pmid)
              for pmid, data in raw_pubmed.items()}
    openalex = {}
    for key, row in records["OpenAlex"].items():
        references = row.get("referenced_works")
        if references is not None and not isinstance(references, list):
            raise ValueError("OpenAlex reference list schema changed")
        openalex[key] = None if references is None else [[typed_id("openalex", ref)] for ref in references]
    sources, networks, details, union = [], [], {}, set()
    for source, listings in zip(LISTS, (openalex, pubmed), strict=True):
        row, analysis = outgoing(source, listings, keys, aliases, contract["network"]["projection_operation_limit"])
        sources.append(row)
        details[source] = analysis
        union.update((a, b) for a, b in analysis["edges"] if b in keys)
        networks.append(network_summary(source, analysis["edges"], keys, analysis["internal_topology"],
                                        co_citation=analysis["co_citation"], coupling=analysis["bibliographic_coupling"]))

    def context(source, linked, signal, supported=None):
        sources.append(coverage(source, count, linked, Counter(unavailable=linked), signal, supported))

    epmc = records["Europe PMC"].values()
    s2 = records["Semantic Scholar"].values()
    context("Europe PMC", len(epmc), "Works with a reference-list availability flag of Y",
            sum(row.get("hasReferences") == "Y" for row in epmc))
    context("Semantic Scholar", len(s2), "Works with a positive reported reference count",
            sum(type(row.get("referenceCount")) is int and row["referenceCount"] > 0 for row in s2))

    other = unique(snapshot["other"], lambda row: row["key"])
    if other.keys() != keys:
        raise ValueError("Source provenance register differs from the cohort")
    crossref = [row for row in other.values() if typed_id("doi", row["crossref_doi"])]
    matching_counts = [row for row in crossref
                       if typed_id("doi", row["crossref_doi"]) == typed_id("doi", cohort[row["key"]]["doi"])
                       and type(row["crossref_incoming_count"]) is int and row["crossref_incoming_count"] >= 0]
    context("Crossref", len(matching_counts), "Works with a retained incoming citation count", len(matching_counts))
    dora_count = sum("DORA" in row["source"].split("; ") for row in other.values())
    context("DoRA", dora_count, "Linked register metadata")

    oc = unique(snapshot["opencitations"], lambda row: row["key"])
    if not oc.keys() <= keys or any(
        row["status"] != "Unique exact DOI" or resolve([typed_id("doi", row["doi"])], aliases) != key
        for key, row in oc.items()
    ):
        raise ValueError("OpenCitations selection does not match the retained cohort")
    if any(row["key"] not in oc for row in snapshot["oc_edges"]):
        raise ValueError("OpenCitations incoming assertion lacks a selected observation")
    context("OpenCitations", len(oc), "Selected works with retained incoming links",
            sum(row["count"] > 0 for row in oc.values()))
    incoming, exclusions = oc_edges(snapshot["oc_edges"], keys, aliases)
    internal_incoming = [(a, b) for a, b in incoming if a in keys and b in keys]
    union.update(internal_incoming)
    networks.append(network_summary("OpenCitations incoming", incoming, keys, graph.audit(sorted(keys), internal_incoming)))
    details["OpenCitations incoming"] = {"edges": incoming, "exclusions": exclusions}

    data_rows = {(row["data_from"], row["pub_to"]) for row in snapshot["datacite"] if row["state"] == "candidate"}
    data_keys = {key for _, key in data_rows if key in keys}
    context("DataCite", len(data_keys), "Selected works with candidate dataset or software links", len(data_keys))
    all_edges = sorted(union)
    combined_topology = graph.audit(sorted(keys), all_edges)
    networks.append(network_summary("Combined canonical network", all_edges, keys, combined_topology))
    themes, assignments = theme_analysis(cohort, contract["themes"], snapshot["review"])
    with_lists = {row["key"] for source in LISTS for row in details[source]["lists"] if row["state"] == "usable"}
    repeated_pairs = {(row["a"], row["b"]) for source in LISTS
                      for row in details[source]["co_citation"]["pairs"] if row["weight"] >= 2}
    summary = {
        "with_usable_lists": len(with_lists),
        "repeated_co_cited_pairs": len(repeated_pairs),
        "schema": SCHEMA, "generation": generation, "contract_version": contract["version"],
        "cohort": count, "reference_coverage": sources, "networks": networks,
        "themes": themes, "provider_dates": dates,
        "data_cite_candidate_links": len(data_rows),
    }
    evidence = {
        "schema": SCHEMA, "generation": generation, "cohort_keys": sorted(keys),
        "networks": details, "combined_edges": all_edges,
        "combined_topology": combined_topology, "theme_assignments": assignments,
    }
    return summary, evidence


def load_snapshot(manifest_path, manifest_sha256):
    raw = manifest_path.read_bytes()
    if sha256(raw).hexdigest() != manifest_sha256:
        raise ValueError("Snapshot manifest changed")
    manifest = json.loads(raw)

    def read(item):
        relative = Path(item["path"])
        path = (manifest_path.parent / relative).resolve()
        if relative.is_absolute() or not path.is_relative_to(manifest_path.parent.resolve()):
            raise ValueError("Source input must stay within the private snapshot")
        content = path.read_bytes()
        if sha256(content).hexdigest() != item["sha256"]:
            raise ValueError("Retained source input changed")
        return json.loads(content)

    snapshot = {key: read(entry) for key, entry in manifest["inputs"].items()}
    pages = manifest["archive"]
    if not pages or len({item["path"] for item in pages}) != len(pages):
        raise ValueError("Exact archive page inventory required")
    snapshot["archive"] = [entry for page in pages for entry in read(page)]
    if (len(snapshot["cohort"]) != manifest["cohort_count"]
            or digest(sorted(row["key"] for row in snapshot["cohort"])) != manifest["cohort_keys_sha256"]):
        raise ValueError("Retained cohort population drift")
    return snapshot


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True, help="New directory for private outputs")
    args = parser.parse_args()
    snapshot = load_snapshot(args.manifest, args.manifest_sha256)
    contract = json.loads(CONTRACT.read_bytes())
    modules = (Path(__file__), Path(graph.__file__), Path(rapid.__file__))
    generation = digest({"snapshot_manifest": args.manifest_sha256, "contract": digest(contract),
                         "implementation": {p.name: sha256(p.read_bytes()).hexdigest() for p in modules}})
    summary, evidence = analyse(snapshot, contract, generation=generation)
    args.output.mkdir(mode=0o700)
    for name, item in (("summary", summary), ("evidence", evidence)):
        (args.output / (name + ".private.json")).write_bytes(encode(item))
    print(json.dumps({"generation": generation, "cohort": summary["cohort"]}))


if __name__ == "__main__":
    main()
