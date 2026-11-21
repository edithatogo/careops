"""Publication relationship rules and selective correction fixtures."""

import unittest

from scripts.publication_relationship_assurance import reconcile


def observation(**fields):
    row = {
        "publication_key": "PMID:1", "predicate": "has_related_output",
        "subject": ["research_output", "datacite:10.9999/output"], "object": ["publication", "PMID:1"],
        "origin": "fixture-origin", "origin_revision": "1" * 64, "record_sha256": "2" * 64,
        "field_path": "/related-identifier", "assertion": "supports", "source": "fixture provider",
    }
    return dict(row, **fields)


def evaluate(rows, **kwargs):
    return reconcile(rows, canonical_keys={"PMID:1", "PMID:2"}, **kwargs)


class PublicationRelationshipTests(unittest.TestCase):
    def test_repeated_upstream_claim_keeps_one_origin_and_revision(self):
        original = observation()
        repeated = observation(source="fixture redistribution", record_sha256="3" * 64)

        def verify(row):
            return "registry_reference" if row == original else None

        base, _ = evaluate([original], verify_evidence=verify)
        current, dependencies = evaluate([repeated, original], verify_evidence=verify, previous=base)
        relationship = next(iter(current.values()))
        self.assertEqual(relationship["supporting_origins"], [original["origin"]])
        self.assertEqual(relationship["change"], "unchanged")
        self.assertEqual(relationship["status"], "candidate")
        self.assertEqual(len(dependencies), 1)
        self.assertEqual(dependencies[0]["relationship_keys"], list(current))
        with self.assertRaisesRegex(ValueError, "direction"):
            evaluate([observation(subject=original["object"], object=original["subject"])], verify_evidence=verify)

    def test_correction_reopens_only_the_affected_review(self):
        original = observation()
        other = observation(
            publication_key="PMID:2", object=["publication", "PMID:2"], origin="independent fixture",
        )

        def source(_):
            return "registry_reference"

        def reviewer(_, claim):
            return claim["receipt"] == "fixture-current"

        before, _ = evaluate([original, other], verify_evidence=source)
        reviews = {key: {"expected_revision": row["revision"], "disposition": "confirmed", "receipt": "fixture-current"}
                   for key, row in before.items()}
        reviewed, _ = evaluate([original, other], verify_evidence=source, reviews=reviews, verify_review=reviewer)
        self.assertTrue(all(row["status"] == "verified_by_reviewer" for row in reviewed.values()))
        changed, _ = evaluate(
            [observation(origin_revision="4" * 64), other], verify_evidence=source,
            reviews=reviews, verify_review=reviewer, previous=reviewed,
        )
        by_work = {row["publication_key"]: row for row in changed.values()}
        self.assertEqual(by_work["PMID:1"]["status"], "candidate")
        self.assertEqual(by_work["PMID:1"]["change"], "reevaluate")
        self.assertEqual(by_work["PMID:2"]["change"], "unchanged")
        absent, _ = evaluate([other], verify_evidence=source, previous=reviewed)
        self.assertIn("evidence_unavailable", {row["status"] for row in absent.values()})

    def test_copied_claims_and_verified_conflicts(self):
        source = observation(
            predicate="publication_version_relation", subject=["publication", "PMID:1"],
            object=["publication", "PMID:2"],
        )
        conflict = dict(source, origin="conflicting fixture", assertion="contradicts")
        state, _ = evaluate([source], verify_evidence=lambda _: None)
        self.assertEqual(next(iter(state.values()))["status"], "candidate")
        state, _ = evaluate([source], verify_evidence=lambda _: "original_publication_deposit")
        self.assertEqual(next(iter(state.values()))["status"], "verified_by_rule")
        state, _ = evaluate([source, conflict], verify_evidence=lambda _: "original_publication_deposit")
        disputed = next(iter(state.values()))
        self.assertEqual(disputed["status"], "disputed")
        self.assertEqual(disputed["contradictory_origins"], [conflict["origin"]])


if __name__ == "__main__":
    unittest.main()
