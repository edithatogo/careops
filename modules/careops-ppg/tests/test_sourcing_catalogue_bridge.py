import unittest

from scripts.ppg_sourcing_catalogue_bridge import reconcile


class SourcingCatalogueBridgeTests(unittest.TestCase):
    def setUp(self):
        self.discovery = {
            "kind": "ppg-discovery-merge-v1",
            "snapshotKey": "a" * 64,
            "publicationIdentityAssigned": False,
            "editionInferred": False,
            "catalogueCoverageComplete": False,
            "sourceWrites": False,
            "clinicalApplicabilityAccepted": False,
            "leads": [{
                "discoveryKey": "b" * 64,
                "fetchURL": "https://example.gov.au/publication/one",
                "channels": ["sitemap"],
                "signalState": "needs-authoritative-verification",
                "occurrences": [{"sourceURL": "https://example.gov.au/sitemap.xml",
                                 "sourceSHA256": "c" * 64, "ordinal": 7}],
            }, {
                "discoveryKey": "d" * 64,
                "fetchURL": "https://example.gov.au/publication/two",
                "channels": ["rss", "sitemap"],
                "signalState": "needs-authoritative-verification",
                "occurrences": [{"sourceURL": "https://example.gov.au/rss.xml",
                                 "sourceSHA256": "e" * 64, "ordinal": 2}],
            }],
        }
        self.catalogue = [
            {"RecordKey": "pub:one", "RecordKind": "Publication", "PublicationKey": "pub:one",
             "OfficialURL": "https://example.gov.au/publication/one"},
            {"RecordKey": "cap:one", "RecordKind": "Capture", "PublicationKey": "pub:one",
             "EvidenceURL": "https://example.gov.au/publication/one"},
            {"RecordKey": "edition:other", "RecordKind": "Edition", "EditionKey": "edition:other",
             "OfficialURL": "https://example.gov.au/publication/two"},
            # Collection membership is deliberately not an identity match.
            {"RecordKey": "collection:all", "RecordKind": "Collection",
             "RecordJSON": '{"links":["https://example.gov.au/publication/two"]}'},
        ]

    def test_exact_identity_url_join_preserves_occurrences_without_promoting(self):
        result = reconcile(self.discovery, self.catalogue, "1" * 64, "2" * 64)
        self.assertEqual(result["exactIdentityURLLeadMatches"], 2)
        self.assertEqual(result["singlePublicationCandidates"], 1)
        self.assertEqual(result["unmatchedLeads"], 0)
        first, second = result["leads"]
        self.assertEqual(first["classification"], "one-publication-candidate-at-exact-url")
        self.assertEqual([x["recordKey"] for x in first["catalogueCandidates"]], ["cap:one", "pub:one"])
        self.assertEqual(first["occurrences"], self.discovery["leads"][0]["occurrences"])
        self.assertEqual(second["classification"], "edition-candidate-only-at-exact-url")
        self.assertFalse(result["publicationIdentityAssigned"])
        self.assertEqual(result["catalogueWrites"], 0)

    def test_duplicate_publication_candidates_are_reported_as_conflict(self):
        self.catalogue.append({"RecordKey": "pub:one-alias", "RecordKind": "Publication",
                               "PublicationKey": "pub:one-alias",
                               "OfficialURL": "https://example.gov.au/publication/one"})
        result = reconcile(self.discovery, self.catalogue, "1" * 64, "2" * 64)
        self.assertEqual(result["multiplePublicationIdentityConflicts"], 1)
        self.assertEqual(result["leads"][0]["classification"],
                         "multiple-publication-identities-at-exact-url")

    def test_promotion_flags_must_remain_false(self):
        self.discovery["editionInferred"] = True
        with self.assertRaises(ValueError):
            reconcile(self.discovery, self.catalogue, "1" * 64, "2" * 64)


if __name__ == "__main__":
    unittest.main()
