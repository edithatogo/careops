"""Validate portable source profiles and optional private deployment envelopes offline."""

from __future__ import annotations

import argparse
import json
from pathlib import Path, PureWindowsPath


def validate(root: Path) -> list[str]:
    errors: list[str] = []
    path = root / ".careops/module.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [f"{path}: {exc}"]
    if not isinstance(data, dict):
        return ["module profile must be a JSON object"]
    if type(data.get("schemaVersion")) is not int or data.get("schemaVersion") != 1:
        errors.append("unsupported schemaVersion")
    if data.get("releasePolicy") != "development-first-verified-promotion":
        errors.append(
            "releasePolicy must preserve development-first verified promotion"
        )
    if (
        data.get("standards")
        != "https://github.com/edithatogo/careops/blob/main/docs/development-and-delivery.md"
    ):
        errors.append("standards must refer to the shared delivery policy")
    if not isinstance(data.get("sourceKind"), str) or data.get("sourceKind") not in {
        "portfolio",
        "reusable-source",
        "implementation",
        "migration-toolkit",
        "historical-implementation",
    }:
        errors.append("invalid sourceKind")
    if not isinstance(data.get("module"), str) or not data["module"].strip():
        errors.append("module is required")
    guide = data.get("localGuide")
    if (
        not isinstance(guide, str)
        or "\0" in guide
        or Path(guide).is_absolute()
        or PureWindowsPath(guide).is_absolute()
        or ".." in Path(guide).parts
    ):
        errors.append("localGuide must be a repository-relative path")
    else:
        try:
            target = (root / guide).resolve()
            if not target.is_relative_to(root.resolve()):
                errors.append("localGuide must stay inside the repository")
            elif not target.is_file():
                errors.append("localGuide does not exist")
        except (OSError, ValueError):
            errors.append("localGuide is invalid")
    tasks = data.get("nextTasks")
    if not isinstance(tasks, list) or not tasks:
        errors.append("nextTasks must contain an executable queue")
        return errors
    ids: set[str] = set()
    for task in tasks:
        if not isinstance(task, dict):
            errors.append("task must be an object")
            continue
        task_id = task.get("id")
        if not isinstance(task_id, str) or not task_id or task_id in ids:
            errors.append("task IDs must be nonempty and unique")
        else:
            ids.add(task_id)
        for field in ("operation", "success", "lane"):
            if not isinstance(task.get(field), str) or not task[field].strip():
                errors.append(f"{task_id}: {field} is required")
        if not isinstance(task.get("status"), str) or task.get("status") not in {"queued", "in-progress", "blocked", "complete"}:
            errors.append(f"{task_id}: invalid task status")
        if not isinstance(task.get("tools"), list) or not task["tools"]:
            errors.append(f"{task_id}: tools are required")
    return errors


def validate_deployment(
    profile: object, schema: dict, catalog: dict, expected_commit: str
) -> list[str]:
    """Validate only the envelope and selection, never read referenced bindings.

    Return fixed messages: a private profile's values and identifiers must not
    be included in public logs. This does not verify native rights or readiness.
    """
    from jsonschema import Draft202012Validator

    Draft202012Validator.check_schema(schema)
    if not Draft202012Validator(schema).is_valid(profile):
        return ["deployment envelope does not satisfy schema v1"]
    if not isinstance(profile, dict) or type(profile.get("schemaVersion")) is not int:
        return ["unsupported deployment schema version"]
    source = profile.get("source")
    if not isinstance(source, dict) or source.get("commit") != expected_commit:
        return ["source revision does not match selected checkout"]
    known = {item["id"]: item for item in catalog["modules"]}
    errors = []
    if profile["platformProfile"] not in catalog["profiles"]:
        errors.append("unknown platform profile")
    premium_only = set(catalog.get("contracts", {}).get("dataProjection", {}).get("premiumOnlyExtensions", []))
    for module_id, selection in profile["modules"].items():
        if module_id not in known:
            errors.append("unknown module selection")
        elif not set(selection["extensions"]).issubset(known[module_id]["extensions"]):
            errors.append("unknown extension for selected module")
        elif profile["platformProfile"] == "standard-m365" and premium_only.intersection(selection["extensions"]):
            errors.append("premium extension requires explicit premium profile")
    return errors


ALM_CAPABILITIES = frozenset(f"ALM-{number:02d}" for number in range(1, 25))
ALM_SOURCE_REQUIRED = frozenset({"ALM-01", "ALM-09", "ALM-14", "ALM-21", "ALM-24"})
ALM_TARGET_REQUIRED = frozenset({"ALM-06", "ALM-12", "ALM-16", "ALM-17", "ALM-18", "ALM-22"})
ALM_DATAVERSE_REQUIRED = frozenset({"ALM-02", "ALM-03", "ALM-04", "ALM-05", "ALM-08", "ALM-13"})


