"""Pure Phase 3 & Phase 4 lake lifecycle, retention and deduplication validators.

Covers local/source contracts for Findings #8-#14 without network calls,
tenant mutations, or deleting live SharePoint/Power Automate resources.
"""

from __future__ import annotations

import re
from collections import defaultdict
from typing import Any

SYNTHETIC_PREFIXES = ("TEST_ONLY_", "RIMS_SYNTHETIC_")
CALENDAR_WRAPPER_SUFFIXES = ("Classification", "Deadline", "Preference")
CANONICAL_CROSSREF_FLOW = "Crossref | Incremental DOI enrichment"
CANONICAL_CALENDAR_FLOW = "Calendar | Live subscriptions"
YYYY_MM_RE = re.compile(r"^(\d{4}-\d{2})")


def audit_consume_or_pause(sources: list[dict[str, Any]]) -> dict[str, Any]:
    """Enforce consume-or-pause across active Bronze collectors (Finding #8).

    Every active collector must have both an enabled Silver bridge and a
    dynamic latest-manifest reader; otherwise it is flagged ``pause_recommended``.
    """
    keep_active: list[str] = []
    pause_recommended: list[dict[str, Any]] = []
    already_paused: list[str] = []

    for src in sources:
        name = str(src.get("source_id", "")).strip()
        if not name:
            raise ValueError("Each source entry must include a non-empty source_id")
        if not src.get("active", False):
            already_paused.append(name)
            continue
        missing = []
        if not src.get("silver_bridge_enabled", False):
            missing.append("silver_bridge_enabled")
        if not src.get("dynamic_manifest_reader", False):
            missing.append("dynamic_manifest_reader")
        if missing:
            pause_recommended.append({"source_id": name, "missing": missing})
        else:
            keep_active.append(name)

    return {
        "keep_active": keep_active,
        "pause_recommended": pause_recommended,
        "already_paused": already_paused,
        "native_changes_applied": False,
    }


def validate_portable_pbip_bindings(bindings: dict[str, str]) -> dict[str, Any]:
    """Validate parameterised Git PBIP bindings (Finding #9).

    Rejects personal OneDrive paths, local filesystem paths, and inline base64
    snapshot payloads.
    """
    violations: list[dict[str, str]] = []
    for key, value in bindings.items():
        text = str(value)
        lower = text.lower()
        if "/personal/" in lower:
            violations.append({"binding": key, "reason": "personal_onedrive_path"})
        elif text.startswith(("file://", "/Users/", "/Volumes/", "C:\\")):
            violations.append({"binding": key, "reason": "local_machine_path"})
        elif "base64" in lower or text.startswith("data:"):
            violations.append({"binding": key, "reason": "inline_base64_snapshot"})
    return {
        "valid": not violations,
        "violations": violations,
        "parameterised": not violations,
    }


def plan_notification_cadence(
    *, flow_name: str, frequency: str, interval: int
) -> dict[str, Any]:
    """Recommend cadence lean-up for high-frequency polling flows (Finding #10)."""
    if interval < 1:
        raise ValueError("interval must be >= 1")
    freq = frequency.strip().lower()
    is_high_freq_poll = freq == "minute" and interval <= 15
    if is_high_freq_poll:
        return {
            "flow_name": flow_name,
            "current": f"{interval} {freq}",
            "action": "reduce_cadence",
            "recommended": "daily or list-change triggered",
        }
    return {
        "flow_name": flow_name,
        "current": f"{interval} {freq}",
        "action": "keep",
        "recommended": f"{interval} {freq}",
    }


def plan_lake_retention(
    snapshots: list[dict[str, Any]],
    *,
    keep_latest: int = 3,
    empty_registry_present: bool = False,
) -> dict[str, Any]:
    """Compute bounded lake retention and pruning plan (Finding #11).

    Retains the latest ``keep_latest`` committed snapshots plus the latest
    committed snapshot per calendar month (``YYYY-MM``) as a monthly baseline.
    Marks superseded, failed, and uncommitted runs as prune candidates.
    """
    if keep_latest < 1:
        raise ValueError("keep_latest must be >= 1")

    committed = sorted(
        (s for s in snapshots if s.get("status") == "committed"),
        key=lambda s: str(s.get("timestamp", "")),
        reverse=True,
    )
    retained_ids: set[str] = {str(s["id"]) for s in committed[:keep_latest]}

    # Preserve one monthly baseline per YYYY-MM (latest committed in that month)
    months_seen: set[str] = set()
    for snap in committed:
        match = YYYY_MM_RE.match(str(snap.get("timestamp", "")))
        if match and match.group(1) not in months_seen:
            months_seen.add(match.group(1))
            retained_ids.add(str(snap["id"]))

    retain = [str(s["id"]) for s in snapshots if str(s["id"]) in retained_ids]
    prune = [str(s["id"]) for s in snapshots if str(s["id"]) not in retained_ids]

    return {
        "retain": retain,
        "prune": prune,
        "remove_empty_02_registry": empty_registry_present,
        "native_deletions_applied": False,
    }


def build_canonical_flow_register(flows: list[dict[str, Any]]) -> dict[str, Any]:
    """Classify surviving, retired, and duplicate flows (Findings #12-#14)."""
    surviving: list[str] = []
    retire_candidates: list[dict[str, str]] = []
    calendar_wrappers: list[str] = []
    registry_writers: list[str] = []
    crossref_flows: list[str] = []
    by_name: dict[str, int] = defaultdict(int)

    for flow in flows:
        name = str(flow.get("name", "")).strip()
        if not name:
            raise ValueError("Each flow entry must include a non-empty name")
        by_name[name] += 1
        state = str(flow.get("state", "Stopped"))
        is_test = bool(flow.get("is_test", False)) or name.startswith(SYNTHETIC_PREFIXES)

        if is_test and state.lower() != "started":
            retire_candidates.append({"name": name, "reason": "stopped_test_or_qualification"})
            continue

        if any(name.endswith(sfx) for sfx in CALENDAR_WRAPPER_SUFFIXES):
            calendar_wrappers.append(name)
            retire_candidates.append(
                {"name": name, "reason": f"merge_into:{CANONICAL_CALENDAR_FLOW}"}
            )
            continue

        if "crossref" in name.lower():
            crossref_flows.append(name)
            if name != CANONICAL_CROSSREF_FLOW:
                retire_candidates.append(
                    {"name": name, "reason": f"superseded_by:{CANONICAL_CROSSREF_FLOW}"}
                )
                continue

        if flow.get("writes_publication_registry", False):
            registry_writers.append(name)

        surviving.append(name)

    return {
        "surviving": surviving,
        "retire_candidates": retire_candidates,
        "calendar_wrappers_to_merge": calendar_wrappers,
        "crossref_flows_seen": crossref_flows,
        "registry_writers": registry_writers,
        "single_registry_writer_ok": len(registry_writers) <= 1,
        "native_changes_applied": False,
    }
