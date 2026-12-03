"""Join sourcing leads to exact URL fields on existing catalogue identities.

This is a read-only consumer handoff. It never creates publication, edition,
capture, collection, relationship, or clinical-application records.
"""
from __future__ import annotations

import hashlib
import json
import os
from collections import defaultdict
from pathlib import Path


IDENTITY_KINDS = {"Publication", "Edition", "Capture"}
URL_FIELDS = ("OfficialURL", "EvidenceURL")


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def reconcile(discovery: dict, catalogue: list, discovery_sha256: str,
              catalogue_sha256: str) -> dict:
    if not isinstance(discovery, dict) or discovery.get("kind") != "ppg-discovery-merge-v1":
        raise ValueError("qualified discovery merge report required")
    if (discovery.get("publicationIdentityAssigned") is not False
            or discovery.get("editionInferred") is not False
            or discovery.get("catalogueCoverageComplete") is not False
            or discovery.get("sourceWrites") is not False
            or discovery.get("clinicalApplicabilityAccepted") is not False):
        raise ValueError("discovery report must retain false promotion and completion flags")
    leads = discovery.get("leads")
    if not isinstance(leads, list) or len(leads) > 5000:
        raise ValueError("bounded discovery lead list required")
    if not isinstance(catalogue, list) or len(catalogue) > 10000:
        raise ValueError("bounded catalogue export required")
    for digest in (discovery_sha256, catalogue_sha256):
        if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError("input SHA-256 required")

    by_url: dict[str, list[dict]] = defaultdict(list)
    seen_keys = set()
    for row in catalogue:
        if not isinstance(row, dict) or row.get("RecordKind") not in IDENTITY_KINDS:
            continue
        key = row.get("RecordKey")
        if not isinstance(key, str) or not key or key in seen_keys:
            raise ValueError("unique catalogue identity RecordKey required")
        seen_keys.add(key)
        fields = [field for field in URL_FIELDS
                  if isinstance(row.get(field), str) and row[field].startswith("https://")]
        for field in fields:
            by_url[row[field]].append({
                "recordKey": key,
                "recordKind": row["RecordKind"],
                "publicationKey": row.get("PublicationKey"),
                "editionKey": row.get("EditionKey"),
                "matchedField": field,
                "officialURL": row.get("OfficialURL"),
                "evidenceURL": row.get("EvidenceURL"),
            })

    result_leads = []
    matched = 0
    publication_matches = 0
    conflicts = 0
    for lead in leads:
        if (not isinstance(lead, dict) or not isinstance(lead.get("fetchURL"), str)
                or not lead["fetchURL"].startswith("https://")
                or not isinstance(lead.get("discoveryKey"), str)
                or not isinstance(lead.get("occurrences"), list)):
            raise ValueError("provenance-bearing HTTPS lead required")
        candidates = sorted(by_url.get(lead["fetchURL"], []),
                            key=lambda c: (c["recordKind"], c["recordKey"], c["matchedField"]))
        publication_keys = sorted({c["publicationKey"] for c in candidates
                                   if c["recordKind"] == "Publication" and c["publicationKey"]})
        edition_keys = sorted({c["editionKey"] for c in candidates
                               if c["recordKind"] == "Edition" and c["editionKey"]})
        if candidates:
            matched += 1
        if publication_keys:
            publication_matches += 1
        if len(publication_keys) > 1:
            classification = "multiple-publication-identities-at-exact-url"
            conflicts += 1
        elif len(publication_keys) == 1:
            classification = "one-publication-candidate-at-exact-url"
        elif edition_keys:
            classification = "edition-candidate-only-at-exact-url"
        elif any(c["recordKind"] == "Capture" for c in candidates):
            classification = "capture-candidate-only-at-exact-url"
        else:
            classification = "no-exact-identity-url-match"
        result_leads.append({
            "discoveryKey": lead["discoveryKey"],
            "fetchURL": lead["fetchURL"],
            "channels": lead.get("channels", []),
            "signalState": lead.get("signalState"),
            "occurrences": lead["occurrences"],
            "catalogueCandidates": candidates,
            "publicationKeys": publication_keys,
            "editionKeys": edition_keys,
            "classification": classification,
            "identityAssigned": False,
            "editionInferred": False,
        })

    return {
        "kind": "ppg-sourcing-catalogue-bridge-v1",
        "discoverySnapshotKey": discovery.get("snapshotKey"),
        "catalogueInputSHA256": catalogue_sha256,
        "discoveryInputSHA256": discovery_sha256,
        "catalogueRowsRead": len(catalogue),
        "identityRowsIndexed": sum(1 for r in catalogue
                                    if isinstance(r, dict) and r.get("RecordKind") in IDENTITY_KINDS),
        "leadCount": len(result_leads),
        "exactIdentityURLLeadMatches": matched,
        "singlePublicationCandidates": publication_matches - conflicts,
        "multiplePublicationIdentityConflicts": conflicts,
        "unmatchedLeads": len(result_leads) - matched,
        "leads": result_leads,
        "catalogueWrites": 0,
        "publicationIdentityAssigned": False,
        "editionIdentityAssigned": False,
        "capturesCreated": False,
        "checkpointAdvanced": False,
        "clinicalApplicabilityAccepted": False,
        "catalogueCoverageComplete": False,
    }


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Read-only exact-URL sourcing lead handoff to catalogue identities")
    parser.add_argument("--discovery", type=Path, required=True)
    parser.add_argument("--catalogue", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    discovery = json.loads(args.discovery.read_text(encoding="utf-8"))
    catalogue = json.loads(args.catalogue.read_text(encoding="utf-8"))
    result = reconcile(discovery, catalogue, _sha256(args.discovery), _sha256(args.catalogue))
    encoded = json.dumps(result, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":"), allow_nan=False).encode("utf-8")
    fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(encoded)
    print(json.dumps({"output": str(args.output), **{k: result[k] for k in (
        "catalogueRowsRead", "leadCount", "exactIdentityURLLeadMatches",
        "singlePublicationCandidates", "multiplePublicationIdentityConflicts",
        "unmatchedLeads", "catalogueWrites")}}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
