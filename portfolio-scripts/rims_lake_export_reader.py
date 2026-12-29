"""Pure, network-free reader for committed RIMS lake exports.

Shared entrypoint helper for ``portfolio-scripts/rims_*.py`` and
``portfolio-scripts/research_observatory/`` consumers. Refuses symlinks,
path traversal, uncommitted manifests, and byte-hash mismatches.
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import Any

SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
DEFAULT_MAX_BYTES = 64 * 1024 * 1024


def _reject_symlinks_under(base: Path, target: Path) -> None:
    """Reject any symlink component from ``base`` down to ``target``."""
    cur = base
    if cur.is_symlink():
        raise ValueError(f"Symlink path refused: {cur}")
    try:
        rel = target.relative_to(base)
    except ValueError as exc:
        raise ValueError(f"Path escapes manifest directory: {target}") from exc
    for part in rel.parts:
        cur = cur / part
        if cur.is_symlink():
            raise ValueError(f"Symlink path refused: {cur}")


def _validate_relative_posix(rel_path: str) -> PurePosixPath:
    if not isinstance(rel_path, str) or not rel_path.strip():
        raise ValueError("Artifact path must be a non-empty relative POSIX string")
    if "\\" in rel_path or rel_path.startswith("/"):
        raise ValueError(f"Artifact path must be relative POSIX: {rel_path!r}")
    parsed = PurePosixPath(rel_path)
    if parsed.is_absolute() or ".." in parsed.parts or parsed.parts in ((), (".",)):
        raise ValueError(f"Artifact path traversal or empty path refused: {rel_path!r}")
    return parsed


def _parse_utc_timestamp(value: Any) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("captured_utc must be a non-empty ISO-8601 timestamp string")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"Invalid captured_utc timestamp: {value!r}") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"captured_utc must be timezone-aware: {value!r}")
    return parsed


def load_committed_manifest(
    manifest_path: str | Path, *, max_bytes: int = DEFAULT_MAX_BYTES
) -> dict[str, Any]:
    """Load and validate a committed lake export manifest without network I/O."""
    path = Path(manifest_path)
    if path.is_symlink():
        raise ValueError(f"Symlink manifest refused: {path}")
    if not path.is_file():
        raise ValueError(f"Manifest is not a regular file: {path}")
    size = path.stat().st_size
    if size > max_bytes:
        raise ValueError(f"Manifest exceeds max_bytes ({size} > {max_bytes})")

    raw = path.read_bytes()
    manifest_sha256 = hashlib.sha256(raw).hexdigest()
    try:
        data = json.loads(
            raw.decode("utf-8"),
            parse_constant=lambda c: (_ for _ in ()).throw(
                ValueError(f"Non-standard JSON constant refused: {c}")
            ),
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Manifest is not valid UTF-8 JSON: {exc}") from exc

    if not isinstance(data, dict):
        raise ValueError("Manifest must be a JSON object")
    if data.get("status") != "committed":
        raise ValueError(
            f"Only committed manifests may be read (got status={data.get('status')!r})"
        )
    run_id = data.get("run_id")
    if not isinstance(run_id, str) or not run_id.strip():
        raise ValueError("Manifest requires a non-empty string run_id")
    captured_dt = _parse_utc_timestamp(data.get("captured_utc"))

    artifacts = data.get("artifacts")
    if not isinstance(artifacts, list) or not artifacts:
        raise ValueError("Manifest requires a non-empty artifacts list")

    validated_artifacts: list[dict[str, str]] = []
    seen_names: set[str] = set()
    for entry in artifacts:
        if not isinstance(entry, dict):
            raise ValueError("Each artifact entry must be a JSON object")
        name = entry.get("name")
        rel_path = entry.get("path")
        sha = entry.get("sha256")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Each artifact entry requires a non-empty name")
        if name in seen_names:
            raise ValueError(f"Duplicate artifact name in manifest: {name!r}")
        seen_names.add(name)
        parsed_rel = _validate_relative_posix(rel_path)
        if not isinstance(sha, str) or not SHA256_RE.fullmatch(sha):
            raise ValueError(f"Artifact {name!r} requires a 64-hex lowercase sha256")
        validated_artifacts.append(
            {"name": name, "path": parsed_rel.as_posix(), "sha256": sha}
        )

    return {
        "status": "committed",
        "run_id": run_id,
        "captured_utc": data["captured_utc"],
        "_captured_dt": captured_dt,
        "manifest_path": str(path),
        "manifest_sha256": manifest_sha256,
        "artifacts": validated_artifacts,
    }


def read_committed_export(
    manifest_path: str | Path,
    artifact_name: str,
    *,
    parse_json: bool = True,
    max_bytes: int = DEFAULT_MAX_BYTES,
) -> dict[str, Any]:
    """Read and SHA-256 verify one named artifact from a committed manifest."""
    path = Path(manifest_path)
    manifest = load_committed_manifest(path, max_bytes=max_bytes)
    entry = next(
        (a for a in manifest["artifacts"] if a["name"] == artifact_name), None
    )
    if entry is None:
        raise ValueError(f"Artifact {artifact_name!r} not found in manifest")

    base_dir = path.parent.resolve()
    rel = PurePosixPath(entry["path"])
    candidate = path.parent / Path(*rel.parts)
    _reject_symlinks_under(path.parent, candidate)
    resolved = candidate.resolve()
    try:
        resolved.relative_to(base_dir)
    except ValueError as exc:
        raise ValueError(f"Resolved artifact escapes manifest directory: {entry['path']!r}") from exc
    if not resolved.is_file():
        raise ValueError(f"Artifact is not a regular file: {entry['path']!r}")
    if resolved.stat().st_size > max_bytes:
        raise ValueError(f"Artifact exceeds max_bytes limit: {entry['path']!r}")

    raw = resolved.read_bytes()
    actual_sha = hashlib.sha256(raw).hexdigest()
    if actual_sha != entry["sha256"]:
        raise ValueError(
            f"SHA-256 mismatch for artifact {artifact_name!r}: expected {entry['sha256']}, got {actual_sha}"
        )

    if parse_json:
        try:
            payload: Any = json.loads(
                raw.decode("utf-8"),
                parse_constant=lambda c: (_ for _ in ()).throw(
                    ValueError(f"Non-standard JSON constant refused: {c}")
                ),
            )
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"Artifact {artifact_name!r} is not valid UTF-8 JSON: {exc}") from exc
    else:
        payload = raw

    return {
        "run_id": manifest["run_id"],
        "captured_utc": manifest["captured_utc"],
        "manifest_sha256": manifest["manifest_sha256"],
        "artifact_name": artifact_name,
        "artifact_sha256": actual_sha,
        "payload": payload,
    }


def list_committed_exports(lake_dir: str | Path) -> list[dict[str, Any]]:
    """List valid committed direct-child manifests sorted newest-first."""
    root = Path(lake_dir)
    if root.is_symlink() or not root.is_dir():
        raise ValueError(f"lake_dir must be a real directory: {root}")

    candidates: list[Path] = []
    for child in sorted(root.iterdir()):
        if child.is_symlink():
            continue
        if child.is_file() and child.name.endswith(".manifest.json"):
            candidates.append(child)
        elif child.is_dir():
            nested = child / "manifest.json"
            if nested.exists() and not nested.is_symlink():
                candidates.append(nested)

    found: list[dict[str, Any]] = []
    for cand in candidates:
        try:
            manifest = load_committed_manifest(cand)
        except ValueError:
            continue
        found.append(manifest)

    found.sort(key=lambda m: m["_captured_dt"], reverse=True)
    for item in found:
        item.pop("_captured_dt", None)
    return found
