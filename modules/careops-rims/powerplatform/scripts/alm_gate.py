#!/usr/bin/env python3
"""Offline ALM gate, deterministic packer, and private PBIP binder for CHHHS RIMS."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import zipfile
from pathlib import Path

FIXED_ZIP_TIMESTAMP = (2026, 1, 1, 0, 0, 0)
DEFAULT_ROOT = Path(__file__).resolve().parents[4]
DEFAULT_MODULE_DIR = Path(__file__).resolve().parents[2]
DEFAULT_SOLUTION_DIR = DEFAULT_MODULE_DIR / "powerplatform" / "solutions" / "CHHHSRIMSPlatform"
DEFAULT_SEGMENTATION_PATH = DEFAULT_MODULE_DIR / "powerplatform" / "segmentation.yaml"
DEFAULT_SETTINGS_DIR = DEFAULT_MODULE_DIR / "powerplatform" / "config"
DEFAULT_PBIP_DIR = DEFAULT_MODULE_DIR / "powerbi"

SYNTHETIC_GUID_RE = re.compile(
    r"^(?:00000000-0000-0000-0000-000000000000|00000000-0000-4000-8000-[0-9a-f]{12})$",
    re.IGNORECASE,
)
GUID_RE = re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.IGNORECASE)
PERSONAL_PATH_RE = re.compile(r"(?:/(?:Users|Volumes)/[^/\s\"']+/|[A-Za-z]:\\Users\\[^\\\s\"']+\\)")
TENANT_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@health\.[A-Za-z.]+\.gov\.au", re.IGNORECASE)
SHAREPOINT_URL_RE = re.compile(r"https?://([a-z0-9.-]+)\.sharepoint\.com\b", re.IGNORECASE)
DYNAMICS_URL_RE = re.compile(r"https?://([a-z0-9.-]+)\.crm\d*\.dynamics\.com\b", re.IGNORECASE)
ALLOWED_SHAREPOINT_HOSTS = {"example", "tenant"}
ALLOWED_DYNAMICS_HOSTS = {"example-dev", "example-qa", "example-prod", "example"}
SECRET_ASSIGN_RE = re.compile(
    r"""(?i)(?:"?(?:client_?secret|api_?key|access_?token|password|connection_?string)"?\s*[:=]\s*["']?([^"'\s,}]{8,})|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----)"""
)
INLINE_BASE64_RE = re.compile(
    r"(?i)(?:BinaryEncoding\.Base64|data:[a-z0-9.+-]+/[a-z0-9.+-]+;base64,)"
)
PSHAREPOINT_LINEAGE_TAG = "00000000-0000-4000-8000-000000000901"


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _parse_prohibited_types(segmentation_path: Path) -> set[int]:
    text = segmentation_path.read_text(encoding="utf-8")
    match = re.search(r"prohibited_component_types\s*:\s*\[([^\]]*)\]", text)
    if not match:
        raise ValueError(f"Missing prohibited_component_types in {segmentation_path}")
    items = [part.strip() for part in match.group(1).split(",") if part.strip()]
    return {int(item) for item in items}


def _scan_text_for_leaks(label: str, text: str) -> list[str]:
    errors: list[str] = []
    if PERSONAL_PATH_RE.search(text):
        errors.append(f"{label}: contains personal filesystem path")
    if TENANT_EMAIL_RE.search(text):
        errors.append(f"{label}: contains tenant email address")
    for host in SHAREPOINT_URL_RE.findall(text):
        if host.lower() not in ALLOWED_SHAREPOINT_HOSTS:
            errors.append(f"{label}: contains non-placeholder SharePoint URL host '{host}'")
    for host in DYNAMICS_URL_RE.findall(text):
        if host.lower() not in ALLOWED_DYNAMICS_HOSTS:
            errors.append(f"{label}: contains non-placeholder Dynamics URL host '{host}'")
    for guid in GUID_RE.findall(text):
        if not SYNTHETIC_GUID_RE.match(guid):
            errors.append(f"{label}: contains non-synthetic GUID '{guid}'")
    if SECRET_ASSIGN_RE.search(text):
        errors.append(f"{label}: contains potential secret material")
    return errors


def validate_unpacked_solution(
    solution_dir: Path | str,
    segmentation_path: Path | str,
    settings_dir: Path | str | None = None,
) -> list[str]:
    """Validate an unpacked Power Platform solution and optional deploymentSettings templates."""
    sol_path = Path(solution_dir)
    seg_path = Path(segmentation_path)
    errors: list[str] = []

    if not seg_path.is_file():
        return [f"Missing segmentation file: {seg_path}"]
    try:
        prohibited = _parse_prohibited_types(seg_path)
    except ValueError as exc:
        return [str(exc)]

    solution_xml = sol_path / "Other" / "Solution.xml"
    if not solution_xml.is_file():
        return [f"Missing required solution manifest: {solution_xml}"]

    xml_text = solution_xml.read_text(encoding="utf-8")
    upper_xml = xml_text.upper()
    if "<!DOCTYPE" in upper_xml or "<!ENTITY" in upper_xml:
        return [f"Disallowed DTD or ENTITY declaration in {solution_xml}"]
    if "<ImportExportXml" not in xml_text or "</ImportExportXml>" not in xml_text:
        return [f"Invalid XML in {solution_xml}: missing ImportExportXml root element"]

    for match in re.finditer(r"<RootComponent\b([^>]*)>", xml_text):
        attrs = match.group(1)
        type_match = re.search(r'\btype\s*=\s*["\']([^"\']*)["\']', attrs)
        schema_match = re.search(r'\bschemaName\s*=\s*["\']([^"\']*)["\']', attrs)
        raw_type = type_match.group(1) if type_match else ""
        if not raw_type.isdigit():
            errors.append(f"Other/Solution.xml: non-numeric RootComponent type '{raw_type}'")
            continue
        comp_type = int(raw_type)
        if comp_type in prohibited:
            schema = schema_match.group(1) if schema_match else "<unknown>"
            errors.append(
                f"Other/Solution.xml: prohibited Plane 1 component type {comp_type} ({schema})"
            )

    for file_path in sorted(sol_path.rglob("*")):
        if not file_path.is_file():
            continue
        rel = file_path.relative_to(sol_path).as_posix()
        try:
            content = file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            errors.append(f"{rel}: non-UTF-8 file in unpacked solution")
            continue
        errors.extend(_scan_text_for_leaks(rel, content))

    if settings_dir is not None:
        sdir = Path(settings_dir)
        if sdir.is_dir():
            for cfg in sorted(sdir.glob("deployment*.json")):
                rel = cfg.name
                try:
                    raw = cfg.read_text(encoding="utf-8")
                    data = json.loads(raw)
                except (OSError, json.JSONDecodeError) as exc:
                    errors.append(f"{rel}: invalid JSON ({exc})")
                    continue
                if not isinstance(data, dict):
                    errors.append(f"{rel}: expected JSON object")
                    continue
                errors.extend(_scan_text_for_leaks(rel, raw))
                for env_var in data.get("EnvironmentVariables", []):
                    val = str(env_var.get("Value", ""))
                    if val and SECRET_ASSIGN_RE.search(val):
                        errors.append(f"{rel}: secret-like value in EnvironmentVariables")

    return errors


def pack_deterministic(
    solution_dir: Path | str,
    out_dir: Path | str,
    name: str = "CHHHSRIMSPlatform",
) -> Path:
    """Create a deterministic ZIP archive and SHA256SUMS.txt for an unpacked solution."""
    sol_path = Path(solution_dir)
    target_dir = Path(out_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    zip_path = target_dir / f"{name}.zip"
    files = sorted(
        (p for p in sol_path.rglob("*") if p.is_file()),
        key=lambda p: p.relative_to(sol_path).as_posix(),
    )

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in files:
            arcname = file_path.relative_to(sol_path).as_posix()
            info = zipfile.ZipInfo(filename=arcname, date_time=FIXED_ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            zf.writestr(info, file_path.read_bytes())

    digest = _sha256_file(zip_path)
    (target_dir / "SHA256SUMS.txt").write_text(f"{digest}  {zip_path.name}\n", encoding="utf-8")
    return zip_path


def _check_pbip_public_safe(pbip_dir: Path) -> list[str]:
    errors: list[str] = []
    for file_path in sorted(pbip_dir.rglob("*")):
        if not file_path.is_file():
            continue
        rel = file_path.relative_to(pbip_dir).as_posix()
        try:
            text = file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if PERSONAL_PATH_RE.search(text):
            errors.append(f"{rel}: contains personal filesystem path")
        if INLINE_BASE64_RE.search(text):
            errors.append(f"{rel}: contains inline base64 snapshot")
        for host in SHAREPOINT_URL_RE.findall(text):
            if host.lower() not in ALLOWED_SHAREPOINT_HOSTS:
                errors.append(f"{rel}: contains live SharePoint URL host '{host}'")
        for host in DYNAMICS_URL_RE.findall(text):
            if host.lower() not in ALLOWED_DYNAMICS_HOSTS:
                errors.append(f"{rel}: contains live Dynamics URL host '{host}'")
    return errors


def _normalize_model_tmdl(text: str, site_url: str) -> str:
    escaped_url = site_url.replace('"', '""')
    lines = text.splitlines()
    out: list[str] = []
    in_multiline_expr = False
    param_injected = False

    for line in lines:
        if line.lstrip().startswith("annotation PBI_QueryOrder = ["):
            updated = line
            if '"pSharePointSiteUrl"' not in updated:
                updated = updated.replace(
                    "annotation PBI_QueryOrder = [",
                    'annotation PBI_QueryOrder = ["pSharePointSiteUrl", ',
                    1,
                )
            updated = updated.replace('"GrantsRegistry"', '"GrantsRegistrySource"')
            out.append(updated)
            continue

        if not param_injected and line.startswith("expression pNCBIEmail ="):
            out.append(
                f'expression pSharePointSiteUrl = "{escaped_url}" '
                'meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=false]'
            )
            out.append(f"\tlineageTag: {PSHAREPOINT_LINEAGE_TAG}")
            out.append("")
            out.append(line)
            param_injected = True
            in_multiline_expr = False
            continue

        if line.startswith("expression ") and line.endswith("="):
            header = line
            if header == "expression GrantsRegistry =":
                header = "expression GrantsRegistrySource ="
            out.append(header)
            in_multiline_expr = True
            continue

        if in_multiline_expr:
            if line.startswith("\tlineageTag:") or line == "":
                if line.startswith("\tlineageTag:"):
                    in_multiline_expr = False
                out.append(line)
                continue
            updated = line
            if 'SiteUrl = "https://<tenant>.sharepoint.com/sites/<site>",' in updated:
                updated = updated.replace(
                    '"https://<tenant>.sharepoint.com/sites/<site>"',
                    "pSharePointSiteUrl",
                )
            if updated.startswith("\t") and not updated.startswith("\t\t"):
                updated = "\t" + updated
            out.append(updated)
            continue

        out.append(line)

    return "\n".join(out) + ("\n" if text.endswith("\n") else "")


def _normalize_table_tmdl(text: str, is_grants_registry: bool) -> str:
    lines = text.splitlines()
    out: list[str] = []
    in_partition_source = False

    for line in lines:
        desc_match = re.match(r'^(\t*)description:\s*"(.*)"\s*$', line)
        if desc_match:
            indent, desc = desc_match.groups()
            out.append(f"{indent}/// {desc}")
            continue

        if is_grants_registry and line.strip() == "source =":
            in_partition_source = True
            out.append(line)
            continue

        if in_partition_source and line.strip() == "GrantsRegistry":
            out.append(line.replace("GrantsRegistry", "GrantsRegistrySource", 1))
            in_partition_source = False
            continue

        out.append(line)

    return "\n".join(out) + ("\n" if text.endswith("\n") else "")


def bind_private_pbip(
    config_path: Path | str,
    output_dir: Path | str,
    pbip_dir: Path | str | None = None,
    repo_root: Path | str | None = None,
) -> Path:
    """Create a private bound PBIP copy outside the repo root with Fabric TMDL normalizations."""
    root = Path(repo_root or DEFAULT_ROOT).resolve()
    src_pbip = Path(pbip_dir or DEFAULT_PBIP_DIR).resolve()
    dst_dir = Path(output_dir).resolve()

    if dst_dir == root or root in dst_dir.parents:
        raise ValueError(f"Refusing to write bound PBIP inside repository root: {dst_dir}")

    cfg = json.loads(Path(config_path).read_text(encoding="utf-8"))
    site_url = cfg.get("sharepoint_site_url", "")
    if not isinstance(site_url, str) or not site_url.startswith("https://"):
        raise ValueError("Config must provide an https:// 'sharepoint_site_url'")

    safety_errors = _check_pbip_public_safe(src_pbip)
    if safety_errors:
        raise ValueError("Tracked PBIP failed public-safety checks: " + "; ".join(safety_errors))

    if dst_dir.exists():
        shutil.rmtree(dst_dir)
    dst_dir.mkdir(parents=True, mode=0o700)

    pbip_copy = dst_dir / src_pbip.name
    shutil.copytree(src_pbip, pbip_copy)

    for model_tmdl in pbip_copy.rglob("definition/model.tmdl"):
        content = model_tmdl.read_text(encoding="utf-8")
        model_tmdl.write_text(_normalize_model_tmdl(content, site_url), encoding="utf-8")

    for table_tmdl in pbip_copy.rglob("definition/tables/*.tmdl"):
        content = table_tmdl.read_text(encoding="utf-8")
        is_grants = table_tmdl.name == "GrantsRegistry.tmdl"
        table_tmdl.write_text(_normalize_table_tmdl(content, is_grants), encoding="utf-8")

    file_hashes = {
        p.relative_to(dst_dir).as_posix(): _sha256_file(p)
        for p in sorted(dst_dir.rglob("*"), key=lambda p: p.relative_to(dst_dir).as_posix())
        if p.is_file()
    }
    receipt = {
        "schema_version": 1,
        "parameter": "pSharePointSiteUrl",
        "bound_site_url_sha256": hashlib.sha256(site_url.encode("utf-8")).hexdigest(),
        "files": file_hashes,
    }
    receipt_path = dst_dir / "binding-receipt.json"
    receipt_path.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return receipt_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="CHHHS RIMS Power Platform ALM gate")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true", help="Validate tracked solution and settings")
    group.add_argument("--pack", metavar="OUT_DIR", help="Deterministically pack solution zip")
    group.add_argument(
        "--bind",
        nargs=2,
        metavar=("CONFIG", "OUT_DIR"),
        help="Bind PBIP copy outside repository root",
    )
    args = parser.parse_args(argv)

    if args.check:
        errors = validate_unpacked_solution(
            DEFAULT_SOLUTION_DIR,
            DEFAULT_SEGMENTATION_PATH,
            DEFAULT_SETTINGS_DIR,
        )
        if errors:
            for err in errors:
                print(f"ERROR: {err}", file=sys.stderr)
            return 1
        print("OK: CHHHSRIMSPlatform ALM gate passed")
        return 0

    if args.pack:
        errors = validate_unpacked_solution(
            DEFAULT_SOLUTION_DIR,
            DEFAULT_SEGMENTATION_PATH,
            DEFAULT_SETTINGS_DIR,
        )
        if errors:
            for err in errors:
                print(f"ERROR: {err}", file=sys.stderr)
            return 1
        zip_path = pack_deterministic(DEFAULT_SOLUTION_DIR, args.pack)
        print(f"OK: packed {zip_path}")
        return 0

    if args.bind:
        config_path, out_dir = args.bind
        try:
            receipt = bind_private_pbip(config_path, out_dir)
        except ValueError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
        print(f"OK: bound PBIP receipt at {receipt}")
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
