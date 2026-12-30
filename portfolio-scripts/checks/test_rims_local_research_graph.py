"""Tests for local stdlib topic baseline, collaboration/citation graph & grant matcher."""
import importlib.util
from pathlib import Path
import unittest

_path = Path(__file__).resolve().parents[1] / "rims_local_research_graph.py"
_spec = importlib.util.spec_from_file_location("rims_local_research_graph", _path)
graph = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(graph)


class LocalResearchGraphTests(unittest.TestCase):
    def test_topics_vs_baseline_comparison(self):
        vocab = {
            "clinical_safety": ["patient safety", "handover"],
            "infectious_disease": ["sepsis", "antimicrobial"],
        }
        records = [
            {"id": "pub-syn-001", "title": "Patient safety handover audit", "keywords": ["handover"]},
            {"id": "pub-syn-002", "title": "Sepsis antimicrobial stewardship", "mesh_terms": ["sepsis"]},
            {"id": "pub-syn-003", "title": "Unrelated topic study"},
        ]
        result = graph.extract_topics_vs_baseline(records, vocabulary=vocab)
        self.assertTrue(result["baseline_comparison"])
        self.assertFalse(result["copilot_used"])
        self.assertEqual(result["baseline"]["pub-syn-001"], "clinical_safety")
        self.assertEqual(result["tf_normalised"]["pub-syn-001"]["top_topic"], "clinical_safety")
        self.assertEqual(result["tf_normalised"]["pub-syn-002"]["top_topic"], "infectious_disease")
        self.assertIsNone(result["tf_normalised"]["pub-syn-003"]["top_topic"])
        self.assertEqual(result["agreement_count"], 3)
        self.assertEqual(result["agreement_fraction"], 1.0)

    def test_topics_rejects_empty_vocabulary(self):
        with self.assertRaises(ValueError):
            graph.extract_topics_vs_baseline([], vocabulary={})

    def test_collaboration_graph_never_infers_employment(self):
        records = [
            {
                "id": "pub-syn-001",
                "source_id": "OpenAlex",
                "authors": [
                    {"person_id": "person-syn-a", "organisation_ids": ["org-syn-1"]},
                    {"person_id": "person-syn-b", "organisation_ids": ["org-syn-1"]},
                ],
            }
        ]
        result = graph.build_collaboration_graph(records)
        self.assertFalse(result["employment_inferred"])
        self.assertFalse(result["native_verified"])
        self.assertEqual(len(result["coauthor_edges"]), 1)
        self.assertEqual(result["coauthor_edges"][0]["source"], "person-syn-a")
        self.assertEqual(result["coauthor_edges"][0]["target"], "person-syn-b")
        self.assertEqual(len(result["affiliation_edges"]), 2)
        self.assertTrue(all(not e["employment_inferred"] for e in result["affiliation_edges"]))

    def test_citations_are_strictly_source_separated(self):
        obs = [
            {"source_id": "Crossref", "citing_id": "pub-c1", "cited_id": "pub-t1"},
            {"source_id": "Crossref", "citing_id": "pub-c1", "cited_id": "pub-t1"},
            {"source_id": "OpenCitations", "citing_id": "pub-c1", "cited_id": "pub-t1"},
        ]
        result = graph.build_source_separated_citations(obs)
        self.assertTrue(result["cross_source_sum_prohibited"])
        self.assertEqual(result["sources"]["Crossref"]["edge_count"], 1)
        self.assertEqual(result["sources"]["OpenCitations"]["edge_count"], 1)
        with self.assertRaises(ValueError):
            graph.build_source_separated_citations(
                [{"source_id": "Unknown", "citing_id": "a", "cited_id": "b"}]
            )

    def test_grant_matching_does_not_auto_promote(self):
        pubs = [
            {"id": "pub-syn-001", "grant_refs": [{"grant_id": "AWD-SYN-1"}]},
            {"id": "pub-syn-002", "grant_refs": [{"funder": "NHMRC", "code": "OPP-SYN-2"}]},
        ]
        grants = [
            {"grant_id": "AWD-SYN-1", "record_type": "award", "funder": "NHMRC", "code": "A1"},
            {"grant_id": "OPP-SYN-2", "record_type": "opportunity", "funder": "NHMRC", "code": "OPP-SYN-2"},
        ]
        unverified = graph.match_grant_candidates(pubs, grants)
        self.assertEqual(unverified["confirmed_count"], 0)
        self.assertEqual(unverified["candidate_count"], 2)
        self.assertFalse(unverified["auto_promoted"])
        statuses = {m["publication_id"]: m["status"] for m in unverified["matches"]}
        self.assertEqual(statuses["pub-syn-001"], "award_reference_candidate")
        self.assertEqual(statuses["pub-syn-002"], "opportunity_candidate")

        verified = graph.match_grant_candidates(
            pubs, grants, verify_award=lambda p, g, r: g["grant_id"] == "AWD-SYN-1"
        )
        self.assertEqual(verified["confirmed_count"], 1)
        self.assertEqual(verified["candidate_count"], 1)


if __name__ == "__main__":
    unittest.main()
