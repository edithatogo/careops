# SPDX-License-Identifier: Apache-2.0
"""Prepare a private, version-bound initial import without editing the source workbook."""

import argparse
import csv
import json
import os
import re
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlsplit

from .backfill import bounds, prepare, read_input, read_table, selected_review, text

GUID = re.compile(r"^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$", re.IGNORECASE)
SCOPE = re.compile(r"^[A-Za-z0-9_-]{1,70}$")


def sharepoint_site(value):
    """Accept a concrete HTTPS SharePoint web without credentials or query data."""
    if not isinstance(value, str):
        raise ValueError("A bound SharePoint site is required")
    u = urlsplit(value)
    if (
        u.scheme != "https"
        or not (u.hostname or "").endswith(".sharepoint.com")
        or u.username
        or u.password
        or u.port
        or u.query
        or u.fragment
        or not u.path.rstrip("/")
    ):
        raise ValueError("Use an exact SharePoint web URL")
    return value.rstrip("/")


def build_plan(source, review, mapping, mapping_bytes, approval, metadata, binding):
    """Create source-only List payloads for individually reviewed application rows.

    The result is an initial import plan for one source edition, not a recurring
    synchronization contract. The caller must still qualify native access,
    notification effects, target uniqueness, source freshness and recovery.
    """
    if not all(isinstance(x, dict) for x in (mapping, approval, metadata, binding)):
        raise ValueError("Mapping, approval, metadata and binding must be objects")
    mapping_hash = sha256(mapping_bytes).hexdigest()
    if (
        approval.get("approved") is not True
        or approval.get("sourceSha256") != source.sha256
        or approval.get("mappingSha256") != mapping_hash
        or metadata.get("sha256") != source.sha256
    ):
        raise ValueError("The approval or metadata does not match the exact source and mapping")

    source_site = sharepoint_site(binding.get("sourceSite"))
    list_site = sharepoint_site(binding.get("listSite"))
    if urlsplit(source_site).hostname != urlsplit(list_site).hostname:
        raise ValueError("Source and target must be in the same SharePoint tenant")
    list_id, file_id, scope = binding.get("listId"), metadata.get("uniqueId"), binding.get("scope")
    if not isinstance(list_id, str) or not GUID.fullmatch(list_id):
        raise ValueError("An exact target List ID is required")
    if not isinstance(file_id, str) or not GUID.fullmatch(file_id):
        raise ValueError("An exact source file ID is required")
    if not isinstance(scope, str) or not SCOPE.fullmatch(scope):
        raise ValueError("A safe, explicit source scope is required")
    etag = metadata.get("etag")
    if not isinstance(etag, str) or not etag.strip() or etag.strip() == "*" or file_id.lower() not in etag.lower():
        raise ValueError("The source needs a concrete, file-bound ETag")
    if not isinstance(metadata.get("version"), str) or not metadata["version"]:
        raise ValueError("The captured source version is required")

    prefix = mapping.get("refPrefix")
    selected = selected_review(source, review, prefix)["applications"]
    assignments = mapping.get("assignments")
    if not isinstance(assignments, list):
        raise ValueError("The existing reference mapping is required")
    keys = prepare(source, mapping)
    selected_rows = {row["worksheetRow"] for row in selected}
    assigned_rows = {row["worksheetRow"] for row in assignments}
    held_rows = len(review) - len(selected)
    if (
        selected_rows != assigned_rows
        or approval.get("candidateRows") != len(selected_rows)
        or approval.get("heldRows") != held_rows
        or not selected_rows
    ):
        raise ValueError("The approved mapping and reviewed rows differ")

    unit_col = source.headers.index("UNIT")
    marker_col = source.headers.index("Selection Sheet Received")
    top = bounds(source.extent)[0]
    records = []
    for row_number in sorted(assigned_rows):
        offset = row_number - top - 1
        row, reference = source.rows[offset], keys[offset].upper()
        unit, marker = text(row[unit_col]), text(row[marker_col]).casefold()
        if not unit:
            raise ValueError("A selected application is missing its unit")
        status = {"complete": "Received", "outstanding": "Outstanding"}.get(marker, "Needs review")
        records.append(
            {
                "Title": reference,
                "ApplicationRef": reference,
                "FlowScope": scope,
                "Unit": unit,
                "SourceStatus": status,
                "SourcePresence": "Present",
                "SourceVersion": etag,
            }
        )
    return {
        "schemaVersion": 1,
        "kind": "version-bound-create-only-bootstrap",
        "source": {
            "site": source_site,
            "fileId": file_id.lower(),
            "etag": etag,
            "sha256": source.sha256,
            "version": metadata["version"],
            "table": source.name,
        },
        "target": {"site": list_site, "listId": list_id.lower(), "scope": scope, "refPrefix": prefix},
        "mappingSha256": mapping_hash,
        "approvedRows": len(records),
        "heldRows": held_rows,
        "records": records,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("review", type=Path)
    p.add_argument("mapping", type=Path)
    p.add_argument("approval", type=Path)
    p.add_argument("metadata", type=Path)
    p.add_argument("binding", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    mapping_bytes = args.mapping.read_bytes()
    with args.review.open(encoding="utf-8-sig", newline="") as f:
        review = list(csv.DictReader(f))
    plan = build_plan(
        read_table(read_input(args.source)), review, json.loads(mapping_bytes), mapping_bytes,
        json.loads(args.approval.read_bytes()), json.loads(args.metadata.read_bytes()),
        json.loads(args.binding.read_bytes()),
    )
    fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(plan, f, indent=2)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    print(json.dumps({"plan": str(args.output), "approvedRows": plan["approvedRows"], "heldRows": plan["heldRows"]}))


if __name__ == "__main__":
    main()
