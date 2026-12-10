"""Offline archive, restore, protected-key guard, and target-switch checks (T17)."""

import hashlib
import json

PROTECTED_KEYS = ("IntakeKey", "CaseReference", "SourceFormId", "ReferencePrefix", "CanonicalKey")
ALLOWED_STATES = ("Open", "Withdrawn", "Archived")
_TRANSITIONS = {
    ("Open", "Withdrawn"),
    ("Open", "Archived"),
    ("Withdrawn", "Archived"),
    ("Archived", "Open"),
    ("Withdrawn", "Open"),
}


def snapshot_digest(record: dict) -> str:
    """Return a deterministic SHA-256 hex digest of protected keys and SourceSnapshot."""
    payload = {key: record.get(key) for key in PROTECTED_KEYS if key in record}
    payload["SourceSnapshot"] = record.get("SourceSnapshot")
    encoded = json.dumps(payload, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def guard_mutation(existing: dict, proposed: dict | None = None, *, hard_delete: bool = False) -> bool:
    """Deny hard deletes and any change or removal of protected keys or SourceSnapshot."""
    if hard_delete:
        raise PermissionError("Hard delete of protected intake record is denied; archive instead.")
    if proposed is not None:
        for key in PROTECTED_KEYS:
            if key in existing and proposed.get(key) != existing[key]:
                raise PermissionError(f"Protected key {key!r} cannot be altered or removed.")
        if "SourceSnapshot" in existing and proposed.get("SourceSnapshot") != existing["SourceSnapshot"]:
            raise PermissionError("Protected SourceSnapshot cannot be altered or removed.")
    return True


def transition_state(record: dict, target_state: str, *, actor: str, reason: str) -> dict:
    """Transition an application between Open, Withdrawn, and Archived while preserving keys."""
    if target_state not in ALLOWED_STATES:
        raise ValueError(f"Unsupported target state {target_state!r}.")
    if not actor or not actor.strip():
        raise ValueError("A non-empty actor is required.")
    if not reason or not reason.strip():
        raise ValueError("A non-empty reason is required.")
    current_state = record.get("RecordState", "Open")
    if (current_state, target_state) not in _TRANSITIONS:
        raise ValueError(f"Invalid state transition from {current_state!r} to {target_state!r}.")
    updated = dict(record)
    updated["RecordState"] = target_state
    history = list(record.get("StateHistory", []))
    history.append(
        {
            "fromState": current_state,
            "toState": target_state,
            "actor": actor,
            "reason": reason,
            "provenanceHash": snapshot_digest(record),
        }
    )
    updated["StateHistory"] = history
    return updated


def _has_valid_provenance(record: dict, bindings: set[str] | None = None) -> bool:
    if not record.get("IntakeKey") or not record.get("CaseReference") or "SourceSnapshot" not in record:
        return False
    if record.get("RecordState") not in ALLOWED_STATES:
        return False
    expected_hash = record.get("ProvenanceHash")
    if expected_hash is not None and expected_hash != snapshot_digest(record):
        return False
    if bindings is not None:
        source_id = record.get("SourceFormId") or record.get("BindingNamespace")
        if source_id not in bindings:
            return False
    return True


def restore_and_replay(archive_bundle: dict, replay_events: list[dict]) -> dict:
    """Restore archived applications and tasks, then apply replay events without duplicates."""
    apps_by_key: dict[str, dict] = {}
    quarantined: list[dict] = []
    for raw_app in archive_bundle.get("applications", []):
        if not _has_valid_provenance(raw_app):
            quarantined.append({"record": raw_app, "reason": "unverifiable-provenance"})
            continue
        apps_by_key.setdefault(raw_app["IntakeKey"], dict(raw_app))

    tasks_by_key: dict[str, dict] = {}
    for raw_task in archive_bundle.get("tasks", []):
        task_key = raw_task.get("IntakeKey")
        parent_key = raw_task.get("ApplicationIntakeKey")
        if not task_key or parent_key not in apps_by_key:
            quarantined.append({"record": raw_task, "reason": "orphaned-or-unkeyed-task"})
            continue
        tasks_by_key.setdefault(task_key, dict(raw_task))

    outcomes: list[dict] = []
    for event in replay_events:
        kind = event.get("kind")
        key = event.get("IntakeKey")
        if kind == "intake":
            existing = apps_by_key.get(key)
            if existing is not None:
                disposition = "Closed" if existing["RecordState"] in ("Archived", "Withdrawn") else "Reused"
                outcomes.append(
                    {"IntakeKey": key, "disposition": disposition, "CaseReference": existing["CaseReference"]}
                )
            elif _has_valid_provenance(event):
                apps_by_key[key] = dict(event)
                outcomes.append(
                    {"IntakeKey": key, "disposition": "Created", "CaseReference": event["CaseReference"]}
                )
            else:
                quarantined.append({"record": event, "reason": "unverifiable-replay-intake"})
        elif kind == "task":
            parent = apps_by_key.get(event.get("ApplicationIntakeKey"))
            if parent is None:
                quarantined.append({"record": event, "reason": "missing-parent-application"})
            elif parent["RecordState"] in ("Archived", "Withdrawn"):
                outcomes.append(
                    {"IntakeKey": key, "disposition": "Closed", "CaseReference": parent["CaseReference"]}
                )
            elif key in tasks_by_key:
                outcomes.append(
                    {"IntakeKey": key, "disposition": "Reused", "CaseReference": parent["CaseReference"]}
                )
            else:
                tasks_by_key[key] = dict(event)
                outcomes.append(
                    {"IntakeKey": key, "disposition": "Created", "CaseReference": parent["CaseReference"]}
                )
    return {
        "applications": list(apps_by_key.values()),
        "tasks": list(tasks_by_key.values()),
        "quarantined": quarantined,
        "replayOutcomes": outcomes,
    }


def reconcile_target_switch(
    source_inventory: dict,
    destination_inventory: dict,
    *,
    prior_writer_state: str,
) -> dict:
    """Reconcile source and destination inventories after confirming the prior writer is closed."""
    if prior_writer_state != "closed":
        return {
            "status": "held",
            "keepPriorRoute": True,
            "reason": "Prior writer is still active",
            "matched": [],
            "missingInDestination": [],
            "unexpectedInDestination": [],
            "keyConflicts": [],
            "quarantined": [],
        }

    bindings = set(source_inventory.get("sourceBindings", [])) or None
    quarantined: list[dict] = []

    def _index_apps(inventory: dict, side: str) -> dict[str, dict]:
        indexed: dict[str, dict] = {}
        for app in inventory.get("applications", []):
            if not _has_valid_provenance(app, bindings):
                quarantined.append({"side": side, "record": app, "reason": "unverifiable-origin"})
                continue
            indexed[app["IntakeKey"]] = app
        return indexed

    src_apps = _index_apps(source_inventory, "source")
    dst_apps = _index_apps(destination_inventory, "destination")
    src_tasks = {t["ApplicationIntakeKey"]: set() for t in source_inventory.get("tasks", []) if "ApplicationIntakeKey" in t}
    for t in source_inventory.get("tasks", []):
        if "ApplicationIntakeKey" in t and "IntakeKey" in t:
            src_tasks[t["ApplicationIntakeKey"]].add(t["IntakeKey"])
    dst_tasks = {t["ApplicationIntakeKey"]: set() for t in destination_inventory.get("tasks", []) if "ApplicationIntakeKey" in t}
    for t in destination_inventory.get("tasks", []):
        if "ApplicationIntakeKey" in t and "IntakeKey" in t:
            dst_tasks[t["ApplicationIntakeKey"]].add(t["IntakeKey"])

    matched: list[str] = []
    missing_in_dst = sorted(k for k in src_apps if k not in dst_apps)
    unexpected_in_dst = sorted(k for k in dst_apps if k not in src_apps)
    key_conflicts: list[dict] = []

    for key in sorted(set(src_apps) & set(dst_apps)):
        s_app, d_app = src_apps[key], dst_apps[key]
        if (
            s_app["CaseReference"] != d_app["CaseReference"]
            or s_app["SourceSnapshot"] != d_app["SourceSnapshot"]
            or snapshot_digest(s_app) != snapshot_digest(d_app)
            or src_tasks.get(key, set()) != dst_tasks.get(key, set())
        ):
            key_conflicts.append({"IntakeKey": key, "reason": "key-snapshot-or-tasks-mismatch"})
        else:
            matched.append(key)

    clean = not (quarantined or missing_in_dst or unexpected_in_dst or key_conflicts)
    return {
        "status": "reconciled" if clean else "held",
        "keepPriorRoute": not clean,
        "reason": "Clean target switch" if clean else "Inventory mismatch or unverifiable origin",
        "matched": matched,
        "missingInDestination": missing_in_dst,
        "unexpectedInDestination": unexpected_in_dst,
        "keyConflicts": key_conflicts,
        "quarantined": quarantined,
    }
