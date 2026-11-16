# Copyright (c) 2026 CareOps contributors.
# SPDX-License-Identifier: Apache-2.0
"""Verify P1 evidence identities without importing or executing recovered source.

Record validation and optional local byte/Git checks are reported separately.
Successful verification never grants source admission or native acceptance.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path, PurePosixPath
from typing import cast

Record = dict[str, object]
GIT = shutil.which("git")


class EvidenceError(ValueError):
    """A content-free evidence consistency or identity failure."""


def require(condition: bool, code: str) -> None:
    """Refuse inconsistent evidence with a stable, non-sensitive error code."""
    if not condition:
        raise EvidenceError(code)


def object_value(value: object, code: str) -> Record:
    """Require an object before interpreting its fields."""
    require(isinstance(value, dict), code)
    return cast(Record, value)


def objects(value: object, code: str) -> list[Record]:
    """Require an array of objects."""
    require(isinstance(value, list), code)
    return [object_value(item, code) for item in cast(list, value)]


def strings(value: object, code: str) -> list[str]:
    """Require an array of strings."""
    require(isinstance(value, list), code)
    require(all(isinstance(item, str) for item in cast(list, value)), code)
    return cast(list[str], value)


def digest(value: object, length: int, code: str) -> str:
    """Require a full lowercase object or content digest."""
    require(isinstance(value, str), code)
    result = cast(str, value)
    require(re.fullmatch(r"[0-9a-f]{" + str(length) + "}", result) is not None, code)
    return result


def source_path(value: object) -> str:
    """Accept a normalized relative source path, never a host path."""
    require(isinstance(value, str), "source-path")
    path = cast(str, value)
    parsed = PurePosixPath(path)
    require(bool(path) and not parsed.is_absolute(), "source-path")
    require("\\" not in path and ".." not in parsed.parts, "source-path")
    require(str(parsed) == path and path != ".", "source-path")
    require(":" not in parsed.parts[0], "source-path")
    require(all(ord(char) >= 32 and ord(char) != 127 for char in path), "source-path")
    return path


def load_json(path: Path) -> Record:
    """Reject duplicate JSON keys instead of accepting an ambiguous record."""
    def unique(pairs: list[tuple[str, object]]) -> Record:
        result: Record = {}
        for key, value in pairs:
            require(key not in result, "duplicate-json-key")
            result[key] = value
        return result

    def reject_constant(_value: str) -> object:
        raise EvidenceError("non-finite-json")

    return object_value(
        json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=unique,
            parse_constant=reject_constant,
        ),
        "json-object",
    )


def verify_document(record: Record, manifest: Record, manifest_sha256: str) -> None:
    """Check the bounded P1 record and its binding to the artifact manifest."""
    require(type(record.get("schema_version")) is int and record["schema_version"] == 1, "schema-version")
    require(record.get("scope") == "p1-source-reconciliation", "scope")
    require(record.get("source_manifest_sha256") == manifest_sha256, "manifest-binding")
    claims = object_value(record.get("claims"), "claims")
    for name in ("source_imports_admitted", "native_qualified", "operationally_accepted", "merged"):
        require(claims.get(name) is False, "unsupported-completion-claim")

    artifacts = objects(manifest.get("artifacts"), "artifacts")
    require(bool(artifacts), "empty-artifacts")
    require(len(artifacts) == manifest.get("distinct_artifacts"), "artifact-count")
    identifiers: set[str] = set()
    filenames: set[str] = set()
    instances = 0
    for artifact in artifacts:
        identifier = artifact.get("id")
        require(isinstance(identifier, str) and bool(identifier), "artifact-id")
        require(identifier not in identifiers, "duplicate-artifact-id")
        identifiers.add(cast(str, identifier))
        digest(artifact.get("sha256"), 64, "artifact-digest")
        size = artifact.get("size_bytes")
        require(type(size) is int and cast(int, size) >= 0, "artifact-size")
        names = [artifact.get("filename"), *strings(artifact.get("aliases", []), "aliases")]
        require(artifact.get("instances") == len(names), "artifact-instances")
        for name in names:
            path = source_path(name)
            require(len(PurePosixPath(path).parts) == 1, "artifact-filename")
            require(path not in filenames, "duplicate-artifact-filename")
            filenames.add(path)
        instances += len(names)
    require(instances == manifest.get("received_file_instances"), "instance-count")

    source = object_value(record.get("source"), "source")
    for name in ("root", "commit", "tree", "tag_object"):
        digest(source.get(name), 40, "source-identity")
    require(source["commit"] != source["tag_object"], "tag-is-not-source-commit")
    main = object_value(record.get("public_main"), "public-main")
    digest(main.get("commit"), 40, "main-identity")
    digest(main.get("tree"), 40, "main-identity")

    rights_ids: set[str] = set()
    for evidence in objects(record.get("rights_evidence"), "rights-evidence"):
        identifier = evidence.get("id")
        require(isinstance(identifier, str) and bool(identifier), "rights-id")
        require(identifier not in rights_ids, "duplicate-rights-id")
        rights_ids.add(cast(str, identifier))
        require(evidence.get("status") in {"declaration_only", "unresolved"}, "unproved-rights-clearance")
        source_path(evidence.get("path"))
        require(evidence.get("source_commit") == source["commit"], "rights-source-commit")
        digest(evidence.get("blob"), 40, "rights-blob")
        digest(evidence.get("sha256"), 64, "rights-content-digest")

    owners = objects(record.get("owners"), "owners")
    owner_heads: dict[int, str] = {}
    for owner in owners:
        number = owner.get("pr")
        require(type(number) is int and cast(int, number) > 0, "owner-pr")
        require(number not in owner_heads, "duplicate-owner")
        owner_heads[cast(int, number)] = digest(owner.get("head"), 40, "owner-head")
        digest(owner.get("tree"), 40, "owner-tree")
        require(owner.get("handoff_accepted") is False, "unproved-owner-acceptance")

    packets = objects(record.get("packets"), "packets")
    packet_ids: set[str] = set()
    for packet in packets:
        name = packet.get("id")
        require(isinstance(name, str) and bool(name), "packet-id")
        require(name not in packet_ids, "duplicate-packet")
        packet_ids.add(cast(str, name))
        numbers = packet.get("owner_prs")
        require(isinstance(numbers, list), "packet-owners")
        require(all(type(n) is int and n in owner_heads for n in cast(list, numbers)), "unknown-owner")
        status = packet.get("status")
        require(status in {"prepared_for_existing_owner", "blocked_owner_nomination"}, "packet-status")
        require(bool(numbers) == (status == "prepared_for_existing_owner"), "unassigned-packet")
        require(bool(strings(packet.get("missing_evidence"), "missing-evidence")), "missing-evidence")
        require(packet.get("source_imports_admitted") is False, "unproved-packet-admission")
        members = strings(packet.get("source_paths"), "packet-path-membership")
        require(len(members) == len(set(members)), "packet-path-membership")
        for member in members:
            source_path(member)
        require(type(packet.get("latest_source_path_count")) is int, "packet-path-count")
        require(packet["latest_source_path_count"] == len(members), "packet-path-count")

    rows = objects(record.get("paths"), "paths")
    counts = object_value(record.get("counts"), "counts")
    require(all(type(v) is int and v >= 0 for v in counts.values()), "invalid-count")
    require(len(rows) == counts.get("exception_paths"), "exception-count")
    seen: set[str] = set()
    delta_count = 0
    for row in rows:
        path = source_path(row.get("path"))
        require(path not in seen, "duplicate-source-path")
        seen.add(path)
        require(type(row.get("post_baseline")) is bool, "delta-marker")
        delta_count += row["post_baseline"] is True
        identity = object_value(row.get("source"), "path-source")
        digest(identity.get("blob"), 40, "source-blob")
        digest(identity.get("sha256"), 64, "source-content-digest")
        require(identity.get("mode") in {"100644", "100755"}, "source-mode")
        require(row.get("main_status") in {"absent", "divergent"}, "main-status")
        require(row.get("packet") in packet_ids, "unknown-packet")
        require(row.get("source_import_admitted") is False, "unproved-source-admission")
        destination = row.get("proposed_destination")
        if destination is None:
            require(row.get("destination_status") == "unselected", "destination-status")
        else:
            source_path(destination)
            require(row.get("destination_status") == "tentative_owner_review_required", "destination-status")
        require(bool(strings(row.get("missing_evidence"), "missing-evidence")), "missing-evidence")
        references = strings(row.get("rights_evidence_ids"), "rights-evidence")
        require(bool(references) and set(references) <= rights_ids, "unknown-rights-evidence")
        if "screening" in row:
            screening = object_value(row["screening"], "path-screening")
            require(screening.get("approval") is False, "unproved-screening-approval")
            digest(screening.get("checker_blob"), 40, "screening-checker")
            strings(screening.get("rule_ids"), "screening-rules")
        overrides = objects(row.get("owner_overrides"), "owner-overrides")
        seen_owners: set[int] = set()
        for override in overrides:
            number = override.get("pr")
            require(type(number) is int and number in owner_heads and number not in seen_owners, "override-owner")
            seen_owners.add(cast(int, number))
            require(override.get("head") == owner_heads[number], "stale-owner-head")
            require(override.get("status") in {"absent", "identical", "divergent"}, "owner-status")
    require(delta_count == counts.get("post_baseline_paths"), "delta-count")
    for packet in packets:
        expected_members = {r["path"] for r in rows if r["packet"] == packet["id"]}
        require(set(cast(list, packet["source_paths"])) == expected_members, "packet-path-membership")
    if "privacy_screening" in record:
        summary = object_value(record["privacy_screening"], "screening-summary")
        rules: Counter[str] = Counter()
        checker = object_value(summary.get("checker"), "screening-checker")
        for row in rows:
            screening = object_value(row.get("screening"), "path-screening")
            require(screening["checker_blob"] == checker.get("blob"), "screening-checker")
            rules.update(strings(screening["rule_ids"], "screening-rules"))
        require(type(summary.get("screened_paths")) is int, "screening-summary-mismatch")
        require(type(summary.get("finding_count")) is int, "screening-summary-mismatch")
        rule_counts = object_value(summary.get("rule_counts"), "screening-summary-mismatch")
        require(all(type(v) is int and v > 0 for v in rule_counts.values()), "screening-summary-mismatch")
        require(summary["screened_paths"] == len(rows), "screening-summary-mismatch")
        require(summary["finding_count"] == sum(rules.values()), "screening-summary-mismatch")
        require(rule_counts == dict(rules), "screening-summary-mismatch")
        require(summary.get("approvals") == "empty_object", "screening-summary-mismatch")


def verify_artifacts(manifest: Record, roots: list[Path]) -> int:
    """Check every declared artifact instance without copying or publishing it."""
    checked = 0
    for artifact in objects(manifest["artifacts"], "artifacts"):
        names = [cast(str, artifact["filename"]), *strings(artifact.get("aliases", []), "aliases")]
        for name in names:
            source_path(name)
            require(len(PurePosixPath(name).parts) == 1, "artifact-filename")
            candidates = [root / name for root in roots if (root / name).exists()]
            require(bool(candidates), "artifact-missing")
            for path in candidates:
                require(not path.is_symlink() and path.is_file(), "artifact-file-type")
                require(path.stat().st_size == artifact["size_bytes"], "artifact-size-mismatch")
                with path.open("rb") as stream:
                    actual = hashlib.file_digest(stream, "sha256").hexdigest()
                require(actual == artifact["sha256"], "artifact-digest-mismatch")
            checked += 1
    return checked


def git(repo: Path, *args: str) -> bytes:
    """Read local Git objects through a fixed executable and read-operation set."""
    require(GIT is not None, "git-unavailable")
    require(bool(args) and args[0] in {"cat-file", "diff", "ls-tree", "rev-list", "rev-parse"}, "git-read-operation")
    result = subprocess.run(  # noqa: S603 -- fixed Git reads, no shell
        ["git", "-C", str(repo), *args], capture_output=True, shell=False, check=False
    )
    require(result.returncode == 0, "git-read-failed")
    return result.stdout


def tree(repo: Path, commit: str) -> dict[str, Record]:
    """Read regular blob identities, excluding external gitlinks."""
    require(git(repo, "cat-file", "-t", commit).strip() == b"commit", "git-object-not-commit")
    result: dict[str, Record] = {}
    for entry in git(repo, "ls-tree", "-r", "-z", commit).split(b"\0"):
        if entry:
            info, name = entry.split(b"\t", 1)
            mode, kind, blob = info.decode().split()
            if kind == "blob":
                result[name.decode()] = {"blob": blob, "mode": mode}
    return result


def verify_git(record: Record, archive: Path, public: Path, main_ref: str = "origin/main") -> None:
    """Recompute the complete source/main exception set and owner comparisons."""
    source = object_value(record["source"], "source")
    main = object_value(record["public_main"], "main")
    tip = digest(source["commit"], 40, "source-identity")
    baseline = digest(source["root"], 40, "source-identity")
    main_sha = digest(main["commit"], 40, "main-identity")
    require(git(public, "rev-parse", "--verify", main_ref).decode().strip() == main_sha, "stale-main")
    archived = tree(archive, tip)
    maintained = tree(public, main_sha)
    require(git(archive, "rev-parse", tip + "^{tree}").decode().strip() == source["tree"], "source-tree")
    require(git(public, "rev-parse", main_sha + "^{tree}").decode().strip() == main["tree"], "main-tree")
    tag = digest(source["tag_object"], 40, "source-tag")
    require(git(archive, "cat-file", "-t", tag).strip() == b"tag", "git-object-not-tag")
    require(git(archive, "rev-parse", tag + "^{commit}").decode().strip() == tip, "tag-peel")
    require(git(archive, "rev-list", "--max-parents=0", tip).decode().splitlines() == [baseline], "source-root")
    require(int(git(archive, "rev-list", "--count", tip)) == source["commit_count"], "commit-count")
    delta = {p.decode() for p in git(archive, "diff", "--no-ext-diff", "--no-renames", "--name-only", "-z", baseline, tip).split(b"\0") if p}
    rows = objects(record["paths"], "paths")
    require({r["path"] for r in rows if r["post_baseline"] is True} == delta, "git-delta-coverage")
    exceptions = {p for p, v in archived.items() if maintained.get(p, {}).get("blob") != v["blob"]}
    require({r["path"] for r in rows} == exceptions, "git-exception-coverage")
    counts = object_value(record["counts"], "counts")
    expected_counts = {
        "source_files": len(archived),
        "identical_to_main": len(archived) - len(exceptions),
        "absent_from_main": len(set(archived) - set(maintained)),
        "divergent_from_main": len(exceptions & maintained.keys()),
        "main_only_files": len(set(maintained) - set(archived)),
    }
    require(all(counts.get(k) == v for k, v in expected_counts.items()), "git-counts")
    owners = objects(record["owners"], "owners")
    owner_trees: dict[int, dict[str, Record]] = {}
    for owner in owners:
        number = cast(int, owner["pr"])
        head = digest(owner["head"], 40, "owner-head")
        ref = "refs/remotes/origin/pr/" + str(number)
        require(git(public, "rev-parse", "--verify", ref).decode().strip() == head, "stale-owner-ref")
        owner_trees[number] = tree(public, head)
        require(git(public, "rev-parse", head + "^{tree}").decode().strip() == owner["tree"], "owner-tree")
    owner_blobs = {entry["blob"] for files in owner_trees.values() for entry in files.values()}
    derived_counts = {
        "post_baseline_commits": int(git(archive, "rev-list", "--count", baseline + ".." + tip)),
        "source_blob_present_in_owner_heads": sum(archived[p]["blob"] in owner_blobs for p in exceptions),
        "post_baseline_blob_present_in_owner_heads": sum(archived[p]["blob"] in owner_blobs for p in delta),
        "shared_paths_with_mode_difference": sum(v["mode"] != maintained[p]["mode"] for p, v in archived.items() if p in maintained),
        "identical_blob_paths_with_mode_difference": sum(v["mode"] != maintained[p]["mode"] and v["blob"] == maintained[p]["blob"] for p, v in archived.items() if p in maintained),
    }
    require(all(counts[k] == v for k, v in derived_counts.items() if k in counts), "git-counts")
    for evidence in objects(record["rights_evidence"], "rights-evidence"):
        context = archived.get(source_path(evidence["path"]))
        require(context is not None and context["blob"] == evidence["blob"], "rights-object-mismatch")
        content = git(archive, "cat-file", "blob", digest(evidence["blob"], 40, "rights-blob"))
        require(hashlib.sha256(content).hexdigest() == evidence["sha256"], "rights-content-mismatch")
    if "privacy_screening" in record:
        summary = object_value(record["privacy_screening"], "screening-summary")
        for field in ("checker", "policy_recorded_not_used_as_approval"):
            evidence = object_value(summary.get(field), "screening-identity")
            context = maintained.get(source_path(evidence.get("path")))
            require(context is not None and context["blob"] == evidence.get("blob"), "screening-object-mismatch")
            content = git(public, "cat-file", "blob", digest(evidence.get("blob"), 40, "screening-identity"))
            require(hashlib.sha256(content).hexdigest() == evidence.get("sha256"), "screening-content-mismatch")
    for row in rows:
        path = cast(str, row["path"])
        identity = object_value(row["source"], "path-source")
        require(archived[path] == {"blob": identity["blob"], "mode": identity["mode"]}, "source-object-mismatch")
        content = git(archive, "cat-file", "blob", cast(str, identity["blob"]))
        require(hashlib.sha256(content).hexdigest() == identity["sha256"], "source-content-mismatch")
        live = maintained.get(path)
        require(row.get("main") == live, "main-path-mismatch")
        require(row["main_status"] == ("absent" if live is None else "divergent"), "main-status-mismatch")
        expected = []
        for owner in owners:
            candidate = owner_trees[cast(int, owner["pr"])].get(path)
            if candidate != live:
                status = "absent" if candidate is None else ("identical" if candidate["blob"] == identity["blob"] else "divergent")
                expected.append({"pr": owner["pr"], "head": owner["head"], "entry": candidate, "status": status})
        require(row["owner_overrides"] == expected, "owner-comparison-mismatch")


def main() -> int:
    """Report precisely which verification scopes executed."""
    track = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", type=Path, default=track / "p1-reconciliation.json")
    parser.add_argument("--manifest", type=Path, default=track / "source-manifest.json")
    parser.add_argument("--artifact-root", type=Path, action="append", default=[])
    parser.add_argument("--archive-git", type=Path)
    parser.add_argument("--public-git", type=Path)
    parser.add_argument("--main-ref", default="origin/main")
    args = parser.parse_args()
    if bool(args.archive_git) != bool(args.public_git):
        parser.error("Both Git stores are required for source comparison.")
    try:
        record, manifest = load_json(args.record), load_json(args.manifest)
        manifest_hash = hashlib.sha256(args.manifest.read_bytes()).hexdigest()
        verify_document(record, manifest, manifest_hash)
        checked = verify_artifacts(manifest, args.artifact_root) if args.artifact_root else None
        if args.archive_git:
            verify_git(record, args.archive_git, args.public_git, args.main_ref)
        print(json.dumps({"record_consistency": "passed", "artifact_instances_verified": checked, "git_comparison": "passed" if args.archive_git else "not_run", "source_imports_admitted": False}))
        return 0
    except EvidenceError as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
    except (OSError, ValueError, KeyError, TypeError):
        print(json.dumps({"error": "unreadable-or-malformed-evidence"}), file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
