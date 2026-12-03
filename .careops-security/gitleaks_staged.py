# Copyright (c) 2026 CareOps contributors.
# SPDX-License-Identifier: Apache-2.0
"""Run the full staged secret scan and apply only exact, blob-bound reviews."""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path, PurePosixPath

MAX_BLOB = 5 * 1024 * 1024
MAX_REPORT = 20 * 1024 * 1024
DEFAULT_CONFIG = b'title="default"\n[extend]\nuseDefault=true\n'
REVIEW_FIELDS = {
    "path", "blob_sha256", "rule", "start_line", "end_line", "start_column", "end_column", "reason", "reviewer"
}
LOCATION_FIELDS = ("start_line", "end_line", "start_column", "end_column")


class Refusal(Exception):
    """Fail closed without disclosing a finding or local source."""


def command(args, env, *, timeout=300):
    return subprocess.run(args, env=env, capture_output=True, check=False, timeout=timeout)


def git(args, env):
    result = command(["git", *args], env)
    if result.returncode:
        raise Refusal("git failed")
    return result.stdout


def index_entries(env):
    listing = git(["ls-files", "--stage", "-z"], env)
    entries = {}
    for row in listing.split(b"\0"):
        if not row:
            continue
        meta, path = row.split(b"\t", 1)
        mode, oid, stage = meta.decode("ascii").split()
        name = path.decode("utf-8")
        if stage != "0" or name in entries:
            raise Refusal("unmerged index")
        entries[name] = (mode, oid)
    return listing, entries


def blob(entries, path, env):
    mode, oid = entries[path]
    if mode not in {"100644", "100755"} or not re.fullmatch(r"[0-9a-f]{40}", oid):
        raise Refusal("unsupported staged blob")
    size = int(git(["cat-file", "-s", oid], env).strip())
    if size > MAX_BLOB:
        raise Refusal("oversized staged blob")
    data = git(["cat-file", "blob", oid], env)
    if len(data) != size:
        raise Refusal("incomplete staged blob")
    return data


def safe_path(value):
    if not isinstance(value, str) or not value or any(c in value for c in "\\:*?[]\r\n\0"):
        return False
    parts = value.split("/")
    return not PurePosixPath(value).is_absolute() and all(p not in {"", ".", ".."} for p in parts)


def review_key(row):
    return (row["path"], row["blob_sha256"], row["rule"], *(row[k] for k in LOCATION_FIELDS))


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise Refusal("duplicate JSON field")
        result[key] = value
    return result


