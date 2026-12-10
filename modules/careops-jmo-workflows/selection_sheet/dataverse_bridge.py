"""Bridge JMO selection-sheet/mirror rows to Dataverse projection records and Power BI metrics CSV."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

METRICS_HEADERS = (
    "Metric",
    "Category",
    "Unit",
    "Value",
    "ValueState",
    "CoverageN",
    "Facility",
    "Service",
    "ClinicalYear",
    "TermRef",
    "AsOfDate",
    "SourceVersion",
    "SourceRecordsDigest",
    "Basis",
)

ALLOWED_STATES = frozenset({"Needs review", "Outstanding", "Received", "Complete", "Closed", "Held"})


def _clean(value: Any) -> str:
    return "" if value is None else str(value).strip()


def project_to_dataverse_cases(
    rows: list[dict[str, Any]],
    *,
    facility: str,
    service: str,
    term: str,
    mode: str = "Preview",
) -> dict[str, Any]:
    """Project selection-sheet/mirror rows into jmow_case records for Dataverse staging.

    Validates unique ApplicationRef keys and allowed states before producing any output.
    In Preview mode, records are projected without authorising native writes.
    """
    if mode not in {"Preview", "Apply"}:
        raise ValueError(f"Unsupported mode: {mode}")
    if not _clean(facility) or not _clean(service) or not _clean(term):
        raise ValueError("facility, service, and term are required")

    seen: set[str] = set()
    projected: list[dict[str, str]] = []
    held: list[dict[str, str]] = []

    for index, row in enumerate(rows, start=1):
        key = _clean(row.get("ApplicationRef") or row.get("jmow_key"))
        state = _clean(row.get("FollowUpStatus") or row.get("WorkbookStatus") or row.get("jmow_state")) or "Needs review"
        if not key:
            held.append({"row": str(index), "reason": "missing_application_ref"})
            continue
        if key in seen:
            raise ValueError(f"Duplicate ApplicationRef in batch: {key}")
        if state not in ALLOWED_STATES:
            raise ValueError(f"Unsupported state for {key}: {state}")
        seen.add(key)
        projected.append(
            {
                "jmow_key": key,
                "jmow_facility": _clean(row.get("Facility")) or _clean(facility),
                "jmow_service": _clean(row.get("Service")) or _clean(service),
                "jmow_term": _clean(row.get("Term")) or _clean(term),
                "jmow_state": state,
            }
        )

    digest = hashlib.sha256(
        json.dumps(projected, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return {
        "table": "jmow_case",
        "entitySet": "jmow_cases",
        "mode": mode,
        "writesAuthorised": mode == "Apply" and not held,
        "projectedCount": len(projected),
        "heldCount": len(held),
        "recordsDigest": digest,
        "records": projected,
        "held": held,
    }


def _csv_cell(value: Any) -> str:
    text = "" if value is None else str(value)
    if text and text[0] in ("=", "+", "-", "@", "\t", "\r"):
        text = "'" + text
    if any(ch in text for ch in (",", '"', "\n", "\r")):
        return '"' + text.replace('"', '""') + '"'
    return text


def build_powerbi_metrics_csv(
    projection: dict[str, Any],
    *,
    facility: str,
    service: str,
    clinical_year: int,
    term_ref: str,
    as_of_date: str,
    source_version: str,
) -> str:
    """Format projected jmow_case counts into the 14-column recruitment-metrics.pq CSV schema."""
    records = projection["records"]
    counts = Counter(r["jmow_state"] for r in records)
    digest = projection["recordsDigest"]
    coverage = len(records)

    metric_rows = [
        ("TotalCases", "Pipeline", "Count", coverage, "Measured"),
        ("HeldRows", "Quality", "Count", projection["heldCount"], "Measured"),
    ]
    for state in sorted(counts):
        metric_rows.append((f"Cases_{state.replace(' ', '_')}", "Status", "Count", counts[state], "Measured"))

    lines = [",".join(METRICS_HEADERS)]
    for metric, category, unit, value, value_state in metric_rows:
        row = [
            metric,
            category,
            unit,
            "" if value is None else str(value),
            value_state,
            str(coverage),
            facility,
            service,
            str(clinical_year),
            term_ref,
            as_of_date,
            source_version,
            digest,
            "JMO selection-sheet/mirror Dataverse projection",
        ]
        lines.append(",".join(_csv_cell(v) for v in row))
    return "\n".join(lines) + "\n"


def write_powerbi_metrics_csv(path: Path, csv_text: str) -> Path:
    """Write validated Power BI metrics CSV as UTF-8."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(csv_text, encoding="utf-8")
    return path


def write_snapshot_bundle(
    projection: dict[str, Any],
    csv_text: str,
    out_dir: Path,
) -> Path:
    """Write immutable Dataverse JSON, Power BI CSV, and SHA-256 MANIFEST.json."""
    out_dir.mkdir(parents=True, exist_ok=True)
    cases_path = out_dir / "jmow_cases.json"
    metrics_path = out_dir / "recruitment-metrics.csv"
    cases_bytes = (json.dumps(projection, indent=2, sort_keys=True) + "\n").encode("utf-8")
    metrics_bytes = csv_text.encode("utf-8")
    cases_path.write_bytes(cases_bytes)
    metrics_path.write_bytes(metrics_bytes)
    manifest = {
        "schemaVersion": 1,
        "table": projection["table"],
        "mode": projection["mode"],
        "projectedCount": projection["projectedCount"],
        "heldCount": projection["heldCount"],
        "recordsDigest": projection["recordsDigest"],
        "files": {
            "jmow_cases.json": hashlib.sha256(cases_bytes).hexdigest(),
            "recruitment-metrics.csv": hashlib.sha256(metrics_bytes).hexdigest(),
        },
    }
    manifest_path = out_dir / "MANIFEST.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest_path
