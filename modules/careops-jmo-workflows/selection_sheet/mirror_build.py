"""Build an unbound, offline fictional workbook-mirror solution with PAC."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch
from defusedxml import ElementTree as SafeET
from xml.etree.ElementTree import Element, ElementTree, SubElement, register_namespace, tostring
from zipfile import ZipFile

from selection_sheet import build as base
from selection_sheet.flow import EXCEL, SP
from selection_sheet.mirror_flow import definition
from workflow_support import bracket, digest, identifier, save_json, save_xml

SOLUTION = "JMOWorkbookSourceMirror"
VERSION = "1.0.0.0"
TITLE = "JMO workbook source mirror"
VARIABLE = "jmow_WorkbookMirrorConfig"
FLOW_ID = identifier(SOLUTION, TITLE)
WF_FILENAME = f"{SOLUTION}-{FLOW_ID.upper()}.json"
VARIABLE_FILE = f"environmentvariabledefinitions/{VARIABLE}/environmentvariabledefinition.xml"
REFERENCES = {EXCEL: "jmow_workbookmirror_excel", SP: "jmow_workbookmirror_sharepoint"}
PRIVATE_ROOT = Path(os.environ.get("JMO_PRIVATE_ROOT", "private"))
HEADERS = [f"Fictional column {i:03d}" for i in range(1, 120)]


def flow_payload(headers=HEADERS):
    return {"schemaVersion": "1.0.0.0", "properties": {"displayName": TITLE,
            "connectionReferences": {alias: {"runtimeSource": "embedded",
                "connection": {"connectionReferenceLogicalName": logical}, "api": {"name": alias}}
                for alias, logical in REFERENCES.items()}, "definition": definition(headers)}}


def source(folder, headers=HEADERS):
    # Reuse the existing solution writer without changing its staff-flow identities.
    with patch.multiple(base, SOLUTION=SOLUTION, TITLE=TITLE, VARIABLE=VARIABLE, FLOW_ID=FLOW_ID,
                        WF_FILENAME=WF_FILENAME, VARIABLE_FILE=VARIABLE_FILE, REFERENCES=REFERENCES,
                        PROFILES={"create-only": VERSION}, flow_payload=lambda profile: flow_payload(headers)):
        base.source(folder)
    manifest = folder / "Other/Solution.xml"
    tree = SafeET.parse(manifest)
    tree.find(".//Descriptions/Description").set("description", "Offline source-only workbook mirror candidate.")
    save_xml(manifest, tree.getroot())


def private_headers(path, expected_hash):
    data = json.loads(path.read_text())
    headers = data.get("headers")
    if (data.get("kind") != "workbook-table-header-metadata-only" or data.get("table") != "Table5"
            or data.get("applicantRowsRead") is not False or data.get("headerCount") != 119
            or not isinstance(headers, list) or len(headers) != 119
            or any(not isinstance(value, str) or not value for value in headers)
            or len(set(headers)) != 119):
        raise ValueError("Invalid metadata-only header map")
    digest_value = hashlib.sha256(json.dumps(headers, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
    if digest_value != data.get("headerSha256") or digest_value != expected_hash:
        raise ValueError("Header fingerprint mismatch")
    return headers


def require_private_output(out):
    root = PRIVATE_ROOT.resolve(strict=True)
    destination = out.absolute()
    if not destination.is_relative_to(root) or destination == root:
        raise ValueError("Private-header output must be inside the designated private continuation directory")
    parent = destination.parent
    if parent.resolve(strict=True) != parent or not parent.resolve().is_relative_to(root):
        raise ValueError("Private-header output parent must exist and contain no symlink")
    return destination


def build(out, pac, *, headers=HEADERS, private=False, header_hash=None):
    if sys.version_info[:3] != (3, 15, 1):
        raise RuntimeError("Use repository-local Python 3.15.1")
    out = require_private_output(out) if private else out.resolve()
    if out.exists():
        raise FileExistsError(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temporary:
        root = Path(temporary)
        src, readback, release = root / "source", root / "readback", root / "release"
        release.mkdir()
        source(src, headers)
        archive = release / f"{SOLUTION}_1_0_0_0.zip"
        settings = release / "deployment-settings.template.json"
        for args in (["pack", "--folder", str(src), "--zipfile", str(archive), "--packagetype", "Unmanaged"],
                     ["unpack", "--zipfile", str(archive), "--folder", str(readback), "--packagetype", "Unmanaged"],
                     ["create-settings", "--solution-zip", str(archive), "--settings-file", str(settings)]):
            subprocess.run([pac, "solution", *args], capture_output=True, text=True, check=True)
        payload = flow_payload(headers)
        assert json.loads((readback / "Workflows" / WF_FILENAME).read_text()) == payload
        setting_data = json.loads(settings.read_text())
        assert len(setting_data["EnvironmentVariables"]) == 1
        variable = setting_data["EnvironmentVariables"][0]
        assert variable["SchemaName"] == VARIABLE and not variable.get("Value")
        assert {x["LogicalName"] for x in setting_data["ConnectionReferences"]} == set(REFERENCES.values())
        assert all(not x.get("ConnectionId") for x in setting_data["ConnectionReferences"])
        with ZipFile(archive) as package:
            assert package.testzip() is None
            assert json.loads(package.read("Workflows/" + WF_FILENAME)) == payload
            assert package.read(VARIABLE_FILE).startswith(b"<environmentvariabledefinition ")
            workflow = SafeET.fromstring(package.read("customizations.xml")).find(".//Workflow")
            assert (workflow.get("WorkflowId"), workflow.findtext("StateCode"), workflow.findtext("StatusCode")) == (bracket(FLOW_ID), "0", "1")
            manifest = SafeET.fromstring(package.read("solution.xml")).find("SolutionManifest")
            assert manifest.findtext("UniqueName") == SOLUTION
            assert sorted(x.get("type") for x in manifest.findall("RootComponents/RootComponent")) == ["10039", "10039", "29", "380"]
        save_json(release / "flow-definition.json", payload["properties"]["definition"])
        save_json(release / "config.FICTIONAL.json", {name: "fictional" for name in ("sourceSite", "sourceFile", "excelLocation", "excelDrive", "table", "listSite", "listId")})
        version = subprocess.run([pac, "help"], capture_output=True, text=True, check=True).stdout
        save_json(release / "build-receipt.json", {"headerFingerprint": header_hash, "headerMap": "private metadata only" if private else "fictional", "liveSchemaParity": "Unverified", "nativeConnectorAclRuntime": "Unverified", "python": sys.version.split()[0], "pacVersion": next((line for line in version.splitlines() if line.startswith("Version:")), "unknown"), "workflowState": "Inactive in package XML", "nativeInstallation": "Unverified", "artifacts": {p.name: digest(p.read_bytes()) for p in sorted(release.iterdir())}})
        if private:
            os.chmod(release, 0o700)
            for item in release.iterdir():
                os.chmod(item, 0o600)
        release.rename(out)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--pac", required=True)
    parser.add_argument("--header-map", type=Path, help="Private metadata-only Table5 header map")
    parser.add_argument("--header-sha256", help="Independently pinned expected header fingerprint")
    args = parser.parse_args()
    if bool(args.header_map) != bool(args.header_sha256):
        parser.error("--header-map and --header-sha256 must be supplied together")
    if args.header_map:
        headers = private_headers(args.header_map, args.header_sha256)
        print(build(args.out, args.pac, headers=headers, private=True, header_hash=args.header_sha256))
    else:
        print(build(args.out, args.pac))
