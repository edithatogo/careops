# SPDX-License-Identifier: Apache-2.0
"""Build a private refresh plan from a guarded capture and a verified ledger."""
import argparse
import json
import os
from pathlib import Path

from .backfill import read_input, read_table
from .recurring_plan import prepare_refresh


def prepare_capture(baseline_file, mapping_file, plan_file, ledger_file, capture_file):
    mapping_bytes = mapping_file.read_bytes()
    plan_bytes = plan_file.read_bytes()
    capture = json.loads(capture_file.read_bytes())
    if capture.get("kind") != "guarded-exact-target-read" or capture.get("exactReadOnly") is not True or capture.get("metadataBeforeAfterMatched") is not True:
        raise ValueError("Capture has not been qualified")
    snapshot = Path(capture["snapshot"])
    if snapshot.parent.resolve() != capture_file.parent.resolve():
        raise ValueError("Snapshot must stay with the private capture")
    baseline = read_table(read_input(baseline_file))
    current = read_table(read_input(snapshot))
    meta = {"fileId": capture["sourceId"], "etag": capture["sourceEtag"],
            "sha256": capture["sourceSha256"], "metadataBeforeAfterMatched": True}
    return prepare_refresh(baseline, current, json.loads(mapping_bytes), mapping_bytes, json.loads(plan_bytes),
                           plan_bytes, json.loads(ledger_file.read_bytes()), meta, capture["items"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("baseline", "mapping", "plan", "ledger", "capture", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    result = prepare_capture(args.baseline, args.mapping, args.plan, args.ledger, args.capture)
    fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as output:
        json.dump(result, output, separators=(",", ":"))
        output.write("\n")
        output.flush()
        os.fsync(output.fileno())
    print(json.dumps({"changes": len(result["changes"]), "held": len(result["held"]), "unchanged": result["unchanged"]}))


if __name__ == "__main__":
    main()
