"""Qualify retained publication relationships and track revision dependencies.

SPDX-License-Identifier: Apache-2.0
Observation qualification and reviewer authority come from their existing
source adapters. The resulting evidence is usable without writing to a register.
"""

import re
from collections import defaultdict
from hashlib import sha256

from scripts.deploy_report_definition import strict
from scripts.outcome_persistence import digest
from scripts.source_assertion_persistence import recovered_revision
from scripts.source_relationship_evidence import normalise_doi

ENDPOINTS = {
    "authored_by": ("publication", "person"),
    "author_affiliated_with": ("person", "organisation"),
    "institutional_contribution": ("publication", "organisation"),
    "funded_by_award": ("publication", "award"),
    "part_of_study": ("publication", "study"),
    "has_related_output": ("research_output", "publication"),
    "publication_version_relation": ("publication", "publication"),
}
# These rules describe exact registry source relationships. Business links
# involving identity, local attribution or funding need an applicable review.
SOURCE_RULES = {
    "part_of_study": "study_registry_reference",
    "publication_version_relation": "original_publication_deposit",
}


def _key(value):
    if not isinstance(value, str) or not value or value != value.strip():
        raise ValueError("Exact relationship identity required")
    return value


def _hash(value):
    if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{64}", value):
        raise ValueError("Exact evidence digest required")
    return value


def reconcile(observations, *, canonical_keys, verify_evidence,
              reviews=None, verify_review=None, previous=None):
    """Return current decisions, dependent keys and their change disposition.

    The evidence verifier checks the source revision, original assertion origin,
    typed identifiers and applicable authority. A provider label is descriptive.
    The review verifier checks the actual review authority and current revision.
    """
    if not callable(verify_evidence) or (verify_review is not None and not callable(verify_review)):
        raise ValueError("Relationship evidence verifier required")
    register = {_key(key) for key in canonical_keys}
    grouped = defaultdict(dict)
    identity = {}
    for item in observations:
        publication = _key(item["publication_key"])
        predicate = item["predicate"]
        if predicate not in ENDPOINTS:
            raise ValueError("Unsupported publication relationship meaning")
        subject, obj = tuple(item["subject"]), tuple(item["object"])
        if len(subject) != 2 or len(obj) != 2 or (subject[0], obj[0]) != ENDPOINTS[predicate]:
            raise ValueError("Typed relationship direction required")
        _key(subject[1])
        _key(obj[1])
        if publication not in register or (
                "publication" in ENDPOINTS[predicate] and ("publication", publication) not in (subject, obj)):
            raise ValueError("Relationship must bind to a selected canonical publication")
        if item["assertion"] not in {"supports", "contradicts"}:
            raise ValueError("Explicit evidence disposition required")
        origin = _key(item["origin"])
        evidence_revision = _hash(item["origin_revision"])
        _hash(item["record_sha256"])
        _key(item["field_path"])
        key = digest([publication, predicate, subject, obj])
        identity[key] = (publication, predicate, subject, obj)
        signature = (origin, evidence_revision, item["assertion"])
        designation = verify_evidence(item)
        if designation is not None:
            _key(designation)
        # Copies of one upstream claim count once. One verified source can
        # establish the role even when other observations are redistributions.
        roles = grouped[key].setdefault(signature, set())
        if designation is not None:
            roles.add(designation)

    current = {}
    dependencies = defaultdict(set)
    reviews = reviews or {}
    previous = previous or {}
    for key, claims in sorted(grouped.items()):
        publication, predicate, subject, obj = identity[key]
        revision = digest([[*claim, sorted(roles)] for claim, roles in sorted(claims.items())])
        supported = {origin for (origin, _, state), roles in claims.items() if roles and state == "supports"}
        conflicts = {origin for (origin, _, state), roles in claims.items() if roles and state == "contradicts"}
        exact_rule = SOURCE_RULES.get(predicate)
        rule = exact_rule is not None and any(
            state == "supports" and exact_rule in roles for (_, _, state), roles in claims.items()
        )
        status = "disputed" if conflicts else "verified_by_rule" if rule else "candidate"
        review = reviews.get(key)
        if (review and review.get("expected_revision") == revision
                and review.get("disposition") in {"confirmed", "rejected"}
                and verify_review is not None and verify_review(key, review) is True):
            status = "verified_by_reviewer" if review["disposition"] == "confirmed" else "rejected_by_reviewer"
        current[key] = {
            "publication_key": publication, "predicate": predicate, "subject": subject, "object": obj,
            "revision": revision, "status": status, "supporting_origins": sorted(supported),
            "contradictory_origins": sorted(conflicts),
        }
        for origin, version, _ in claims:
            dependencies[(origin, version)].add(key)
    for key, result in current.items():
        old = previous.get(key)
        result["change"] = "new" if old is None else (
            "unchanged" if (old["revision"], old["status"]) == (result["revision"], result["status"])
            else "reevaluate"
        )
    for key in sorted(previous.keys() - current.keys()):
        old = previous[key]
        current[key] = dict(
            old, status="evidence_unavailable", change="source_absent",
            prior_status=old.get("prior_status", old["status"]),
        )
    return current, [
        {"origin": origin, "revision": version, "relationship_keys": sorted(keys)}
        for (origin, version), keys in sorted(dependencies.items())
    ]


