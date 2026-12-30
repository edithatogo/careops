"""Cross-domain identity, candidate gating, and read-only consumer bridge.

SPDX-License-Identifier: Apache-2.0
Composes scripts.publication_relationship_assurance.reconcile without
duplicating it. Never promotes affiliation mentions to employment, topical
grant matches to confirmed awards, or service keywords to authorship.
"""
from __future__ import annotations

import re

from scripts.publication_relationship_assurance import reconcile
from scripts.source_relationship_evidence import normalise_doi

_ORCID_RE = re.compile(r"^(\d{4})-(\d{4})-(\d{4})-(\d{3}[\dX])$")
_ROR_RE = re.compile(r"^https://ror\.org/0[a-hj-km-np-tv-z0-9]{6}\d{2}$")
_DOI_RE = re.compile(r"^10\.\d{4,9}/\S{1,500}$")
_PMID_RE = re.compile(r"^[1-9]\d*$")
_KEY_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{1,127}$")
_CONSUMERS = frozenset({"grants", "improvement", "catalogue", "decisions"})
_PROHIBITED_AUTO_BASES = frozenset({
    "service_keyword_only",
    "name_only",
    "topical_grant_match",
    "affiliation_as_employment",
})


def _orcid_checksum_valid(digits_and_check: str) -> bool:
    total = 0
    for ch in digits_and_check[:-1]:
        total = (total + int(ch)) * 2
    remainder = total % 11
    result = (12 - remainder) % 11
    expected = "X" if result == 10 else str(result)
    return digits_and_check[-1] == expected


def validate_canonical_identity(kind: str, value: str) -> str:
    """Validate and canonicalise a source-qualified identifier."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"empty {kind} identifier")
    raw = value.strip()
    if kind == "orcid":
        cleaned = re.sub(r"^https?://orcid\.org/", "", raw, flags=re.I).upper()
        match = _ORCID_RE.fullmatch(cleaned)
        if not match:
            raise ValueError("invalid ORCID format")
        compact = cleaned.replace("-", "")
        if not _orcid_checksum_valid(compact):
            raise ValueError("invalid ORCID ISO 7064 checksum")
        return f"https://orcid.org/{cleaned}"
    if kind == "ror":
        cleaned = raw.lower()
        if not cleaned.startswith("https://"):
            cleaned = f"https://ror.org/{cleaned.removeprefix('ror:')}"
        if not _ROR_RE.fullmatch(cleaned):
            raise ValueError("invalid ROR identifier")
        return cleaned
    if kind == "doi":
        norm = normalise_doi(raw)
        if not norm or not _DOI_RE.fullmatch(norm):
            raise ValueError("invalid DOI identifier")
        return norm
    if kind == "pmid":
        if not _PMID_RE.fullmatch(raw):
            raise ValueError("invalid PMID identifier")
        return raw
    if kind in {"award_key", "study_key"}:
        if not _KEY_RE.fullmatch(raw):
            raise ValueError(f"invalid {kind} identifier")
        return raw
    raise ValueError(f"unsupported identifier kind: {kind!r}")


def assess_cross_domain_candidates(
    observations,
    *,
    canonical_keys,
    verify_evidence,
    reviews=None,
    verify_review=None,
    previous=None,
):
    """Gate weak heuristic claims and delegate qualified edges to reconcile()."""
    admitted = []
    held_weak = []
    for obs in observations:
        basis = obs.get("evidence_basis", "")
        if basis in _PROHIBITED_AUTO_BASES:
            held_weak.append({
                "publication_key": obs.get("publication_key"),
                "predicate": obs.get("predicate"),
                "evidence_basis": basis,
                "status": "held_insufficient_basis",
                "auto_promoted": False,
            })
            continue
        admitted.append(obs)
    reconciled, dependencies = reconcile(
        admitted,
        canonical_keys=canonical_keys,
        verify_evidence=verify_evidence,
        reviews=reviews,
        verify_review=verify_review,
        previous=previous,
    )
    return {
        "relationships": reconciled,
        "dependencies": dependencies,
        "held_weak_claims": held_weak,
        "employment_inferred": False,
        "auto_promoted": False,
    }


def project_readonly_consumers(
    reconciled: dict,
    *,
    consumers=("grants", "improvement", "catalogue", "decisions"),
) -> dict:
    """Emit read-only, identifier+status+provenance snapshots per optional consumer."""
    unknown = set(consumers) - _CONSUMERS
    if unknown:
        raise ValueError(f"unsupported consumer(s): {sorted(unknown)}")
    confirmed_statuses = frozenset({"verified_by_rule", "verified_by_reviewer"})
    verified = []
    non_verified = []
    for key in sorted(reconciled):
        rec = reconciled[key]
        entry = {
            "relationship_key": key,
            "publication_key": rec["publication_key"],
            "predicate": rec["predicate"],
            "subject": list(rec["subject"]),
            "object": list(rec["object"]),
            "status": rec["status"],
            "revision": rec["revision"],
            "supporting_origins": list(rec["supporting_origins"]),
        }
        if rec["status"] in confirmed_statuses:
            verified.append(entry)
        else:
            non_verified.append(entry)
    return {
        name: {
            "consumer": name,
            "schema": "careops-rims.readonly-relationship-consumer/1",
            "write_authority": False,
            "premium_required": False,
            "confirmed_count": len(verified),
            "candidate_or_held_count": len(non_verified),
            "confirmed": verified,
            "non_confirmed": non_verified,
        }
        for name in consumers
    }
