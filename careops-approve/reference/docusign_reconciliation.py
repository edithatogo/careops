# SPDX-License-Identifier: Apache-2.0
"""Pure source-qualified agreement projection and capture receipt checks.

No acquisition, authentication, sending, native writes, or authority inference.
The caller must qualify origin keys and source claims before invoking this module.
Keep accepted observations append-only; the projection is replaceable. The receipt
validator checks internal consistency, not the truth of provider assertions.
"""
import csv
import hashlib
import io
import json
from collections import defaultdict
from collections.abc import Iterable, Mapping
from datetime import datetime, timedelta
from functools import cache
from pathlib import Path
from typing import TypedDict, cast

from jsonschema import Draft202012Validator

CONTRACTS = Path(__file__).resolve().parents[1] / "contracts"
TERMINAL = frozenset({"completed", "declined", "voided"})
MAX_SNAPSHOT_BYTES = 64 * 1024 * 1024


class Observation(TypedDict):
    schemaVersion: int
    source: str
    sourceScope: str
    observationKey: str
    accountKey: str | None
    envelopeKey: str | None
    identityBasis: str
    subjectKind: str
    status: str
    eventAt: str
    observedAt: str


@cache
def _validator(name: str) -> Draft202012Validator:
    schema = json.loads((CONTRACTS / name).read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def _validate(name: str, value: object) -> None:
    validator = _validator(name)
    # Do not echo an invalid value (it could contain private material).
    if not validator.is_valid(value):
        raise ValueError("Input fails the minimized contract")


def _time(value: str) -> datetime:
    return datetime.fromisoformat(value)


def _canonical_time(value: datetime) -> str:
    if value.utcoffset() != timedelta(0):
        raise ValueError("Canonical timestamps must be timezone-aware UTC")
    return value.isoformat(timespec="microseconds").replace("+00:00", "Z")


def _event_payload(row: Observation) -> dict[str, object]:
    return {key: value for key, value in row.items() if key != "observedAt"}


def _group_key(row: Observation) -> str:
    if row["identityBasis"] == "verified-origin":
        return f'ds:{row["accountKey"]}:{row["envelopeKey"]}'
    return f'candidate:{row["sourceScope"]}:{row["observationKey"]}'


def _project_group(key: str, rows: list[Observation]) -> dict[str, object]:
    platform = [row for row in rows if row["source"] == "platform"
                and row["subjectKind"] == "envelope"]
    status = "unknown"
    conflict = False
    if platform:
        latest = max(_time(row["eventAt"]) for row in platform)
        latest_states = {row["status"] for row in platform if _time(row["eventAt"]) == latest}
        terminal = {row["status"] for row in platform if row["status"] in TERMINAL}
        conflict = len(latest_states) != 1 or len(terminal) > 1
        if terminal:
            first_terminal = min(_time(row["eventAt"]) for row in platform
                                 if row["status"] in TERMINAL)
            conflict = conflict or any(row["status"] not in TERMINAL
                                       and _time(row["eventAt"]) >= first_terminal
                                       for row in platform)
        if not conflict:
            status = next(iter(latest_states))
        if conflict:
            status = "conflict"
    claims = sorted({row["status"] for row in rows if row["source"] == "email"
                     and row["subjectKind"] == "envelope"})
    # Any terminal claim that disagrees with authoritative state needs review.
    email_conflict = bool((set(claims) & TERMINAL) - {status}) if platform else False
    review = conflict or email_conflict or status == "unknown"
    return {"agreementKey": key, "platformStatus": status,
            "emailClaims": claims, "observationCount": len(rows),
            "completionVerified": status == "completed" and not review,
            "reviewRequired": review, "governanceStatus": "unassessed",
            "recordsStatus": "unassessed"}


def _distinct(observations: Iterable[dict[str, object]]) -> list[Observation]:
    """Choose the earliest trusted observation in a batch, not a persisted update."""
    distinct: dict[tuple[str, str, str], Observation] = {}
    for item in observations:
        _validate("docusign-observation.schema.json", item)
        row = cast(Observation, dict(item))
        event_at, observed_at = _time(row["eventAt"]), _time(row["observedAt"])
        if event_at > observed_at:
            raise ValueError("Event time follows observation time")
        row["eventAt"] = _canonical_time(event_at)
        row["observedAt"] = _canonical_time(observed_at)
        row["schemaVersion"] = 1
        identity = (row["source"], row["sourceScope"], row["observationKey"])
        previous = distinct.get(identity)
        if previous is not None and _event_payload(previous) != _event_payload(row):
            raise ValueError("Observation identity reused with contradictory content")
        if previous is None or _time(row["observedAt"]) < _time(previous["observedAt"]):
            distinct[identity] = row
    return [distinct[key] for key in sorted(distinct)]


def project(observations: Iterable[dict[str, object]]) -> list[dict[str, object]]:
    """Deterministic, replay-safe projection of already normalized observations."""
    groups: dict[str, list[Observation]] = defaultdict(list)
    for row in _distinct(observations):
        groups[_group_key(row)].append(row)
    # ponytail: bounded reference batch; native writer needs persisted idempotency/CAS.
    return [_project_group(key, groups[key]) for key in sorted(groups)]


class Partition(TypedDict):
    partitionKey: str
    pages: int
    candidates: int
    accepted: int
    duplicates: int
    excluded: int
    deadLetters: int
    exhausted: bool
    readErrors: int


class Excluded(TypedDict):
    partitionKey: str
    reason: str


class Replay(TypedDict):
    runKey: str
    scopeHash: str
    sourceSnapshotHash: str
    newIdentities: int
    exhausted: bool
    readErrors: int
    deadLetters: int
    accountedCandidates: int
    partitions: list[Partition]


class CaptureReceipt(TypedDict):
    schemaVersion: int
    status: str
    scopeHash: str
    sourceSnapshotHash: str
    runKey: str
    includedPartitions: list[str]
    excludedPartitions: list[Excluded]
    partitions: list[Partition]
    replay: Replay


def validate_capture_receipt(value: dict[str, object]) -> dict[str, object]:
    """Refuse internally incomplete capture candidates without claiming native coverage."""
    _validate("docusign-capture-receipt.schema.json", value)
    receipt = cast(CaptureReceipt, value)
    included = set(receipt["includedPartitions"])
    excluded = [row["partitionKey"] for row in receipt["excludedPartitions"]]
    partitions = receipt["partitions"]
    observed = [row["partitionKey"] for row in partitions]
    if len(observed) != len(set(observed)) or set(observed) != included:
        raise ValueError("Included partition coverage does not reconcile")
    if len(excluded) != len(set(excluded)) or included.intersection(excluded):
        raise ValueError("Excluded partition inventory conflicts")
    for row in partitions:
        if row["candidates"] != row["accepted"] + row["duplicates"] + row["excluded"]:
            raise ValueError("Partition counts do not reconcile")
    candidates = sum(row["candidates"] for row in partitions)
    replay = receipt["replay"]
    if (replay["runKey"] == receipt["runKey"] or replay["scopeHash"] != receipt["scopeHash"]
            or replay["sourceSnapshotHash"] != receipt["sourceSnapshotHash"]
            or replay["accountedCandidates"] != candidates):
        raise ValueError("Replay is not bound to the same scoped capture")
    replay_by_key = {row["partitionKey"]: row for row in replay["partitions"]}
    if len(replay_by_key) != len(replay["partitions"]) or set(replay_by_key) != included:
        raise ValueError("Replay partition coverage does not reconcile")
    for original in partitions:
        repeated = replay_by_key[original["partitionKey"]]
        if (repeated["candidates"] != original["candidates"] or repeated["accepted"] != 0
                or repeated["excluded"] != original["excluded"]
                or repeated["duplicates"] != original["accepted"] + original["duplicates"]):
            raise ValueError("Replay partition dispositions do not reconcile")
    return {"outcome": "internally-reconciled-candidate", "candidateCount": candidates,
            "acceptedCount": sum(row["accepted"] for row in partitions),
            "partitionCount": len(partitions), "nativeCoverageVerified": False}


def _json_bytes(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False,
                      separators=(",", ":")).encode("utf-8")


def _csv_cell(value: object) -> object:
    if isinstance(value, list):
        return json.dumps(value)
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def snapshot_projection(observations: Iterable[dict[str, object]]) -> dict[str, bytes]:
    """Stage only an offline observation/projection snapshot, not a SharePoint backup."""
    rows = [dict(row) for row in _distinct(observations)]
    agreements = project(rows)
    stream = io.StringIO(newline="")
    fields = ["agreementKey", "platformStatus", "emailClaims", "observationCount",
              "completionVerified", "reviewRequired", "governanceStatus", "recordsStatus"]
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\r\n")
    writer.writeheader()
    for row in agreements:
        writer.writerow({name: _csv_cell(row[name]) for name in fields})
    members = {"observations.json": _json_bytes(rows), "agreements.json": _json_bytes(agreements),
               "agreements.csv": stream.getvalue().encode("utf-8")}
    manifest = {"format": "careops-approve.projection-snapshot/1",
                "observationCount": len(rows), "agreementCount": len(agreements),
                "nativeCoverageVerified": False, "documentCoverageVerified": False,
                "fullBackup": False,
                "sha256": {name: hashlib.sha256(data).hexdigest() for name, data in members.items()}}
    members["manifest.json"] = _json_bytes(manifest)
    if sum(map(len, members.values())) > MAX_SNAPSHOT_BYTES:
        raise ValueError("Projection snapshot exceeds reference size bound")
    return members


def restore_projection(members: Mapping[str, object]) -> list[dict[str, object]]:
    """Verify canonical bytes and rederive the projection; never write to a tenant.

    The package must be obtained from a trusted recovery location. Internal
    digest agreement cannot authenticate a maliciously replaced whole package.
    """
    names = {"observations.json", "agreements.json", "agreements.csv", "manifest.json"}
    if set(members) != names or any(not isinstance(data, bytes) for data in members.values()):
        raise ValueError("Incomplete projection snapshot")
    verified = cast(Mapping[str, bytes], members)
    # ponytail: this is a bounded in-memory reference, not a streaming backup service.
    if sum(map(len, verified.values())) > MAX_SNAPSHOT_BYTES:
        raise ValueError("Projection snapshot exceeds reference size bound")
    rows = json.loads(verified["observations.json"])
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError("Snapshot observations must be objects")
    candidate = cast(list[dict[str, object]], rows)
    if snapshot_projection(candidate) != members:
        raise ValueError("Projection snapshot bytes or manifest do not reconcile")
    return project(candidate)
