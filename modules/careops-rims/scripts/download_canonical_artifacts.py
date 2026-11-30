"""Download canonical live platform definitions and artifacts locally.

Fetches:
1. Live Semantic Model (TMDL definition) from Fabric REST API (Dataset {{ISOLATED_MODEL_ID}})
2. Live Report (PBIR definition) from Fabric REST API (Report {{REPORT_ID}})
3. Power Automate Ingestion Package (sharepoint-upsert.zip)
4. SharePoint Publication Registry Seed Data (CSV and JSON)
5. Executive Monthly Word Digest (DOCX)
"""
from __future__ import annotations

import base64
import binascii
import json
import re
import shutil
import time
import urllib.error
import urllib.request
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import urlsplit
from uuid import UUID

ROOT = Path(__file__).resolve().parent.parent
TARGET_DIR = ROOT / "downloads/canonical_live_artifacts"
TOKEN_FILE = ROOT / "private/ops/live_token.json"

WS_ID = "{{WORKSPACE_ID}}"
REPORT_ID = "{{REPORT_ID}}"
MODEL_ID = "{{ISOLATED_MODEL_ID}}"
MAX_PARTS = 10000
MAX_PART_BYTES = 100 * 1024 * 1024
MAX_RESPONSE_BYTES = 150 * 1024 * 1024


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _open(request):
    """Never forward a bearer token through an unverified redirect."""
    return urllib.request.build_opener(_NoRedirect()).open(request, timeout=60)


def _url_parts(value: str):
    if not isinstance(value, str):
        raise ValueError('Qualified Fabric URL required')
    try:
        parsed = urlsplit(value)
        port = parsed.port
    except ValueError as exc:
        raise ValueError('Qualified Fabric URL required') from exc
    if (parsed.scheme != 'https' or parsed.username is not None or parsed.password is not None
            or port is not None or parsed.query or parsed.fragment):
        raise ValueError('Qualified Fabric URL required')
    return parsed


def _definition_endpoint(value: str) -> None:
    parsed = _url_parts(value)
    parts = parsed.path.split('/')
    if (parsed.hostname != 'api.fabric.microsoft.com' or len(parts) != 7
            or parts[:3] != ['', 'v1', 'workspaces'] or parts[4] not in {'semanticModels', 'reports'}
            or parts[6] != 'getDefinition'):
        raise ValueError('Exact Fabric definition endpoint required')
    try:
        if any(str(UUID(parts[index])) != parts[index] for index in (3, 5)):
            raise ValueError('noncanonical_id')
    except ValueError as exc:
        raise ValueError('Canonical Fabric resource IDs required') from exc


def _operation_endpoint(value: str) -> None:
    parsed = _url_parts(value)
    host = parsed.hostname or ''
    trusted_host = host == 'api.fabric.microsoft.com' or bool(
        re.fullmatch(r'wabi-[a-z0-9-]+\.analysis\.windows\.net', host)
    )
    parts = parsed.path.split('/')
    if not trusted_host or len(parts) != 4 or parts[:3] != ['', 'v1', 'operations']:
        raise ValueError('Qualified Fabric operation endpoint required')
    try:
        if str(UUID(parts[3])) != parts[3]:
            raise ValueError('noncanonical_id')
    except ValueError as exc:
        raise ValueError('Canonical Fabric operation ID required') from exc


def _response_json(response):
    raw = response.read(MAX_RESPONSE_BYTES + 1)
    if len(raw) > MAX_RESPONSE_BYTES:
        raise ValueError('Fabric response exceeds the qualified bound')
    return json.loads(raw.decode('utf-8'))


def get_token() -> str:
    with open(TOKEN_FILE, "r", encoding="utf-8") as f:
        d = json.load(f)
    if isinstance(d, str):
        d = json.loads(d)
    return d["token"]


def trigger_get_definition(endpoint_url: str, token: str) -> str:
    _definition_endpoint(endpoint_url)
    req = urllib.request.Request(
        endpoint_url,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        data=b"",
        method="POST"
    )
    with _open(req) as resp:
        loc = resp.headers.get("Location")
        _operation_endpoint(loc)
        return loc