def datacite_bindings(projection_raw, *, expected_sha256, publications, load_response):
    """Read byte-bound native source assertions against the current register.

    Each active Dataset or Software reference retains its exact direction,
    provider relation, version and source evidence. Unusable DOI values stay
    in the canonical population and cannot create candidate links.
    """
    if sha256(projection_raw).hexdigest() != _hash(expected_sha256):
        raise ValueError("Retained relationship projection changed")
    projection = strict(projection_raw)
    if (projection.get("schema") != "retained_research_relationship_projection_v9"
            or projection.get("native_write") is not False):
        raise ValueError("Complete retained relationship projection required")
    indexed = defaultdict(set)
    canonical = set()
    for work in publications:
        key = _key(work["CanonicalKey"])
        if key in canonical:
            raise ValueError("Duplicate publication key")
        canonical.add(key)
        doi = normalise_doi(work.get("DOI"))
        if doi and re.fullmatch(r"10\.[0-9]{4,9}/\S{1,500}", doi):
            indexed[doi].add(key)
    references = {}
    for edge in projection["edges"]:
        if edge.get("kind") != "datacite_research_output_reference":
            continue
        key = _key(edge["edge_key"])
        if key in references:
            raise ValueError("Duplicate DataCite assertion")
        if edge["state"] == "withdrawn":
            references[key] = {"state": "withdrawn", "publication_keys": []}
            continue
        hashes = {evidence["raw_sha256"] for evidence in edge["evidence"]}
        verified = []
        for sha in sorted(hashes):
            raw = load_response(_hash(sha))
            if sha256(raw).hexdigest() != sha:
                raise ValueError("DataCite archive response changed")
            verified.append(recovered_revision(
                edge, raw, projection_raw=projection_raw, projection_sha256=expected_sha256
            )["record"])
        if not verified or any(v["SourceRecord"] != verified[0]["SourceRecord"] for v in verified):
            raise ValueError("Missing or conflicting DataCite source record")
        target = edge["to_key"]
        publication_keys = sorted(indexed[target.removeprefix("doi:")])
        references[key] = {
            "state": "candidate", "publication_keys": publication_keys, "output_key": edge["from_key"],
            "target_doi": target, "output_type": edge["identifiers"]["resource_type_general"],
            "relation_type": edge["identifiers"]["relation_type"],
            "source_version": edge["identifiers"]["version"], "response_hashes": sorted(hashes),
            "source_revision_sha256": digest(verified[0]["SourceRecord"]),
        }
    return references
