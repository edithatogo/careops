#!/usr/bin/env python3
"""Build and validate a native Power BI Pro pyBibX & DAX bibliometrics overlay."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PLACEHOLDER_SITE_URL = "https://example.sharepoint.com/sites/rims"
PLACEHOLDER_FOLDER_PATH = "/Shared Documents/CareOps RIMS/02 Snapshots"

PBIR_DEF_SCHEMA = (
    "https://developer.microsoft.com/json-schemas/fabric/item/report/"
    "definitionProperties/2.0.0/schema.json"
)
PBIR_REPORT_SCHEMA = (
    "https://developer.microsoft.com/json-schemas/fabric/item/report/"
    "definition/report/3.0.0/schema.json"
)
PBIR_PAGES_SCHEMA = (
    "https://developer.microsoft.com/json-schemas/fabric/item/report/"
    "definition/pagesMetadata/1.0.0/schema.json"
)
PBIR_PAGE_SCHEMA = (
    "https://developer.microsoft.com/json-schemas/fabric/item/report/"
    "definition/page/2.0.0/schema.json"
)
PBIR_VISUAL_SCHEMA = (
    "https://developer.microsoft.com/json-schemas/fabric/item/report/"
    "definition/visualContainer/2.4.0/schema.json"
)
PBIR_MOBILE_SCHEMA = (
    "https://developer.microsoft.com/json-schemas/fabric/item/report/"
    "definition/pageMobileLayout/1.0.0/schema.json"
)

CANVAS_WIDTH = 1280
CANVAS_HEIGHT = 720
MOBILE_WIDTH = 320

SNAPSHOT_TABLES: list[dict[str, object]] = [
    {
        "name": "DimClinicalService",
        "snapshot": "dim_clinical_service.json",
        "columns": [
            ("ServiceKey", "string", True),
            ("District", "string", False),
            ("Site", "string", False),
            ("Service", "string", False),
            ("StrategicPriorityTag", "string", False),
        ],
    },
    {
        "name": "DimResearcher",
        "snapshot": "dim_researcher.json",
        "columns": [
            ("ResearcherKey", "string", True),
            ("DisplayName", "string", False),
            ("ORCID", "string", False),
            ("ServiceKey", "string", False),
            ("CareerStartYear", "int64", False),
            ("IsActive", "boolean", False),
        ],
    },
    {
        "name": "BridgePublicationResearcher",
        "snapshot": "bridge_publication_researcher.json",
        "columns": [
            ("PublicationKey", "string", False),
            ("ResearcherKey", "string", False),
            ("AuthorShare", "double", False),
            ("IsDORACaptured", "boolean", False),
            ("IsClinicalTrial", "boolean", False),
            ("IsEvidenceSynthesis", "boolean", False),
            ("IsOpenAccess", "boolean", False),
            ("PublicationYear", "int64", False),
            ("PublicationUrl", "string", False),
        ],
    },
    {
        "name": "DimTopic",
        "snapshot": "dim_topic.json",
        "columns": [
            ("TopicKey", "string", True),
            ("ThemeName", "string", False),
            ("Period", "string", False),
            ("CallonCentrality", "double", False),
            ("CallonDensity", "double", False),
            ("ThemeRank", "int64", False),
            ("StrategicPriorityTag", "string", False),
        ],
    },
    {
        "name": "BridgePublicationTopic",
        "snapshot": "bridge_publication_topic.json",
        "columns": [
            ("PublicationKey", "string", False),
            ("TopicKey", "string", False),
            ("TopicWeight", "double", False),
        ],
    },
    {
        "name": "FactPublicationCitationYear",
        "snapshot": "fact_publication_citation_year.json",
        "columns": [
            ("PublicationKey", "string", False),
            ("PublicationYear", "int64", False),
            ("CitationCount", "int64", False),
            ("FWCI", "double", False),
            ("IsTop10Percent", "boolean", False),
            ("IsFunded", "boolean", False),
            ("ServiceKey", "string", False),
        ],
    },
    {
        "name": "DimCollaboratorOrg",
        "snapshot": "dim_collaborator_org.json",
        "columns": [
            ("OrgKey", "string", True),
            ("RORId", "string", False),
            ("OrgName", "string", False),
            ("Country", "string", False),
            ("Latitude", "double", False),
            ("Longitude", "double", False),
        ],
    },
    {
        "name": "BridgePublicationOrg",
        "snapshot": "bridge_publication_org.json",
        "columns": [
            ("PublicationKey", "string", False),
            ("OrgKey", "string", False),
            ("CollaborationRole", "string", False),
        ],
    },
    {
        "name": "GrantsTriaged",
        "snapshot": "grants_triaged.json",
        "columns": [
            ("GrantKey", "string", True),
            ("Title", "string", False),
            ("Funder", "string", False),
            ("ServiceKey", "string", False),
            ("ResearcherKey", "string", False),
            ("Status", "string", False),
            ("IsEligible", "boolean", False),
            ("CloseDate", "dateTime", False),
            ("DaysToClose", "int64", False),
            ("IsCHHHSAttributed", "boolean", False),
            ("AwardAmountAUD", "double", False),
        ],
    },
    {
        "name": "SourceFreshnessSLA",
        "snapshot": "source_freshness_sla.json",
        "columns": [
            ("SourceName", "string", True),
            ("LastRefreshedUtc", "dateTime", False),
            ("SLATargetHours", "int64", False),
            ("AgeHours", "double", False),
            ("SLAStatus", "string", False),
        ],
    },
    {
        "name": "FactSourcePresence",
        "snapshot": "fact_source_presence.json",
        "columns": [
            ("EntityType", "string", False),
            ("CanonicalKey", "string", False),
            ("SourceName", "string", False),
            ("SourceNativeId", "string", False),
            ("FoundFlag", "boolean", False),
            ("IsUniqueToSource", "boolean", False),
            ("FirstObservedUTC", "dateTime", False),
            ("LastVerifiedUTC", "dateTime", False),
            ("FieldsContributed", "string", False),
        ],
    },
    {
        "name": "FactMultiSourceCitations",
        "snapshot": "fact_multi_source_citations.json",
        "columns": [
            ("CanonicalKey", "string", False),
            ("SourceName", "string", False),
            ("CitationCount", "int64", False),
            ("RetrievedUTC", "dateTime", False),
        ],
    },
    {
        "name": "BridgeCoAuthorship",
        "snapshot": "bridge_co_authorship.json",
        "columns": [
            ("CHHHSResearcherKey", "string", False),
            ("CollaboratorName", "string", False),
            ("CollaboratorORCID", "string", False),
            ("CollaboratorOrgROR", "string", False),
            ("CollaborationScope", "string", False),
            ("Year", "int64", False),
            ("CoAuthoredPapers", "int64", False),
        ],
    },
    {
        "name": "BridgeOutputGrantTrial",
        "snapshot": "bridge_output_grant_trial.json",
        "columns": [
            ("CanonicalKey", "string", False),
            ("LinkedEntityType", "string", False),
            ("LinkedId", "string", False),
            ("FunderOrRegistry", "string", False),
            ("LinkSource", "string", False),
        ],
    },
    {
        "name": "FactClinicalTranslation",
        "snapshot": "fact_clinical_translation.json",
        "columns": [
            ("CanonicalKey", "string", True),
            ("PMID", "string", False),
            ("RCR", "double", False),
            ("APT", "double", False),
            ("IsClinical", "boolean", False),
            ("CitedByClinicalCount", "int64", False),
            ("HumanScore", "double", False),
            ("AnimalScore", "double", False),
            ("MolecularScore", "double", False),
            ("OAStatus", "string", False),
        ],
    },
]

REQUIRED_TABLE_NAMES = [str(t["name"]) for t in SNAPSHOT_TABLES]

REQUIRED_ROLES: dict[str, str] = {
    "BoardExecutiveRole": (
        "role BoardExecutiveRole\n"
        "\tmodelPermission: read\n"
    ),
    "ServiceLeadRole": (
        "role ServiceLeadRole\n"
        "\tmodelPermission: read\n"
        "\n"
        "\ttablePermission DimClinicalService =\n"
        '\t\t[ServiceKey] IN VALUES(DimResearcher[ServiceKey]) || USERPRINCIPALNAME() = ""\n'
    ),
    "ResearcherRole": (
        "role ResearcherRole\n"
        "\tmodelPermission: read\n"
        "\n"
        "\ttablePermission DimResearcher =\n"
        "\t\t[ORCID] = USERPRINCIPALNAME()\n"
    ),
}

DAX_MEASURES: list[dict[str, str]] = [
    # Output
    {
        "name": "Publications",
        "formatString": "#,0",
        "expression": "DISTINCTCOUNT(FactPublicationCitationYear[PublicationKey])",
    },
    {
        "name": "Fractional Publications",
        "formatString": "#,0.00",
        "expression": "SUM(BridgePublicationResearcher[AuthorShare])",
    },
    {
        "name": "Active Researchers",
        "formatString": "#,0",
        "expression": "CALCULATE(DISTINCTCOUNT(DimResearcher[ResearcherKey]), DimResearcher[IsActive] = TRUE())",
    },
    {
        "name": "Publications per Researcher",
        "formatString": "0.00",
        "expression": "DIVIDE([Publications], [Active Researchers], 0)",
    },
    {
        "name": "DORA Capture %",
        "formatString": "0.0%",
        "expression": (
            "DIVIDE(\n"
            "    CALCULATE(DISTINCTCOUNT(BridgePublicationResearcher[PublicationKey]), BridgePublicationResearcher[IsDORACaptured] = TRUE()),\n"
            "    [Publications],\n"
            "    0\n"
            ")"
        ),
    },
    {
        "name": "Clinical Trial %",
        "formatString": "0.0%",
        "expression": (
            "DIVIDE(\n"
            "    CALCULATE(DISTINCTCOUNT(BridgePublicationResearcher[PublicationKey]), BridgePublicationResearcher[IsClinicalTrial] = TRUE()),\n"
            "    [Publications],\n"
            "    0\n"
            ")"
        ),
    },
    {
        "name": "Evidence Synthesis %",
        "formatString": "0.0%",
        "expression": (
            "DIVIDE(\n"
            "    CALCULATE(DISTINCTCOUNT(BridgePublicationResearcher[PublicationKey]), BridgePublicationResearcher[IsEvidenceSynthesis] = TRUE()),\n"
            "    [Publications],\n"
            "    0\n"
            ")"
        ),
    },
    {
        "name": "Open Access %",
        "formatString": "0.0%",
        "expression": (
            "DIVIDE(\n"
            "    CALCULATE(DISTINCTCOUNT(BridgePublicationResearcher[PublicationKey]), BridgePublicationResearcher[IsOpenAccess] = TRUE()),\n"
            "    [Publications],\n"
            "    0\n"
            ")"
        ),
    },
    # Citations & Impact
    {
        "name": "Total Citations",
        "formatString": "#,0",
        "expression": "SUM(FactPublicationCitationYear[CitationCount])",
    },
    {
        "name": "Citations per Paper",
        "formatString": "0.00",
        "expression": "DIVIDE([Total Citations], [Publications], 0)",
    },
    {
        "name": "Uncited %",
        "formatString": "0.0%",
        "expression": (
            "DIVIDE(\n"
            "    CALCULATE(DISTINCTCOUNT(FactPublicationCitationYear[PublicationKey]), FactPublicationCitationYear[CitationCount] = 0),\n"
            "    [Publications],\n"
            "    0\n"
            ")"
        ),
    },
    {
        "name": "Mean FWCI",
        "formatString": "0.00",
        "expression": "AVERAGE(FactPublicationCitationYear[FWCI])",
    },
    {
        "name": "Top 10% Cited Share (PPtop10)",
        "formatString": "0.0%",
        "expression": (
            "DIVIDE(\n"
            "    CALCULATE(DISTINCTCOUNT(FactPublicationCitationYear[PublicationKey]), FactPublicationCitationYear[IsTop10Percent] = TRUE()),\n"
            "    [Publications],\n"
            "    0\n"
            ")"
        ),
    },
    # Dynamic native DAX indices
    {
        "name": "h-index",
        "formatString": "#,0",
        "expression": (
            "VAR PubCites =\n"
            "    ADDCOLUMNS(\n"
            "        VALUES(FactPublicationCitationYear[PublicationKey]),\n"
            "        \"@Cites\", CALCULATE(SUM(FactPublicationCitationYear[CitationCount]))\n"
            "    )\n"
            "VAR Ranked =\n"
            "    ADDCOLUMNS(\n"
            "        PubCites,\n"
            "        \"@Rank\", RANKX(PubCites, [@Cites], , DESC, Dense)\n"
            "    )\n"
            "RETURN\n"
            "    COALESCE(MAXX(FILTER(Ranked, [@Cites] >= [@Rank]), [@Rank]), 0)"
        ),
    },
    {
        "name": "g-index",
        "formatString": "#,0",
        "expression": (
            "VAR PubCites =\n"
            "    ADDCOLUMNS(\n"
            "        VALUES(FactPublicationCitationYear[PublicationKey]),\n"
            "        \"@Cites\", CALCULATE(SUM(FactPublicationCitationYear[CitationCount]))\n"
            "    )\n"
            "VAR Ranked =\n"
            "    ADDCOLUMNS(\n"
            "        PubCites,\n"
            "        \"@Rank\", RANKX(PubCites, [@Cites], , DESC, Skip)\n"
            "    )\n"
            "VAR WithCum =\n"
            "    ADDCOLUMNS(\n"
            "        Ranked,\n"
            "        \"@CumCites\", VAR r = [@Rank] RETURN SUMX(FILTER(Ranked, [@Rank] <= r), [@Cites])\n"
            "    )\n"
            "RETURN\n"
            "    COALESCE(MAXX(FILTER(WithCum, [@CumCites] >= [@Rank] * [@Rank]), [@Rank]), 0)"
        ),
    },
    {
        "name": "i10-index",
        "formatString": "#,0",
        "expression": (
            "COUNTROWS(\n"
            "    FILTER(\n"
            "        ADDCOLUMNS(\n"
            "            VALUES(FactPublicationCitationYear[PublicationKey]),\n"
            "            \"@Cites\", CALCULATE(SUM(FactPublicationCitationYear[CitationCount]))\n"
            "        ),\n"
            "        [@Cites] >= 10\n"
            "    )\n"
            ")"
        ),
    },
    {
        "name": "m-quotient",
        "formatString": "0.00",
        "expression": (
            "VAR StartYear = MIN(DimResearcher[CareerStartYear])\n"
            "VAR YearsActive = MAX(1, YEAR(TODAY()) - StartYear + 1)\n"
            "RETURN\n"
            "    DIVIDE([h-index], YearsActive, 0)"
        ),
    },
    # Funding
    {
        "name": "Open Eligible Opportunities",
        "formatString": "#,0",
        "expression": (
            "CALCULATE(\n"
            "    DISTINCTCOUNT(GrantsTriaged[GrantKey]),\n"
            "    GrantsTriaged[Status] = \"Open\",\n"
            "    GrantsTriaged[IsEligible] = TRUE()\n"
            ")"
        ),
    },
    {
        "name": "Closing Within 30 Days",
        "formatString": "#,0",
        "expression": (
            "CALCULATE(\n"
            "    DISTINCTCOUNT(GrantsTriaged[GrantKey]),\n"
            "    GrantsTriaged[Status] = \"Open\",\n"
            "    GrantsTriaged[DaysToClose] >= 0,\n"
            "    GrantsTriaged[DaysToClose] <= 30\n"
            ")"
        ),
    },
    {
        "name": "CHHHS Attributed Awards",
        "formatString": "#,0",
        "expression": (
            "CALCULATE(\n"
            "    DISTINCTCOUNT(GrantsTriaged[GrantKey]),\n"
            "    GrantsTriaged[IsCHHHSAttributed] = TRUE()\n"
            ")"
        ),
    },
    {
        "name": "Funded Publications %",
        "formatString": "0.0%",
        "expression": (
            "DIVIDE(\n"
            "    CALCULATE(DISTINCTCOUNT(FactPublicationCitationYear[PublicationKey]), FactPublicationCitationYear[IsFunded] = TRUE()),\n"
            "    [Publications],\n"
            "    0\n"
            ")"
        ),
    },
    {
        "name": "Funding to Output Yield",
        "formatString": "0.000",
        "expression": (
            "VAR AwardAUD = CALCULATE(SUM(GrantsTriaged[AwardAmountAUD]), GrantsTriaged[IsCHHHSAttributed] = TRUE())\n"
            "RETURN\n"
            "    DIVIDE([Publications], DIVIDE(AwardAUD, 100000, 0), 0)"
        ),
    },
    # Governance
    {
        "name": "Small Cell Safe Count",
        "formatString": "#,0",
        "expression": "VAR n = [Publications] RETURN IF(n > 0 && n < 5, BLANK(), n)",
    },
    # Multi-source coverage (25 sources)
    {
        "name": "Sources Reporting Entity",
        "formatString": "#,0",
        "expression": (
            "CALCULATE(\n"
            "    DISTINCTCOUNT(FactSourcePresence[SourceName]),\n"
            "    FactSourcePresence[FoundFlag] = TRUE()\n"
            ")"
        ),
    },
    {
        "name": "Unique-to-Source Outputs",
        "formatString": "#,0",
        "expression": (
            "CALCULATE(\n"
            "    DISTINCTCOUNT(FactSourcePresence[CanonicalKey]),\n"
            "    FactSourcePresence[FoundFlag] = TRUE(),\n"
            "    FactSourcePresence[IsUniqueToSource] = TRUE()\n"
            ")"
        ),
    },
    {
        "name": "DoRA Repository Gap Count",
        "formatString": "#,0",
        "expression": (
            "VAR AllPubs =\n"
            "    CALCULATETABLE(\n"
            "        VALUES(FactSourcePresence[CanonicalKey]),\n"
            "        FactSourcePresence[EntityType] = \"Publication\",\n"
            "        FactSourcePresence[FoundFlag] = TRUE()\n"
            "    )\n"
            "VAR InDoRA =\n"
            "    CALCULATETABLE(\n"
            "        VALUES(FactSourcePresence[CanonicalKey]),\n"
            "        FactSourcePresence[EntityType] = \"Publication\",\n"
            "        FactSourcePresence[FoundFlag] = TRUE(),\n"
            "        FactSourcePresence[SourceName] = \"DoRA\"\n"
            "    )\n"
            "RETURN\n"
            "    COUNTROWS(EXCEPT(AllPubs, InDoRA))"
        ),
    },
    {
        "name": "DoRA Coverage %",
        "formatString": "0.0%",
        "expression": (
            "VAR TotalPubs =\n"
            "    CALCULATE(\n"
            "        DISTINCTCOUNT(FactSourcePresence[CanonicalKey]),\n"
            "        FactSourcePresence[EntityType] = \"Publication\",\n"
            "        FactSourcePresence[FoundFlag] = TRUE()\n"
            "    )\n"
            "VAR InDoRA =\n"
            "    CALCULATE(\n"
            "        DISTINCTCOUNT(FactSourcePresence[CanonicalKey]),\n"
            "        FactSourcePresence[EntityType] = \"Publication\",\n"
            "        FactSourcePresence[FoundFlag] = TRUE(),\n"
            "        FactSourcePresence[SourceName] = \"DoRA\"\n"
            "    )\n"
            "RETURN\n"
            "    DIVIDE(InDoRA, TotalPubs, 0)"
        ),
    },
    {
        "name": "Citation Consensus (Max)",
        "formatString": "#,0",
        "expression": "MAX(FactMultiSourceCitations[CitationCount])",
    },
    {
        "name": "Citation Consensus (Median)",
        "formatString": "#,0.0",
        "expression": "MEDIAN(FactMultiSourceCitations[CitationCount])",
    },
    {
        "name": "External Collaboration %",
        "formatString": "0.0%",
        "expression": (
            "VAR TotalPairs = SUM(BridgeCoAuthorship[CoAuthoredPapers])\n"
            "VAR ExternalPairs =\n"
            "    CALCULATE(\n"
            "        SUM(BridgeCoAuthorship[CoAuthoredPapers]),\n"
            "        BridgeCoAuthorship[CollaborationScope] IN {\"External Australian\", \"International\"}\n"
            "    )\n"
            "RETURN\n"
            "    DIVIDE(ExternalPairs, TotalPairs, 0)"
        ),
    },
    {
        "name": "International Collaboration %",
        "formatString": "0.0%",
        "expression": (
            "VAR TotalPairs = SUM(BridgeCoAuthorship[CoAuthoredPapers])\n"
            "VAR IntlPairs =\n"
            "    CALCULATE(\n"
            "        SUM(BridgeCoAuthorship[CoAuthoredPapers]),\n"
            "        BridgeCoAuthorship[CollaborationScope] = \"International\"\n"
            "    )\n"
            "RETURN\n"
            "    DIVIDE(IntlPairs, TotalPairs, 0)"
        ),
    },
    {
        "name": "Outputs Linked to Grants %",
        "formatString": "0.0%",
        "expression": (
            "VAR GrantLinked =\n"
            "    CALCULATE(\n"
            "        DISTINCTCOUNT(BridgeOutputGrantTrial[CanonicalKey]),\n"
            "        BridgeOutputGrantTrial[LinkedEntityType] = \"Grant\"\n"
            "    )\n"
            "RETURN\n"
            "    DIVIDE(GrantLinked, [Publications], 0)"
        ),
    },
    {
        "name": "Outputs Linked to Trials or Datasets",
        "formatString": "#,0",
        "expression": (
            "CALCULATE(\n"
            "    DISTINCTCOUNT(BridgeOutputGrantTrial[CanonicalKey]),\n"
            "    BridgeOutputGrantTrial[LinkedEntityType] IN {\"ClinicalTrial\", \"Dataset\"}\n"
            ")"
        ),
    },
    # NIH iCite translational clinical impact
    {
        "name": "Mean RCR",
        "formatString": "0.00",
        "expression": "AVERAGE(FactClinicalTranslation[RCR])",
    },
    {
        "name": "Clinical Research %",
        "formatString": "0.0%",
        "expression": (
            "DIVIDE(\n"
            "    CALCULATE(DISTINCTCOUNT(FactClinicalTranslation[CanonicalKey]), FactClinicalTranslation[IsClinical] = TRUE()),\n"
            "    DISTINCTCOUNT(FactClinicalTranslation[CanonicalKey]),\n"
            "    0\n"
            ")"
        ),
    },
    {
        "name": "Cited by Clinical Trials/Guidelines %",
        "formatString": "0.0%",
        "expression": (
            "DIVIDE(\n"
            "    CALCULATE(DISTINCTCOUNT(FactClinicalTranslation[CanonicalKey]), FactClinicalTranslation[CitedByClinicalCount] > 0),\n"
            "    DISTINCTCOUNT(FactClinicalTranslation[CanonicalKey]),\n"
            "    0\n"
            ")"
        ),
    },
    {
        "name": "Mean APT (Translation Potential)",
        "formatString": "0.0%",
        "expression": "AVERAGE(FactClinicalTranslation[APT])",
    },
]

REQUIRED_MEASURE_NAMES = [m["name"] for m in DAX_MEASURES]

RELATIONSHIPS: list[tuple[str, str, str, str, str]] = [
    ("Rel_Researcher_Service", "DimResearcher", "ServiceKey", "DimClinicalService", "ServiceKey"),
    ("Rel_Fact_Service", "FactPublicationCitationYear", "ServiceKey", "DimClinicalService", "ServiceKey"),
    ("Rel_BridgePubRes_Researcher", "BridgePublicationResearcher", "ResearcherKey", "DimResearcher", "ResearcherKey"),
    ("Rel_BridgePubTopic_Topic", "BridgePublicationTopic", "TopicKey", "DimTopic", "TopicKey"),
    ("Rel_BridgePubOrg_Org", "BridgePublicationOrg", "OrgKey", "DimCollaboratorOrg", "OrgKey"),
    ("Rel_Grants_Service", "GrantsTriaged", "ServiceKey", "DimClinicalService", "ServiceKey"),
    ("Rel_Grants_Researcher", "GrantsTriaged", "ResearcherKey", "DimResearcher", "ResearcherKey"),
    ("Rel_CoAuth_Researcher", "BridgeCoAuthorship", "CHHHSResearcherKey", "DimResearcher", "ResearcherKey"),
]

# Each page defines: name, displayName, optional drillthroughFilter, visuals
PAGES_SPEC: list[dict[str, object]] = [
    {
        "name": "ExecutiveBrief",
        "displayName": "Executive Brief",
        "visuals": [
            {"id": "kpi_publications", "type": "card", "x": 20, "y": 16, "w": 196, "h": 96, "title": "Publications", "fields": ["BibliometricsMeasures.Publications"]},
            {"id": "kpi_citations", "type": "card", "x": 228, "y": 16, "w": 196, "h": 96, "title": "Total Citations", "fields": ["BibliometricsMeasures.Total Citations"]},
            {"id": "kpi_fwci", "type": "card", "x": 436, "y": 16, "w": 196, "h": 96, "title": "Mean FWCI", "fields": ["BibliometricsMeasures.Mean FWCI"]},
            {"id": "kpi_h_index", "type": "card", "x": 644, "y": 16, "w": 196, "h": 96, "title": "h-index", "fields": ["BibliometricsMeasures.h-index"]},
            {"id": "kpi_oa_pct", "type": "card", "x": 852, "y": 16, "w": 196, "h": 96, "title": "Open Access %", "fields": ["BibliometricsMeasures.Open Access %"]},
            {"id": "kpi_active_researchers", "type": "card", "x": 1060, "y": 16, "w": 196, "h": 96, "title": "Active Researchers", "fields": ["BibliometricsMeasures.Active Researchers"]},
            {"id": "output_trend_line", "type": "lineChart", "x": 20, "y": 128, "w": 612, "h": 420, "title": "Publication Output Trend", "fields": ["FactPublicationCitationYear.PublicationYear", "BibliometricsMeasures.Publications"]},
            {"id": "service_output_bar", "type": "clusteredBarChart", "x": 648, "y": 128, "w": 608, "h": 420, "title": "Output by District / Site / Service", "fields": ["DimClinicalService.District", "DimClinicalService.Site", "DimClinicalService.Service", "BibliometricsMeasures.Small Cell Safe Count"]},
            {"id": "strategic_priority_tags", "type": "tableEx", "x": 20, "y": 564, "w": 1236, "h": 140, "title": "Strategic Priority Tags", "fields": ["DimClinicalService.StrategicPriorityTag", "BibliometricsMeasures.Publications", "BibliometricsMeasures.Mean FWCI"]},
        ],
    },
    {
        "name": "ResearchThemesPyBibX",
        "displayName": "Research Themes (pyBibX)",
        "visuals": [
            {
                "id": "callon_strategic_scatter",
                "type": "scatterChart",
                "x": 20,
                "y": 16,
                "w": 612,
                "h": 332,
                "title": "Callon Strategic Diagram (Centrality x Density)",
                "fields": ["DimTopic.CallonCentrality", "DimTopic.CallonDensity", "DimTopic.ThemeName", "DimTopic.Period"],
                "playAxis": "DimTopic.Period",
            },
            {
                "id": "theme_rank_ribbon",
                "type": "ribbonChart",
                "x": 648,
                "y": 16,
                "w": 608,
                "h": 332,
                "title": "Temporal Theme Rank Evolution",
                "fields": ["DimTopic.Period", "DimTopic.ThemeName", "DimTopic.ThemeRank"],
            },
            {
                "id": "theme_small_multiples_line",
                "type": "lineChart",
                "x": 20,
                "y": 364,
                "w": 300,
                "h": 340,
                "title": "Theme Output Small Multiples",
                "fields": ["FactPublicationCitationYear.PublicationYear", "DimTopic.ThemeName", "BibliometricsMeasures.Publications"],
            },
            {
                "id": "hierarchy_decomp_tree",
                "type": "decompositionTree",
                "x": 336,
                "y": 364,
                "w": 340,
                "h": 340,
                "title": "District -> Site -> Service -> Theme -> Researcher",
                "fields": ["BibliometricsMeasures.Publications", "DimClinicalService.District", "DimClinicalService.Site", "DimClinicalService.Service", "DimTopic.ThemeName", "DimResearcher.DisplayName"],
            },
            {
                "id": "ror_collaborator_matrix",
                "type": "pivotTable",
                "x": 692,
                "y": 364,
                "w": 280,
                "h": 340,
                "title": "ROR Collaborators",
                "fields": ["DimCollaboratorOrg.OrgName", "DimCollaboratorOrg.Country", "BibliometricsMeasures.Publications"],
            },
            {
                "id": "ror_collaborator_map",
                "type": "map",
                "x": 988,
                "y": 364,
                "w": 268,
                "h": 340,
                "title": "ROR Collaborator Map",
                "fields": ["DimCollaboratorOrg.Latitude", "DimCollaboratorOrg.Longitude", "DimCollaboratorOrg.OrgName", "BibliometricsMeasures.Publications"],
            },
        ],
    },
    {
        "name": "ResearcherProfile",
        "displayName": "Researcher Profile",
        "drillthroughField": {"table": "DimResearcher", "column": "ResearcherKey"},
        "visuals": [
            {"id": "profile_h_index", "type": "card", "x": 20, "y": 16, "w": 236, "h": 96, "title": "h-index", "fields": ["BibliometricsMeasures.h-index"]},
            {"id": "profile_g_index", "type": "card", "x": 270, "y": 16, "w": 236, "h": 96, "title": "g-index", "fields": ["BibliometricsMeasures.g-index"]},
            {"id": "profile_i10_index", "type": "card", "x": 520, "y": 16, "w": 236, "h": 96, "title": "i10-index", "fields": ["BibliometricsMeasures.i10-index"]},
            {"id": "profile_m_quotient", "type": "card", "x": 770, "y": 16, "w": 236, "h": 96, "title": "m-quotient", "fields": ["BibliometricsMeasures.m-quotient"]},
            {"id": "profile_mean_fwci", "type": "card", "x": 1020, "y": 16, "w": 236, "h": 96, "title": "Mean FWCI", "fields": ["BibliometricsMeasures.Mean FWCI"]},
            {"id": "profile_themes", "type": "clusteredBarChart", "x": 20, "y": 128, "w": 400, "h": 268, "title": "Research Themes", "fields": ["DimTopic.ThemeName", "BibliometricsMeasures.Publications"]},
            {"id": "profile_collaborators", "type": "tableEx", "x": 436, "y": 128, "w": 404, "h": 268, "title": "Collaborators", "fields": ["DimCollaboratorOrg.OrgName", "DimCollaboratorOrg.Country", "BibliometricsMeasures.Publications"]},
            {"id": "profile_grants", "type": "tableEx", "x": 856, "y": 128, "w": 400, "h": 268, "title": "Attributed Grants", "fields": ["GrantsTriaged.Title", "GrantsTriaged.Funder", "GrantsTriaged.AwardAmountAUD"]},
            {"id": "profile_publications", "type": "tableEx", "x": 20, "y": 412, "w": 1236, "h": 292, "title": "Publications & Links", "fields": ["BridgePublicationResearcher.PublicationKey", "BridgePublicationResearcher.PublicationYear", "BridgePublicationResearcher.PublicationUrl", "BibliometricsMeasures.Total Citations"]},
        ],
    },
    {
        "name": "FundingHub",
        "displayName": "Funding Hub",
        "visuals": [
            {"id": "freshness_sla_banner", "type": "card", "x": 20, "y": 16, "w": 608, "h": 80, "title": "Source Freshness SLA", "fields": ["SourceFreshnessSLA.SLAStatus", "SourceFreshnessSLA.LastRefreshedUtc"]},
            {"id": "funding_open_kpi", "type": "card", "x": 644, "y": 16, "w": 196, "h": 80, "title": "Open Eligible", "fields": ["BibliometricsMeasures.Open Eligible Opportunities"]},
            {"id": "funding_closing_kpi", "type": "card", "x": 852, "y": 16, "w": 196, "h": 80, "title": "Closing <= 30 Days", "fields": ["BibliometricsMeasures.Closing Within 30 Days"]},
            {"id": "funding_awards_kpi", "type": "card", "x": 1060, "y": 16, "w": 196, "h": 80, "title": "CHHHS Awards", "fields": ["BibliometricsMeasures.CHHHS Attributed Awards"]},
            {"id": "triaged_opportunities_table", "type": "tableEx", "x": 20, "y": 112, "w": 740, "h": 292, "title": "Triaged Open Opportunities", "fields": ["GrantsTriaged.Title", "GrantsTriaged.Funder", "GrantsTriaged.Status", "GrantsTriaged.DaysToClose"]},
            {"id": "closing_soon_calendar", "type": "clusteredBarChart", "x": 776, "y": 112, "w": 480, "h": 292, "title": "Closing Soon Calendar", "fields": ["GrantsTriaged.CloseDate", "BibliometricsMeasures.Closing Within 30 Days"]},
            {"id": "chhhs_attributed_awards", "type": "tableEx", "x": 20, "y": 420, "w": 1236, "h": 284, "title": "CHHHS Attributed Awards", "fields": ["GrantsTriaged.Title", "GrantsTriaged.Funder", "GrantsTriaged.AwardAmountAUD", "BibliometricsMeasures.Funding to Output Yield"]},
        ],
    },
    {
        "name": "MultiSourceCoverage",
        "displayName": "Multi-Source Coverage",
        "visuals": [
            {
                "id": "source_coverage_matrix",
                "type": "pivotTable",
                "x": 20,
                "y": 16,
                "w": 460,
                "h": 220,
                "title": "25-Source Coverage & Overlap Heatmap",
                "fields": ["FactSourcePresence.SourceName", "FactSourcePresence.EntityType", "BibliometricsMeasures.Sources Reporting Entity", "BibliometricsMeasures.Unique-to-Source Outputs"],
            },
            {
                "id": "dora_gap_kpi",
                "type": "card",
                "x": 496,
                "y": 16,
                "w": 200,
                "h": 220,
                "title": "DoRA Repository Gap Count",
                "fields": ["BibliometricsMeasures.DoRA Repository Gap Count", "BibliometricsMeasures.DoRA Coverage %"],
            },
            {
                "id": "multi_engine_citations_col",
                "type": "clusteredColumnChart",
                "x": 712,
                "y": 16,
                "w": 544,
                "h": 220,
                "title": "Multi-Engine Citation Comparison",
                "fields": ["FactMultiSourceCitations.SourceName", "FactMultiSourceCitations.CitationCount", "BibliometricsMeasures.Citation Consensus (Max)", "BibliometricsMeasures.Citation Consensus (Median)"],
            },
            {
                "id": "dora_missing_papers_table",
                "type": "tableEx",
                "x": 20,
                "y": 252,
                "w": 460,
                "h": 220,
                "title": "DoRA Missing Papers",
                "fields": ["FactSourcePresence.CanonicalKey", "FactSourcePresence.SourceName", "FactSourcePresence.SourceNativeId", "BibliometricsMeasures.DoRA Repository Gap Count"],
            },
            {
                "id": "icite_translation_scatter",
                "type": "scatterChart",
                "x": 496,
                "y": 252,
                "w": 380,
                "h": 220,
                "title": "NIH iCite Translational Impact (HumanScore vs APT)",
                "fields": ["FactClinicalTranslation.HumanScore", "FactClinicalTranslation.APT", "FactClinicalTranslation.RCR", "FactClinicalTranslation.PMID"],
            },
            {
                "id": "coauthorship_scope_matrix",
                "type": "pivotTable",
                "x": 892,
                "y": 252,
                "w": 364,
                "h": 220,
                "title": "Co-Authorship Internal vs External",
                "fields": ["BridgeCoAuthorship.CollaborationScope", "BridgeCoAuthorship.CoAuthoredPapers", "BibliometricsMeasures.External Collaboration %", "BibliometricsMeasures.International Collaboration %"],
            },
            {
                "id": "coauthorship_ror_map",
                "type": "map",
                "x": 20,
                "y": 488,
                "w": 460,
                "h": 216,
                "title": "Collaborator ROR Map",
                "fields": ["DimCollaboratorOrg.Latitude", "DimCollaboratorOrg.Longitude", "DimCollaboratorOrg.OrgName", "BridgeCoAuthorship.CollaboratorOrgROR"],
            },
            {
                "id": "output_grant_trial_table",
                "type": "tableEx",
                "x": 496,
                "y": 488,
                "w": 760,
                "h": 216,
                "title": "Output-Grant-Trial-Dataset Linkage",
                "fields": ["BridgeOutputGrantTrial.CanonicalKey", "BridgeOutputGrantTrial.LinkedEntityType", "BridgeOutputGrantTrial.LinkedId", "BridgeOutputGrantTrial.FunderOrRegistry", "BridgeOutputGrantTrial.LinkSource"],
            },
        ],
    },
]


def _q(name: str) -> str:
    if name and all(c.isalnum() or c == "_" for c in name) and not name[0].isdigit():
        return name
    return "'" + name.replace("'", "''") + "'"


def _indent(text: str, level: int) -> str:
    pad = "\t" * level
    return "\n".join(pad + line for line in text.splitlines())


def _render_m_snapshot_query(snapshot_filename: str, columns: list[tuple[str, str, bool]]) -> str:
    col_names = ", ".join(f'"{name}"' for name, _, _ in columns)
    return (
        "let\n"
        "    SiteFiles = SharePoint.Files(pSharePointSiteUrl, [ApiVersion = 15]),\n"
        "    SnapshotRow = Table.SelectRows(SiteFiles, each [Folder Path] = pSharePointSiteUrl & pSnapshotFolderPath & \"/\" and [Name] = \""
        + snapshot_filename
        + "\"),\n"
        "    RawJson = Json.Document(SnapshotRow{0}[Content]),\n"
        "    AsTable = Table.FromRecords(RawJson),\n"
        f"    Selected = Table.SelectColumns(AsTable, {{{col_names}}}, MissingField.UseNull)\n"
        "in\n"
        "    Selected"
    )


def _render_table_tmdl(spec: dict[str, object]) -> str:
    name = str(spec["name"])
    snapshot = str(spec["snapshot"])
    columns: list[tuple[str, str, bool]] = spec["columns"]  # type: ignore[assignment]
    lines = [f"table {_q(name)}"]
    for col_name, dtype, is_key in columns:
        lines.append(f"\n\tcolumn {_q(col_name)}")
        lines.append(f"\t\tdataType: {dtype}")
        if is_key:
            lines.append("\t\tisKey")
        lines.append("\t\tsummarizeBy: none")
        lines.append(f"\t\tsourceColumn: {_q(col_name)}")
    lines.append(f"\n\tpartition {_q(name)} = m")
    lines.append("\t\tmode: import")
    lines.append("\t\tsource =")
    lines.append(_indent(_render_m_snapshot_query(snapshot, columns), 3))
    return "\n".join(lines) + "\n"


def _render_measures_tmdl() -> str:
    lines = ["table BibliometricsMeasures"]
    lines.append("\n\tcolumn _MeasureHolder")
    lines.append("\t\tdataType: int64")
    lines.append("\t\tisHidden")
    lines.append("\t\tsummarizeBy: none")
    lines.append("\t\tsourceColumn: _MeasureHolder")
    for meas in DAX_MEASURES:
        expr = meas["expression"]
        if "\n" in expr:
            lines.append(f"\n\tmeasure {_q(meas['name'])} =")
            lines.append(_indent(expr, 2))
        else:
            lines.append(f"\n\tmeasure {_q(meas['name'])} = {expr}")
        lines.append(f"\t\tformatString: {meas['formatString']}")
    lines.append("\n\tpartition BibliometricsMeasures = calculated")
    lines.append("\t\tmode: import")
    lines.append("\t\tsource = ROW(\"_MeasureHolder\", 1)")
    return "\n".join(lines) + "\n"


def _write_json(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def build_overlay_package(output_dir: Path) -> dict[str, object]:
    """Generate the native Power BI Pro TMDL + PBIR overlay package."""
    output_dir = Path(output_dir)
    sm_def = output_dir / "semantic_model" / "definition"
    tables_dir = sm_def / "tables"
    roles_dir = sm_def / "roles"
    tables_dir.mkdir(parents=True, exist_ok=True)
    roles_dir.mkdir(parents=True, exist_ok=True)

    (sm_def / "database.tmdl").write_text(
        "database CareOpsRIMS_PyBibX\n\tcompatibilityLevel: 1600\n",
        encoding="utf-8",
    )
    (sm_def / "model.tmdl").write_text(
        "model Model\n"
        "\tculture: en-AU\n"
        "\tdefaultPowerBIDataSourceVersion: powerBI_V3\n"
        "\tsourceQueryCulture: en-AU\n",
        encoding="utf-8",
    )
    (sm_def / "expressions.tmdl").write_text(
        f'expression pSharePointSiteUrl = "{PLACEHOLDER_SITE_URL}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n\n'
        f'expression pSnapshotFolderPath = "{PLACEHOLDER_FOLDER_PATH}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n',
        encoding="utf-8",
    )

    rel_lines: list[str] = []
    for rel_name, from_t, from_c, to_t, to_c in RELATIONSHIPS:
        rel_lines.append(f"relationship {_q(rel_name)}")
        rel_lines.append(f"\tfromColumn: {_q(from_t)}.{_q(from_c)}")
        rel_lines.append(f"\ttoColumn: {_q(to_t)}.{_q(to_c)}")
        rel_lines.append("")
    (sm_def / "relationships.tmdl").write_text("\n".join(rel_lines), encoding="utf-8")

    for spec in SNAPSHOT_TABLES:
        (tables_dir / f"{spec['name']}.tmdl").write_text(_render_table_tmdl(spec), encoding="utf-8")

    (tables_dir / "BibliometricsMeasures.tmdl").write_text(_render_measures_tmdl(), encoding="utf-8")

    for role_name, role_tmdl in REQUIRED_ROLES.items():
        (roles_dir / f"{role_name}.tmdl").write_text(role_tmdl, encoding="utf-8")

    # PBIR Report
    report_root = output_dir / "report"
    report_def = report_root / "definition"
    pages_dir = report_def / "pages"
    pages_dir.mkdir(parents=True, exist_ok=True)

    _write_json(
        report_root / "definition.pbir",
        {
            "$schema": PBIR_DEF_SCHEMA,
            "version": "4.0",
            "datasetReference": {"byPath": {"path": "../semantic_model"}},
        },
    )
    _write_json(
        report_def / "report.json",
        {
            "$schema": PBIR_REPORT_SCHEMA,
            "themeCollection": {"baseTheme": {"name": "CY24SU10", "reportVersionAtImport": "5.55", "type": "SharedResources"}},
            "settings": {"useStylableVisualContainerHeader": True},
        },
    )
    _write_json(
        pages_dir / "pages.json",
        {
            "$schema": PBIR_PAGES_SCHEMA,
            "pageOrder": [str(p["name"]) for p in PAGES_SPEC],
            "activePageName": str(PAGES_SPEC[0]["name"]),
        },
    )

    if len(PAGES_SPEC) != 5:
        errors.append(f"Expected 5 PBIR pages, got {len(PAGES_SPEC)}")
    for page_spec in PAGES_SPEC:
        page_name = str(page_spec["name"])
        page_dir = pages_dir / page_name
        page_payload: dict[str, object] = {
            "$schema": PBIR_PAGE_SCHEMA,
            "name": page_name,
            "displayName": str(page_spec["displayName"]),
            "displayOption": "FitToPage",
            "width": CANVAS_WIDTH,
            "height": CANVAS_HEIGHT,
        }
        if "drillthroughField" in page_spec:
            dt = page_spec["drillthroughField"]  # type: ignore[assignment]
            page_payload["filterConfig"] = {
                "filters": [
                    {
                        "name": f"drillthrough_{dt['table']}_{dt['column']}",
                        "field": {"Column": {"Expression": {"SourceRef": {"Entity": dt["table"]}}, "Property": dt["column"]}},
                        "type": "Drillthrough",
                    }
                ]
            }
        _write_json(page_dir / "page.json", page_payload)

        visuals: list[dict[str, object]] = page_spec["visuals"]  # type: ignore[assignment]
        mobile_visuals: list[dict[str, object]] = []
        mobile_y = 0
        for vis in visuals:
            vis_id = str(vis["id"])
            vis_type = str(vis["type"])
            vis_h = int(vis["h"])
            visual_obj: dict[str, object] = {
                "visualType": vis_type,
                "title": str(vis["title"]),
                "query": {"fields": list(vis["fields"])},  # type: ignore[arg-type]
            }
            if "playAxis" in vis:
                visual_obj["playAxis"] = str(vis["playAxis"])
            _write_json(
                page_dir / "visuals" / vis_id / "visual.json",
                {
                    "$schema": PBIR_VISUAL_SCHEMA,
                    "name": vis_id,
                    "position": {
                        "x": int(vis["x"]),
                        "y": int(vis["y"]),
                        "width": int(vis["w"]),
                        "height": vis_h,
                        "z": 0,
                    },
                    "visual": visual_obj,
                },
            )
            mobile_h = max(80, min(260, vis_h))
            mobile_visuals.append(
                {
                    "name": vis_id,
                    "position": {"x": 0, "y": mobile_y, "width": MOBILE_WIDTH, "height": mobile_h},
                }
            )
            mobile_y += mobile_h + 8

        _write_json(
            page_dir / "mobile.json",
            {
                "$schema": PBIR_MOBILE_SCHEMA,
                "pageName": page_name,
                "width": MOBILE_WIDTH,
                "height": mobile_y,
                "visuals": mobile_visuals,
            },
        )

    return {
        "outputDir": str(output_dir),
        "tables": len(REQUIRED_TABLE_NAMES),
        "measures": len(REQUIRED_MEASURE_NAMES),
        "roles": len(REQUIRED_ROLES),
        "pages": len(PAGES_SPEC),
    }


def _boxes_overlap(a: dict[str, int], b: dict[str, int]) -> bool:
    return not (
        a["x"] + a["width"] <= b["x"]
        or b["x"] + b["width"] <= a["x"]
        or a["y"] + a["height"] <= b["y"]
        or b["y"] + b["height"] <= a["y"]
    )


def validate_generated_package(output_dir: Path) -> list[str]:
    """Validate TMDL tables, measures, RLS roles, safety rules, and PBIR geometry."""
    output_dir = Path(output_dir)
    errors: list[str] = []

    sm_def = output_dir / "semantic_model" / "definition"
    tables_dir = sm_def / "tables"
    roles_dir = sm_def / "roles"

    for param in ("pSharePointSiteUrl", "pSnapshotFolderPath"):
        expr_path = sm_def / "expressions.tmdl"
        if not expr_path.is_file() or param not in expr_path.read_text(encoding="utf-8"):
            errors.append(f"Missing required parameter in expressions.tmdl: {param}")

    if len(REQUIRED_TABLE_NAMES) != 15:
        errors.append(f"Expected 15 TMDL tables, got {len(REQUIRED_TABLE_NAMES)}")
    for table_name in REQUIRED_TABLE_NAMES:
        t_path = tables_dir / f"{table_name}.tmdl"
        if not t_path.is_file():
            errors.append(f"Missing TMDL table: {table_name}")
            continue
        text = t_path.read_text(encoding="utf-8")
        if "SharePoint.Files(pSharePointSiteUrl, [ApiVersion = 15])" not in text:
            errors.append(f"Table {table_name} does not read from SharePoint.Files snapshot parameter")

    if len(REQUIRED_MEASURE_NAMES) < 37:
        errors.append(f"Expected at least 37 DAX measures, got {len(REQUIRED_MEASURE_NAMES)}")
    measures_path = tables_dir / "BibliometricsMeasures.tmdl"
    if not measures_path.is_file():
        errors.append("Missing BibliometricsMeasures.tmdl")
    else:
        measures_text = measures_path.read_text(encoding="utf-8")
        for meas_name in REQUIRED_MEASURE_NAMES:
            token = f"measure {_q(meas_name)} ="
            if token not in measures_text:
                errors.append(f"Missing required DAX measure: {meas_name}")

    if len(REQUIRED_ROLES) != 3:
        errors.append(f"Expected 3 RLS roles, got {len(REQUIRED_ROLES)}")
    for role_name in REQUIRED_ROLES:
        if not (roles_dir / f"{role_name}.tmdl").is_file():
            errors.append(f"Missing TMDL RLS role: {role_name}")

    # Forbidden patterns across all generated text files
    personal_path_re = re.compile(r"/(?:User" + r"s|Volume" + r"s)/[^/\s]+/")
    live_tenant_re = re.compile(r"(?i)@health\.[a-z.]+\.gov\.au|\.ghe\.com\b")
    for file_path in sorted(output_dir.rglob("*")):
        if not file_path.is_file():
            continue
        text = file_path.read_text(encoding="utf-8")
        rel = file_path.relative_to(output_dir)
        if "Web.Contents" in text:
            errors.append(f"Forbidden Web.Contents found in {rel}")
        if "Binary.FromText" in text:
            errors.append(f"Forbidden Binary.FromText found in {rel}")
        if personal_path_re.search(text):
            errors.append(f"Personal filesystem path found in {rel}")
        if live_tenant_re.search(text):
            errors.append(f"Live tenant reference found in {rel}")

    # Validate PBIR JSON envelopes, desktop overlaps, and mobile layouts
    pages_dir = output_dir / "report" / "definition" / "pages"
    for json_path in sorted((output_dir / "report").rglob("*.json")):
        try:
            data = json.loads(json_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"Invalid JSON in {json_path.relative_to(output_dir)}: {exc}")
            continue
        if not isinstance(data, dict) or "$schema" not in data:
            errors.append(f"Missing $schema envelope in {json_path.relative_to(output_dir)}")

    pbir_path = output_dir / "report" / "definition.pbir"
    if not pbir_path.is_file():
        errors.append("Missing report/definition.pbir")
    else:
        try:
            pbir_data = json.loads(pbir_path.read_text(encoding="utf-8"))
            if "$schema" not in pbir_data:
                errors.append("Missing $schema in report/definition.pbir")
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in report/definition.pbir: {exc}")

    if len(PAGES_SPEC) != 5:
        errors.append(f"Expected 5 PBIR pages, got {len(PAGES_SPEC)}")
    for page_spec in PAGES_SPEC:
        page_name = str(page_spec["name"])
        page_dir = pages_dir / page_name
        if not (page_dir / "page.json").is_file():
            errors.append(f"Missing page.json for {page_name}")
            continue

        mobile_path = page_dir / "mobile.json"
        if not mobile_path.is_file():
            errors.append(f"Missing mobile.json layout for {page_name}")
        else:
            try:
                mobile_data = json.loads(mobile_path.read_text(encoding="utf-8"))
                if mobile_data.get("width") != MOBILE_WIDTH or not mobile_data.get("visuals"):
                    errors.append(f"Invalid mobile layout geometry for {page_name}")
            except (OSError, json.JSONDecodeError) as exc:
                errors.append(f"Invalid mobile.json for {page_name}: {exc}")

        rects: list[tuple[str, dict[str, int]]] = []
        visuals_dir = page_dir / "visuals"
        if not visuals_dir.is_dir():
            errors.append(f"Missing visuals directory for {page_name}")
            continue
        for vis_json in sorted(visuals_dir.glob("*/visual.json")):
            try:
                vis_data = json.loads(vis_json.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            pos = vis_data.get("position", {})
            vid = str(vis_data.get("name", vis_json.parent.name))
            rect = {k: int(pos.get(k, 0)) for k in ("x", "y", "width", "height")}
            if rect["x"] < 0 or rect["y"] < 0 or rect["x"] + rect["width"] > CANVAS_WIDTH or rect["y"] + rect["height"] > CANVAS_HEIGHT:
                errors.append(f"Visual {vid} on {page_name} exceeds {CANVAS_WIDTH}x{CANVAS_HEIGHT} bounds")
            rects.append((vid, rect))

        for i in range(len(rects)):
            for j in range(i + 1, len(rects)):
                if _boxes_overlap(rects[i][1], rects[j][1]):
                    errors.append(f"Overlapping visuals on {page_name}: {rects[i][0]} and {rects[j][0]}")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build and validate the native Power BI Pro pyBibX & DAX overlay.")
    parser.add_argument("--output-dir", required=True, type=Path, help="Target directory for generated TMDL + PBIR package.")
    args = parser.parse_args(argv)
    summary = build_overlay_package(args.output_dir)
    errors = validate_generated_package(args.output_dir)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print(json.dumps({"status": "ok", **summary}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
