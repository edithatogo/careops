"""Unit tests for build_bibliometrics_star_schema."""
# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_bibliometrics_star_schema import (  # noqa: E402
    ALL_17_SOURCES,
    ALL_25_SOURCES,
    TABLE_NAMES,
    ZERO_KEY_ADDED_SOURCES,
    build_star_schema,
    classify_strategic_priority,
    filter_chhhs_attributed_awards,
    main,
    summarize_source_coverage,
)


def _sample_inputs() -> dict:
    return {
        "clinical_services": [
            {
                "District": "CHHHS",
                "SiteKey": "CAIRNS",
                "SiteName": "Cairns Hospital",
                "ServiceCode": "INF-TROP",
                "ServiceName": "Infectious Diseases & Tropical Health",
            },
            {
                "District": "CHHHS",
                "SiteKey": "ATHERTON",
                "SiteName": "Atherton Hospital",
                "ServiceCode": "RUR-MED",
                "ServiceName": "Rural Generalist Medicine",
            },
        ],
        "researchers": [
            {
                "DisplayName": "Dr Jane Smith",
                "ORCID": "https://orcid.org/0000-0001-2345-6789",
                "District": "CHHHS",
                "SiteKey": "CAIRNS",
                "SiteName": "Cairns Hospital",
                "ServiceCode": "INF-TROP",
                "ServiceName": "Infectious Diseases & Tropical Health",
                "FirstPubYear": 2019,
            }
        ],
        "dora_records": [
            # Period 2019-2022: T_MOTOR1 + T_MOTOR2 (subfield SF_M) co-occur with each other AND with T_BASIC1 (SF_B)
            # T_NICHE1 + T_NICHE2 (subfield SF_N) co-occur strongly only with each other -> low centrality, high density
            # T_EMERG1 (subfield SF_E) appears alone -> low centrality, low density
            {
                "CanonicalKey": "PUB:2019-1",
                "PublicationYear": 2020,
                "CHHHSAffiliatedAuthors": "J. Smith; Dr Alex Taylor",
                "Authors": [
                    {
                        "AuthorName": "J. Smith",
                        "ORCID": "0000-0001-2345-6789",
                        "AuthorPosition": 1,
                        "Affiliation": "Cairns Hospital",
                    },
                    {
                        "AuthorName": "Prof External Only",
                        "ORCID": "0000-0009-9999-9999",
                        "AuthorPosition": 2,
                        "Affiliation": "University of Elsewhere",
                    },
                    {
                        "AuthorName": "Dr Alex Taylor",
                        "AuthorPosition": 3,
                        "Affiliation": "Atherton Hospital",
                        "District": "CHHHS",
                        "SiteKey": "ATHERTON",
                        "ServiceCode": "RUR-MED",
                    },
                ],
                "Topics": [
                    {"TopicId": "T_MOTOR1", "Domain": "Health", "Field": "Medicine", "Subfield": "SF_M", "TopicName": "Melioidosis sepsis", "Weight": 0.6, "IsPrimary": True},
                    {"TopicId": "T_MOTOR2", "Domain": "Health", "Field": "Medicine", "Subfield": "SF_M", "TopicName": "Antimicrobial stewardship", "Weight": 0.3, "IsPrimary": False},
                    {"TopicId": "T_BASIC1", "Domain": "Health", "Field": "Systems", "Subfield": "SF_B", "TopicName": "Emergency department patient flow", "Weight": 0.1, "IsPrimary": False},
                ],
                "Organizations": [
                    {"RORId": "https://ror.org/01ej9dk98", "OrgName": "James Cook University", "CountryCode": "AU"},
                    {"RORId": "https://ror.org/052gg0110", "OrgName": "University of Oxford", "CountryCode": "GB"},
                ],
                "CitationYears": [
                    {"CitationYear": 2021, "CitationCount": 12, "FWCI": 2.4, "IsTop10Pct": True},
                ],
            },
            {
                "CanonicalKey": "PUB:2019-2",
                "PublicationYear": 2021,
                "CHHHSAffiliatedAuthors": "Dr Jane Smith",
                "Topics": [
                    {"TopicId": "T_MOTOR1", "Domain": "Health", "Field": "Medicine", "Subfield": "SF_M", "TopicName": "Melioidosis sepsis", "Weight": 0.5, "IsPrimary": True},
                    {"TopicId": "T_MOTOR2", "Domain": "Health", "Field": "Medicine", "Subfield": "SF_M", "TopicName": "Antimicrobial stewardship", "Weight": 0.3, "IsPrimary": False},
                    {"TopicId": "T_BASIC1", "Domain": "Health", "Field": "Systems", "Subfield": "SF_B", "TopicName": "Emergency department patient flow", "Weight": 0.2, "IsPrimary": False},
                ],
            },
            {
                "CanonicalKey": "PUB:2019-3",
                "PublicationYear": 2021,
                "CHHHSAffiliatedAuthors": "Dr Alex Taylor",
                "Topics": [
                    {"TopicId": "T_BASIC1", "Domain": "Health", "Field": "Systems", "Subfield": "SF_B", "TopicName": "Emergency department patient flow", "Weight": 0.5, "IsPrimary": True},
                    {"TopicId": "T_MOTOR1", "Domain": "Health", "Field": "Medicine", "Subfield": "SF_M", "TopicName": "Melioidosis sepsis", "Weight": 0.5, "IsPrimary": False},
                ],
            },
            {
                "CanonicalKey": "PUB:2019-4",
                "PublicationYear": 2022,
                "CHHHSAffiliatedAuthors": "Dr Jane Smith",
                "Topics": [
                    {"TopicId": "T_NICHE1", "Domain": "Health", "Field": "Equity", "Subfield": "SF_N", "TopicName": "First Nations yarning circles", "Weight": 0.5, "IsPrimary": True},
                    {"TopicId": "T_NICHE2", "Domain": "Health", "Field": "Equity", "Subfield": "SF_N", "TopicName": "Aboriginal cultural safety", "Weight": 0.5, "IsPrimary": False},
                ],
            },
            {
                "CanonicalKey": "PUB:2019-5",
                "PublicationYear": 2022,
                "CHHHSAffiliatedAuthors": "Dr Jane Smith",
                "Topics": [
                    {"TopicId": "T_EMERG1", "Domain": "Health", "Field": "Rural", "Subfield": "SF_E", "TopicName": "Telehealth retrieval", "Weight": 1.0, "IsPrimary": True},
                ],
            },
            # Period 2023-2026: T_EMERG1 becomes Motor with T_TRIAL1
            {
                "CanonicalKey": "PUB:2024-1",
                "PublicationYear": 2024,
                "CHHHSAffiliatedAuthors": "Dr Jane Smith",
                "Topics": [
                    {"TopicId": "T_EMERG1", "Domain": "Health", "Field": "Rural", "Subfield": "SF_R", "TopicName": "Telehealth retrieval", "Weight": 0.6, "IsPrimary": True},
                    {"TopicId": "T_TRIAL1", "Domain": "Health", "Field": "Clinical", "Subfield": "SF_R", "TopicName": "Randomised clinical trial sepsis", "Weight": 0.4, "IsPrimary": False},
                ],
            },
        ],
        "grants": [
            {
                "OpportunityKey": "OPP:OPEN-1",
                "Title": "Tropical Health Innovation Grant",
                "Funder": "NHMRC",
                "CHHHSRelevance": "High",
                "ReviewStatus": "Needs Review",
                "Deadline": "2026-06-15",
                "IsCHHHSAttributed": True,
            },
            {
                "OpportunityKey": "OPP:SOON-1",
                "Title": "Rural Telehealth Implementation",
                "Funder": "MRFF",
                "CHHHSRelevance": "High",
                "ReviewStatus": "Needs Review",
                "Deadline": "2026-05-10",
                "AttributedOrg": "Cairns and Hinterland Hospital and Health Service",
            },
            {
                "OpportunityKey": "OPP:CLOSED-1",
                "Title": "Expired Clinical Grant",
                "Funder": "ARC",
                "CHHHSRelevance": "Medium",
                "ReviewStatus": "Needs Review",
                "Deadline": "2026-04-01",
                "IsCHHHSAttributed": False,
            },
            {
                "OpportunityKey": "OPP:OOS-1",
                "Title": "Metropolitan Biotech Only",
                "Funder": "Industry",
                "CHHHSRelevance": "Out of Scope",
                "ReviewStatus": "Needs Review",
                "Deadline": "2026-07-01",
                "IsCHHHSAttributed": False,
            },
        ],
        "sources": [
            {
                "SourceName": "OpenAlex",
                "LastCommittedUTC": "2026-04-28T10:00:00Z",
                "RowCount": 420,
                "PreviousRowCount": 400,
            },
            {
                "SourceName": "DORA",
                "LastCommittedUTC": "2026-04-01T10:00:00Z",
                "RowCount": 180,
                "PreviousRowCount": 180,
            },
            {
                "SourceName": "GrantConnect",
                "LastCommittedUTC": "2026-04-29T00:00:00Z",
                "RowCount": 0,
                "PreviousRowCount": 25,
                "Error": "HTTP 403",
            },
        ],
    }