def load_reviews(raw):
    document = json.loads(raw, object_pairs_hook=unique_object)
    if (not isinstance(document, dict) or set(document) != {"schemaVersion", "scannerVersion", "config_sha256", "reviews"}
            or type(document["schemaVersion"]) is not int or document["schemaVersion"] != 1
            or document["scannerVersion"] != "8.30.1" or not isinstance(document["reviews"], list)
            or not isinstance(document["config_sha256"], str)
            or not re.fullmatch(r"[0-9a-f]{64}", document["config_sha256"])):
        raise Refusal("invalid reviews")
    keys = set()
    for row in document["reviews"]:
        if not isinstance(row, dict) or set(row) != REVIEW_FIELDS or not safe_path(row["path"]):
            raise Refusal("invalid review")
        if not isinstance(row["blob_sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", row["blob_sha256"]):
            raise Refusal("invalid review hash")
        if not isinstance(row["rule"], str) or not re.fullmatch(r"[A-Za-z0-9._-]+", row["rule"]):
            raise Refusal("invalid review rule")
        if any(type(row[k]) is not int or row[k] < 1 for k in LOCATION_FIELDS):
            raise Refusal("invalid review location")
        if row["end_line"] < row["start_line"] or (row["end_line"] == row["start_line"] and row["end_column"] < row["start_column"]):
            raise Refusal("invalid review span")
        if any(not isinstance(row[k], str) or not row[k].strip() or len(row[k]) > 500 for k in ("reason", "reviewer")):
            raise Refusal("missing review basis")
        key = review_key(row)
        if key in keys:
            raise Refusal("duplicate review")
        keys.add(key)
    return keys, document["config_sha256"]


def accept_findings(findings, reviews, entries, env):
    if not isinstance(findings, list):
        raise Refusal("invalid scanner report")
    seen, digests = set(), {}
    for item in findings:
        if not isinstance(item, dict):
            raise Refusal("invalid scanner finding")
        path, rule = item.get("File"), item.get("RuleID")
        location = tuple(item.get(k) for k in ("StartLine", "EndLine", "StartColumn", "EndColumn"))
        if not safe_path(path) or not isinstance(rule, str) or not re.fullmatch(r"[A-Za-z0-9._-]+", rule):
            raise Refusal("invalid scanner location")
        if any(type(v) is not int or v < 1 for v in location) or item.get("Commit") or item.get("SymlinkFile"):
            raise Refusal("invalid scanner span")
        if item.get("Fingerprint") != f"{path}:{rule}:{location[0]}" or path not in entries:
            raise Refusal("scanner identity mismatch")
        if path not in digests:
            digests[path] = hashlib.sha256(blob(entries, path, env)).hexdigest()
        key = (path, digests[path], rule, *location)
        if key not in reviews or key in seen:
            raise Refusal("unreviewed finding")
        seen.add(key)


def run(reviews_path, require_staged_control=False):
    if sys.version_info[:3] != (3, 15, 1):
        raise Refusal("unqualified runtime")
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0")
    env.pop("GITLEAKS_CONFIG", None)
    env.pop("GITLEAKS_CONFIG_TOML", None)
    if reviews_path.is_symlink() or not reviews_path.is_file():
        raise Refusal("invalid review control")
    review_bytes = reviews_path.read_bytes()
    reviews, config_digest = load_reviews(review_bytes)
    before, entries = index_entries(env)
    if require_staged_control:
        if blob(entries, ".careops-security/gitleaks-reviewed-staged.json", env) != review_bytes:
            raise Refusal("review control is not the staged blob")
        script = Path(__file__)
        if script.is_symlink() or blob(entries, ".careops-security/gitleaks_staged.py", env) != script.read_bytes():
            raise Refusal("secret guard is not the staged blob")
    version = command(["gitleaks", "version"], env)
    if version.returncode or version.stdout.strip() != b"8.30.1":
        raise Refusal("unqualified scanner")
    with tempfile.TemporaryDirectory(prefix="careops-staged-secret-") as directory:
        folder = Path(directory)
        config = blob(entries, ".gitleaks.toml", env) if ".gitleaks.toml" in entries else DEFAULT_CONFIG
        if hashlib.sha256(config).hexdigest() != config_digest:
            raise Refusal("reviewed scanner configuration changed")
        parsed = tomllib.loads(config.decode("utf-8"))
        if "path" in parsed.get("extend", {}):
            raise Refusal("external scanner configuration")
        config_path = folder / "config.toml"
        config_path.write_bytes(config)
        report = folder / "report.json"
        result = command(
            ["gitleaks", "git", ".", "--pre-commit", "--staged", "--config", str(config_path),
             "--gitleaks-ignore-path", "/dev/null", "--ignore-gitleaks-allow", "--redact", "--no-banner",
             "--no-color", "--log-level", "info", "--report-format", "json", "--report-path", str(report)],
            env,
        )
        if result.returncode not in (0, 1) or report.is_symlink() or not report.is_file() or report.stat().st_size > MAX_REPORT:
            raise Refusal("scanner incomplete")
        findings = json.loads(report.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        if not isinstance(findings, list) or (result.returncode == 0) != (len(findings) == 0):
            raise Refusal("scanner status mismatch")
        log = result.stderr.decode("utf-8", errors="replace")
        if re.search(r"\b(?:ERR|FTL)\b", log) or not re.search(r"\bINF scanned ~\d+ bytes\b", log):
            raise Refusal("scanner completion not verified")
        accept_findings(findings, reviews, entries, env)
    after, _ = index_entries(env)
    if before != after:
        raise Refusal("staged content changed")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reviews", type=Path, required=True)
    parser.add_argument("--require-staged-control", action="store_true")
    args = parser.parse_args()
    try:
        run(args.reviews, args.require_staged_control)
    except Exception:  # noqa: BLE001 -- errors and findings must never disclose local content
        print("Staged secret scan blocked; diagnostics withheld.", file=sys.stderr)
        return 1
    print("Staged secret scan passed with exact reviews.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
