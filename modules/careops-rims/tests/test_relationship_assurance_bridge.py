"""Tests for cross-domain identity validation, candidate gating & consumer bridge."""
import random
import unittest

from scripts.relationship_assurance_bridge import (
    assess_cross_domain_candidates,
    project_readonly_consumers,
    validate_canonical_identity,
)


def _obs(pub="pub-syn-1", predicate="funded_by_award", obj=("award", "awd-syn-1"),
         origin="crossref", origin_rev="a" * 64, record_sha="b" * 64,
         field_path="/funding", assertion="supports", basis="registry_record"):
    return {
        "publication_key": pub,
        "predicate": predicate,
        "subject": ["publication", pub],
        "object": list(obj),
        "origin": origin,
        "origin_revision": origin_rev,
        "record_sha256": record_sha,
        "field_path": field_path,
        "assertion": assertion,
        "evidence_basis": basis,
    }


class RelationshipAssuranceBridgeTests(unittest.TestCase):
    def test_validate_canonical_identity(self):
        self.assertEqual(
            validate_canonical_identity("orcid", "0000-0002-1825-0097"),
            "https://orcid.org/0000-0002-1825-0097",
        )
        with self.assertRaises(ValueError):
            validate_canonical_identity("orcid", "0000-0002-1825-0098")
        self.assertEqual(
            validate_canonical_identity("ror", "https://ror.org/02bfwt286"),
            "https://ror.org/02bfwt286",
        )
        self.assertEqual(
            validate_canonical_identity("doi", "https://doi.org/10.1234/Syn-Test"),
            "10.1234/syn-test",
        )
        self.assertEqual(validate_canonical_identity("pmid", "12345678"), "12345678")
        self.assertEqual(validate_canonical_identity("award_key", "AWD-SYN-1"), "AWD-SYN-1")
        with self.assertRaises(ValueError):
            validate_canonical_identity("unknown", "x")

    def test_two_providers_same_crossref_origin_collapse_to_one(self):
        obs = [
            _obs(origin="crossref-deposit", field_path="/openalex/copy"),
            _obs(origin="crossref-deposit", field_path="/openaire/copy"),
        ]
        result = assess_cross_domain_candidates(
            obs, canonical_keys=["pub-syn-1"],
            verify_evidence=lambda item: "deposit_record",
        )
        (rel,) = result["relationships"].values()
        self.assertEqual(rel["supporting_origins"], ["crossref-deposit"])
        self.assertEqual(rel["status"], "candidate")

    def test_weak_heuristic_bases_are_held_not_promoted(self):
        obs = [
            _obs(predicate="authored_by", obj=("person", "per-syn-1"), basis="service_keyword_only"),
            _obs(predicate="author_affiliated_with", obj=("organisation", "org-syn-1"), basis="affiliation_as_employment"),
            _obs(predicate="funded_by_award", obj=("award", "awd-syn-1"), basis="topical_grant_match"),
        ]
        result = assess_cross_domain_candidates(
            obs, canonical_keys=["pub-syn-1"],
            verify_evidence=lambda item: "verified",
        )
        self.assertEqual(result["relationships"], {})
        self.assertEqual(len(result["held_weak_claims"]), 3)
        self.assertFalse(result["employment_inferred"])
        self.assertFalse(result["auto_promoted"])

    def test_conflicting_grant_ids_are_disputed(self):
        obs = [
            _obs(origin="origin-a", assertion="supports"),
            _obs(origin="origin-b", origin_rev="c" * 64, assertion="contradicts"),
        ]
        result = assess_cross_domain_candidates(
            obs, canonical_keys=["pub-syn-1"],
            verify_evidence=lambda item: "award_record",
        )
        (rel,) = result["relationships"].values()
        self.assertEqual(rel["status"], "disputed")
        self.assertEqual(rel["supporting_origins"], ["origin-a"])
        self.assertEqual(rel["contradictory_origins"], ["origin-b"])

    def test_selective_invalidation_and_absent_evidence_preservation(self):
        first = assess_cross_domain_candidates(
            [
                _obs(pub="pub-syn-1", predicate="part_of_study", obj=("study", "std-syn-1"), origin="dora"),
                _obs(pub="pub-syn-2", predicate="funded_by_award", obj=("award", "awd-syn-2"), origin="nhmrc"),
            ],
            canonical_keys=["pub-syn-1", "pub-syn-2"],
            verify_evidence=lambda item: "study_registry_reference" if item["predicate"] == "part_of_study" else "award_record",
        )
        second = assess_cross_domain_candidates(
            [_obs(pub="pub-syn-1", predicate="part_of_study", obj=("study", "std-syn-1"), origin="dora")],
            canonical_keys=["pub-syn-1", "pub-syn-2"],
            verify_evidence=lambda item: "study_registry_reference",
            previous=first["relationships"],
        )
        changes = {r["publication_key"]: r["change"] for r in second["relationships"].values()}
        statuses = {r["publication_key"]: r["status"] for r in second["relationships"].values()}
        self.assertEqual(changes["pub-syn-1"], "unchanged")
        self.assertEqual(changes["pub-syn-2"], "source_absent")
        self.assertEqual(statuses["pub-syn-2"], "evidence_unavailable")

    def test_metamorphic_order_and_duplicate_invariance(self):
        base = [
            _obs(pub="pub-syn-1", origin="orig-1"),
            _obs(pub="pub-syn-1", origin="orig-2", origin_rev="d" * 64),
            _obs(pub="pub-syn-1", origin="orig-1"),
        ]
        shuffled = list(base)
        random.Random(42).shuffle(shuffled)
        r1 = assess_cross_domain_candidates(
            base, canonical_keys=["pub-syn-1"], verify_evidence=lambda item: "award_record"
        )
        r2 = assess_cross_domain_candidates(
            shuffled, canonical_keys=["pub-syn-1"], verify_evidence=lambda item: "award_record"
        )
        self.assertEqual(r1["relationships"], r2["relationships"])
        self.assertEqual(r1["dependencies"], r2["dependencies"])

    def test_readonly_consumer_projections(self):
        reconciled = assess_cross_domain_candidates(
            [
                _obs(pub="pub-syn-1", predicate="part_of_study", obj=("study", "std-syn-1"), origin="dora"),
                _obs(pub="pub-syn-1", predicate="funded_by_award", obj=("award", "awd-syn-1"), origin="nhmrc"),
            ],
            canonical_keys=["pub-syn-1"],
            verify_evidence=lambda item: "study_registry_reference" if item["predicate"] == "part_of_study" else "award_record",
        )["relationships"]
        views = project_readonly_consumers(reconciled)
        self.assertEqual(set(views), {"grants", "improvement", "catalogue", "decisions"})
        for name, view in views.items():
            self.assertFalse(view["write_authority"], name)
            self.assertFalse(view["premium_required"], name)
            self.assertEqual(view["confirmed_count"], 1, name)
            self.assertEqual(view["candidate_or_held_count"], 1, name)
        with self.assertRaises(ValueError):
            project_readonly_consumers(reconciled, consumers=("invalid",))


if __name__ == "__main__":
    unittest.main()
