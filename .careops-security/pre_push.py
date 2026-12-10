# Copyright (c) 2026 CareOps contributors.
# SPDX-License-Identifier: Apache-2.0
"""Pre-transfer approved-destination and Presidio gate; diagnostics contain no raw data."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import stat
import subprocess
import sys
from collections.abc import Callable, Mapping
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location(
    "careops_presidio_scan", HERE / "presidio_scan.py"
)
SCAN = importlib.util.module_from_spec(SPEC)
try:
    SPEC.loader.exec_module(SCAN)
except Exception:  # noqa: BLE001 -- unavailable helper must not disclose a traceback
    print("CareOps push blocked: trusted scanner unavailable.", file=sys.stderr)
    raise SystemExit(1)
OID, Refusal, git = SCAN.OID, SCAN.Refusal, SCAN.git
iter_selected_text = SCAN.iter_selected_text
ZERO = "0" * 40
OBSERVATORY_REVIEWS = "presidio-reviewed-observatory.json"
REGISTRY_REVIEWS = "presidio-reviewed-registry.json"
REVIEW_FILES = ("presidio-reviewed-findings.json", "presidio-reviewed-costing.json", "presidio-reviewed-decisions.json", "presidio-reviewed-rims.json", OBSERVATORY_REVIEWS, REGISTRY_REVIEWS)
REJECT_FILE = "presidio-rejected-source.json"
SCAN_BATCH_ITEMS = 256
SCAN_BATCH_BYTES = 1024 * 1024
# The retained legacy full-history audit can take longer than ten minutes on
# large repositories. A timeout still refuses the push, never a partial pass.
LEGACY_AUDIT_TIMEOUT_SECONDS = 2 * 60 * 60


def run(command: list[str], *, data: bytes | None = None, timeout: int = 60) -> bytes:
    result = subprocess.run(
        command, input=data, capture_output=True, check=False, timeout=timeout
    )
    if result.returncode:
        raise Refusal("required_command_failed")
    return result.stdout


def load_destination_policy(detector: dict) -> dict:
    """Explicit destination authority, independent of immutable detector reviews."""
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise Refusal("duplicate_destination_member")
            result[key] = value
        return result

    path = HERE / "destination-policy.json"
    if path.is_symlink():
        raise Refusal("linked_destination_policy")
    policy = json.loads(path.read_text(), object_pairs_hook=unique)
    if (
        not isinstance(policy, dict)
        or set(policy) != {"schemaVersion", "repository", "host", "requiredVisibility"}
        or type(policy["schemaVersion"]) is not int
        or policy["schemaVersion"] != 1
        or policy["repository"] != detector["repository"]
        or policy["host"] != detector["host"]
        or policy["host"] != "github.com"
        or policy["requiredVisibility"] not in ("PRIVATE", "PUBLIC")
    ):
        raise Refusal("invalid_destination_policy")
    return policy


def destination(url: str, policy: dict, command=run, *, advertise=True) -> list[str]:
    """Only the approved repository; no credentials, query, fragments or alternate host."""
    repo = policy["repository"]
    permitted = {
        f"https://github.com/{repo}",
        f"https://github.com/{repo}.git",
        f"git@github.com:{repo}",
        f"git@github.com:{repo}.git",
    }
    visibility = policy.get("requiredVisibility")
    if (
        policy["host"] != "github.com"
        or visibility not in ("PRIVATE", "PUBLIC")
        or url not in permitted
    ):
        raise Refusal("destination_not_approved")
    state = json.loads(
        command(["gh", "api", "--hostname", "github.com", "repos/" + repo])
    )
    if (
        state.get("full_name", "").lower() != repo.lower()
        or state.get("private") is not (visibility == "PRIVATE")
        or state.get("visibility") != visibility.lower()
    ):
        raise Refusal("destination_visibility_not_verified")
    if not advertise:
        return []  # CI uses its explicit fetched range, without Git transport credentials.
    refs = command(["git", "ls-remote", "--heads", url])
    if len(refs) > 2 * 1024 * 1024:
        raise Refusal("remote_scope_limit")
    tips = []
    for line in refs.decode().splitlines():
        parts = line.split()
        if (
            len(parts) != 2
            or not OID.fullmatch(parts[0])
            or not parts[1].startswith("refs/heads/")
        ):
            raise Refusal("invalid_remote_metadata")
        tips.append(parts[0])
    return sorted(set(tips))


def check_transport_rewrites() -> None:
    """Refuse URL rewriting both before and after a potentially long scan."""
    result = subprocess.run(
        ["git", "config", "--get-regexp", r"^url\..*\.(insteadof|pushinsteadof)$"],
        capture_output=True, check=False,
    )
    if result.returncode != 1:
        raise Refusal("unreviewed_transport_rewrite")


def confirm_destination(url: str, policy: dict, known: list[str]) -> None:
    """Previously excluded remote tips must still be advertised at transfer time."""
    check_transport_rewrites()
    if not set(known).issubset(destination(url, policy)):
        raise Refusal("remote_tips_changed")


def push_rows(payload: bytes) -> list[tuple[str, str]]:
    if len(payload) > 1024 * 1024:
        raise Refusal("push_scope_limit")
    rows = []
    for line in payload.decode().splitlines():
        fields = line.split()
        if len(fields) != 4 or any(
            not OID.fullmatch(v) for v in [fields[1], fields[3]]
        ):
            raise Refusal("invalid_push_metadata")
        if not fields[2].startswith("refs/heads/"):
            raise Refusal("non_branch_push_requires_review")
        if fields[1] != ZERO:
            rows.append((fields[1], fields[3]))
    return rows


def _parse_review_rows(raw: str | bytes, policy_hash: str, max_blob: int,
                       entity_count: int) -> list[dict]:
    """Validate the same exact-review schema for loading and typed metadata."""

    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise Refusal("duplicate_review_member")
            result[key] = value
        return result

    value = json.loads(raw, object_pairs_hook=unique)
    if (
        not isinstance(value, dict)
        or set(value) != {"schemaVersion", "policy_sha256", "findings"}
        or type(value["schemaVersion"]) is not int
        or value["schemaVersion"] != 1
        or value["policy_sha256"] != policy_hash
        or not isinstance(value["findings"], list)
    ):
        raise Refusal("text_review_policy_changed")

    fields = {
        "identity", "blob_sha256", "entity_index", "start", "end",
        "value_sha256", "reason", "reviewer",
    }
    for row in value["findings"]:
        if not isinstance(row, dict) or set(row) != fields:
            raise Refusal("invalid_exact_review")
        if any(
            not isinstance(row[key], str) or not re.fullmatch("[a-f0-9]{64}", row[key])
            for key in ("identity", "blob_sha256", "value_sha256")
        ):
            raise Refusal("invalid_review_digest")
        if (
            any(type(row[key]) is not int for key in ("start", "end", "entity_index"))
            or not 0 <= row["start"] <= row["end"] <= max_blob
            or not 0 <= row["entity_index"] < entity_count
            or any(not isinstance(row[key], str) or not row[key] for key in ("reason", "reviewer"))
        ):
            raise Refusal("invalid_review_binding")
    return value["findings"]


@lru_cache(maxsize=4)
def _review_control_metadata(identity: str, text: str, policy_sha256: str,
                             entities: tuple[str, ...], max_blob: int):
    """Cache four byte-bounded control candidates; text and policy are keys."""
    raw = text.encode()
    if len(raw) > max_blob:
        return None
    oid = hashlib.sha1(
        b"blob " + str(len(raw)).encode() + b"\0" + raw, usedforsecurity=False
    ).hexdigest()
    expected = {
        hashlib.sha256((".careops-security/" + name + ":" + oid).encode()).hexdigest()
        for name in REVIEW_FILES
    }
    if identity not in expected:
        return None

    try:
        _parse_review_rows(text, policy_sha256, max_blob, len(entities))
        numbers = frozenset((m.start(1), m.end(1)) for m in re.finditer(
            '(?<!\\\\)"(?:start|end|entity_index)"\\s*:\\s*(0|[1-9][0-9]*)', text))
        labels = tuple((m.start(1), m.end(1)) for m in re.finditer(
            '(?<!\\\\)"(blob_sha256)"\\s*:', text))
        digest_tokens = tuple(re.finditer(
            '(?<!\\\\)"(?:identity|blob_sha256|value_sha256|policy_sha256)"\\s*:\\s*"([a-f0-9]{64})"', text))
        digests = tuple((m.start(1), m.end(1)) for m in digest_tokens)
        offset_tokens = tuple(re.finditer(
            r'(?<!\\)"(?:start|end|entity_index)"\s*:\s*(0|[1-9][0-9]*)', text))
        typed_tokens = tuple(sorted((m.start(), m.end()) for m in (*digest_tokens, *offset_tokens)))
        return numbers, labels, digests, typed_tokens
    except (Refusal, ValueError):
        return None


def review_control_number(item: dict, finding: dict, policy: dict) -> bool:
    """Only typed offsets/digests in the exact review control path, never free text."""
    entity = policy["entities"][finding["entity_index"]]
    if entity not in {"PHONE_NUMBER", "PERSON"}:
        return False
    if len(item["text"].encode()) > policy["maxBlobBytes"]:
        return False
    metadata = _review_control_metadata(
        item["identity"], item["text"],
        hashlib.sha256((HERE / "presidio-policy.json").read_bytes()).hexdigest(),
        tuple(policy["entities"]), policy["maxBlobBytes"],
    )
    if metadata is None:
        return False
    numbers, labels, digests, typed_tokens = metadata
    start, end = finding["start"], finding["end"]
    if (start, end) in numbers or any(a <= start < end <= b for a, b in labels):
        return True
    if any((a == start and b == end)
           or (entity == "PERSON" and end - start >= 32 and a <= start < end <= b)
           for a, b in digests):
        return True
    # An NER span can join fixed digest or offset fields and the next such pair.
    # Only the validated typed pairs and intervening commas/whitespace qualify.
    if entity == "PERSON" and end - start >= 32:
        cursor = start
        for a, b in typed_tokens:
            if b <= cursor:
                continue
            if a > cursor and (cursor == start or item["text"][cursor:a].strip(" ,\t\r\n")):
                return False
            cursor = b
            if end <= cursor:
                return True
    return False


def load_reviews(policy: dict) -> dict:
    """Read fixed, bounded exact-review controls; never discover arbitrary files."""
    policy_hash = hashlib.sha256((HERE / "presidio-policy.json").read_bytes()).hexdigest()
    combined = {"schemaVersion": 1, "policy_sha256": policy_hash, "findings": []}
    total = 0
    for name in REVIEW_FILES:
        path = HERE / name
        if path.is_symlink():
            raise Refusal("linked_review_control")
        raw = path.read_bytes()
        total += len(raw)
        # The original partitions keep their combined budget. Each explicitly
        # named additional control adds only one independently bounded blob.
        limit = policy["maxTotalBytes"]
        if name == OBSERVATORY_REVIEWS:
            limit += policy["maxBlobBytes"]
        elif name == REGISTRY_REVIEWS:
            limit += 2 * policy["maxBlobBytes"]
        if len(raw) > policy["maxBlobBytes"] or total > limit:
            raise Refusal("review_control_scope_limit")
        rows = _parse_review_rows(raw, policy_hash, policy["maxBlobBytes"], len(policy["entities"]))
        combined["findings"].extend(rows)
    return combined


def load_rejections(policy: dict) -> set[tuple[str, str]]:
    """Retired source with confirmed private bindings cannot use old allowances."""
    path = HERE / REJECT_FILE
    if path.is_symlink():
        raise Refusal("linked_rejection_control")
    if not stat.S_ISREG(path.lstat().st_mode):
        raise Refusal("nonregular_rejection_control")
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(descriptor, "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise Refusal("nonregular_rejection_control")
        raw = stream.read(policy["maxBlobBytes"] + 1)
    if len(raw) > policy["maxBlobBytes"]:
        raise Refusal("rejection_control_scope_limit")
    def unique(pairs):
        result = {}
        for key, item in pairs:
            if key in result:
                raise Refusal("duplicate_rejection_member")
            result[key] = item
        return result

    value = json.loads(raw, object_pairs_hook=unique)
    if (set(value) != {"schemaVersion", "policy_sha256", "rejected"}
            or type(value["schemaVersion"]) is not int or value["schemaVersion"] != 1
            or value["policy_sha256"] != hashlib.sha256((HERE / "presidio-policy.json").read_bytes()).hexdigest()
            or not isinstance(value["rejected"], list) or not value["rejected"]):
        raise Refusal("invalid_rejection_control")
    result = set()
    for row in value["rejected"]:
        if (not isinstance(row, dict) or set(row) != {"identity", "blob_sha256", "reason"}
                or any(not isinstance(row[k], str) or not re.fullmatch("[a-f0-9]{64}", row[k])
                       for k in ("identity", "blob_sha256"))
                or not isinstance(row["reason"], str) or not row["reason"]):
            raise Refusal("invalid_rejection_binding")
        result.add((row["identity"], row["blob_sha256"]))
    return result


AttributionBinding = tuple[str, str, int, int, int, str]
REPOSITORY = re.compile(r"[A-Za-z0-9_.-]{1,100}/[A-Za-z0-9_.-]{1,100}")
COAUTHOR = re.compile(
    r"Co-authored-by: [^<>\r\n]{1,200} "
    r"<((?:[1-9][0-9]{0,19}\+)?[A-Za-z0-9][A-Za-z0-9-]{0,38}@users\.noreply\.github\.com)>"
)


def eligible_push(env: Mapping[str, str], repository: str, base: str, tip: str) -> bool:
    """Network proof is only considered for the trusted protected push event."""
    return bool(
        REPOSITORY.fullmatch(repository)
        and OID.fullmatch(base) and OID.fullmatch(tip)
        and env.get("GITHUB_ACTIONS") == "true"
        and env.get("GITHUB_REPOSITORY") == repository
        and env.get("GITHUB_EVENT_NAME") == "push"
        and env.get("GITHUB_REF") == "refs/heads/main"
        and env.get("GITHUB_REF_PROTECTED") == "true"
        and env.get("GITHUB_SHA") == tip
    )


def attribution_spans(message: str) -> tuple[str, list[tuple[int, int, str]]] | None:
    """Select only canonical addresses in a separate, final co-author block."""
    if len(message) > 16384:
        return None
    before, sep, footer = message.rstrip("\n").rpartition("\n\n")
    if not sep:
        return None
    number = re.search(r" \(#([1-9][0-9]{0,9})\)$", before.split("\n", 1)[0])
    if not number:
        return None
    offset, spans = len(before) + len(sep), []
    lines = footer.split("\n")
    if len(lines) > 20:
        return None
    for line in lines:
        candidate = COAUTHOR.fullmatch(line)
        if not candidate:
            return None
        start, end = candidate.span(1)
        spans.append((offset + start, offset + end, candidate[1]))
        offset += len(line) + 1
    return number[1], spans


def digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def verified_bindings(
    repository: str,
    base: str,
    tip: str,
    message: str,
    email_entity: int,
    env: Mapping[str, str],
    public_metadata: Callable[[str], object],
) -> frozenset[AttributionBinding]:
    """Return no exception if event, message, PR or associated author proof is incomplete."""
    if not eligible_push(env, repository, base, tip):
        return frozenset()
    attempt = attribution_spans(message)
    if attempt is None:
        return frozenset()
    number, spans = attempt
    try:
        commit = public_metadata(f"repos/{repository}/commits/{tip}")
        if not isinstance(commit, dict):
            return frozenset()
        verification = commit["commit"]["verification"]
        if (commit["sha"] != tip or [p["sha"] for p in commit["parents"]] != [base]
                or verification["verified"] is not True or verification["reason"] != "valid"
                or commit["committer"]["login"] != "web-flow"
                or commit["commit"]["message"].rstrip("\n") != message.rstrip("\n")):
            return frozenset()
        pr = public_metadata(f"repos/{repository}/pulls/{number}")
        if not isinstance(pr, dict):
            return frozenset()
        count = pr["commits"]
        head = pr["head"]["sha"]
        if (pr["number"] != int(number) or pr["merged"] is not True or pr["merge_commit_sha"] != tip
                or pr["base"]["ref"] != "main" or pr["base"]["repo"]["full_name"] != repository
                or pr["base"]["repo"]["visibility"] != "public" or pr["base"]["repo"]["private"] is not False
                or not OID.fullmatch(head) or head in {base, tip}
                or type(count) is not int or not 1 <= count <= 100):
            return frozenset()
        authors = public_metadata(f"repos/{repository}/pulls/{number}/commits?per_page=100")
        if (not isinstance(authors, list) or len(authors) != count
                or len({row["sha"] for row in authors}) != count
                or not any(row["sha"] == head for row in authors)
                or any(row["commit"]["message"].rstrip("\n") == message.rstrip("\n") for row in authors)):
            # A rebase preserves the source commit message; this is a distinct squash message.
            return frozenset()
        public = set()
        for row in authors:
            account = row.get("author")
            if account is None or type(account["id"]) is not int or not OID.fullmatch(row["sha"]):
                continue
            # Accept the legacy login form only when it is also the exact public author email.
            login_address = f'{account["login"]}@users.noreply.github.com'
            numbered = f'{account["id"]}+{login_address}'
            address = row["commit"]["author"]["email"]
            if address in (numbered, login_address):
                public.add(address)
        blob = digest(message)
        identity = digest("message:" + blob)
        return frozenset(
            (identity, blob, email_entity, start, end, digest(address))
            for start, end, address in spans if address in public
        )
    except (OSError, KeyError, TypeError, ValueError, AttributeError):
        # No evidence means the detector's normal decision still applies.
        return frozenset()


def admits_finding(item: dict, finding: dict, verified: frozenset[AttributionBinding]) -> bool:
    """Suppress only a detector row identical to a verified exact email span."""
    if not verified:
        return False
    binding = tuple(finding.get(key) for key in (
        "identity", "blob_sha256", "entity_index", "start", "end", "value_sha256",
    ))
    if (binding[:2] != (item["identity"], item["blob_sha256"])
            or any(type(n) is not int for n in binding[2:5]) or binding not in verified):
        return False
    text = item["text"]
    blob = digest(text)
    return (
        blob == item["blob_sha256"] and digest("message:" + blob) == item["identity"]
        and digest(text[binding[3]:binding[4]]) == binding[5]
    )


def scan_verified_main_attribution(root, rows, bases, policy, repository, base, tip):
    """Keep network proof outside the offline detector, and out of local pushes and PRs."""
    if not eligible_push(os.environ, repository, base, tip):
        scan_outgoing(root, rows, bases, policy)
        return

    def public_metadata(path):
        try:
            # No token or redirect is needed for approved public metadata.
            return json.loads(run([
                "curl", "-q", "-fsS", "--proto", "=https", "--max-time", "15",
                "--max-filesize", str(4 * 1024 * 1024),
                "-H", "Accept: application/vnd.github+json",
                "-H", "X-GitHub-Api-Version: 2022-11-28", "https://api.github.com/" + path,
            ], timeout=16))
        except (Refusal, subprocess.SubprocessError) as exc:
            raise OSError("github_proof_unavailable") from exc

    message = git(root, "show", "-s", "--format=%B", tip).decode()
    attribution = verified_bindings(
        repository, base, tip, message, policy["entities"].index("EMAIL_ADDRESS"), os.environ, public_metadata,
    )

    def inspect(scan_root, items, scan_policy):
        scanner(scan_root, items, scan_policy, attribution=attribution)

    scan_outgoing(root, rows, bases, policy, inspect=inspect)


def scanner(root: Path, items: list[dict], policy: dict, command=run, *,
            attribution: frozenset[AttributionBinding] = frozenset()) -> None:
    rejected = load_rejections(policy)
    batch_bindings = {(item["identity"], item["blob_sha256"]) for item in items}
    if batch_bindings & rejected:
        raise Refusal("known_private_source_blob")
    python = root / ".venv-careops-presidio/bin/python"
    if not python.is_file() or python.parent.parent.is_symlink():
        raise Refusal("presidio_runtime_missing")
    reviews = load_reviews(policy)
    # Validate every partition before limiting the worker payload to this batch.
    reviews["findings"] = [
        review for review in reviews["findings"]
        if (review["identity"], review["blob_sha256"]) in batch_bindings
    ]
    payload = json.dumps(
        {
            "policy": policy,
            "items": items,
            "reviews": reviews,
            "expected_prefix": str(python.parent.parent),
        }
    ).encode()
    result = json.loads(
        command(
            [str(python), "-I", str(HERE / "presidio_scan.py")],
            data=payload,
            timeout=300,
        )
    )
    if (
        result.get("protocol") != 1
        or result.get("error")
        or result.get("checked") != len(items)
        or not isinstance(result.get("findings"), list)
    ):
        raise Refusal("presidio_scan_not_verified")
    selected = {item["identity"]: item for item in items}
    for group in result["findings"]:
        if not isinstance(group.get("details"), list) or not group["details"]:
            raise Refusal("invalid_scanner_findings")
        item = selected[group["identity"]]
        if any(
            not admits_finding(item, finding, attribution)
            and not review_control_number(item, finding, policy)
            for finding in group["details"]
        ):
            raise Refusal("presidio_personal_details_detected")


def scan_outgoing(root: Path, rows: list[tuple[str, str]], bases: list[str],
                  policy: dict, *, select=None, inspect=None) -> None:
    """Scan all selected objects in bounded batches; any batch refusal blocks the push."""
    select = iter_selected_text if select is None else select
    inspect = scanner if inspect is None else inspect
    max_bytes, max_items = policy["maxTotalBytes"], policy["maxBlobs"]
    if type(max_bytes) is not int or type(max_items) is not int or min(max_bytes, max_items) < 1:
        raise Refusal("invalid_batch_policy")
    batch_bytes = min(max_bytes, SCAN_BATCH_BYTES)
    batch_items = min(max_items, SCAN_BATCH_ITEMS)
    pending, identities, total = [], set(), 0
    inspected = False
    for tip, _old in rows:
        for item in select(root, tip, bases, policy):
            if item["identity"] in identities:
                continue
            size = len(item["text"].encode())
            if size > max_bytes:
                raise Refusal("text_scope_limit")
            if pending and (total + size > batch_bytes or len(pending) >= batch_items):
                inspect(root, pending, policy)
                inspected = True
                pending, total = [], 0
            identities.add(item["identity"])
            pending.append(item)
            total += size
    # Even a clean/deletion-only push must prove scanner and model availability.
    if pending or not inspected:
        inspect(root, pending, policy)


def notify() -> None:
    """Generic local owner notification only. Its success never controls permission to push."""
    if (
        sys.platform == "darwin"
        and not os.environ.get("CI")
        and not os.environ.get("CAREOPS_NOTIFICATION_WRAPPED")
    ):
        try:
            subprocess.run(
                [
                    "osascript",
                    "-e",
                    'display notification "Push blocked. Review the local privacy gate." with title "CareOps privacy"',
                ],
                capture_output=True,
                check=False,
                timeout=3,
            )
        except (OSError, subprocess.SubprocessError):
            print(
                "Local notification unavailable; push remains blocked.", file=sys.stderr
            )


def main() -> int:
    class SilentParser(argparse.ArgumentParser):
        def error(self, _message):
            raise Refusal("invalid_gate_arguments")

    parser = SilentParser(description=__doc__)
    parser.add_argument("remote", nargs="?")
    parser.add_argument("url", nargs="?")
    parser.add_argument(
        "--legacy", help="Installed managed dispatcher retained verbatim"
    )
    parser.add_argument("--ci-base")
    parser.add_argument("--ci-tip")
    args = parser.parse_args()
    try:
        policy = json.loads((HERE / "presidio-policy.json").read_text())
        destination_policy = load_destination_policy(policy)
        root = Path(
            run(["git", "rev-parse", "--show-toplevel"]).decode().strip()
        ).resolve()
        if git(root, "rev-parse", "--is-shallow-repository").strip() != b"false":
            raise Refusal("complete_history_required")
        # Network metadata preflight precedes analysis. No source text leaves this process tree.
        if args.ci_tip:
            if os.environ.get("GITHUB_REPOSITORY") != destination_policy["repository"]:
                raise Refusal("ci_repository_not_approved")
            destination(
                "https://github.com/" + destination_policy["repository"] + ".git",
                destination_policy,
                advertise=False,
            )
            if (
                not args.ci_base
                or not OID.fullmatch(args.ci_base)
                or not OID.fullmatch(args.ci_tip)
            ):
                raise Refusal("explicit_ci_range_required")
            rows, known, payload = [(args.ci_tip, args.ci_base)], [args.ci_base], b""
        else:
            if not args.remote or not args.url:
                raise Refusal("explicit_destination_required")
            # URL rewriting can route a seemingly approved URL to another server.
            check_transport_rewrites()
            known = destination(args.url, destination_policy)
            payload = sys.stdin.buffer.read(1024 * 1024 + 1)
            rows = push_rows(payload)
        bases = []
        for oid in known:
            try:
                if git(root, "cat-file", "-t", oid).strip() == b"commit":
                    bases.append(oid)
            except Refusal:
                pass  # Never exclude an unknown object; conservative full scan instead.
        if args.ci_tip and destination_policy["requiredVisibility"] == "PUBLIC":
            scan_verified_main_attribution(
                root, rows, bases, policy, destination_policy["repository"], args.ci_base, args.ci_tip,
            )
        else:
            scan_outgoing(root, rows, bases, policy)
        if args.legacy:
            run(
                [sys.executable, "-I", args.legacy, "pre-push", args.remote, args.url],
                data=payload,
                timeout=LEGACY_AUDIT_TIMEOUT_SECONDS,
            )
        elif not args.ci_tip:
            for tip, old in rows:
                effective_base = None if old == ZERO else old
                if effective_base is None and bases:
                    try:
                        main_oid = git(root, "rev-parse", "origin/main").decode().strip()
                        effective_base = git(root, "merge-base", tip, main_oid).decode().strip()
                    except Refusal:
                        try:
                            effective_base = git(root, "merge-base", tip, bases[0]).decode().strip()
                        except Refusal:
                            effective_base = None
                selection = tip if not effective_base else effective_base + ".." + tip
                run(
                    [
                        "gitleaks",
                        "git",
                        ".",
                        "--log-opts=" + selection,
                        "--gitleaks-ignore-path",
                        str(HERE / "gitleaks-reviewed.ignore"),
                        "--ignore-gitleaks-allow",
                        "--redact",
                        "--no-banner",
                    ],
                    timeout=300,
                )
                command = [
                    sys.executable,
                    "-I",
                    str(HERE / "check.py"),
                    "--revision",
                    tip,
                ]
                run(
                    command + (["--base", effective_base] if effective_base else ["--history"]),
                    timeout=LEGACY_AUDIT_TIMEOUT_SECONDS,
                )
        if not args.ci_tip:
            confirm_destination(args.url, destination_policy, known)
        print("CareOps approved destination and offline Presidio gate passed.")
        return 0
    except Exception:  # noqa: BLE001 -- privacy boundary; arbitrary raw errors must not escape
        # No exception, filename, URL, subprocess stderr, match or snippet is echoed.
        print(
            "CareOps push blocked: approved destination or complete privacy scan not verified.",
            file=sys.stderr,
        )
        notify()
        return 1


if __name__ == "__main__":
    try:
        code = main()
    except Exception:  # noqa: BLE001 -- startup failure is a refusal, never a bypass
        print("CareOps push blocked: privacy gate could not start.", file=sys.stderr)
        notify()
        code = 1
    raise SystemExit(code)