def profile_digest(profile: dict) -> str:
    import hashlib

    canonical = json.dumps(profile, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                           allow_nan=False).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def validate_alm_dispositions(profile: dict, evidence: object) -> list[str]:
    """Check private declarations after envelope validation, not evidence authenticity."""
    import re

    def digest(value: object) -> bool:
        return isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value) is not None and value != "0" * 64

    def bounded_text(value: object) -> bool:
        return isinstance(value, str) and bool(value.strip()) and len(value) <= 512 and all(
            32 <= ord(character) and not 0xD800 <= ord(character) <= 0xDFFF for character in value)

    if (not isinstance(evidence, dict) or set(evidence) != {"schemaVersion", "profileSha256", "modules"}
            or type(evidence["schemaVersion"]) is not int or evidence["schemaVersion"] != 1):
        return ["invalid ALM disposition envelope"]
    if evidence["profileSha256"] != profile_digest(profile):
        return ["ALM dispositions refer to a different deployment selection"]
    modules = evidence["modules"]
    if not isinstance(modules, dict) or set(modules) != set(profile["modules"]):
        return ["ALM module coverage does not match selected modules"]
    errors = set()
    for module, selected in profile["modules"].items():
        record = modules[module]
        if (not isinstance(record, dict) or set(record) != {"artifactSha256", "capabilities"}
                or not digest(record["artifactSha256"])):
            errors.add("invalid ALM module artifact declaration")
            continue
        capabilities = record["capabilities"]
        if not isinstance(capabilities, dict) or set(capabilities) != ALM_CAPABILITIES:
            errors.add("ALM capability coverage must contain all 24 decisions")
            continue
        required = ALM_SOURCE_REQUIRED
        if profile["stage"] != "local":
            required |= ALM_TARGET_REQUIRED
        if "dataverse" in selected["extensions"]:
            required |= ALM_DATAVERSE_REQUIRED
        for capability, decision in capabilities.items():
            if (not isinstance(decision, dict) or set(decision) != {"disposition", "status", "ownerRole", "reason", "receiptSha256"}
                    or not bounded_text(decision["ownerRole"]) or not bounded_text(decision["reason"])):
                errors.add("invalid ALM capability declaration")
                continue
            disposition, status, receipt = (decision[k] for k in ("disposition", "status", "receiptSha256"))
            if not isinstance(disposition, str) or not isinstance(status, str):
                errors.add("invalid ALM capability declaration")
                continue
            valid_statuses = {"required": {"qualified", "pending", "blocked"},
                              "not-applicable": {"not-applicable"}, "deferred": {"pending", "blocked"}}
            if status not in valid_statuses.get(disposition, set()) or (status == "qualified" and not digest(receipt)) or (status != "qualified" and receipt is not None):
                errors.add("invalid ALM qualification or receipt reference")
                continue
            if capability in required and disposition != "required":
                errors.add("mandatory ALM capability must be selected")
            if disposition == "required" and status != "qualified":
                errors.add("required ALM qualification declaration remains outstanding")
    return sorted(errors)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        action="append",
        help="repeat for independent repository roots",
    )
    parser.add_argument("--deployment-profile", type=Path, help="private envelope file")
    parser.add_argument("--expected-source-commit", help="verified exact source checkout")
    parser.add_argument("--alm-dispositions", type=Path, help="private ALM declaration sidecar")
    args = parser.parse_args()
    roots = args.root or [Path(__file__).resolve().parents[1]]
    if args.deployment_profile is not None:
        if len(roots) != 1 or not args.expected_source_commit:
            parser.error("deployment validation requires one source root and expected commit")
        from standard_bootstrap import read_json

        try:
            schema = read_json(roots[0] / "portfolio/deployment-profile.schema.json")
            catalog = read_json(roots[0] / "portfolio/module-capabilities.json")
            profile = read_json(args.deployment_profile)
            errors = validate_deployment(profile, schema, catalog, args.expected_source_commit)
            if not errors and args.alm_dispositions is not None:
                errors = validate_alm_dispositions(profile, read_json(args.alm_dispositions))
        except (OSError, ValueError, TypeError, KeyError):
            errors = ["deployment profile or source contract unavailable or malformed"]
        print(json.dumps({"passed": not errors, "errors": errors, "deploymentAuthorized": False}))
        return int(bool(errors))
    if args.expected_source_commit or args.alm_dispositions is not None:
        parser.error("source commit and ALM dispositions are only for deployment validation")
    failed = False
    for root in roots:
        errors = validate(root)
        failed |= bool(errors)
        print(
            json.dumps(
                {"moduleRoot": root.name, "passed": not errors, "errors": errors}
            )
        )
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
