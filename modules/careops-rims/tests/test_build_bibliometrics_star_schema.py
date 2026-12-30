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
    TABLE_NAMES,
    build_star_schema,
    classify_strategic_priority,
    filter_chhhs_attributed_awards,
    main,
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
    def test_emits_all_ten_tables(self) -> None:
        tables = build_star_schema(_sample_inputs(), reference_date="2026-04-30")
        self.assertEqual(set(tables.keys()), set(TABLE_NAMES))
        self.assertEqual(len(tables), 10)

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


if __name__ == "__main__":
    unittest.main()
