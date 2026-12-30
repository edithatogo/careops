"""Build deterministic CHHHS bibliometrics star-schema snapshots and funding triage.

Pure stdlib-only transformation emitting 15 normalized star-schema and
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

ALL_17_SOURCES: tuple[str, ...] = (
    "PubMed",
    "DoRA",
    "Europe PMC",
    "OpenAlex",
    "Semantic Scholar",
    "Crossref",
    "OpenCitations",
    "DataCite",
    "ClinicalTrials.gov",
    "ROR",
    "ARDC",
    "ARC",
    "NHMRC",
    "MRFF",
    "QGIP",
    "GrantConnect",
    "NIH",
)

ZERO_KEY_ADDED_SOURCES: tuple[str, ...] = (
    "NIH iCite",
    "ORCID",
    "Unpaywall",
    "ANZCTR",
    "Zenodo",
    "bioRxiv/medRxiv",
    "DOAJ",
    "OpenAIRE",
)

ALL_25_SOURCES: tuple[str, ...] = ALL_17_SOURCES + ZERO_KEY_ADDED_SOURCES

_BIBLIOGRAPHIC_SOURCES: frozenset[str] = frozenset({
    "PubMed",
    "DoRA",
    "Europe PMC",
    "OpenAlex",
    "Semantic Scholar",
    "Crossref",
    "OpenCitations",
    "DataCite",
    "NIH iCite",
    "bioRxiv/medRxiv",
    "DOAJ",
    "OpenAIRE",
})

_CITATION_SOURCES: frozenset[str] = frozenset({
    "OpenAlex",
    "Crossref",
    "Semantic Scholar",
    "OpenCitations",
    "NIH iCite",
})

_COLLAB_SCOPES: frozenset[str] = frozenset({
    "Internal Cross-Site",
    "Internal Cross-Service",
    "External Australian",
    "International",
})

_LINKED_ENTITY_TYPES: frozenset[str] = frozenset({
    "Grant",
    "ClinicalTrial",
    "Dataset",
})

_SOURCE_ALIASES: dict[str, str] = {
    re.sub(r"[^a-z0-9]", "", s.casefold()): s for s in ALL_25_SOURCES
}
_SOURCE_ALIASES.update({
    "clinicaltrials": "ClinicalTrials.gov",
    "icite": "NIH iCite",
    "biorxiv": "bioRxiv/medRxiv",
    "medrxiv": "bioRxiv/medRxiv",
    "orcid": "ORCID",
    "unpaywall": "Unpaywall",
    "anzctr": "ANZCTR",
    "zenodo": "Zenodo",
    "doaj": "DOAJ",
    "openaire": "OpenAIRE",
})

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
    "FactSourcePresence",
    "FactMultiSourceCitations",
    "BridgeCoAuthorship",
    "BridgeOutputGrantTrial",
    "FactClinicalTranslation",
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


def _normalize_source_name(value: Any) -> str:
    text = _clean_text(value)
    if not text:
        raise ValueError("SourceName must not be empty")
    canonical = _SOURCE_ALIASES.get(re.sub(r"[^a-z0-9]", "", text.casefold()))
    if canonical is None:
        raise ValueError(f"Unsupported SourceName: {text!r}")
    return canonical


def _normalize_fields_contributed(raw: Any) -> list[str]:
    if raw is None:
        return []
    if isinstance(raw, str):
        parts = [_clean_text(p) for p in re.split(r"[,;|]", raw)]
        return sorted({p for p in parts if p})
    if isinstance(raw, Iterable):
        return sorted({_clean_text(p) for p in raw if _clean_text(p)})
    return []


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
        raw_topics = pub.get("Topics") if pub.get("Topics") is not None else (pub.get("topics") or [])
        seen_topics: set[str] = set()
        for idx, topic in enumerate(raw_topics):
            topic_id = _clean_text(topic.get("TopicId") or topic.get("id"))
            if not topic_id or topic_id in seen_topics:
                continue
            seen_topics.add(topic_id)
            raw_domain = topic.get("Domain") if topic.get("Domain") is not None else topic.get("domain")
            raw_field = topic.get("Field") if topic.get("Field") is not None else topic.get("field")
            raw_subfield = topic.get("Subfield") if topic.get("Subfield") is not None else topic.get("subfield")
            domain = _clean_text(raw_domain.get("display_name") if isinstance(raw_domain, dict) else raw_domain)
            field = _clean_text(raw_field.get("display_name") if isinstance(raw_field, dict) else raw_field)
            subfield = _clean_text(raw_subfield.get("display_name") if isinstance(raw_subfield, dict) else raw_subfield)
            topic_name = _clean_text(topic.get("TopicName") or topic.get("display_name"))
            topic_meta.setdefault(topic_id, {
                "TopicId": topic_id,
                "Domain": domain,
                "Field": field,
                "Subfield": subfield,
                "TopicName": topic_name,
                "StrategicPriorityTag": classify_strategic_priority(topic_name, domain, field, subfield),
            })
            raw_weight = topic.get("Weight") if topic.get("Weight") is not None else topic.get("score")
            weight = float(raw_weight if raw_weight is not None else 1.0)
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


def _build_fact_source_presence(
    inputs: dict[str, Any],
    publications: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    deduped: dict[tuple[str, str, str], dict[str, Any]] = {}

    def register(row: dict[str, Any], *, default_entity_type: str = "Publication", default_key: str = "") -> None:
        raw_src = row.get("SourceName") or row.get("Source")
        if not _clean_text(raw_src):
            return
        source_name = _normalize_source_name(raw_src)
        entity_type = _clean_text(row.get("EntityType")) or default_entity_type
        canon_key = _clean_text(row.get("CanonicalKey")) or default_key
        if not canon_key:
            return
        found_flag = bool(row.get("FoundFlag", True))
        fields = _normalize_fields_contributed(row.get("FieldsContributed"))
        key = (entity_type, canon_key, source_name)
        existing = deduped.get(key)
        if existing is None:
            deduped[key] = {
                "CanonicalKey": canon_key,
                "EntityType": entity_type,
                "FieldsContributed": fields,
                "FirstObservedUTC": _clean_text(row.get("FirstObservedUTC")),
                "FoundFlag": found_flag,
                "IsUniqueToSource": False,
                "LastVerifiedUTC": _clean_text(row.get("LastVerifiedUTC")),
                "SourceName": source_name,
                "SourceNativeId": _clean_text(row.get("SourceNativeId")),
            }
        else:
            existing["FoundFlag"] = existing["FoundFlag"] or found_flag
            existing["FieldsContributed"] = sorted(set(existing["FieldsContributed"]) | set(fields))
            if not existing["SourceNativeId"]:
                existing["SourceNativeId"] = _clean_text(row.get("SourceNativeId"))
            first_obs = _clean_text(row.get("FirstObservedUTC"))
            if first_obs and (not existing["FirstObservedUTC"] or first_obs < existing["FirstObservedUTC"]):
                existing["FirstObservedUTC"] = first_obs
            last_ver = _clean_text(row.get("LastVerifiedUTC"))
            if last_ver and last_ver > existing["LastVerifiedUTC"]:
                existing["LastVerifiedUTC"] = last_ver

    for row in inputs.get("source_presence", []):
        register(row)

    for pub in publications:
        canon_key = _pub_canonical_key(pub)
        for item in pub.get("SourcePresence") or pub.get("source_presence") or []:
            if isinstance(item, str):
                register({"SourceName": item}, default_entity_type="Publication", default_key=canon_key)
            else:
                register(item, default_entity_type="Publication", default_key=canon_key)

    for grant in inputs.get("grants") or inputs.get("opportunities") or []:
        opp_key = _clean_text(grant.get("OpportunityKey"))
        for item in grant.get("SourcePresence") or grant.get("source_presence") or []:
            if isinstance(item, str):
                register({"SourceName": item}, default_entity_type="Grant", default_key=opp_key)
            else:
                register(item, default_entity_type="Grant", default_key=opp_key)

    found_sources_by_key: dict[str, set[str]] = {}
    for row in deduped.values():
        if row["FoundFlag"]:
            found_sources_by_key.setdefault(row["CanonicalKey"], set()).add(row["SourceName"])

    rows = list(deduped.values())
    for row in rows:
        row["IsUniqueToSource"] = (
            row["FoundFlag"] and len(found_sources_by_key.get(row["CanonicalKey"], ())) == 1
        )
    rows.sort(key=lambda r: (r["EntityType"], r["CanonicalKey"], r["SourceName"]))
    return rows


def summarize_source_coverage(presence_rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Summarize per-source counts, unique counts, DoRA gap, and pairwise overlap."""
    sources_by_key: dict[str, set[str]] = {}
    pub_sources_by_key: dict[str, set[str]] = {}

    for row in presence_rows:
        if not bool(row.get("FoundFlag", True)):
            continue
        canon_key = _clean_text(row.get("CanonicalKey"))
        raw_src = row.get("SourceName")
        if not canon_key or not _clean_text(raw_src):
            continue
        source_name = _normalize_source_name(raw_src)
        sources_by_key.setdefault(canon_key, set()).add(source_name)
        entity_type = _clean_text(row.get("EntityType")) or "Publication"
        if entity_type == "Publication":
            pub_sources_by_key.setdefault(canon_key, set()).add(source_name)

    source_counts: dict[str, int] = {}
    unique_to_source_counts: dict[str, int] = {}
    overlap_counts: dict[str, dict[str, int]] = {}

    for srcs in sources_by_key.values():
        sorted_srcs = sorted(srcs)
        for s in sorted_srcs:
            source_counts[s] = source_counts.get(s, 0) + 1
            if len(sorted_srcs) == 1:
                unique_to_source_counts[s] = unique_to_source_counts.get(s, 0) + 1
        for s1 in sorted_srcs:
            inner = overlap_counts.setdefault(s1, {})
            for s2 in sorted_srcs:
                inner[s2] = inner.get(s2, 0) + 1

    dora_gap_count = sum(
        1
        for srcs in pub_sources_by_key.values()
        if "DoRA" not in srcs and any(s in _BIBLIOGRAPHIC_SOURCES for s in srcs)
    )

    return {
        "dora_gap_count": dora_gap_count,
        "pairwise_overlap": {
            s1: dict(sorted(overlap_counts[s1].items()))
            for s1 in sorted(overlap_counts)
        },
        "source_counts": dict(sorted(source_counts.items())),
        "unique_to_source_counts": dict(sorted(unique_to_source_counts.items())),
    }


