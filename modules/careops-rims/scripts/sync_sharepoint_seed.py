# Invoke with the explicitly selected repository-local Python3.15.1.
"""Sync enriched publication registry seed CSV to SharePoint list via Playwright-CLI.

Updates all 1,265 items in-place with:
- MatchedFacilities, CHHHSAffiliatedAuthors, AttributionEvidence
- ReviewStatus ('Included' vs 'Needs Review')
- OpenAlex metrics (OpenAlexID, CitationCount_OpenAlex, OpenAccessStatus, OAUrl)
- Crossref metrics (CitationCount_Crossref, CitationMetricsObservedUTC)
- Bibliometric metadata (MeSHHeadings, AffiliationsRaw, AffiliationHierarchy, FunderNames, GrantIDs)
"""

from __future__ import annotations

import csv
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
SEED_CSV = ROOT_DIR / "private" / "ops" / "sharepoint-seed" / "publication-registry-seed.csv"
LIST_GUID = "{{SHAREPOINT_LIST_ID}}"
WEB_URL = os.environ.get("SHAREPOINT_WEB_URL", "")
if not WEB_URL:
    raise RuntimeError("Set SHAREPOINT_WEB_URL to the approved SharePoint site/web path")


def clamp_text(val: str | None, max_len: int = 255) -> str | None:
    if not val:
        return None
    val = val.strip()
    return val[:max_len] if len(val) > max_len else val


def load_seed_rows() -> list[dict[str, any]]:
    if not SEED_CSV.exists():
        raise FileNotFoundError(f"Seed CSV not found: {SEED_CSV}")

    items = []
    with open(SEED_CSV, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for idx, r in enumerate(reader):
            item_id = idx + 1
            entry = {
                "id": item_id,
                "field_14": clamp_text(r.get("MatchedFacilities")),
                "field_15": clamp_text(r.get("CHHHSAffiliatedAuthors")),
                "field_16": r.get("AttributionEvidence") or None,
                "field_17": clamp_text(r.get("ReviewStatus") or "Needs Review"),
                "field_18": clamp_text(r.get("ReviewNotes")),
                "OpenAlexID": clamp_text(r.get("OpenAlexID")),
                "CitationCount_OpenAlex": int(r["CitationCount_OpenAlex"]) if r.get("CitationCount_OpenAlex") else None,
                "OpenAccessStatus": clamp_text(r.get("OpenAccessStatus")),
                "OAUrl": clamp_text(r.get("OAUrl")),
                "MeSHHeadings": r.get("MeSHHeadings") or None,
                "AffiliationsRaw": r.get("AffiliationsRaw") or None,
                "AffiliationHierarchy": r.get("AffiliationHierarchy") or None,
                "CitationCount_Crossref": int(r["CitationCount_Crossref"]) if r.get("CitationCount_Crossref") else None,
                "CitationMetricsObservedUTC": clamp_text(r.get("CitationMetricsObservedUTC")),
                "FunderNames": r.get("FunderNames") or None,
                "GrantIDs": clamp_text(r.get("GrantIDs")),
                "AuthorKeywords": r.get("AuthorKeywords") or None,
                "CitationCount_Scopus": int(r["CitationCount_Scopus"]) if r.get("CitationCount_Scopus") else None,
                "PMCID": clamp_text(r.get("PMCID")),
                "Author_x0020_ORCIDs": r.get("AuthorORCIDs") or None,
                "Funding_x0020_Type": clamp_text(r.get("FundingType")),
                "Internal_x0020_Funding": "Yes" if r.get("IsInternalFunding") in (True, "True", "true", "Yes", "yes", 1, "1") else "No",
                "Clinical_x0020_Trial_x0020_ID": clamp_text(r.get("ClinicalTrialID")),
                "Indigenous_x0020_Health_x0020_Fo": "Yes" if r.get("IndigenousHealthFocus") in (True, "True", "true", "Yes", "yes", 1, "1") else "No",
                "Study_x0020_Design": clamp_text(r.get("StudyDesign")),
                "Field_x0020_of_x0020_Research": clamp_text(r.get("FieldOfResearch")),
                "Europe_x0020_PMC_x0020_Open_x002": clamp_text(r.get("EuropePMC_OpenAccess")),
                "Europe_x0020_PMC_x0020_Citations": int(r["EuropePMC_CitedByCount"]) if r.get("EuropePMC_CitedByCount") else None,
            }
            if r.get("DORAURL"):
                entry["field_13"] = {
                    "__metadata": {"type": "SP.FieldUrlValue"},
                    "Url": r["DORAURL"],
                    "Description": r["DORAURL"],
                }
            epmc_url = r.get("EuropePMC_FullTextURL")
            if r.get("PMCID") and (not epmc_url or len(epmc_url) > 255):
                epmc_url = f"https://europepmc.org/articles/{r['PMCID']}"
            if epmc_url and len(epmc_url) <= 255:
                entry["Europe_x0020_PMC_x0020_Full_x002"] = {
                    "__metadata": {"type": "SP.FieldUrlValue"},
                    "Url": epmc_url,
                    "Description": clamp_text(f"Europe PMC ({r.get('PMCID', 'Article')})", 255),
                }
            items.append(entry)

    return items


def execute_batch(items_chunk: list[dict[str, any]]) -> dict:
    raise RuntimeError('Legacy external-browser execution is retired; use the qualified workload route after exact-target review')


def main():
    raise RuntimeError('Legacy external-browser execution is retired; use the qualified workload route after exact-target review')


if __name__ == "__main__":
    main()
