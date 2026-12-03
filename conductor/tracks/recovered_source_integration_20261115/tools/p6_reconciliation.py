# Copyright (c) 2026 CareOps contributors.
# SPDX-License-Identifier: Apache-2.0
"""Fail-closed P6 recovery source and evidence preflight (not a release gate).

This reads local metadata only. It cannot authenticate humans, source rights,
GitHub, CI or native/operational readiness; no mutation, network or Git command.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
from typing import Any


class P6Error(ValueError):
    """Invalid, incomplete or wrongly attributed P6 metadata."""


REQUIRED_REFS = ("main", "p304", "p305", "p313", "p314", "p334")
REQUIRED_CONTEXTS = (
    "Security gate",
    "Public source boundary",
    "security / Shared source security",
    "Privacy and secrets",
    "Dependency vulnerability review (OSV)",
    "Source security (Python 3.15 and OpenGrep)",
)
PACKET_COUNTS = {"P6-SHARED-RECORDS": 23, "P6-MAINTAINED-MODULES": 12}
PINNED_P1_SHA256 = "2c82e01fe45a9d020e0d42e8cc447e4a35ee423f0f7ac802e50c0e0fb8ae0a66"
HEX40 = re.compile(r"[0-9a-f]{40}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")


def _mapping(v: Any, name: str) -> dict:
    if type(v) is not dict:
        raise P6Error(f"{name} must be an object")
    return v


def _list(v: Any, name: str) -> list:
    if type(v) is not list:
        raise P6Error(f"{name} must be a list")
    return v


def _hex(v: Any, regex: re.Pattern, name: str) -> str:
    if type(v) is not str or not regex.fullmatch(v):
        raise P6Error(f"{name} must be a full lower-case hexadecimal digest")
    return v


def _path(v: Any) -> str:
    if not isinstance(v, str) or not v or v.startswith("/") or "\\" in v:
        raise P6Error("invalid repository-relative path")
    if any(x in {"", ".", ".."} for x in v.split("/")) or any(ord(c) < 32 for c in v):
        raise P6Error("path traversal, empty segment or control character")
    return v


def _unique_paths(paths: list) -> set[str]:
    canonical = []
    for value in paths:
        canonical.append(_path(value).casefold())
    if len(canonical) != len(set(canonical)):
        raise P6Error("duplicate path, including casefold collision")
    return set(paths)


def _tree_entry(value: Any, name: str) -> dict | None:
    if value is None:
        return None
    x = _mapping(value, name)
    if set(x) != {"blob", "mode"}:
        raise P6Error(f"{name} must have exactly blob and mode")
    _hex(x["blob"], HEX40, f"{name}.blob")
    if x["mode"] not in {"100644", "100755"} or type(x["mode"]) is not str:
        raise P6Error(f"{name}.mode is not a qualified regular-file mode")
    return x


def _archive_entry(value: Any, name: str) -> dict:
    x = _mapping(value, name)
    if set(x) != {"blob", "sha256", "mode"}:
        raise P6Error(f"{name} must have exact archive blob, sha256 and mode")
    _hex(x["blob"], HEX40, f"{name}.blob")
    _hex(x["sha256"], HEX64, f"{name}.sha256")
    if x["mode"] not in {"100644", "100755"} or type(x["mode"]) is not str:
        raise P6Error(f"{name}.mode invalid")
    return x


def verify_reconciliation(p1_record: dict, p6_snapshot: dict) -> dict:
    """Compare the complete exact P6 rows with the historical P1 evidence.

    Success proves internal metadata consistency against an externally supplied
    snapshot; it never constitutes admission, reviewer approval, or GitHub proof.
    """
    p1 = _mapping(p1_record, "P1 record")
    snap = _mapping(p6_snapshot, "P6 snapshot")
    if type(snap.get("schemaVersion")) is not int or snap.get("schemaVersion") != 1 or snap.get("kind") != "careops.recovery.p6.live-reconciliation":
        raise P6Error("unknown P6 schema/kind")
    src = _mapping(p1.get("source"), "P1 source")
    p1main = _mapping(p1.get("public_main"), "P1 main")
    _hex(src.get("commit"), HEX40, "P1 source.commit")
    _hex(p1main.get("commit"), HEX40, "P1 main.commit")
    _hex(p1main.get("tree"), HEX40, "P1 main.tree")
    basis = _mapping(snap.get("basis"), "basis")
    _hex(basis.get("p1RecordSha256"), HEX64, "basis.p1RecordSha256")
    if set(basis) != {"p1RecordSha256", "sourceCommit", "mainTree"} or basis["p1RecordSha256"] != PINNED_P1_SHA256:
        raise P6Error("P1 evidence digest differs from the admitted immutable record")
    if basis.get("sourceCommit") != src["commit"] or basis.get("mainTree") != p1main["tree"]:
        raise P6Error("baseline source commit/main tree mismatch")
    refs = _mapping(snap.get("refs"), "refs")
    if set(refs) != set(REQUIRED_REFS):
        raise P6Error("P6 must pin the exact inspected branch set")
    for name, oid in refs.items():
        _hex(oid, HEX40, f"refs.{name}")
    if refs["main"] != p1main["commit"]:
        raise P6Error("receiving main differs from historical P1 baseline")
    claims = _mapping(snap.get("claims"), "claims")
    required_false = {"sourceImportsAdmitted", "merged", "nativeQualified", "operationallyAccepted"}
    if set(claims) != required_false or any(claims[k] is not False for k in required_false):
        raise P6Error("P6 snapshot must not claim admission, merge or native acceptance")
    source_paths = _list(p1.get("paths"), "P1 paths")
    expected = {}
    for item in source_paths:
        item = _mapping(item, "P1 row")
        if item.get("packet") not in PACKET_COUNTS:
            continue
        path = _path(item.get("path"))
        if path in expected:
            raise P6Error("duplicate P1 P6 path")
        if item.get("source_import_admitted") is not False:
            raise P6Error("original source admission is not qualified")
        _archive_entry(item.get("source"), f"P1:{path}.source")
        _tree_entry(item.get("main"), f"P1:{path}.main")
        if item.get("main_status") != ("absent" if item["main"] is None else "divergent"):
            raise P6Error("P1 main source status ambiguous")
        if item["main"] is not None and item["main"]["blob"] == item["source"]["blob"]:
            raise P6Error("P1 labelled a blob-identical path divergent")
        rights = _list(item.get("rights_evidence_ids"), f"P1:{path}.rights")
        if not rights or not all(type(v) is str and re.fullmatch(r"R[0-9]{3}", v) for v in rights):
            raise P6Error("P1 rights reference missing or malformed")
        expected[path] = item
    _unique_paths(list(expected))
    if len(expected) != 35 or any(sum(x["packet"] == k for x in expected.values()) != v for k, v in PACKET_COUNTS.items()):
        raise P6Error("P1 must contain exactly 23 shared and 12 maintained entries")
    rows = _list(snap.get("rows"), "P6 rows")
    if len(rows) != 35:
        raise P6Error("P6 record count incomplete")
    row_paths = [_mapping(row, "P6 row").get("path") for row in rows]
    _unique_paths(row_paths)
    if set(row_paths) != set(expected):
        raise P6Error("P6 path set differs from full P1 path set")
    if row_paths != sorted(row_paths):
        raise P6Error("P6 rows must be deterministically sorted")
    owner_match = {k: 0 for k in REQUIRED_REFS}
    absent_main = 0
    mode_drift = 0
    allowed_row_keys = {"path", "packet", "source", "rights_evidence_ids", "observed",
                        "reviewDisposition", "sourceImportAdmitted", "nativeQualified"}
    for row in rows:
        if set(row) != allowed_row_keys:
            raise P6Error("unreviewed P6 field or hidden clearance/acceptance claim")
        path = row["path"]
        old = expected[path]
        if row.get("packet") != old["packet"]:
            raise P6Error(f"P6 packet reassignment: {path}")
        source = _archive_entry(row.get("source"), f"P6:{path}.source")
        if source != old["source"]:
            raise P6Error(f"P6 archive evidence changed: {path}")
        if row.get("rights_evidence_ids") != old["rights_evidence_ids"]:
            raise P6Error(f"P6 rights context changed: {path}")
        if row.get("reviewDisposition") != "retain-current-and-review":
            raise P6Error(f"P6 source disposition was self-promoted: {path}")
        if row.get("sourceImportAdmitted") is not False or row.get("nativeQualified") is not False:
            raise P6Error(f"P6 source/native acceptance cannot be self-asserted: {path}")
        obs = _mapping(row.get("observed"), f"observed:{path}")
        if set(obs) != set(REQUIRED_REFS):
            raise P6Error(f"incomplete inspected branch set for {path}")
        for name, entry in obs.items():
            _tree_entry(entry, f"observed:{name}:{path}")
            if entry is not None and entry["blob"] == source["blob"]:
                owner_match[name] += 1
        if obs["main"] != old["main"]:
            raise P6Error(f"main source bytes/modes misattributed at {path}")
        if obs["main"] is None:
            absent_main += 1
        else:
            if obs["main"]["mode"] != source["mode"]:
                mode_drift += 1
    return {
        "kind": "p6-source-comparison-only",
        "counts": {"total": 35, "shared": 23, "maintained": 12,
                   "absentOnReceivingMain": absent_main, "divergentOnReceivingMain": 35 - absent_main,
                   "modeDifferences": mode_drift, "admitted": 0},
        "sourceMatchesByRef": owner_match,
        "sourceAdmissionQualified": False,
        "integratedToMain": False,
        "nativeQualified": False,
    }


def audit_inventory_delta(before: list[str], after: list[str], exact_added: list[str]) -> dict:
    """Prove an exact additive inventory change, not source acceptance."""
    a = _list(before, "inventory before")
    b = _list(after, "inventory after")
    allowed = _list(exact_added, "approved candidate path list")
    for group in (a, b, allowed):
        _unique_paths(group)
        if group != sorted(group):
            raise P6Error("inventory/path list must be sorted exactly")
    left, right = set(a), set(b)
    removed, added = left - right, right - left
    if removed or added != set(allowed):
        raise P6Error("inventory delta removes or changes beyond exact inspected additions")
    return {"additionalPaths": sorted(added), "removals": [], "sourceAdmissionQualified": False}


def audit_ci_receipt(checks: dict, exact_head: str) -> dict:
    """Syntactic check for independently fetched CI receipts; not authentication."""
    _hex(exact_head, HEX40, "exact head")
    records = _mapping(checks, "CI checks")
    for name in REQUIRED_CONTEXTS:
        if name not in records:
            raise P6Error(f"missing required CI context: {name}")
        job = _mapping(records[name], f"CI {name}")
        if (job.get("head") != exact_head or job.get("state") != "completed"
            or job.get("conclusion") != "success" or type(job.get("executedSteps")) is not int
            or job["executedSteps"] <= 0):
            raise P6Error(f"stale, queued, failed, skipped or zero-step CI: {name}")
    return {"executedRequiredContexts": len(REQUIRED_CONTEXTS),
            "head": exact_head, "releaseAccepted": False}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--p1", type=pathlib.Path, required=True)
    ap.add_argument("--p6", type=pathlib.Path, required=True)
    args = ap.parse_args()
    try:
        if args.p1.is_symlink() or args.p6.is_symlink():
            raise P6Error("refuse symlinked evidence")
        raw = args.p1.read_bytes()
        if hashlib.sha256(raw).hexdigest() != PINNED_P1_SHA256:
            raise P6Error("original P1 record SHA-256 does not match accepted evidence")
        p1 = json.loads(raw)
        p6 = json.loads(args.p6.read_bytes())
        result = verify_reconciliation(p1, p6)
        print(json.dumps(result, sort_keys=True))
        return 0
    except (P6Error, ValueError, OSError) as exc:
        print(json.dumps({"passed": False, "error": str(exc)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
