"""Exercise exact identifiers, list evidence, projection weights and title review.

SPDX-License-Identifier: Apache-2.0
"""
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rims_publication_analysis import (
    CONTRACT, PROVIDERS, analyse, digest, encode, load_snapshot, theme_analysis,
)


def node(name, value, **attrs):
    return {"Name": name, "Value": value,
            "Attributes": [{"Name": key, "Value": value} for key, value in attrs.items()]}


def pubmed(pmid):
    return [
        node("MedlineCitation", [node("PMID", pmid)]),
        node("PubmedData", [
            node("ArticleIdList", [node("ArticleId", "10.10/self", IdType="doi")]),
            node("ReferenceList", [
                node("Reference", [node("Citation", "unidentified")]),
                node("ReferenceList", [node("Reference", [
                    node("ArticleIdList", [node("ArticleId", "3", IdType="pubmed")])
                ])]),
            ]),
        ]),
    ]


def snapshot():
    works = [
        {"key": key, "title": title, "year": 2025, "pmid": str(i), "doi": "10.10/" + key}
        for i, (key, title) in enumerate(
            (("a", "Melioidosis"), ("b", "Diabetes and cancer"),
             ("c", "Other topic"), ("d", "Cardiac arrest")), 1)
    ]
    lists = {"a": ["W3", "W4", "W4", "W1"], "b": ["W3", "W4", "W998"], "c": [], "d": None}
    archive, index = [], []
    for i, row in enumerate(works, 1):
        key = row["key"]
        for provider in PROVIDERS:
            if provider == "OpenAlex":
                record = {"id": f"W{i}", "referenced_works": lists[key]}
            elif provider == "Europe PMC":
                record = {"hasReferences": "Y"}
            else:
                record = {"referenceCount": 8}
            pair = {"source": provider, "key": key, "status": "matched"}
            index.append(pair)
            archive.append({**pair, "versions": [{"observed": "2026-01-01T00:00:00Z", "record": record}]})
    other = [{"key": row["key"], "source": "PubMed", "crossref_doi": row["doi"],
              "crossref_incoming_count": 0} for row in works]
    return {
        "cohort": works, "archive": archive, "index": index, "other": other,
        "pubmed": {"1": pubmed("1")}, "opencitations": [], "oc_edges": [],
        "datacite": [], "review": [],
    }


class RimsPublicationAnalysis(unittest.TestCase):
    def test_cohort_reference_states_and_source_local_pairs(self):
        data = snapshot()
        summary, evidence = analyse(data, json.loads(CONTRACT.read_bytes()), generation="synthetic")
        coverage = {r["source"]: r for r in summary["reference_coverage"]}
        assert summary["cohort"] == 4
        assert [coverage["OpenAlex"][state] for state in ("usable", "empty", "unavailable", "unlinked")] == [2, 1, 1, 0]
        assert coverage["PubMed"]["usable"] == 1
        assert coverage["Europe PMC"]["usable"] == 0 and coverage["Europe PMC"]["signal_works"] == 4
        assert coverage["Semantic Scholar"]["usable"] == 0 and coverage["Semantic Scholar"]["signal_works"] == 4
        oa = evidence["networks"]["OpenAlex"]
        assert oa["co_citation"]["pairs"] == [{"a": "c", "b": "d", "weight": 2, "cosine": 1.0}]
        assert oa["bibliographic_coupling"]["pairs"][0]["weight"] == 2
        assert oa["exclusions"] == {"self_reference": 1, "duplicate_reference": 1}
        assert ("b", "external:openalex:W998") in oa["edges"]
        assert evidence["networks"]["PubMed"]["edges"] == [("a", "c")]
        assert evidence["combined_edges"] == [("a", "c"), ("a", "d"), ("b", "c"), ("b", "d")]
        assert summary["with_usable_lists"] == 2 and summary["repeated_co_cited_pairs"] == 1

        data["index"].pop()
        with self.assertRaisesRegex(ValueError, "admitted index"):
            analyse(data, json.loads(CONTRACT.read_bytes()), generation="synthetic")


    def test_title_review_is_exact_and_annual_zero_retains_denominator(self):
        data = snapshot()
        spec = json.loads(CONTRACT.read_bytes())["themes"]
        cohort = {r["key"]: r for r in data["cohort"]}
        _, rows = theme_analysis(cohort, spec, [])
        edited = rows[1]
        decision = {"key": "b", "title_sha256": edited["title_sha256"], "initial_labels": edited["labels"],
                    "labels": ["Cancer and haematology"], "reason": "Title review"}
        summary, rows = theme_analysis(cohort, spec, [decision])
        assert rows[1]["labels"] == ["Cancer and haematology"]
        assert summary["review"] == {"changed": 1}
        assert {"year": 2025, "theme": "Cardiometabolic and kidney health",
                "works": 0, "cohort": 4} in summary["years"]
        assert sum(summary["dispositions"].values()) == 4
        cohort["b"]["title"] = "A revised title"
        with self.assertRaisesRegex(ValueError, "no longer matches"):
            theme_analysis(cohort, spec, [decision])


    def test_input_bytes_and_exact_cohort_are_pinned(self):
        case = TemporaryDirectory()
        self.addCleanup(case.cleanup)
        tmp_path = Path(case.name)
        data = snapshot()
        pages = data.pop("archive")

        def pin(name, value):
            payload = encode(value)
            path = tmp_path / f"{name}.json"
            path.write_bytes(payload)
            return {"path": path.name, "sha256": sha256(payload).hexdigest()}

        manifest = {
            "inputs": {name: pin(name, value) for name, value in data.items()},
            "archive": [pin("source-page", pages)], "cohort_count": 4,
            "cohort_keys_sha256": digest(sorted(row["key"] for row in data["cohort"])),
        }
        saved = pin("manifest", manifest)
        path = tmp_path / saved["path"]
        assert load_snapshot(path, saved["sha256"])["archive"] == pages
        (tmp_path / "source-page.json").write_bytes(b"[]")
        with self.assertRaisesRegex(ValueError, "source input changed"):
            load_snapshot(path, saved["sha256"])
