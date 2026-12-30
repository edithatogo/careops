"""Build deterministic CHHHS bibliometrics star-schema snapshots and funding triage.

Pure stdlib-only transformation emitting 10 normalized star-schema and
governance tables plus SHA-256 manifest verification.
"""
# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import UTC, date, datetime
from pathlib import Path
from statistics import median
from typing import Any, Iterable

TABLE_NAMES = (
    "DimClinicalService",
    "DimResearcher",
    "BridgePublicationResearcher",
    "DimTopic",
    "BridgePublicationTopic",
    "FactPublicationCitationYear",
    "DimCollaboratorOrg",
    "BridgePublicationOrg",
    "GrantsTriaged",
    "SourceFreshnessSLA",
)

STRATEGIC_PRIORITIES: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "First Nations Health",
        (
            "first nations",
            "indigenous",
            "aboriginal",
            "torres strait",
            "cultural safety",
            "closing the gap",
            "yarning",
        ),
    ),
    (
        "Rural & Remote",
        (
            "rural",
            "remote",
            "regional",
            "telehealth",
            "aeromedical",
            "retrieval",
            "outback",
        ),
    ),
    (
        "Clinical Trials",
        (
            "clinical trial",
            "randomised",
            "randomized",
            "rct",
            "phase i",
            "phase ii",
            "phase iii",
            "phase iv",
            "placebo",
            "double-blind",
        ),
    ),
    (
        "Tropical & Infectious Disease",
        (
            "tropical",
            "infectious",
            "melioidosis",
            "burkholderia",
            "dengue",
            "malaria",
            "tuberculosis",
            "arbovirus",
            "leptospirosis",
            "antimicrobial",
            "sepsis",
            "zoonot",
        ),
    ),
    (
        "Health Services",
        (
            "health service",
            "health system",
            "implementation",
            "workforce",
            "model of care",
            "patient flow",
            "emergency department",
            "primary care",
            "quality improvement",
            "governance",
        ),
    ),
)

_CHHHS_PATTERNS = (
    "chhhs",
    "cairns and hinterland",
    "cairns hospital",
    "atherton hospital",
    "innisfail hospital",
    "mareeba hospital",
    "mossman hospital",
    "tully hospital",
    "babinda hospital",
    "gordonvale",
)

_DEFAULT_SERVICE = {
    "District": "CHHHS",
    "SiteKey": "CAIRNS",
    "SiteName": "Cairns Hospital",
    "ServiceCode": "CLIN-GEN",
    "ServiceName": "General Clinical Services",
}

_DEFAULT_STALE_HOURS = 168.0


def _clean_text(value: Any) -> str:
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value).strip())


def _norm_name(value: Any) -> str:
    return re.sub(r"[^a-z0-9]", "", _clean_text(value).casefold())


def _norm_orcid(value: Any) -> str:
    text = _clean_text(value)
    if not text:
        return ""
    text = re.sub(r"^https?://(?:www\.)?orcid\.org/", "", text, flags=re.IGNORECASE)
    return text.upper()


def _parse_date(value: Any) -> date | None:
    text = _clean_text(value)
    if not text:
        return None
    match = re.match(r"^(\d{4}-\d{2}-\d{2})", text)
    if not match:
        return None
    try:
        return date.fromisoformat(match.group(1))
    except ValueError:
        return None


def _parse_utc_datetime(value: Any) -> datetime | None:
    text = _clean_text(value)
    if not text:
        return None
    normalized = text[:-1] + "+00:00" if text.endswith("Z") else text
    try:
        dt = datetime.fromisoformat(normalized)
    except ValueError:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


def _is_chhhs_text(text: str) -> bool:
    lowered = text.casefold()
    return any(pat in lowered for pat in _CHHHS_PATTERNS)


def _stable_hash(prefix: str, basis: str) -> str:
    digest = hashlib.sha256(basis.encode("utf-8")).hexdigest()[:16]
    return f"{prefix}:{digest}"


def assign_temporal_period(year: int | str | None) -> str:
    """Map publication year to a deterministic 4-year bibliometric period."""
    if year is None or year == "":
        return "Unknown"
    yr = int(year)
    if 2019 <= yr <= 2022:
        return "2019-2022"
    if 2023 <= yr <= 2026:
        return "2023-2026"
    if yr < 2019:
        return "Pre-2019"
    return "2027+"