def poll_operation_result(op_url: str, token: str, max_wait: int = 30) -> dict[str, Any]:
    _operation_endpoint(op_url)
    if type(max_wait) is not int or not 1 <= max_wait <= 60:
        raise ValueError('Bounded operation polling required')
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    for _ in range(max_wait):
        req = urllib.request.Request(op_url, headers=headers)
        with _open(req) as resp:
            data = _response_json(resp)
            status = data.get("status")
            if status == "Succeeded":
                result_url = op_url + "/result"
                res_req = urllib.request.Request(result_url, headers=headers)
                with _open(res_req) as res_resp:
                    return _response_json(res_resp)
            elif status == "Failed":
                raise RuntimeError('Fabric operation failed')
        time.sleep(1)
    raise TimeoutError('Fabric operation did not complete')


def save_definition_parts(parts: list[dict[str, Any]], out_dir: Path) -> list[str]:
    if not isinstance(parts, list) or len(parts) > MAX_PARTS:
        raise ValueError('Bounded definition parts required')
    if out_dir.is_symlink() or not out_dir.resolve().is_relative_to(TARGET_DIR.resolve()):
        raise ValueError('Private artifact destination required')
    if out_dir.exists():
        raise ValueError('Preserve the existing artifact revision')
    prepared = []
    seen = set()
    total = 0
    for part in parts:
        if not isinstance(part, dict):
            raise ValueError('Definition part must be an object')
        path = part.get('path')
        payload = part.get('payload')
        if (not isinstance(path, str) or not path or '\\' in path or '\x00' in path
                or ':' in path or PurePosixPath(path).is_absolute()
                or any(segment in {'', '.', '..'} for segment in path.split('/'))
                or path.casefold() in seen or not isinstance(payload, str)
                or len(payload) > 4 * ((MAX_PART_BYTES + 2) // 3)):
            raise ValueError('Unique relative definition part path required')
        try:
            raw = base64.b64decode(payload, validate=True)
        except (ValueError, binascii.Error) as exc:
            raise ValueError('Valid inline definition payload required') from exc
        total += len(raw)
        if total > MAX_PART_BYTES:
            raise ValueError('Definition payload exceeds the qualified bound')
        seen.add(path.casefold())
        prepared.append((PurePosixPath(path), raw))
    for path, _raw in prepared:
        if any('/'.join(path.parts[:index]).casefold() in seen for index in range(1, len(path.parts))):
            raise ValueError('Definition part path conflicts with a parent file')
    out_dir.mkdir(parents=True, mode=0o700)
    saved_files = []
    for path, raw in prepared:
        file_path = out_dir.joinpath(*path.parts)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with file_path.open('xb') as stream:
            file_path.chmod(0o600)
            stream.write(raw)
        saved_files.append(str(file_path.relative_to(ROOT)))
    return saved_files


def main():
    model_endpoint = f"https://api.fabric.microsoft.com/v1/workspaces/{WS_ID}/semanticModels/{MODEL_ID}/getDefinition"
    report_endpoint = f"https://api.fabric.microsoft.com/v1/workspaces/{WS_ID}/reports/{REPORT_ID}/getDefinition"
    _definition_endpoint(model_endpoint)
    _definition_endpoint(report_endpoint)
    if TARGET_DIR.exists() or TARGET_DIR.is_symlink():
        raise ValueError('Preserve the existing artifact revision')
    TARGET_DIR.mkdir(parents=True, mode=0o700)
    print(f"Initializing download of live platform artifacts into: {TARGET_DIR}")
    token = get_token()

    # 1. Download Semantic Model TMDL Definition
    print("\n[1/5] Fetching live Semantic Model definition (TMDL)...")
    model_op_url = trigger_get_definition(model_endpoint, token)
    model_res = poll_operation_result(model_op_url, token)
    model_parts = model_res.get("definition", {}).get("parts", [])
    model_dir = TARGET_DIR / "semantic_model"
    saved_model_files = save_definition_parts(model_parts, model_dir)
    print(f"  -> Successfully saved {len(saved_model_files)} Semantic Model parts to {model_dir}")

    # 2. Download Report Definition (PBIR)
    print("\n[2/5] Fetching live Report definition (PBIR)...")
    report_op_url = trigger_get_definition(report_endpoint, token)
    report_res = poll_operation_result(report_op_url, token)
    report_parts = report_res.get("definition", {}).get("parts", [])
    report_dir = TARGET_DIR / "report"
    saved_report_files = save_definition_parts(report_parts, report_dir)
    print(f"  -> Successfully saved {len(saved_report_files)} Report definition parts to {report_dir}")

    # 3. Copy Power Automate Flow Package
    print("\n[3/5] Archiving Power Automate canonical package...")
    flow_dir = TARGET_DIR / "power_automate"
    flow_dir.mkdir(parents=True, exist_ok=True)
    src_flow_pkg = ROOT / "private/ops/flow-packages/sharepoint-upsert.zip"
    dst_flow_pkg = flow_dir / "sharepoint-upsert.zip"
    if src_flow_pkg.exists():
        shutil.copy2(src_flow_pkg, dst_flow_pkg)
        print(f"  -> Copied {src_flow_pkg} to {dst_flow_pkg}")

    src_flow_def = ROOT / "config/flows/publication-registry-upsert.definition.json"
    dst_flow_def = flow_dir / "publication-registry-upsert.definition.json"
    if src_flow_def.exists():
        shutil.copy2(src_flow_def, dst_flow_def)

    # 4. Copy SharePoint Publication Registry Seed Data
    print("\n[4/5] Archiving SharePoint Publication Registry dataset...")
    sp_dir = TARGET_DIR / "sharepoint_registry"
    sp_dir.mkdir(parents=True, exist_ok=True)
    src_csv = ROOT / "private/ops/sharepoint-seed/publication-registry-seed.csv"
    dst_csv = sp_dir / "publication-registry-seed.csv"
    if src_csv.exists():
        shutil.copy2(src_csv, dst_csv)
        print(f"  -> Copied {src_csv} to {dst_csv}")

    src_json = ROOT / "private/ops/sharepoint-seed/publication-registry-seed.json"
    dst_json = sp_dir / "publication-registry-seed.json"
    if src_json.exists():
        shutil.copy2(src_json, dst_json)

    # 5. Copy Executive Word Digest
    print("\n[5/5] Archiving Executive Word Digest...")
    doc_dir = TARGET_DIR / "executive_digest"
    doc_dir.mkdir(parents=True, exist_ok=True)
    src_docx = ROOT / "reports/CHHHS-Publications-Monthly-2026-08.docx"
    dst_docx = doc_dir / "CHHHS-Publications-Monthly-2026-08.docx"
    if src_docx.exists():
        shutil.copy2(src_docx, dst_docx)
        print(f"  -> Copied {src_docx} to {dst_docx}")

    # Generate Manifest
    manifest = {
        "downloaded_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "workspace_id": WS_ID,
        "artifacts": {
            "canonical_report": {
                "id": REPORT_ID,
                "name": "CHHHS Research Publications",
                "parts_count": len(saved_report_files),
                "local_path": str(report_dir.relative_to(ROOT)),
            },
            "canonical_semantic_model": {
                "id": MODEL_ID,
                "name": "CHHHS Research Publications",
                "parts_count": len(saved_model_files),
                "local_path": str(model_dir.relative_to(ROOT)),
            },
            "power_automate_flow": {
                "flow_id": "{{FLOW_ID}}",
                "name": "CHHHS Research Publications - Daily Ingestion & Enrichment",
                "local_package": str(dst_flow_pkg.relative_to(ROOT)),
            },
            "sharepoint_registry": {
                "list_id": "{{SHAREPOINT_LIST_ID}}",
                "name": "Publication Registry",
                "local_csv": str(dst_csv.relative_to(ROOT)),
            },
            "executive_digest": {
                "title": "CHHHS Publications Monthly Digest (August 2026)",
                "local_docx": str(dst_docx.relative_to(ROOT)),
            }
        }
    }
    manifest_file = TARGET_DIR / "manifest.json"
    with open(manifest_file, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"\nCreated canonical download manifest: {manifest_file}")
    print("Download completed successfully!")


if __name__ == "__main__":
    main()
