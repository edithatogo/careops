# SPDX-License-Identifier: Apache-2.0
"""Project exact NHMRC person and ROR identifiers into reviewable link evidence.

This deliberately preserves an award as the intermediate relationship. A
person and administering organisation appearing on one award row produce an
award-context candidate, never a claim of employment or affiliation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
PRIVATE_OPS = REPO_ROOT / "private" / "ops"
ROR_ID = re.compile(r"https://ror\.org/[0-9a-z]{9}")
SHA256 = re.compile(r"[0-9a-f]{64}")


def private_output_path(path: Path) -> Path:
    resolved = path.resolve()
    try:
        resolved.relative_to(PRIVATE_OPS.resolve())
    except ValueError as exc:
        raise ValueError("output must be inside this repository's ignored private/ops directory") from exc
    ignored = subprocess.run(
        ["git", "check-ignore", "-q", str(resolved)], cwd=REPO_ROOT,
        capture_output=True, check=False,
    )
    if ignored.returncode != 0:
        raise ValueError("output path must be ignored by Git")
    return resolved


def write_private_json(path: Path, value: dict) -> Path:
    output = private_output_path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    fd = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
    except BaseException:
        output.unlink(missing_ok=True)
        raise
    return output


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def valid_orcid(value: Any) -> bool:
    if not isinstance(value, str) or value != value.strip():
        return False
    match = re.fullmatch(r"(\d{4})-(\d{4})-(\d{4})-(\d{3}[\dX])", value)
    if not match:
        return False
    digits = value.replace("-", "")
    total = 0
    for char in digits[:15]:
        total = (total + int(char)) * 2
    check = (12 - total % 11) % 11
    expected = "X" if check == 10 else str(check)
    return digits[-1] == expected


def load_bounded_ror(directory: Path, manifest_path: Path) -> tuple[dict[str, dict], dict]:
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError("readable ROR manifest JSON required") from exc
    if not isinstance(manifest, dict):
        raise ValueError("ROR manifest must be a JSON object")
    ids = manifest.get("requested_ids")
    files = manifest.get("files")
    if (manifest.get("source") != "ror" or manifest.get("scope") != "exact_retained_source_ror_ids"
            or manifest.get("complete") is not True or not isinstance(ids, list)
            or not isinstance(files, list) or type(manifest.get("count")) is not int
            or len(ids) != manifest["count"] or len(files) != len(ids)
            or any(not isinstance(rid, str) or not re.fullmatch(r"https://ror\.org/[0-9a-z]{9}", rid)
                   for rid in ids)
            or len(set(ids)) != len(ids)):
        raise ValueError("complete exact-retained-ID ROR manifest required")
    root = directory.resolve()
    if not root.is_dir():
        raise ValueError("ROR record directory required")
    declared = {}
    for row in files:
        if (not isinstance(row, dict) or not isinstance(row.get("name"), str)
                or not re.fullmatch(r"[0-9a-z]{9}\.json", row["name"])
                or row["name"] in declared):
            raise ValueError("ROR manifest contains duplicate or invalid file entries")
        declared[row["name"]] = row
    expected_names = {rid.rsplit("/", 1)[-1] + ".json" for rid in ids}
    if (set(declared) != expected_names
            or any(not isinstance(name, str) or not re.fullmatch(r"[0-9a-z]{9}\.json", name)
                   for name in declared)):
        raise ValueError("ROR manifest IDs and files do not have exact one-to-one coverage")
    records = {}
    for name, entry in declared.items():
        path = directory / name
        if (path.is_symlink() or path.resolve().parent != root or not path.is_file()
                or type(entry.get("bytes")) is not int or entry["bytes"] <= 0
                or not isinstance(entry.get("sha256"), str)
                or not SHA256.fullmatch(entry["sha256"])):
            raise ValueError(f"ROR record file entry is invalid or escapes its bounded directory: {name}")
        raw = path.read_bytes()
        if len(raw) != entry.get("bytes") or hashlib.sha256(raw).hexdigest() != entry.get("sha256"):
            raise ValueError(f"ROR record bytes differ from manifest: {name}")
        try:
            row = json.loads(raw)
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"ROR record is not valid JSON: {name}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"ROR record must be a JSON object: {name}")
        expected_id = "https://ror.org/" + name[:-5]
        if row.get("id") != expected_id or expected_id not in ids:
            raise ValueError(f"ROR record identity differs from bounded manifest: {name}")
        records[expected_id] = row
    if set(records) != set(ids):
        raise ValueError("bounded ROR record set is incomplete")
    return records, manifest


def _display_name(record: dict) -> str:
    names = record.get("names")
    if not isinstance(names, list):
        return ""
    # ROR v2 `types` marks the primary name; use it only for display, never matching.
    preferred = [n for n in names if isinstance(n, dict) and "ror_display" in n.get("types", [])]
    selected = preferred or [n for n in names if isinstance(n, dict) and "label" in n]
    return str(selected[0].get("value") or "") if selected else ""


def build_projection(award_payload: dict, ror_records: dict[str, dict], *, input_hashes: dict[str, str]) -> dict:
    if not isinstance(award_payload, dict) or not isinstance(ror_records, dict):
        raise ValueError("NHMRC award projection and bounded ROR records must be objects")
    rows = award_payload.get("records")
    source_hash = award_payload.get("source_workbook_sha256")
    if (award_payload.get("format") != "rims-funding-award-context-projection-v2"
            or award_payload.get("source") != "nhmrc" or not isinstance(rows, list)
            or award_payload.get("complete_selected_sheet") is not True
            or type(award_payload.get("count")) is not int
            or award_payload.get("count") != len(rows)
            or award_payload.get("record_purpose") != "award_context"
            or award_payload.get("raw_workbook_all_sheets_retained") is not True
            or award_payload.get("canonical_opportunity_admission") is not False
            or not isinstance(source_hash, str) or not SHA256.fullmatch(source_hash)):
        raise ValueError("complete NHMRC award-context projection v2 required")
    for rid, record in ror_records.items():
        if (not isinstance(rid, str) or not ROR_ID.fullmatch(rid)
                or not isinstance(record, dict) or record.get("id") != rid):
            raise ValueError("bounded ROR record map must preserve each exact self-identified ROR ID")
    award_keys: set[str] = set()
    people: dict[str, dict] = {}
    person_award, org_award, person_org = [], [], []
    unresolved = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("award context rows must be objects")
        award = row.get("SourceKey")
        if not isinstance(award, str) or not re.fullmatch(r"nhmrc:[A-Za-z0-9._-]+", award) or award in award_keys:
            raise ValueError("award SourceKey must be unique canonical nhmrc key")
        source_id = row.get("SourceID")
        if (not isinstance(source_id, str) or source_id != source_id.strip()
                or award != "nhmrc:" + source_id or row.get("Funder") != "NHMRC"
                or row.get("SourceWorkbookSHA256") != source_hash
                or row.get("RecordKind") != "award_context"):
            raise ValueError(f"NHMRC award key/source metadata mismatch for {award}")
        award_keys.add(award)
        rid = row.get("OrganisationROR")
        org = None
        if rid is None or rid == "":
            unresolved.append({"AwardKey": award, "EntityType": "organisation",
                               "SuppliedIdentifier": rid, "Reason": "no_retained_organisation_ror"})
        elif not isinstance(rid, str) or rid != rid.strip() or not ROR_ID.fullmatch(rid):
            unresolved.append({"AwardKey": award, "EntityType": "organisation",
                               "SuppliedIdentifier": rid, "Reason": "invalid_ror_identifier_shape"})
        else:
            if rid in ror_records:
                org = "ror:" + rid.rsplit("/", 1)[-1]
                org_award.append({"OrganisationKey": org, "AwardKey": award,
                                  "RelationshipType": "administering_organisation_for_award",
                                  "EvidenceField": "OrganisationROR", "Confidence": "source_exact_id",
                                  "ReviewStatus": "Needs Review"})
            else:
                unresolved.append({"AwardKey": award, "EntityType": "organisation",
                                   "SuppliedIdentifier": rid, "Reason": "ror_id_outside_bounded_record_set"})
        raw_orcid = row.get("LeadORCID")
        person = None
        if raw_orcid is not None and raw_orcid != "":
            if valid_orcid(raw_orcid):
                person = "orcid:" + raw_orcid
                people.setdefault(person, {"PersonKey": person, "ORCID": raw_orcid,
                                           "DisplayName": None, "IdentityStatus": "identifier_supported",
                                           "NameMergePerformed": False})
                person_award.append({"PersonKey": person, "AwardKey": award,
                                     "RelationshipType": "CIA_identifier_on_award",
                                     "EvidenceField": "LeadORCID", "Confidence": "source_exact_id",
                                     "ReviewStatus": "Needs Review"})
            else:
                unresolved.append({"AwardKey": award, "EntityType": "person",
                                   "SuppliedIdentifier": raw_orcid, "Reason": "invalid_orcid_checksum_or_shape"})
        if raw_orcid is None or raw_orcid == "":
            unresolved.append({"AwardKey": award, "EntityType": "person",
                               "SuppliedIdentifier": None, "Reason": "no_retained_CIA_ORCID"})
        if person and org:
            person_org.append({"PersonKey": person, "OrganisationKey": org, "ViaAwardKey": award,
                               "RelationshipType": "award_context_person_organisation_candidate",
                               "EvidenceFields": ["LeadORCID", "OrganisationROR"],
                               "Confidence": "candidate", "ReviewStatus": "Unresolved",
                               "AffiliationClaim": False})
    # A label-only or out-of-scope identity must not appear as a linked entity.
    organizations = []
    for rid, record in sorted(ror_records.items()):
        key = "ror:" + rid.rsplit("/", 1)[-1]
        organizations.append({"OrganisationKey": key, "ROR": rid, "DisplayName": _display_name(record),
                              "RecordStatus": record.get("status"), "Source": "bounded_retained_ROR_v2"})
    return {
        "format": "rims-people-organisation-links-v1",
        "source": "NHMRC retained award-context projection joined to exact bounded ROR records",
        "source_row_count": len(rows), "award_count": len(award_keys),
        "person_count": len(people), "organisation_count": len(organizations),
        "person_award_link_count": len(person_award), "organisation_award_link_count": len(org_award),
        "person_organisation_candidate_count": len(person_org), "unresolved_count": len(unresolved),
        "people": sorted(people.values(), key=lambda x: x["PersonKey"]),
        "organisations": organizations,
        "person_award_links": sorted(person_award, key=lambda x: (x["AwardKey"], x["PersonKey"])),
        "organisation_award_links": sorted(org_award, key=lambda x: (x["AwardKey"], x["OrganisationKey"])),
        "person_organisation_candidates": sorted(person_org, key=lambda x: (x["ViaAwardKey"], x["PersonKey"])),
        "unresolved": sorted(unresolved, key=lambda x: (x["AwardKey"], x["EntityType"], x["Reason"])),
        "input_sha256": input_hashes,
        "boundary": "Exact ORCID and ROR identifiers are retained as separate entities. Person-organisation candidates express only that both IDs occur in one NHMRC award context; they are not affiliation/employment assertions. Missing, invalid, or out-of-bounds identifiers remain unresolved. No name-only merge or native register write is performed.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--award-context", type=Path, required=True)
    parser.add_argument("--ror-directory", type=Path, required=True)
    parser.add_argument("--ror-manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = private_output_path(args.output)
    if output.exists():
        raise FileExistsError(output)
    for p in (args.award_context, args.ror_manifest):
        if not p.is_file():
            raise FileNotFoundError(p)
    ror_records, manifest = load_bounded_ror(args.ror_directory, args.ror_manifest)
    context = json.loads(args.award_context.read_text(encoding="utf-8"))
    result = build_projection(context, ror_records, input_hashes={
        "award_context": sha256(args.award_context), "ror_manifest": sha256(args.ror_manifest),
    })
    result["ror_scope"] = manifest["scope"]
    result["ror_record_count"] = manifest["count"]
    # A capture date or a remembered release is not the selected source version.
    result["ror_release"] = manifest.get("version_doi") or manifest.get("release")
    write_private_json(output, result)
    print(json.dumps({k: result[k] for k in ("source_row_count", "person_count", "organisation_count",
                                             "person_award_link_count", "organisation_award_link_count",
                                             "person_organisation_candidate_count", "unresolved_count")}, sort_keys=True))


if __name__ == "__main__":
    main()
