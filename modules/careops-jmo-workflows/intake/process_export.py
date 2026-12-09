"""Project saved JMO case event rows to a minimised, local CareOps log."""

import argparse
import hmac
import json
import os
import re
from datetime import UTC, datetime
from pathlib import Path

STAGES = {
    "decision": {
        "recommended": "submitted",
        "returned": "returned",
        "approved": "decided",
        "declined": "decided",
    },
    "capacity": {"returned": "returned", "confirmed": "decided"},
}


def opaque_id(key, namespace, role, value):
    message = json.dumps(
        [namespace, role, value], ensure_ascii=True, separators=(",", ":")
    )
    return f"{role}:{hmac.digest(key, message.encode(), 'sha256').hex()}"


def observed_time(value):
    try:
        instant = datetime.fromisoformat(value)
        if instant.tzinfo is not None:
            return instant.astimezone(UTC).isoformat().replace("+00:00", "Z")
    except (TypeError, ValueError):
        pass
    raise ValueError("A saved event requires Created with an explicit time zone.")


def project(rows, namespace, secret):
    """Accept fixture exports of the decision and capacity event streams."""
    if len(secret) < 32 or not re.fullmatch(r"[a-z0-9-]{1,40}", namespace):
        raise ValueError(
            "Set a stable source namespace and supply a private key of at least 32 bytes."
        )
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError("Supply a JSON array of saved event objects.")
    events = {}
    objects = {}
    for row in rows:
        stream = row.get("Stream") or ""
        if not isinstance(stream, str):
            raise TypeError("The event stream must be text.")
        stage, _, _ = stream.partition("/")
        if stage not in STAGES:
            continue
        outcome = row.get("State")
        revision = row.get("Sequence")
        reference = row.get("CaseReference", "")
        source = row.get("IntakeKey", "")
        if (
            outcome not in STAGES[stage]
            or type(revision) is not int
            or revision < 1
            or not isinstance(reference, str)
            or not re.fullmatch(r"[A-Z][A-Za-z0-9-]{1,119}", reference)
            or source != f"{stream}/{revision}"
        ):
            raise ValueError(
                "A selected event has an unconfirmed case reference, state or revision key."
            )
        case = opaque_id(secret, namespace, "case", reference)
        event_id = opaque_id(secret, namespace, "event", source)
        event = {
            "event_id": event_id,
            "event_type": f"jmo.{stage}.{STAGES[stage][outcome]}",
            "timestamp_utc": observed_time(row.get("Created")),
            "source_system": "jmo-casework",
            "observed_or_inferred": "observed",
            "confidence": 1,
            "object_ids": [case],
            "qualifiers": {"stage": stage, "outcome": outcome, "revision": revision},
        }
        if events.setdefault(event_id, event) != event:
            raise ValueError("An existing event key has conflicting observed values.")
        objects[case] = {
            "object_id": case,
            "object_type": "jmo-application",
            "attributes": {},
        }
    if not events:
        raise ValueError(
            "No supported saved decision or capacity events were supplied."
        )
    return {
        "ocel_version": "2.0",
        "log_id": opaque_id(secret, namespace, "log", "workforce"),
        "lineage": "JMO saved decision and capacity event rows",
        "schema_version": "1.0.0",
        "objects": sorted(objects.values(), key=lambda item: item["object_id"]),
        "events": sorted(
            events.values(), key=lambda item: (item["timestamp_utc"], item["event_id"])
        ),
        "relations": [],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "events", type=Path, help="Private JSON array of approved fictional event rows"
    )
    parser.add_argument("output", type=Path, help="New private JSON file")
    parser.add_argument("--source", required=True, help="Stable source namespace")
    parser.add_argument(
        "--key-file", required=True, type=Path, help="Private pseudonymisation key"
    )
    args = parser.parse_args()
    result = project(
        json.loads(args.events.read_bytes()), args.source, args.key_file.read_bytes()
    )
    handle = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(handle, "w", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
