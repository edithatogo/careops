"""Pure Phase 2 collector resilience guards and storage profile validators.

Covers local/source contracts for Findings #4-#7 without network calls,
tenant mutations, or bypassing provider access controls.
"""

from __future__ import annotations

import json
import re
from datetime import datetime
from typing import Any
from urllib.parse import urlencode, urlsplit

try:
    from scripts.capture_official_workbooks import SOURCE_CHALLENGE_MARKERS
except ImportError:
    from capture_official_workbooks import SOURCE_CHALLENGE_MARKERS

ISO_DATE_OR_UTC_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}:\d{2}Z)?$"
)
HIGH_VOLUME_LIST_DATASETS = frozenset(
    {
        "GrantConnect Historical Awards",
        "GrantConnect Confirmed Award Links",
    }
)
MIN_DORA_CRAWL_DELAY_SECONDS = 10
MAX_BOUNDED_RETRIES = 3


def build_ardc_incremental_query(
    base_url: str,
    *,
    from_timestamp: str | None = None,
    org_scope: str | None = None,
    metadata_prefix: str = "rif",
    max_pages: int = 20,
    timeout_seconds: int = 60,
) -> dict[str, Any]:
    """Build a bounded ARDC OAI-PMH incremental query plan (Finding #4).

    Refuses unbounded full-catalogue harvests when neither ``from_timestamp``
    nor ``org_scope`` is provided.
    """
    parsed = urlsplit(base_url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError("ARDC base_url must be an https URL")
    if not from_timestamp and not org_scope:
        raise ValueError(
            "Unbounded ARDC full-catalogue harvest refused; supply from_timestamp or org_scope"
        )
    if from_timestamp is not None:
        if not ISO_DATE_OR_UTC_RE.fullmatch(from_timestamp):
            raise ValueError(
                "ARDC from_timestamp must be YYYY-MM-DD or YYYY-MM-DDTHH:MM:SSZ"
            )
        # Validate calendar date semantics
        fmt = "%Y-%m-%dT%H:%M:%SZ" if "T" in from_timestamp else "%Y-%m-%d"
        datetime.strptime(from_timestamp, fmt)
    if org_scope is not None and not org_scope.strip():
        raise ValueError("ARDC org_scope must be non-empty when supplied")
    if not (1 <= max_pages <= 500):
        raise ValueError("max_pages must be between 1 and 500")
    if not (5 <= timeout_seconds <= 300):
        raise ValueError("timeout_seconds must be between 5 and 300")

    params: dict[str, str] = {
        "verb": "ListRecords",
        "metadataPrefix": metadata_prefix,
    }
    if from_timestamp:
        params["from"] = from_timestamp
    if org_scope:
        params["set"] = org_scope.strip()

    return {
        "url": f"{base_url}?{urlencode(params)}",
        "params": params,
        "max_pages": max_pages,
        "timeout_seconds": timeout_seconds,
        "full_catalogue_harvest": False,
        "native_paused_pending_owner_signoff": True,
    }


def classify_mrff_response(
    status_code: int,
    body: str | None,
    *,
    drop_folder: str = "01 Source archive/mrff-manual-drop",
) -> dict[str, Any]:
    """Classify an MRFF HTTP response for WAF challenge routing (Finding #6).

    Never attempts to solve or bypass a challenge page. Routes blocked
    responses to the monitored manual drop folder while preserving the last
    verified archive.
    """
    text = (body or "").strip()
    lower = text.lower()
    matched = [marker for marker in SOURCE_CHALLENGE_MARKERS if marker in lower]
    if matched or status_code in (403, 429, 503):
        return {
            "classification": "waf_blocked_fallback_to_drop_folder",
            "status_code": status_code,
            "matched_markers": matched,
            "preserve_last_good_archive": True,
            "drop_folder": drop_folder,
            "unattended_scrape_allowed": False,
        }
    if not text:
        return {
            "classification": "unexpected_empty",
            "status_code": status_code,
            "matched_markers": [],
            "preserve_last_good_archive": True,
            "drop_folder": drop_folder,
            "unattended_scrape_allowed": False,
        }
    return {
        "classification": "ok_inventory",
        "status_code": status_code,
        "matched_markers": [],
        "preserve_last_good_archive": False,
        "drop_folder": drop_folder,
        "unattended_scrape_allowed": True,
    }


def plan_dora_incremental_retry(
    *,
    since_cursor: str | None,
    max_retries: int = 2,
    delay_seconds: int = MIN_DORA_CRAWL_DELAY_SECONDS,
    max_records_per_run: int = 50,
) -> dict[str, Any]:
    """Validate bounded incremental retry policy for DoRA collection (Finding #6/#7)."""
    if since_cursor is not None and not ISO_DATE_OR_UTC_RE.fullmatch(since_cursor):
        raise ValueError("DoRA since_cursor must be YYYY-MM-DD or YYYY-MM-DDTHH:MM:SSZ")
    if delay_seconds < MIN_DORA_CRAWL_DELAY_SECONDS:
        raise ValueError(
            f"DoRA delay_seconds must be >= {MIN_DORA_CRAWL_DELAY_SECONDS} (robots Crawl-delay)"
        )
    if not (0 <= max_retries <= MAX_BOUNDED_RETRIES):
        raise ValueError(f"max_retries must be between 0 and {MAX_BOUNDED_RETRIES}")
    if not (1 <= max_records_per_run <= 200):
        raise ValueError("max_records_per_run must be between 1 and 200")

    backoff_schedule = [delay_seconds * (2 ** attempt) for attempt in range(max_retries)]
    return {
        "incremental": since_cursor is not None,
        "since_cursor": since_cursor,
        "delay_seconds": delay_seconds,
        "max_retries": max_retries,
        "backoff_seconds": backoff_schedule,
        "max_records_per_run": max_records_per_run,
        "latch_on_provider_failure": True,
    }


def validate_arc_page_payload(payload: Any, *, expected_page: int) -> dict[str, Any]:
    """Reject null, empty, or malformed ARC API page payloads (Finding #7)."""
    if expected_page < 1:
        raise ValueError("expected_page must be >= 1")
    if payload is None:
        raise ValueError(f"ARC page {expected_page} returned null payload")
    if isinstance(payload, str):
        stripped = payload.strip()
        if not stripped:
            raise ValueError(f"ARC page {expected_page} returned empty body")
        try:
            payload = json.loads(stripped)
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"ARC page {expected_page} returned invalid JSON: {exc}"
            ) from exc
    if not isinstance(payload, dict):
        raise ValueError(f"ARC page {expected_page} payload must be a JSON object")
    data = payload.get("data")
    if data is None or not isinstance(data, list):
        raise ValueError(
            f"ARC page {expected_page} missing list 'data' field (null or invalid)"
        )
    return {
        "page": expected_page,
        "record_count": len(data),
        "valid": True,
    }


def build_shared_storage_profile(
    *,
    site_url: str,
    backend: str = "sharepoint_library",
    dataset_routes: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Validate a parameterised shared storage profile (Finding #5).

    Rejects personal OneDrive ``/personal/`` URLs and refuses to store
    high-volume historical award datasets in SharePoint lists.
    """
    parsed = urlsplit(site_url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError("site_url must be an https URL")
    if "/personal/" in parsed.path.lower():
        raise ValueError(
            "Personal OneDrive URLs (/personal/...) are forbidden; use a shared team site"
        )
    if backend not in ("sharepoint_library", "lakehouse"):
        raise ValueError("backend must be 'sharepoint_library' or 'lakehouse'")

    routes = dict(dataset_routes or {})
    for name in HIGH_VOLUME_LIST_DATASETS:
        routes.setdefault(name, "partitioned_parquet_or_json")
        if routes[name] == "sharepoint_list":
            raise ValueError(
                f"High-volume dataset '{name}' must not target a SharePoint list (>5,000-item threshold)"
            )

    return {
        "site_url": site_url.rstrip("/"),
        "backend": backend,
        "dataset_routes": routes,
        "personal_onedrive_rejected": True,
    }