class TestBuildBibliometricsStarSchema(unittest.TestCase):
    def test_emits_all_fifteen_tables(self) -> None:
        tables = build_star_schema(_sample_inputs(), reference_date="2026-04-30")
        self.assertEqual(set(tables.keys()), set(TABLE_NAMES))
        self.assertEqual(len(tables), 15)
        for name in (
            "FactSourcePresence",
            "FactMultiSourceCitations",
            "BridgeCoAuthorship",
            "BridgeOutputGrantTrial",
            "FactClinicalTranslation",
        ):
            self.assertIn(name, tables)

    def test_callon_quadrants_across_two_periods(self) -> None:
        tables = build_star_schema(_sample_inputs(), reference_date="2026-04-30")
        dim_topic = tables["DimTopic"]
        periods = {r["Period"] for r in dim_topic}
        self.assertEqual(periods, {"2019-2022", "2023-2026"})

        by_period_topic = {(r["Period"], r["TopicId"]): r for r in dim_topic}
        self.assertEqual(by_period_topic[("2019-2022", "T_MOTOR1")]["Quadrant"], "Motor")
        self.assertEqual(by_period_topic[("2019-2022", "T_NICHE1")]["Quadrant"], "Niche")
        self.assertEqual(by_period_topic[("2019-2022", "T_BASIC1")]["Quadrant"], "Basic")
        self.assertEqual(by_period_topic[("2019-2022", "T_EMERG1")]["Quadrant"], "Emerging or Declining")
        # In 2023-2026, T_EMERG1 co-occurs in SF_R and shifts quadrant
        self.assertEqual(by_period_topic[("2023-2026", "T_EMERG1")]["Quadrant"], "Motor")

    def test_researcher_disambiguation_and_fractional_weights(self) -> None:
        tables = build_star_schema(_sample_inputs(), reference_date="2026-04-30")
        researchers = tables["DimResearcher"]
        names = [r["DisplayName"] for r in researchers]
        # J. Smith merged via ORCID with Dr Jane Smith; Prof External Only dropped
        self.assertEqual(len(researchers), 2)
        self.assertIn("Dr Jane Smith", names)
        self.assertIn("Dr Alex Taylor", names)
        self.assertNotIn("Prof External Only", names)

        bridges = tables["BridgePublicationResearcher"]
        pub1_weights = [r["FractionalWeight"] for r in bridges if r["CanonicalKey"] == "PUB:2019-1"]
        self.assertEqual(len(pub1_weights), 2)
        self.assertAlmostEqual(sum(pub1_weights), 1.0, places=6)

    def test_strategic_priority_tagging_all_five_priorities(self) -> None:
        self.assertEqual(classify_strategic_priority("First Nations yarning circles"), "First Nations Health")
        self.assertEqual(classify_strategic_priority("Telehealth retrieval in outback"), "Rural & Remote")
        self.assertEqual(classify_strategic_priority("Melioidosis sepsis management"), "Tropical & Infectious Disease")
        self.assertEqual(classify_strategic_priority("Randomised clinical trial sepsis"), "Clinical Trials")
        self.assertEqual(classify_strategic_priority("Emergency department patient flow"), "Health Services")
        self.assertEqual(classify_strategic_priority("Cardiology echocardiography"), "General Clinical")

    def test_funding_triage_and_chhhs_attribution(self) -> None:
        tables = build_star_schema(_sample_inputs(), reference_date="2026-04-30")
        grants = {r["OpportunityKey"]: r for r in tables["GrantsTriaged"]}
        self.assertEqual(grants["OPP:OPEN-1"]["TriageStatus"], "Eligible Open")
        self.assertEqual(grants["OPP:SOON-1"]["TriageStatus"], "Closing Soon")
        self.assertEqual(grants["OPP:CLOSED-1"]["TriageStatus"], "Closed")
        self.assertEqual(grants["OPP:OOS-1"]["TriageStatus"], "Out of Scope")

        attributed = filter_chhhs_attributed_awards(tables["GrantsTriaged"])
        self.assertEqual([r["OpportunityKey"] for r in attributed], ["OPP:OPEN-1", "OPP:SOON-1"])

    def test_source_freshness_sla(self) -> None:
        tables = build_star_schema(_sample_inputs(), reference_date="2026-04-30")
        sla = {r["SourceName"]: r for r in tables["SourceFreshnessSLA"]}
        self.assertEqual(sla["OpenAlex"]["Status"], "Healthy")
        self.assertEqual(sla["OpenAlex"]["DeltaPct"], 5.0)
        self.assertEqual(sla["DORA"]["Status"], "Stale")
        self.assertEqual(sla["GrantConnect"]["Status"], "Blocked")

    def test_deterministic_json_and_sha256_manifest_parity(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            in_dir = tmp_path / "in"
            out_a = tmp_path / "out_a"
            out_b = tmp_path / "out_b"
            in_dir.mkdir()
            (in_dir / "inputs.json").write_text(json.dumps(_sample_inputs()), encoding="utf-8")

            self.assertEqual(main(["--input-dir", str(in_dir), "--output-dir", str(out_a), "--reference-date", "2026-04-30"]), 0)
            self.assertEqual(main(["--input-dir", str(in_dir), "--output-dir", str(out_b), "--reference-date", "2026-04-30"]), 0)

            manifest_a = json.loads((out_a / "manifest.json").read_text(encoding="utf-8"))
            manifest_b = json.loads((out_b / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest_a, manifest_b)
            self.assertEqual(set(manifest_a["tables"].keys()), set(TABLE_NAMES))
            for name in TABLE_NAMES:
                self.assertEqual(
                    (out_a / f"{name}.json").read_bytes(),
                    (out_b / f"{name}.json").read_bytes(),
                )

    def test_all_17_sources_presence_and_uniqueness(self) -> None:
        self.assertEqual(len(ALL_17_SOURCES), 17)
        inputs = _sample_inputs()
        inputs["source_presence"] = [
            {
                "EntityType": "Publication",
                "CanonicalKey": "PUB:SHARED",
                "SourceName": "dora",
                "SourceNativeId": "DORA-1",
                "FoundFlag": True,
                "FirstObservedUTC": "2026-01-01T00:00:00Z",
                "LastVerifiedUTC": "2026-04-30T00:00:00Z",
                "FieldsContributed": ["Title", "DOI"],
            },
            {
                "EntityType": "Publication",
                "CanonicalKey": "PUB:SHARED",
                "SourceName": "openalex",
                "SourceNativeId": "W123",
                "FoundFlag": True,
                "FieldsContributed": "Topics,Citations",
            },
            {
                "EntityType": "Publication",
                "CanonicalKey": "PUB:UNIQUE-PM",
                "SourceName": "PubMed",
                "SourceNativeId": "PMID:999",
                "FoundFlag": True,
            },
            {
                "EntityType": "Grant",
                "CanonicalKey": "GRT:1",
                "SourceName": "clinicaltrials",
                "SourceNativeId": "NCT00000001",
                "FoundFlag": True,
            },
        ]
        tables = build_star_schema(inputs, reference_date="2026-04-30")
        presence = tables["FactSourcePresence"]
        by_key_src = {(r["CanonicalKey"], r["SourceName"]): r for r in presence}

        self.assertEqual(by_key_src[("PUB:SHARED", "DoRA")]["IsUniqueToSource"], False)
        self.assertEqual(by_key_src[("PUB:SHARED", "OpenAlex")]["IsUniqueToSource"], False)
        self.assertEqual(by_key_src[("PUB:UNIQUE-PM", "PubMed")]["IsUniqueToSource"], True)
        self.assertEqual(by_key_src[("GRT:1", "ClinicalTrials.gov")]["IsUniqueToSource"], True)

        with self.assertRaises(ValueError):
            build_star_schema(
                {"source_presence": [{"CanonicalKey": "X", "SourceName": "UnknownSource"}]},
                reference_date="2026-04-30",
            )

    def test_summarize_source_coverage_dora_gap_and_pairwise_overlap(self) -> None:
        inputs = {
            "source_presence": [
                {"EntityType": "Publication", "CanonicalKey": "P1", "SourceName": "DoRA", "FoundFlag": True},
                {"EntityType": "Publication", "CanonicalKey": "P1", "SourceName": "OpenAlex", "FoundFlag": True},
                {"EntityType": "Publication", "CanonicalKey": "P2", "SourceName": "OpenAlex", "FoundFlag": True},
                {"EntityType": "Publication", "CanonicalKey": "P2", "SourceName": "PubMed", "FoundFlag": True},
                {"EntityType": "Publication", "CanonicalKey": "P3", "SourceName": "Europe PMC", "FoundFlag": True},
                {"EntityType": "Publication", "CanonicalKey": "P4", "SourceName": "Crossref", "FoundFlag": False},
            ]
        }
        tables = build_star_schema(inputs, reference_date="2026-04-30")
        summary = summarize_source_coverage(tables["FactSourcePresence"])
        self.assertEqual(summary["dora_gap_count"], 2)  # P2 and P3 absent from DoRA
        self.assertEqual(summary["source_counts"], {"DoRA": 1, "Europe PMC": 1, "OpenAlex": 2, "PubMed": 1})
        self.assertEqual(summary["unique_to_source_counts"], {"Europe PMC": 1})
        self.assertEqual(summary["pairwise_overlap"]["OpenAlex"]["DoRA"], 1)
        self.assertEqual(summary["pairwise_overlap"]["OpenAlex"]["PubMed"], 1)
        self.assertEqual(summary["pairwise_overlap"]["PubMed"]["OpenAlex"], 1)

    def test_lowercase_openalex_topics_populate_dim_topic_and_quadrants(self) -> None:
        inputs = {
            "publications": [
                {
                    "CanonicalKey": "OA:1",
                    "PublicationYear": 2024,
                    "topics": [
                        {
                            "id": "https://openalex.org/T1",
                            "display_name": "Melioidosis sepsis",
                            "domain": {"display_name": "Health Sciences"},
                            "field": {"display_name": "Medicine"},
                            "subfield": {"display_name": "Infectious Diseases"},
                            "score": 0.91,
                        },
                        {
                            "id": "https://openalex.org/T2",
                            "display_name": "Rural telehealth",
                            "domain": {"display_name": "Health Sciences"},
                            "field": {"display_name": "Health Professions"},
                            "subfield": {"display_name": "Public Health"},
                            "score": 0.42,
                        },
                    ],
                }
            ]
        }
        tables = build_star_schema(inputs, reference_date="2026-04-30")
        dim_topic = tables["DimTopic"]
        self.assertEqual(len(dim_topic), 2)
        by_id = {r["TopicId"]: r for r in dim_topic}
        self.assertEqual(by_id["https://openalex.org/T1"]["TopicName"], "Melioidosis sepsis")
        self.assertEqual(by_id["https://openalex.org/T1"]["Subfield"], "Infectious Diseases")
        self.assertEqual(by_id["https://openalex.org/T1"]["StrategicPriorityTag"], "Tropical & Infectious Disease")
        self.assertIn(by_id["https://openalex.org/T1"]["Quadrant"], {"Motor", "Niche", "Basic", "Emerging or Declining"})
        self.assertEqual(len(tables["BridgePublicationTopic"]), 2)

    def test_multi_source_citations_co_authorship_scopes_and_grant_trial_links(self) -> None:
        inputs = _sample_inputs()
        inputs["researchers"].append({
            "DisplayName": "Dr Sam Lee",
            "ORCID": "0000-0002-1111-2222",
            "District": "CHHHS",
            "SiteKey": "CAIRNS",
            "SiteName": "Cairns Hospital",
            "ServiceCode": "RUR-MED",
            "ServiceName": "Rural Generalist Medicine",
        })
        inputs["dora_records"][0]["Authors"] = [
            {"AuthorName": "J. Smith", "ORCID": "0000-0001-2345-6789", "AuthorPosition": 1, "Affiliation": "Cairns Hospital"},
            {"AuthorName": "Dr Sam Lee", "ORCID": "0000-0002-1111-2222", "AuthorPosition": 2, "Affiliation": "Cairns Hospital"},
            {"AuthorName": "Dr Alex Taylor", "AuthorPosition": 3, "Affiliation": "Atherton Hospital", "District": "CHHHS", "SiteKey": "ATHERTON", "ServiceCode": "RUR-MED"},
            {"AuthorName": "Prof Domestic", "AuthorPosition": 4, "CountryCode": "AU", "RORId": "https://ror.org/01ej9dk98"},
            {"AuthorName": "Prof Overseas", "AuthorPosition": 5, "CountryCode": "GB", "RORId": "https://ror.org/052gg0110"},
        ]
        inputs["dora_records"][0]["MultiSourceCitations"] = [
            {"SourceName": "OpenAlex", "CitationCount": 14, "RetrievedUTC": "2026-04-30T00:00:00Z"},
            {"SourceName": "Semantic Scholar", "CitationCount": 16, "RetrievedUTC": "2026-04-30T00:00:00Z"},
            {"SourceName": "Crossref", "CitationCount": 12, "RetrievedUTC": "2026-04-30T00:00:00Z"},
            {"SourceName": "OpenCitations", "CitationCount": 10, "RetrievedUTC": "2026-04-30T00:00:00Z"},
        ]
        inputs["dora_records"][0]["Grants"] = [
            {"GrantId": "NHMRC-2020-1", "Funder": "NHMRC", "LinkSource": "OpenAlex"},
        ]
        inputs["dora_records"][0]["ClinicalTrials"] = [
            {"NCTId": "NCT01234567", "Registry": "ClinicalTrials.gov", "LinkSource": "PubMed"},
        ]
        inputs["dora_records"][0]["Datasets"] = [
            {"DatasetId": "10.5281/zenodo.12345", "Repository": "Zenodo", "LinkSource": "DataCite"},
        ]

        tables = build_star_schema(inputs, reference_date="2026-04-30")

        citations = tables["FactMultiSourceCitations"]
        self.assertEqual(len(citations), 4)
        self.assertEqual({r["SourceName"] for r in citations}, {"OpenAlex", "Semantic Scholar", "Crossref", "OpenCitations"})

        co_auth = tables["BridgeCoAuthorship"]
        scopes = {r["CollaborationScope"] for r in co_auth}
        self.assertEqual(
            scopes,
            {"Internal Cross-Site", "Internal Cross-Service", "External Australian", "International"},
        )

        links = tables["BridgeOutputGrantTrial"]
        self.assertEqual(len(links), 3)
        self.assertEqual({r["LinkedEntityType"] for r in links}, {"Grant", "ClinicalTrial", "Dataset"})

    def test_all_25_sources_normalization_and_presence(self) -> None:
        self.assertEqual(len(ALL_17_SOURCES), 17)
        self.assertEqual(len(ZERO_KEY_ADDED_SOURCES), 8)
        self.assertEqual(len(ALL_25_SOURCES), 25)
        self.assertEqual(ALL_25_SOURCES, ALL_17_SOURCES + ZERO_KEY_ADDED_SOURCES)

        alias_cases = [
            ("icite", "NIH iCite"),
            ("biorxiv", "bioRxiv/medRxiv"),
            ("medrxiv", "bioRxiv/medRxiv"),
            ("orcid", "ORCID"),
            ("unpaywall", "Unpaywall"),
            ("anzctr", "ANZCTR"),
            ("zenodo", "Zenodo"),
            ("doaj", "DOAJ"),
            ("openaire", "OpenAIRE"),
        ]
        inputs = {
            "source_presence": [
                {
                    "EntityType": "Publication",
                    "CanonicalKey": f"PUB:{idx}",
                    "SourceName": raw,
                    "FoundFlag": True,
                }
                for idx, (raw, _) in enumerate(alias_cases)
            ]
        }
        tables = build_star_schema(inputs, reference_date="2026-04-30")
        by_key = {r["CanonicalKey"]: r["SourceName"] for r in tables["FactSourcePresence"]}
        for idx, (_, expected) in enumerate(alias_cases):
            self.assertEqual(by_key[f"PUB:{idx}"], expected)

    def test_fact_clinical_translation_and_icite_citations(self) -> None:
        inputs = {
            "clinical_translation": [
                {
                    "CanonicalKey": "PUB:2024-1",
                    "PMID": "12345678",
                    "RCR": 2.34567,
                    "APT": 0.75,
                    "IsClinical": True,
                    "CitedByClinicalCount": 4,
                    "HumanScore": 0.8,
                    "AnimalScore": 0.1,
                    "MolecularScore": 0.1,
                    "OAStatus": "gold",
                }
            ],
            "multi_source_citations": [
                {"CanonicalKey": "PUB:2024-1", "SourceName": "icite", "CitationCount": 19, "RetrievedUTC": "2026-04-30T00:00:00Z"},
            ],
        }
        tables = build_star_schema(inputs, reference_date="2026-04-30")
        ct = tables["FactClinicalTranslation"]
        self.assertEqual(len(ct), 1)
        self.assertEqual(
            set(ct[0].keys()),
            {
                "CanonicalKey",
                "PMID",
                "RCR",
                "APT",
                "IsClinical",
                "CitedByClinicalCount",
                "HumanScore",
                "AnimalScore",
                "MolecularScore",
                "OAStatus",
            },
        )
        self.assertEqual(ct[0]["PMID"], "12345678")
        self.assertEqual(ct[0]["RCR"], 2.3457)
        self.assertEqual(ct[0]["APT"], 0.75)
        self.assertTrue(ct[0]["IsClinical"])
        self.assertEqual(ct[0]["CitedByClinicalCount"], 4)
        self.assertEqual(ct[0]["OAStatus"], "gold")

        # Also accepts icite_records alias
        tables_alias = build_star_schema(
            {"icite_records": [{"PMID": "87654321", "RCR": 1.2, "APT": 0.5, "IsClinical": False}]},
            reference_date="2026-04-30",
        )
        self.assertEqual(tables_alias["FactClinicalTranslation"][0]["CanonicalKey"], "PMID:87654321")
        self.assertEqual(tables["FactMultiSourceCitations"][0]["SourceName"], "NIH iCite")


if __name__ == "__main__":
    unittest.main()