def classify_strategic_priority(
    topic_name: str,
    domain: str = "",
    field: str = "",
    subfield: str = "",
) -> str:
    """Classify a topic into a CHHHS strategic priority or General Clinical."""
    corpus = f"{topic_name} {subfield} {field} {domain}".casefold()
    for label, keywords in STRATEGIC_PRIORITIES:
        if any(kw in corpus for kw in keywords):
            return label
    return "General Clinical"


def _parse_affiliated_authors(raw: Any) -> list[str]:
    if raw is None:
        return []
    if isinstance(raw, list):
        names: list[str] = []
        for item in raw:
            if isinstance(item, dict):
                name = _clean_text(item.get("AuthorName") or item.get("DisplayName") or item.get("Name"))
                if name:
                    names.append(name)
            else:
                name = _clean_text(item)
                if name:
                    names.append(name)
        return names
    text = _clean_text(raw)
    if not text:
        return []
    return [_clean_text(part) for part in re.split(r"[;|]", text) if _clean_text(part)]


def _pub_canonical_key(pub: dict[str, Any]) -> str:
    for field in ("CanonicalKey", "DORAKey", "DOI", "PMID", "Title"):
        val = _clean_text(pub.get(field))
        if val:
            return val if field == "CanonicalKey" else f"{field}:{val}"
    return _stable_hash("PUB", json.dumps(pub, sort_keys=True))