def _build_fact_multi_source_citations(
    inputs: dict[str, Any],
    publications: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    deduped: dict[tuple[str, str], dict[str, Any]] = {}

    def register(row: dict[str, Any], *, default_key: str = "") -> None:
        canon_key = _clean_text(row.get("CanonicalKey")) or default_key
        raw_src = row.get("SourceName") or row.get("Source")
        if not canon_key or not _clean_text(raw_src):
            return
        source_name = _normalize_source_name(raw_src)
        if source_name not in _CITATION_SOURCES:
            raise ValueError(f"Unsupported citation source: {source_name!r}")
        deduped[(canon_key, source_name)] = {
            "CanonicalKey": canon_key,
            "CitationCount": int(row.get("CitationCount") or 0),
            "RetrievedUTC": _clean_text(row.get("RetrievedUTC")),
            "SourceName": source_name,
        }

    for row in inputs.get("multi_source_citations", []):
        register(row)

    for pub in publications:
        canon_key = _pub_canonical_key(pub)
        for item in pub.get("MultiSourceCitations") or pub.get("multi_source_citations") or []:
            register(item, default_key=canon_key)

    return [deduped[k] for k in sorted(deduped)]


def _build_bridge_co_authorship(
    inputs: dict[str, Any],
    publications: list[dict[str, Any]],
    dim_researchers: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    res_by_key = {r["ResearcherKey"]: r for r in dim_researchers}
    res_by_orcid = {r["ORCID"]: r["ResearcherKey"] for r in dim_researchers if r["ORCID"]}
    res_by_name = {_norm_name(r["DisplayName"]): r["ResearcherKey"] for r in dim_researchers}

    counts: dict[tuple[str, str, str, str, str, int | None], int] = {}

    def add_pair(
        *,
        chhhs_key: str,
        collab_name: str,
        collab_orcid: str,
        collab_ror: str,
        scope: str,
        year: int | None,
        papers: int = 1,
    ) -> None:
        if scope not in _COLLAB_SCOPES:
            raise ValueError(f"Unsupported CollaborationScope: {scope!r}")
        bucket = (chhhs_key, collab_name, collab_orcid, collab_ror, scope, year)
        counts[bucket] = counts.get(bucket, 0) + papers

    for row in inputs.get("co_authorships", []):
        chhhs_key = _clean_text(row.get("CHHHSResearcherKey"))
        collab_name = _clean_text(row.get("CollaboratorName"))
        if not chhhs_key or not collab_name:
            continue
        yr_raw = row.get("Year")
        add_pair(
            chhhs_key=chhhs_key,
            collab_name=collab_name,
            collab_orcid=_norm_orcid(row.get("CollaboratorORCID")),
            collab_ror=_clean_text(row.get("CollaboratorOrgROR")),
            scope=_clean_text(row.get("CollaborationScope")),
            year=int(yr_raw) if yr_raw not in (None, "") else None,
            papers=int(row.get("CoAuthoredPapers") or 1),
        )

    for pub in publications:
        pub_year_raw = pub.get("PublicationYear")
        pub_year = int(pub_year_raw) if pub_year_raw not in (None, "") else None
        authors = pub.get("Authors")
        if not isinstance(authors, list) or len(authors) < 2:
            continue

        chhhs_on_pub: list[str] = []
        seen_chhhs: set[str] = set()
        externals_on_pub: list[dict[str, str]] = []

        for author in authors:
            if isinstance(author, str):
                a_name = _clean_text(author)
                a_orcid = ""
                a_ror = ""
                a_country = ""
                is_domestic = None
                a_is_chhhs = None
            else:
                a_name = _clean_text(author.get("AuthorName") or author.get("DisplayName") or author.get("Name"))
                a_orcid = _norm_orcid(author.get("ORCID") or author.get("AuthorORCID"))
                a_ror = _clean_text(author.get("RORId") or author.get("OrgROR") or author.get("CollaboratorOrgROR"))
                a_country = _clean_text(author.get("CountryCode")).upper()
                is_domestic = author.get("IsDomestic")
                a_is_chhhs = author.get("IsCHHHS")

            res_key = res_by_orcid.get(a_orcid) if a_orcid else None
            if not res_key and a_name:
                res_key = res_by_name.get(_norm_name(a_name))

            if res_key and a_is_chhhs is not False:
                if res_key not in seen_chhhs:
                    seen_chhhs.add(res_key)
                    chhhs_on_pub.append(res_key)
            elif a_name:
                if a_country:
                    scope = "External Australian" if a_country == "AU" else "International"
                elif is_domestic is not None:
                    scope = "External Australian" if bool(is_domestic) else "International"
                else:
                    scope = "External Australian"
                externals_on_pub.append({
                    "name": a_name,
                    "orcid": a_orcid,
                    "ror": a_ror,
                    "scope": scope,
                })

        if not chhhs_on_pub:
            continue

        # Internal Cross-Site / Cross-Service pairs among CHHHS researchers
        for i, k1 in enumerate(chhhs_on_pub):
            r1 = res_by_key[k1]
            for k2 in chhhs_on_pub[i + 1 :]:
                r2 = res_by_key[k2]
                if r1["SiteKey"] != r2["SiteKey"]:
                    scope = "Internal Cross-Site"
                elif r1["ServiceCode"] != r2["ServiceCode"]:
                    scope = "Internal Cross-Service"
                else:
                    continue
                add_pair(
                    chhhs_key=k1,
                    collab_name=r2["DisplayName"],
                    collab_orcid=r2["ORCID"],
                    collab_ror="",
                    scope=scope,
                    year=pub_year,
                )
                add_pair(
                    chhhs_key=k2,
                    collab_name=r1["DisplayName"],
                    collab_orcid=r1["ORCID"],
                    collab_ror="",
                    scope=scope,
                    year=pub_year,
                )

            for ext in externals_on_pub:
                add_pair(
                    chhhs_key=k1,
                    collab_name=ext["name"],
                    collab_orcid=ext["orcid"],
                    collab_ror=ext["ror"],
                    scope=ext["scope"],
                    year=pub_year,
                )

    rows = [
        {
            "CHHHSResearcherKey": ck,
            "CoAuthoredPapers": n,
            "CollaborationScope": scope,
            "CollaboratorName": cname,
            "CollaboratorORCID": corcid,
            "CollaboratorOrgROR": cror,
            "Year": yr,
        }
        for (ck, cname, corcid, cror, scope, yr), n in counts.items()
    ]
    rows.sort(
        key=lambda r: (
            r["CHHHSResearcherKey"],
            r["Year"] if r["Year"] is not None else -1,
            r["CollaborationScope"],
            r["CollaboratorName"],
            r["CollaboratorORCID"],
            r["CollaboratorOrgROR"],
        )
    )
    return rows


def _build_bridge_output_grant_trial(
    inputs: dict[str, Any],
    publications: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    deduped: set[tuple[str, str, str, str, str]] = set()

    def register(row: dict[str, Any], *, default_key: str = "", default_type: str = "") -> None:
        canon_key = _clean_text(row.get("CanonicalKey")) or default_key
        entity_type = _clean_text(row.get("LinkedEntityType")) or default_type
        linked_id = _clean_text(
            row.get("LinkedId") or row.get("GrantId") or row.get("OpportunityKey")
            or row.get("NCTId") or row.get("TrialId") or row.get("DatasetId") or row.get("id")
        )
        if not canon_key or not linked_id:
            return
        if entity_type not in _LINKED_ENTITY_TYPES:
            raise ValueError(f"Unsupported LinkedEntityType: {entity_type!r}")
        funder_or_reg = _clean_text(
            row.get("FunderOrRegistry") or row.get("Funder") or row.get("Registry") or row.get("Repository")
        )
        link_source = _clean_text(row.get("LinkSource") or row.get("SourceName"))
        deduped.add((canon_key, entity_type, linked_id, funder_or_reg, link_source))

    for row in inputs.get("output_grant_trials", []):
        register(row)

    for pub in publications:
        canon_key = _pub_canonical_key(pub)
        for item in pub.get("OutputGrantTrials") or pub.get("output_grant_trials") or []:
            register(item, default_key=canon_key)
        for item in pub.get("Grants") or []:
            register(item, default_key=canon_key, default_type="Grant")
        for item in pub.get("ClinicalTrials") or []:
            register(item, default_key=canon_key, default_type="ClinicalTrial")
        for item in pub.get("Datasets") or []:
            register(item, default_key=canon_key, default_type="Dataset")

    return [
        {
            "CanonicalKey": ck,
            "FunderOrRegistry": fr,
            "LinkSource": ls,
            "LinkedEntityType": et,
            "LinkedId": lid,
        }
        for ck, et, lid, fr, ls in sorted(deduped)
    ]


def _build_fact_clinical_translation(inputs: dict[str, Any]) -> list[dict[str, Any]]:
    raw_rows = inputs.get("clinical_translation") or inputs.get("icite_records") or []
    deduped: dict[str, dict[str, Any]] = {}
    for row in raw_rows:
        pmid = _clean_text(row.get("PMID") or row.get("pmid"))
        canon_key = _clean_text(row.get("CanonicalKey")) or (f"PMID:{pmid}" if pmid else "")
        if not canon_key:
            continue
        deduped[canon_key] = {
            "APT": round(float(row.get("APT") if row.get("APT") is not None else 0.0), 4),
            "AnimalScore": round(float(row.get("AnimalScore") if row.get("AnimalScore") is not None else 0.0), 4),
            "CanonicalKey": canon_key,
            "CitedByClinicalCount": int(row.get("CitedByClinicalCount") or 0),
            "HumanScore": round(float(row.get("HumanScore") if row.get("HumanScore") is not None else 0.0), 4),
            "IsClinical": bool(row.get("IsClinical", False)),
            "MolecularScore": round(float(row.get("MolecularScore") if row.get("MolecularScore") is not None else 0.0), 4),
            "OAStatus": _clean_text(row.get("OAStatus")),
            "PMID": pmid,
            "RCR": round(float(row.get("RCR") if row.get("RCR") is not None else 0.0), 4),
        }
    return [deduped[k] for k in sorted(deduped)]


def build_star_schema(
    inputs: dict[str, Any],
    *,
    reference_date: str | None = None,
) -> dict[str, list[dict[str, Any]]]:
    """Deterministically build all 15 bibliometrics star-schema and triage tables."""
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
    fact_source_presence = _build_fact_source_presence(inputs, publications)
    fact_multi_citations = _build_fact_multi_source_citations(inputs, publications)
    bridge_co_authorship = _build_bridge_co_authorship(inputs, publications, dim_researcher)
    bridge_output_grant_trial = _build_bridge_output_grant_trial(inputs, publications)
    fact_clinical_translation = _build_fact_clinical_translation(inputs)

    return {
        "BridgeCoAuthorship": bridge_co_authorship,
        "BridgeOutputGrantTrial": bridge_output_grant_trial,
        "BridgePublicationOrg": bridge_pub_org,
        "BridgePublicationResearcher": bridge_pub_researcher,
        "BridgePublicationTopic": bridge_pub_topic,
        "DimClinicalService": dim_clinical_service,
        "DimCollaboratorOrg": dim_org,
        "DimResearcher": dim_researcher,
        "DimTopic": dim_topic,
        "FactClinicalTranslation": fact_clinical_translation,
        "FactMultiSourceCitations": fact_multi_citations,
        "FactPublicationCitationYear": fact_citation_year,
        "FactSourcePresence": fact_source_presence,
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
