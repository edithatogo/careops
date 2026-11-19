"""Compare complete pip-audit JSON reports against resolved PyPI inventories.

This local comparator complements the full-lock audit. It performs no network
access and does not reproduce GitHub Dependency Review's ecosystem or policy
semantics. A separately reviewed advisory receipt supplies canonical IDs and
severity for every advisory emitted by pip-audit.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


MAX_INPUT_BYTES = 10 * 1024 * 1024
SEVERITIES = {"low", "moderate", "high", "critical", "unknown"}
BLOCKING = {"moderate", "high", "critical", "unknown"}
PURL = re.compile(r"pkg:pypi/([a-z0-9][a-z0-9._-]*)@([A-Za-z0-9_.!+%-]+)")
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}")


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def canonical_package(name: str) -> str:
    require(isinstance(name, str) and bool(name), "Invalid package name")
    return re.sub(r"[-_.]+", "-", name).lower()


def canonical_id(value: str) -> str:
    require(
        isinstance(value, str) and bool(IDENTIFIER.fullmatch(value)),
        "Invalid advisory identifier",
    )
    return value.upper()


def read_json(path: Path) -> tuple[dict, str]:
    raw = path.read_bytes()
    require(len(raw) <= MAX_INPUT_BYTES, "Input exceeds size bound")
    value = json.loads(raw)
    require(isinstance(value, dict), "Expected JSON object")
    return value, hashlib.sha256(raw).hexdigest()


def inventory(snapshot: dict) -> set[tuple[str, str]]:
    require(snapshot.get("version") == 0, "Unsupported dependency snapshot version")
    require(bool(re.fullmatch(r"[a-f0-9]{40}", snapshot.get("sha", ""))), "Invalid snapshot SHA")
    manifests = snapshot.get("manifests")
    require(isinstance(manifests, dict) and bool(manifests), "Missing snapshot manifests")
    require(len(manifests) == 1, "Expected one resolved dependency manifest")
    packages: set[tuple[str, str]] = set()
    for manifest in manifests.values():
        resolved = manifest.get("resolved") if isinstance(manifest, dict) else None
        require(isinstance(resolved, dict) and bool(resolved), "Missing resolved package inventory")
        for purl, item in resolved.items():
            match = PURL.fullmatch(purl) if isinstance(purl, str) else None
            require(match is not None, "Unsupported package URL in resolved inventory")
            require(
                isinstance(item, dict) and item.get("package_url") == purl,
                "Resolved inventory identity mismatch",
            )
            identity = (canonical_package(match[1]), match[2])
            require(identity not in packages, "Duplicate package in resolved inventory")
            packages.add(identity)
    require(bool(packages), "Empty resolved package inventory")
    return packages


def audit_report(
    report: dict,
    expected: set[tuple[str, str]],
    receipt_aliases: dict[str, tuple[str, str]],
) -> dict[tuple[str, str], set[str]]:
    require(isinstance(report.get("fixes"), list), "Unsupported pip-audit JSON report")
    dependencies = report.get("dependencies")
    require(isinstance(dependencies, list) and bool(dependencies), "Missing pip-audit dependencies")
    found: dict[tuple[str, str], set[str]] = {}
    for dependency in dependencies:
        require(isinstance(dependency, dict), "Invalid pip-audit dependency")
        package = canonical_package(dependency.get("name"))
        version = dependency.get("version")
        require(isinstance(version, str) and bool(version), "Missing audited package version")
        key = (package, version)
        require(key not in found, "Duplicate pip-audit package identity")
        vulnerabilities = dependency.get("vulns")
        require(isinstance(vulnerabilities, list), "Missing pip-audit vulnerability list")
        ids: set[str] = set()
        for vulnerability in vulnerabilities:
            require(isinstance(vulnerability, dict), "Invalid pip-audit vulnerability")
            identifiers = {canonical_id(vulnerability.get("id"))}
            aliases = vulnerability.get("aliases", [])
            require(isinstance(aliases, list), "Invalid pip-audit aliases")
            identifiers.update(canonical_id(alias) for alias in aliases)
            require(
                identifiers <= receipt_aliases.keys(),
                "Advisory identifier missing from severity receipt",
            )
            matching = {receipt_aliases[value][0] for value in identifiers}
            require(len(matching) == 1, "Conflicting canonical advisory identifiers")
            ids.update(matching)
        found[key] = ids
    require(set(found) == expected, "pip-audit package set does not match resolved inventory")
    return found


def advisory_catalog(document: dict) -> tuple[dict[str, tuple[str, str]], dict]:
    require(
        set(document) == {"schemaVersion", "source", "bindings", "advisories"}
        and document.get("schemaVersion") == 1,
        "Unsupported advisory receipt schema",
    )
    source = document.get("source")
    require(
        isinstance(source, dict)
        and set(source) == {"name", "version", "sha256"}
        and isinstance(source.get("name"), str)
        and bool(re.fullmatch(r"[A-Za-z0-9._-]{1,80}", source["name"]))
        and isinstance(source.get("version"), str)
        and bool(re.fullmatch(r"[A-Za-z0-9._:-]{1,100}", source["version"]))
        and bool(re.fullmatch(r"[a-f0-9]{64}", source.get("sha256", ""))),
        "Missing immutable advisory database identity",
    )
    rows = document.get("advisories")
    require(isinstance(rows, list), "Invalid advisory receipt entries")
    aliases: dict[str, tuple[str, str]] = {}
    severities: dict[str, str] = {}
    for row in rows:
        require(
            isinstance(row, dict)
            and set(row) == {"id", "aliases", "severity"},
            "Invalid advisory receipt entry",
        )
        canonical = canonical_id(row.get("id"))
        severity = row.get("severity")
        require(
            isinstance(severity, str) and severity in SEVERITIES,
            "Unsupported advisory severity",
        )
        row_aliases = row.get("aliases", [])
        require(isinstance(row_aliases, list), "Invalid receipt aliases")
        identifiers = [canonical, *row_aliases]
        for value in identifiers:
            identity = canonical_id(value)
            require(identity not in aliases, "Duplicate advisory alias in receipt")
            aliases[identity] = (canonical, severity)
        severities[canonical] = severity
    return aliases, source


def compare(
    base_snapshot: dict,
    head_snapshot: dict,
    base_report: dict,
    head_report: dict,
    receipt: dict,
    *,
    input_sha256: dict[str, str],
) -> dict:
    base_inventory = inventory(base_snapshot)
    head_inventory = inventory(head_snapshot)
    aliases, source = advisory_catalog(receipt)
    expected_bindings = {
        "baseSnapshotSha256": input_sha256.get("baseSnapshot"),
        "headSnapshotSha256": input_sha256.get("headSnapshot"),
        "baseAuditSha256": input_sha256.get("baseAudit"),
        "headAuditSha256": input_sha256.get("headAudit"),
    }
    bindings = receipt.get("bindings")
    require(
        isinstance(bindings, dict)
        and set(bindings) == set(expected_bindings)
        and all(
            isinstance(value, str)
            and bool(re.fullmatch(r"[a-f0-9]{64}", value))
            and value == expected_bindings[name]
            for name, value in bindings.items()
        ),
        "Advisory receipt does not bind these exact audit and inventory inputs",
    )
    base = audit_report(base_report, base_inventory, aliases)
    head = audit_report(head_report, head_inventory, aliases)
    base_findings = {
        (package, version, advisory, aliases[advisory][1])
        for (package, version), advisories in base.items()
        for advisory in advisories
    }
    head_findings = {
        (package, version, advisory, aliases[advisory][1])
        for (package, version), advisories in head.items()
        for advisory in advisories
    }
    base_keys = {(package, advisory) for package, _, advisory, _ in base_findings}
    introduced = []
    pre_existing = []
    informational = []
    blocking = []
    for package, version, advisory, severity in sorted(head_findings):
        item = {"package": package, "version": version, "advisory": advisory, "severity": severity}
        is_new = (package, advisory) not in base_keys
        if is_new:
            introduced.append(item)
        else:
            pre_existing.append(item)
        if severity == "unknown" or (severity in BLOCKING and is_new):
            blocking.append(item)
        elif is_new:
            informational.append(item)
    return {
        "schemaVersion": 1,
        "policy": "fail-introduced-moderate-high-critical-and-any-unknown",
        "baseSha": base_snapshot["sha"],
        "headSha": head_snapshot["sha"],
        "advisoryDatabase": source,
        "advisoryReceiptSha256": hashlib.sha256(
            json.dumps(receipt, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest(),
        "introduced": introduced,
        "preExisting": pre_existing,
        "informational": informational,
        "blocking": blocking,
        "passed": not blocking,
        "scope": "PyPI pip-audit reports matched to complete supplied resolved snapshots; not GitHub Dependency Review parity",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-snapshot", type=Path, required=True)
    parser.add_argument("--head-snapshot", type=Path, required=True)
    parser.add_argument("--base-audit", type=Path, required=True)
    parser.add_argument("--head-audit", type=Path, required=True)
    parser.add_argument("--advisories", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        paths = {
            "baseSnapshot": args.base_snapshot,
            "headSnapshot": args.head_snapshot,
            "baseAudit": args.base_audit,
            "headAudit": args.head_audit,
            "advisories": args.advisories,
        }
        loaded = {name: read_json(path) for name, path in paths.items()}
        inputs = {name: pair[0] for name, pair in loaded.items()}
        input_sha256 = {
            name: pair[1] for name, pair in loaded.items() if name != "advisories"
        }
        result = compare(
            inputs["baseSnapshot"],
            inputs["headSnapshot"],
            inputs["baseAudit"],
            inputs["headAudit"],
            inputs["advisories"],
            input_sha256=input_sha256,
        )
        with args.output.open("x", encoding="utf-8") as output:
            output.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
        return 0 if result["passed"] else 1
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError, TypeError, KeyError) as exc:
        print(f"Dependency advisory comparison failed closed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