def _build_clinical_services(
    inputs: dict[str, Any],
    researchers: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    services: dict[tuple[str, str], dict[str, Any]] = {}

    def register(row: dict[str, Any]) -> None:
        district = _clean_text(row.get("District")) or _DEFAULT_SERVICE["District"]
        site_key = _clean_text(row.get("SiteKey")) or _DEFAULT_SERVICE["SiteKey"]
        site_name = _clean_text(row.get("SiteName")) or site_key
        service_code = _clean_text(row.get("ServiceCode")) or _DEFAULT_SERVICE["ServiceCode"]
        service_name = _clean_text(row.get("ServiceName")) or service_code
        key = (site_key, service_code)
        if key not in services:
            services[key] = {
                "District": district,
                "SiteKey": site_key,
                "SiteName": site_name,
                "ServiceCode": service_code,
                "ServiceName": service_name,
            }

    for row in inputs.get("clinical_services", []):
        register(row)
    for row in researchers:
        register(row)
    if not services:
        register(_DEFAULT_SERVICE)

    return sorted(
        services.values(),
        key=lambda r: (r["District"], r["SiteKey"], r["ServiceCode"]),
    )


def _build_researchers_and_bridge(
    inputs: dict[str, Any],
    publications: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Curate CHHHS researchers via ORCID + DORA affiliation and compute fractional weights."""
    by_orcid: dict[str, str] = {}
    by_name: dict[str, str] = {}
    researchers: dict[str, dict[str, Any]] = {}
    seed_services: list[dict[str, Any]] = []

    def ensure_researcher(
        *,
        display_name: str,
        orcid: str = "",
        district: str = "",
        site_key: str = "",
        site_name: str = "",
        service_code: str = "",
        service_name: str = "",
        first_pub_year: int | None = None,
    ) -> str:
        norm_o = _norm_orcid(orcid)
        norm_n = _norm_name(display_name)
        key = by_orcid.get(norm_o) if norm_o else None
        if not key and norm_n:
            key = by_name.get(norm_n)
        if not key:
            basis = f"orcid:{norm_o}" if norm_o else f"name:{norm_n}"
            key = _stable_hash("RES", basis)

        if norm_o:
            by_orcid[norm_o] = key
        if norm_n:
            by_name[norm_n] = key

        existing = researchers.get(key)
        if existing is None:
            researchers[key] = {
                "District": district or _DEFAULT_SERVICE["District"],
                "FirstPubYear": first_pub_year,
                "ORCID": norm_o,
                "ResearcherKey": key,
                "ServiceCode": service_code or _DEFAULT_SERVICE["ServiceCode"],
                "SiteKey": site_key or _DEFAULT_SERVICE["SiteKey"],
                "DisplayName": display_name,
            }
        else:
            if norm_o and not existing["ORCID"]:
                existing["ORCID"] = norm_o
            if len(display_name) > len(existing["DisplayName"]):
                existing["DisplayName"] = display_name
            if district and existing["District"] == _DEFAULT_SERVICE["District"]:
                existing["District"] = district
            if site_key and existing["SiteKey"] == _DEFAULT_SERVICE["SiteKey"]:
                existing["SiteKey"] = site_key
            if service_code and existing["ServiceCode"] == _DEFAULT_SERVICE["ServiceCode"]:
                existing["ServiceCode"] = service_code
            if first_pub_year is not None:
                prev_yr = existing["FirstPubYear"]
                if prev_yr is None or first_pub_year < prev_yr:
                    existing["FirstPubYear"] = first_pub_year

        if site_key or service_code:
            seed_services.append({
                "District": district or _DEFAULT_SERVICE["District"],
                "SiteKey": site_key or _DEFAULT_SERVICE["SiteKey"],
                "SiteName": site_name or site_key or _DEFAULT_SERVICE["SiteName"],
                "ServiceCode": service_code or _DEFAULT_SERVICE["ServiceCode"],
                "ServiceName": service_name or service_code or _DEFAULT_SERVICE["ServiceName"],
            })
        return key

    # 1. Seed curated CHHHS researcher directory
    for seed in inputs.get("researchers", []):
        if seed.get("IsCHHHS") is False:
            continue
        name = _clean_text(seed.get("DisplayName") or seed.get("AuthorName"))
        if not name:
            continue
        yr = seed.get("FirstPubYear")
        ensure_researcher(
            display_name=name,
            orcid=_clean_text(seed.get("ORCID")),
            district=_clean_text(seed.get("District")),
            site_key=_clean_text(seed.get("SiteKey")),
            site_name=_clean_text(seed.get("SiteName")),
            service_code=_clean_text(seed.get("ServiceCode")),
            service_name=_clean_text(seed.get("ServiceName")),
            first_pub_year=int(yr) if yr is not None else None,
        )

    # 2. Match & enrich from publications + DORA CHHHSAffiliatedAuthors
    bridges: list[dict[str, Any]] = []
    for pub in publications:
        canon_key = _pub_canonical_key(pub)
        pub_year_raw = pub.get("PublicationYear")
        pub_year = int(pub_year_raw) if pub_year_raw not in (None, "") else None

        dora_names = _parse_affiliated_authors(
            pub.get("CHHHSAffiliatedAuthors") or pub.get("CHHHS affiliated authors")
        )
        dora_norm_set = {_norm_name(n) for n in dora_names}

        authors = pub.get("Authors")
        matched_for_pub: list[tuple[str, int]] = []
        seen_keys_on_pub: set[str] = set()

        if isinstance(authors, list) and authors:
            for idx, author in enumerate(authors, start=1):
                if isinstance(author, str):
                    a_name = _clean_text(author)
                    a_orcid = ""
                    a_affil = ""
                    a_is_chhhs = None
                    pos = idx
                    extra = {}
                else:
                    a_name = _clean_text(author.get("AuthorName") or author.get("DisplayName") or author.get("Name"))
                    a_orcid = _norm_orcid(author.get("ORCID") or author.get("AuthorORCID"))
                    a_affil = _clean_text(author.get("Affiliation") or author.get("AffiliationText"))
                    a_is_chhhs = author.get("IsCHHHS")
                    pos = int(author.get("AuthorPosition") or author.get("Position") or idx)
                    extra = author

                norm_n = _norm_name(a_name)
                in_seed = (a_orcid in by_orcid) or (norm_n in by_name)
                in_dora = norm_n in dora_norm_set
                explicit_chhhs = a_is_chhhs is True or (a_is_chhhs is not False and _is_chhhs_text(a_affil))

                if not (in_seed or in_dora or explicit_chhhs):
                    continue

                res_key = ensure_researcher(
                    display_name=a_name,
                    orcid=a_orcid,
                    district=_clean_text(extra.get("District")),
                    site_key=_clean_text(extra.get("SiteKey")),
                    site_name=_clean_text(extra.get("SiteName")),
                    service_code=_clean_text(extra.get("ServiceCode")),
                    service_name=_clean_text(extra.get("ServiceName")),
                    first_pub_year=pub_year,
                )
                if res_key not in seen_keys_on_pub:
                    seen_keys_on_pub.add(res_key)
                    matched_for_pub.append((res_key, pos))
        else:
            for idx, d_name in enumerate(dora_names, start=1):
                res_key = ensure_researcher(display_name=d_name, first_pub_year=pub_year)
                if res_key not in seen_keys_on_pub:
                    seen_keys_on_pub.add(res_key)
                    matched_for_pub.append((res_key, idx))

        count = len(matched_for_pub)
        if count > 0:
            base_weight = round(1.0 / count, 6)
            for i, (res_key, pos) in enumerate(matched_for_pub):
                weight = round(1.0 - base_weight * (count - 1), 6) if i == count - 1 else base_weight
                bridges.append({
                    "AuthorPosition": pos,
                    "CanonicalKey": canon_key,
                    "FractionalWeight": weight,
                    "ResearcherKey": res_key,
                })

    dim_researchers = sorted(researchers.values(), key=lambda r: r["ResearcherKey"])
    bridges.sort(key=lambda r: (r["CanonicalKey"], r["AuthorPosition"], r["ResearcherKey"]))
    return dim_researchers, bridges, seed_services


def _classify_quadrant(centrality: float, density: float, med_c: float, med_d: float) -> str:
    if centrality >= med_c and density >= med_d:
        return "Motor"
    if centrality < med_c and density >= med_d:
        return "Niche"
    if centrality >= med_c and density < med_d:
        return "Basic"
    return "Emerging or Declining"


def _build_topics_and_bridge(
    publications: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Compute per-period Callon Centrality x Density quadrants and topic bridges."""
    # Group publication-topic links by period
    period_pub_topics: dict[str, dict[str, list[dict[str, Any]]]] = {}
    topic_meta: dict[str, dict[str, str]] = {}
    bridges: list[dict[str, Any]] = []

    for pub in publications:
        canon_key = _pub_canonical_key(pub)
        period = assign_temporal_period(pub.get("PublicationYear"))
        raw_topics = pub.get("Topics") or []
        seen_topics: set[str] = set()
        for idx, topic in enumerate(raw_topics):
            topic_id = _clean_text(topic.get("TopicId"))
            if not topic_id or topic_id in seen_topics:
                continue
            seen_topics.add(topic_id)
            domain = _clean_text(topic.get("Domain"))
            field = _clean_text(topic.get("Field"))
            subfield = _clean_text(topic.get("Subfield"))
            topic_name = _clean_text(topic.get("TopicName"))
            topic_meta.setdefault(topic_id, {
                "TopicId": topic_id,
                "Domain": domain,
                "Field": field,
                "Subfield": subfield,
                "TopicName": topic_name,
                "StrategicPriorityTag": classify_strategic_priority(topic_name, domain, field, subfield),
            })
            weight = float(topic.get("Weight", 1.0))
            is_primary = bool(topic.get("IsPrimary", idx == 0))
            period_pub_topics.setdefault(period, {}).setdefault(canon_key, []).append({
                "TopicId": topic_id,
                "Weight": weight,
                "IsPrimary": is_primary,
            })
            bridges.append({
                "CanonicalKey": canon_key,
                "IsPrimary": is_primary,
                "Period": period,
                "TopicId": topic_id,
                "Weight": round(weight, 6),
            })

    dim_topics: list[dict[str, Any]] = []
    for period in sorted(period_pub_topics):
        pub_map = period_pub_topics[period]
        pub_count: dict[str, int] = {}
        cooccur: dict[tuple[str, str], int] = {}

        for items in pub_map.values():
            tids = sorted({it["TopicId"] for it in items})
            for tid in tids:
                pub_count[tid] = pub_count.get(tid, 0) + 1
            for i, t1 in enumerate(tids):
                for t2 in tids[i + 1 :]:
                    pair = (t1, t2)
                    cooccur[pair] = cooccur.get(pair, 0) + 1

        tids_in_period = sorted(pub_count)
        subfields = {tid: topic_meta[tid]["Subfield"] for tid in tids_in_period}

        def equiv(a: str, b: str) -> float:
            pair = (a, b) if a < b else (b, a)
            cij = cooccur.get(pair, 0)
            if cij == 0:
                return 0.0
            return (cij * cij) / (pub_count[a] * pub_count[b])

        raw_metrics: dict[str, tuple[float, float]] = {}
        for tid in tids_in_period:
            sf = subfields[tid]
            siblings = [other for other in tids_in_period if other != tid and sf and subfields[other] == sf]
            externals = [other for other in tids_in_period if other != tid and other not in siblings]

            centrality = 10.0 * sum(equiv(tid, other) for other in externals)
            if siblings:
                density = 100.0 * (sum(equiv(tid, other) for other in siblings) / len(siblings))
            else:
                density = 0.0
            raw_metrics[tid] = (round(centrality, 4), round(density, 4))

        med_c = median(v[0] for v in raw_metrics.values()) if raw_metrics else 0.0
        med_d = median(v[1] for v in raw_metrics.values()) if raw_metrics else 0.0

        for tid in tids_in_period:
            c_val, d_val = raw_metrics[tid]
            meta = topic_meta[tid]
            dim_topics.append({
                "CallonCentrality": c_val,
                "CallonDensity": d_val,
                "Domain": meta["Domain"],
                "Field": meta["Field"],
                "Period": period,
                "PublicationCount": pub_count[tid],
                "Quadrant": _classify_quadrant(c_val, d_val, med_c, med_d),
                "StrategicPriorityTag": meta["StrategicPriorityTag"],
                "Subfield": meta["Subfield"],
                "TopicId": tid,
                "TopicName": meta["TopicName"],
            })

    dim_topics.sort(key=lambda r: (r["Period"], r["TopicId"]))
    bridges.sort(key=lambda r: (r["CanonicalKey"], r["Period"], r["TopicId"]))
    return dim_topics, bridges


def _build_citation_facts(
    inputs: dict[str, Any],
    publications: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    facts: dict[tuple[str, int], dict[str, Any]] = {}

    def add_row(canon_key: str, row: dict[str, Any]) -> None:
        yr_raw = row.get("CitationYear")
        if yr_raw in (None, ""):
            return
        yr = int(yr_raw)
        facts[(canon_key, yr)] = {
            "CanonicalKey": canon_key,
            "CitationCount": int(row.get("CitationCount") or 0),
            "CitationYear": yr,
            "FWCI": round(float(row.get("FWCI") or 0.0), 4),
            "IsTop10Pct": bool(row.get("IsTop10Pct", False)),
        }

    for row in inputs.get("publication_citations", []):
        canon_key = _clean_text(row.get("CanonicalKey"))
        if canon_key:
            add_row(canon_key, row)

    for pub in publications:
        canon_key = _pub_canonical_key(pub)
        for cy in pub.get("CitationYears") or pub.get("CitationsByYear") or []:
            add_row(canon_key, cy)
        if "CitationYear" in pub:
            add_row(canon_key, pub)

    return [facts[k] for k in sorted(facts)]


def _build_orgs_and_bridge(
    inputs: dict[str, Any],
    publications: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    orgs: dict[str, dict[str, Any]] = {}
    bridges: set[tuple[str, str]] = set()

    def register_org(row: dict[str, Any]) -> str:
        ror_id = _clean_text(row.get("RORId"))
        if not ror_id:
            return ""
        country = _clean_text(row.get("CountryCode")).upper()
        is_domestic = row.get("IsDomestic")
        if is_domestic is None:
            is_domestic = country == "AU"
        orgs.setdefault(ror_id, {
            "CountryCode": country,
            "IsDomestic": bool(is_domestic),
            "OrgName": _clean_text(row.get("OrgName")),
            "RORId": ror_id,
        })
        return ror_id

    for row in inputs.get("collaborator_orgs", []):
        register_org(row)

    for pub in publications:
        canon_key = _pub_canonical_key(pub)
        for org in pub.get("Organizations") or pub.get("CollaboratorOrgs") or []:
            ror_id = register_org(org)
            if ror_id:
                bridges.add((canon_key, ror_id))

    dim_orgs = sorted(orgs.values(), key=lambda r: r["RORId"])
    bridge_rows = [
        {"CanonicalKey": ck, "RORId": ror}
        for ck, ror in sorted(bridges)
    ]
    return dim_orgs, bridge_rows


def _is_chhhs_attributed_grant(row: dict[str, Any]) -> bool:
    if row.get("IsCHHHSAttributed") is not None:
        return bool(row["IsCHHHSAttributed"])
    corpus = " ".join(
        _clean_text(row.get(f))
        for f in ("AttributedOrg", "Recipient", "Institution", "HostOrganisation", "LeadOrganisation")
    )
    return _is_chhhs_text(corpus)


def triage_grant_opportunity(row: dict[str, Any], reference_date: date) -> dict[str, Any]:
    """Classify a grant opportunity into Eligible Open, Closing Soon, Closed, or Out of Scope."""
    opp_key = _clean_text(row.get("OpportunityKey"))
    title = _clean_text(row.get("Title"))
    funder = _clean_text(row.get("Funder"))
    relevance = _clean_text(row.get("CHHHSRelevance")) or "Unknown"
    review_status = _clean_text(row.get("ReviewStatus")) or "Needs Review"
    status = _clean_text(row.get("Status"))
    eligibility = _clean_text(row.get("Eligibility"))
    deadline_date = _parse_date(row.get("Deadline") or row.get("DeadlineBrisbaneDate"))
    days_to_deadline = (deadline_date - reference_date).days if deadline_date is not None else None

    if review_status in ("Eligible Open", "Closing Soon", "Closed", "Out of Scope"):
        triage_status = review_status
    elif (
        relevance.casefold() in ("out of scope", "not relevant", "low", "ineligible", "false")
        or status.casefold() == "out of scope"
        or "ineligible" in eligibility.casefold()
        or "not eligible" in eligibility.casefold()
    ):
        triage_status = "Out of Scope"
    elif status.casefold() == "closed" or (days_to_deadline is not None and days_to_deadline < 0):
        triage_status = "Closed"
    elif days_to_deadline is not None and 0 <= days_to_deadline <= 30:
        triage_status = "Closing Soon"
    else:
        triage_status = "Eligible Open"

    return {
        "CHHHSRelevance": relevance,
        "DaysToDeadline": days_to_deadline,
        "Deadline": deadline_date.isoformat() if deadline_date is not None else "",
        "Funder": funder,
        "IsCHHHSAttributed": _is_chhhs_attributed_grant(row),
        "OpportunityKey": opp_key,
        "ReviewStatus": review_status,
        "Title": title,
        "TriageStatus": triage_status,
    }


def filter_chhhs_attributed_awards(rows: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return only CHHHS-attributed award/grant rows in deterministic order."""
    attributed = [
        dict(row) for row in rows
        if _is_chhhs_attributed_grant(row)
    ]
    attributed.sort(key=lambda r: (_clean_text(r.get("OpportunityKey")), _clean_text(r.get("Title"))))
    return attributed


def _build_grants_triaged(inputs: dict[str, Any], ref_date: date) -> list[dict[str, Any]]:
    raw_grants = inputs.get("grants") or inputs.get("opportunities") or []
    triaged = [triage_grant_opportunity(row, ref_date) for row in raw_grants]
    triaged.sort(key=lambda r: (r["TriageStatus"], r["Deadline"] or "9999-12-31", r["OpportunityKey"]))
    return triaged


def _build_source_freshness(inputs: dict[str, Any], ref_date: date) -> list[dict[str, Any]]:
    raw_sources = inputs.get("sources") or inputs.get("source_freshness") or []
    ref_dt = datetime(ref_date.year, ref_date.month, ref_date.day, 23, 59, 59, tzinfo=UTC)
    rows: list[dict[str, Any]] = []

    for src in raw_sources:
        name = _clean_text(src.get("SourceName"))
        committed_raw = _clean_text(src.get("LastCommittedUTC"))
        committed_dt = _parse_utc_datetime(committed_raw)
        row_count = int(src.get("RowCount") or 0)
        prev_count = src.get("PreviousRowCount")
        if src.get("DeltaPct") is not None:
            delta_pct = round(float(src["DeltaPct"]), 2)
        elif prev_count not in (None, 0):
            delta_pct = round(((row_count - int(prev_count)) / int(prev_count)) * 100.0, 2)
        else:
            delta_pct = 0.0

        explicit_status = _clean_text(src.get("Status"))
        max_stale_hours = float(src.get("SLAHours") or src.get("MaxStaleHours") or _DEFAULT_STALE_HOURS)

        if (
            explicit_status == "Blocked"
            or bool(src.get("Blocked"))
            or bool(_clean_text(src.get("Error")))
            or committed_dt is None
            or (prev_count is not None and int(prev_count) > 0 and row_count == 0)
        ):
            status = "Blocked"
        elif explicit_status == "Stale" or ((ref_dt - committed_dt).total_seconds() / 3600.0) > max_stale_hours:
            status = "Stale"
        else:
            status = "Healthy"

        rows.append({
            "DeltaPct": delta_pct,
            "LastCommittedUTC": committed_raw,
            "RowCount": row_count,
            "SourceName": name,
            "Status": status,
        })

    rows.sort(key=lambda r: r["SourceName"])
    return rows


def build_star_schema(
    inputs: dict[str, Any],
    *,
    reference_date: str | None = None,
) -> dict[str, list[dict[str, Any]]]:
    """Deterministically build all 10 bibliometrics star-schema and triage tables."""
    ref_date = _parse_date(reference_date) if reference_date else date.today()
    if ref_date is None:
        raise ValueError(f"Invalid reference_date: {reference_date!r}")

    publications = list(inputs.get("dora_records") or inputs.get("publications") or [])

    dim_researcher, bridge_pub_researcher, seed_services = _build_researchers_and_bridge(inputs, publications)
    dim_clinical_service = _build_clinical_services(inputs, seed_services)
    dim_topic, bridge_pub_topic = _build_topics_and_bridge(publications)
    fact_citation_year = _build_citation_facts(inputs, publications)
    dim_org, bridge_pub_org = _build_orgs_and_bridge(inputs, publications)
    grants_triaged = _build_grants_triaged(inputs, ref_date)
    source_freshness = _build_source_freshness(inputs, ref_date)

    return {
        "BridgePublicationOrg": bridge_pub_org,
        "BridgePublicationResearcher": bridge_pub_researcher,
        "BridgePublicationTopic": bridge_pub_topic,
        "DimClinicalService": dim_clinical_service,
        "DimCollaboratorOrg": dim_org,
        "DimResearcher": dim_researcher,
        "DimTopic": dim_topic,
        "FactPublicationCitationYear": fact_citation_year,
        "GrantsTriaged": grants_triaged,
        "SourceFreshnessSLA": source_freshness,
    }


def _load_inputs(input_dir: Path) -> dict[str, Any]:
    bundle_path = input_dir / "inputs.json"
    if bundle_path.is_file():
        return json.loads(bundle_path.read_text(encoding="utf-8"))
    inputs: dict[str, Any] = {}
    for path in sorted(input_dir.glob("*.json")):
        inputs[path.stem] = json.loads(path.read_text(encoding="utf-8"))
    return inputs


def write_star_schema_snapshot(
    input_dir: Path,
    output_dir: Path,
    *,
    reference_date: str | None = None,
) -> dict[str, Any]:
    """Write deterministic table JSON files and SHA-256 manifest.json."""
    inputs = _load_inputs(input_dir)
    tables = build_star_schema(inputs, reference_date=reference_date)
    output_dir.mkdir(parents=True, exist_ok=True)

    manifest_tables: dict[str, dict[str, Any]] = {}
    for table_name in sorted(tables):
        rows = tables[table_name]
        payload = json.dumps(rows, sort_keys=True, indent=2) + "\n"
        filename = f"{table_name}.json"
        (output_dir / filename).write_text(payload, encoding="utf-8")
        manifest_tables[table_name] = {
            "file": filename,
            "row_count": len(rows),
            "sha256": hashlib.sha256(payload.encode("utf-8")).hexdigest(),
        }

    manifest = {
        "reference_date": reference_date or date.today().isoformat(),
        "tables": manifest_tables,
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--reference-date", default=None, help="YYYY-MM-DD")
    args = parser.parse_args(argv)
    write_star_schema_snapshot(
        args.input_dir,
        args.output_dir,
        reference_date=args.reference_date,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
