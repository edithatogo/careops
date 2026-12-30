"""Local, stdlib-only topic baseline, collaboration/citation graph & grant matcher.

No network calls, Copilot, or premium connectors. Candidates are never promoted
to confirmed employment, institutional affiliation, or funding awards.
"""
from __future__ import annotations

from collections import Counter, defaultdict
import re

_TOKEN = re.compile(r"[a-z0-9]+")
_CITATION_SOURCES = frozenset({"Crossref", "OpenCitations", "OpenAlex", "DataCite"})


def _tokens(text: str) -> list[str]:
    return _TOKEN.findall(text.lower()) if isinstance(text, str) else []


def extract_topics_vs_baseline(records, *, vocabulary):
    """Compare TF-normalised multi-term topic scoring against exact-keyword baseline."""
    if not isinstance(vocabulary, dict) or not vocabulary:
        raise ValueError("non-empty topic vocabulary required")
    baseline_results = {}
    scored_results = {}
    agree = 0
    for rec in records:
        rec_id = str(rec["id"])
        parts = [rec.get("title", "")]
        parts.extend(rec.get("keywords", ()))
        parts.extend(rec.get("mesh_terms", ()))
        toks = _tokens(" ".join(p for p in parts if isinstance(p, str)))
        counts = Counter(toks)
        total = len(toks) or 1

        # Simple exact-keyword baseline: first matching topic by raw hit count.
        base_hits = {
            topic: sum(counts.get(term.lower(), 0) for term in terms if " " not in term)
            for topic, terms in vocabulary.items()
        }
        base_best = max(base_hits, key=lambda t: (base_hits[t], t)) if any(base_hits.values()) else None

        # TF-normalised multi-term scoring: counts exact single terms and substring phrases.
        joined = " ".join(toks)
        tf_scores = {}
        for topic, terms in vocabulary.items():
            score = 0.0
            for term in terms:
                norm = " ".join(_tokens(term))
                if not norm:
                    continue
                if " " in norm:
                    score += joined.count(norm) * len(norm.split()) / total
                else:
                    score += counts.get(norm, 0) / total
            if score > 0:
                tf_scores[topic] = round(score, 6)
        tf_best = max(tf_scores, key=lambda t: (tf_scores[t], t)) if tf_scores else None

        baseline_results[rec_id] = base_best
        scored_results[rec_id] = {"top_topic": tf_best, "scores": tf_scores}
        if base_best == tf_best:
            agree += 1

    count = len(records)
    return {
        "baseline_comparison": True,
        "record_count": count,
        "agreement_count": agree,
        "agreement_fraction": round(agree / count, 4) if count else None,
        "baseline": baseline_results,
        "tf_normalised": scored_results,
        "copilot_used": False,
    }


def build_collaboration_graph(records):
    """Build source-qualified co-authorship and affiliation mention edges.

    Never infers employment from affiliation mentions.
    """
    coauthor_edges = {}
    affiliation_edges = {}
    for rec in records:
        pub_id = str(rec["id"])
        source = str(rec.get("source_id", "unknown"))
        authors = sorted({str(a["person_id"]) for a in rec.get("authors", ()) if a.get("person_id")})
        for i, a in enumerate(authors):
            for b in authors[i + 1:]:
                key = (a, b)
                edge = coauthor_edges.setdefault(
                    key,
                    {"source": a, "target": b, "kind": "coauthor_mention", "publications": [], "sources": set()},
                )
                edge["publications"].append(pub_id)
                edge["sources"].add(source)
        for author in rec.get("authors", ()):
            pid = author.get("person_id")
            if not pid:
                continue
            for org_id in author.get("organisation_ids", ()):
                if not org_id:
                    continue
                key = (str(pid), str(org_id))
                edge = affiliation_edges.setdefault(
                    key,
                    {
                        "source": str(pid),
                        "target": str(org_id),
                        "kind": "affiliation_mention",
                        "publications": [],
                        "sources": set(),
                        "employment_inferred": False,
                    },
                )
                edge["publications"].append(pub_id)
                edge["sources"].add(source)

    def _finalise(mapping):
        return [
            {**val, "publications": sorted(set(val["publications"])), "sources": sorted(val["sources"])}
            for _, val in sorted(mapping.items())
        ]

    return {
        "coauthor_edges": _finalise(coauthor_edges),
        "affiliation_edges": _finalise(affiliation_edges),
        "employment_inferred": False,
        "native_verified": False,
    }


def build_source_separated_citations(observations):
    """Partition citation counts and edges strictly by source; never sum across sources."""
    by_source = defaultdict(lambda: {"edges": set(), "counts": Counter()})
    for obs in observations:
        source = obs.get("source_id")
        if source not in _CITATION_SOURCES:
            raise ValueError(f"unsupported citation source: {source!r}")
        citing = str(obs["citing_id"])
        cited = str(obs["cited_id"])
        edge = (citing, cited)
        bucket = by_source[source]
        if edge not in bucket["edges"]:
            bucket["edges"].add(edge)
            bucket["counts"][cited] += 1
    return {
        "cross_source_sum_prohibited": True,
        "sources": {
            source: {
                "edge_count": len(data["edges"]),
                "edges": [{"citing_id": a, "cited_id": b} for a, b in sorted(data["edges"])],
                "cited_counts": dict(sorted(data["counts"].items())),
            }
            for source, data in sorted(by_source.items())
        },
    }


def match_grant_candidates(publications, grants, *, verify_award=None):
    """Match publication grant acknowledgements against retained awards/opportunities.

    Matches remain candidates unless caller-supplied verify_award returns True.
    """
    index_by_id = {}
    index_by_funder_code = {}
    for grant in grants:
        gid = str(grant["grant_id"]).strip().upper()
        index_by_id[gid] = grant
        funder = str(grant.get("funder", "")).strip().upper()
        code = str(grant.get("code", "")).strip().upper()
        if funder and code:
            index_by_funder_code[(funder, code)] = grant

    matches = []
    for pub in publications:
        pub_id = str(pub["id"])
        for ref in pub.get("grant_refs", ()):
            ref_id = str(ref.get("grant_id", "")).strip().upper()
            funder = str(ref.get("funder", "")).strip().upper()
            code = str(ref.get("code", "")).strip().upper()
            matched = index_by_id.get(ref_id) if ref_id else None
            match_basis = "exact_grant_id" if matched else None
            if matched is None and funder and code:
                matched = index_by_funder_code.get((funder, code))
                if matched is not None:
                    match_basis = "funder_and_code"
            if matched is None:
                continue
            record_type = str(matched.get("record_type", "opportunity")).lower()
            is_verified = (
                record_type == "award"
                and callable(verify_award)
                and verify_award(pub, matched, ref) is True
            )
            status = (
                "confirmed_award"
                if is_verified
                else "award_reference_candidate"
                if record_type == "award"
                else "opportunity_candidate"
            )
            matches.append({
                "publication_id": pub_id,
                "grant_id": matched["grant_id"],
                "record_type": record_type,
                "match_basis": match_basis,
                "status": status,
                "auto_promoted": False,
            })
    return {
        "matches": matches,
        "confirmed_count": sum(1 for m in matches if m["status"] == "confirmed_award"),
        "candidate_count": sum(1 for m in matches if m["status"] != "confirmed_award"),
        "auto_promoted": False,
    }
