# SPDX-License-Identifier: Apache-2.0
"""Compare a reviewed workbook edition with a later one without writing either."""

import argparse
import json
import os
from collections import Counter
from hashlib import sha256
from pathlib import Path

from .backfill import MARKER, bounds, prepare, read_input, read_table, text


def status(value):
    return {"complete": "Received", "outstanding": "Outstanding"}.get(text(value).casefold(), "Needs review")


def compare_editions(baseline, current, mapping, mapping_bytes, approved_plan):
    """Prepare review dispositions only; no links or updates are authorised.

    Match a selected row only if all cells other than the marker are identical
    and that complete row signature is unique in both editions. Any change in
    another cell, duplicate, missing row or incompatible schema becomes a hold.
    Signatures and identifying workbook cells are not written to the result.
    """
    if (
        json.loads(mapping_bytes) != mapping
        or approved_plan.get("source", {}).get("sha256") != baseline.sha256
        or approved_plan.get("mappingSha256") != sha256(mapping_bytes).hexdigest()
        or baseline.name != current.name
        or baseline.sheet != current.sheet
        or baseline.headers != current.headers
        or bounds(baseline.extent)[:2] != bounds(current.extent)[:2]
    ):
        raise ValueError("The approval, mapping or workbook table does not match")
    assigned = prepare(baseline, mapping)
    approved_refs = [r.get("ApplicationRef") for r in approved_plan.get("records", [])]
    source_refs = [ref for ref in assigned if ref]
    if len(approved_refs) != len(source_refs) or set(approved_refs) != set(source_refs):
        raise ValueError("The approved plan and mapping have different applications")

    marker = baseline.headers.index(MARKER)
    signature = lambda row: row[:marker] + row[marker + 1 :]
    before = [signature(row) for row in baseline.rows]
    after = [signature(row) for row in current.rows]
    before_counts, after_counts = Counter(before), Counter(after)
    positions = {key: index for index, key in enumerate(after) if after_counts[key] == 1}
    top_before, top_after = bounds(baseline.extent)[0], bounds(current.extent)[0]
    applications = []
    for index, reference in enumerate(assigned):
        if not reference:
            continue
        key = before[index]
        item = {"applicationRef": reference, "baselineWorksheetRow": top_before + index + 1,
                "currentWorksheetRow": None, "disposition": "not uniquely matched - review",
                "baselineStatus": status(baseline.rows[index][marker]), "currentStatus": None}
        if before_counts[key] == 1 and after_counts[key] == 1:
            position = positions[key]
            item["currentWorksheetRow"] = top_after + position + 1
            item["currentStatus"] = status(current.rows[position][marker])
            item["disposition"] = ("unchanged" if current.rows[position][marker] == baseline.rows[index][marker]
                                   else "marker changed - review")
        applications.append(item)
    return {"kind": "read-only-cross-edition-review", "baselineSha256": baseline.sha256,
            "currentSha256": current.sha256, "table": current.name, "applications": applications}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("baseline", "current", "mapping", "approved_plan", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    mapping_bytes = args.mapping.read_bytes()
    result = compare_editions(read_table(read_input(args.baseline)), read_table(read_input(args.current)),
                              json.loads(mapping_bytes), mapping_bytes, json.loads(args.approved_plan.read_bytes()))
    fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    print(json.dumps({"output": str(args.output), "applications": len(result["applications"])}))


if __name__ == "__main__":
    main()
