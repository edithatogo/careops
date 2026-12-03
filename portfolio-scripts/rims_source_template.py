"""Reversible, non-deployable source projection; private bindings never enter Git.

SPDX-License-Identifier: Apache-2.0
This module performs no network, deployment, activation or send operation.
"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import re
from uuid import UUID
from zipfile import ZIP_DEFLATED, ZipFile

SCHEMA = "careops-rims.private-binding-source/1"
TOKEN = re.compile(r"\{\{private\.([a-z][a-z0-9_-]*)\}\}")
SOLUTION_NAME = "CHHHSRIMSPlatform"
PACKAGE_METADATA = {"solution.xml", "customizations.xml", "[Content_Types].xml"}
FLOW_CONNECTORS = {
    "shared_powerbi": {"ExecuteDatasetQuery"},
    "shared_sharepointonline": {
        "GetItem", "GetItems", "GetItemAttachments", "GetFileContent", "PostItem",
        "PatchItem", "CreateAttachment", "CreateFile", "HttpRequest",
    },
}
LOCAL_ACTIONS = {
    "Request", "Recurrence", "Compose", "Foreach", "If", "InitializeVariable",
    "IncrementVariable", "ParseJson", "Query", "Response", "Scope", "Select",
    "SetVariable", "Table", "Terminate",
}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def transform(value, substitute):
    """Preserve all object keys, unknown properties, arrays and scalar types."""
    if isinstance(value, dict):
        return {key: transform(item, substitute) for key, item in value.items()}
    if isinstance(value, list):
        return [transform(item, substitute) for item in value]
    return substitute(value) if isinstance(value, str) else value


def project(properties):
    # Control-plane metadata, callback URLs, creator and environment are private.
    result = {key: copy.deepcopy(properties[key])
              for key in ("definition", "connectionReferences")}
    if not all(isinstance(value, dict) for value in result.values()):
        raise ValueError("Definition and exact connection references required")
    if any(not isinstance(result["definition"].get(key), dict)
           for key in ("actions", "triggers")):
        raise ValueError("A complete parsed definition is required")
    return result


def export(properties, bindings, *, whole_values=False):
    """Replace reviewed spans or complete string values with private bindings.

    Detection/rights review remains the caller's responsibility. No inferred
    anonymisation or permission to upload follows from successful substitution.
    """
    original = project(properties)
    if TOKEN.search(json.dumps(original)):
        raise ValueError("Source collides with the reserved binding syntax")
    if not isinstance(bindings, dict) or not bindings:
        raise ValueError("Explicit private literal bindings required")
    if (any(not re.fullmatch(r"[a-z][a-z0-9_-]*", key) for key in bindings)
            or any(not isinstance(value, str) or not value for value in bindings.values())
            or len(set(bindings.values())) != len(bindings)):
        raise ValueError("Unique named nonempty private literals required")
    inverse = {value: key for key, value in bindings.items()}
    counts = dict.fromkeys(bindings, 0)
    pattern = None if whole_values else re.compile("|".join(
        re.escape(value) for value in sorted(inverse, key=len, reverse=True)
    ))

    def token(key):
        counts[key] += 1
        return "{{private." + key + "}}"

    def substitute(text):
        if pattern is None:
            key = inverse.get(text)
            return text if key is None else token(key)
        return pattern.sub(lambda match: token(inverse[match[0]]), text)

    source = {"schema": SCHEMA, "sourceOnly": True, "deployable": False,
              "emailDelivery": "Off", "properties": transform(original, substitute),
              "bindings": [{"key": key, "occurrences": count}
                           for key, count in counts.items() if count]}
    source["properties"]["state"] = "Stopped"
    private = {"schema": SCHEMA, "source_sha256": digest(original),
               "template_sha256": digest(source),
               "bindings": {key: bindings[key] for key, count in counts.items() if count}}
    if restore(source, private) != original:
        raise ValueError("Exact private inverse comparison failed")
    return source, private


def restore(source, private):
    """Restore definition and references without control-plane metadata."""
    if (source.get("schema") != SCHEMA or private.get("schema") != SCHEMA
            or source.get("sourceOnly") is not True or source.get("deployable") is not False
            or source.get("emailDelivery") != "Off"
            or source.get("properties", {}).get("state") != "Stopped"
            or digest(source) != private.get("template_sha256")):
        raise ValueError("Unchanged non-deployable source and exact private map required")
    counts = dict.fromkeys(private["bindings"], 0)

    def substitute(text):
        def replace(match):
            key = match[1]
            if key not in counts:
                raise ValueError("Missing exact private binding")
            counts[key] += 1
            return private["bindings"][key]
        return TOKEN.sub(replace, text)

    result = transform(project(source["properties"]), substitute)
    if ([{"key": key, "occurrences": count} for key, count in counts.items()]
            != source["bindings"] or digest(result) != private.get("source_sha256")):
        raise ValueError("Private binding counts or restored source digest differ")
    return result


def _solution_layout(members, parse_xml):
    solution = parse_xml(members["solution.xml"])
    custom = parse_xml(members["customizations.xml"])
    manifest = solution.find("SolutionManifest")
    if (manifest is None or manifest.findtext("UniqueName") != SOLUTION_NAME
            or manifest.findtext("Managed") != "0" or manifest.findall(".//MissingDependency")):
        raise ValueError("Expected the unmanaged RIMS solution with its dependency closure")
    roots = manifest.find("RootComponents")
    workflows = custom.find("Workflows")
    references = custom.find("connectionreferences")
    if roots is None or workflows is None or references is None:
        raise ValueError("Solution root, workflow declarations and connection references are required")
    if (any(node.tag != "RootComponent" or node.get("type") != "29" for node in roots)
            or any(child.tag not in {"Workflows", "connectionreferences", "Languages"} and len(child)
                   for child in custom)):
        raise ValueError("The source export contains components outside the workflow-only layout")
    root_map = {UUID(node.attrib["id"]): node for node in roots}
    flow_map = {UUID(node.attrib["WorkflowId"]): node for node in workflows}
    ref_map = {node.attrib["connectionreferencelogicalname"]: node for node in references}
    paths = {}
    for uid, node in flow_map.items():
        name = node.findtext("JsonFileName", "").removeprefix("/")
        if not re.fullmatch(r"Workflows/[^/\\]+-" + re.escape(str(uid)) + r"\.json", name, re.I):
            raise ValueError("Unexpected workflow package filename")
        paths[uid] = name
    if (len(root_map) != len(roots) or len(flow_map) != len(workflows) or len(ref_map) != len(references)
            or root_map.keys() != flow_map.keys() or len(set(paths.values())) != len(paths)
            or set(members) != PACKAGE_METADATA | set(paths.values())):
        raise ValueError("Workflow identities or solution archive members are inconsistent")
    return solution, custom, root_map, flow_map, ref_map, paths


def _verify_operations(definition):
    """Constrain this release to the reviewed Power BI and SharePoint operations."""
    pending = [*definition["actions"].values(), *definition["triggers"].values()]
    while pending:
        item = pending.pop()
        for branch in (item, item.get("else", {}), item.get("default", {}),
                       *item.get("cases", {}).values()):
            pending.extend(branch.get("actions", {}).values())
        action_type = item.get("type")
        if not isinstance(action_type, str):
            raise ValueError("Each action and trigger needs a supported type")
        if action_type in LOCAL_ACTIONS:
            continue
        if action_type != "OpenApiConnection":
            raise ValueError("The release contains an unreviewed external action type")
        inputs = item["inputs"]
        host = inputs["host"]
        connector = host["apiId"].rsplit("/", 1)[-1]
        operation = host["operationId"]
        if operation not in FLOW_CONNECTORS.get(connector, ()):
            raise ValueError("The release contains an unreviewed connector operation")
        if operation == "HttpRequest":
            uri = inputs["parameters"]["parameters/uri"]
            method = inputs["parameters"]["parameters/method"]
            if (not re.match(r"(?:@concat\(')?/?_api/web/(?:lists|currentuser)\b", uri, re.I)
                    or re.search(r"sendemail|sendmail|sp\.utilities", uri, re.I)
                    or method not in {"GET", "POST"}
                    or ("currentuser" in uri.lower() and method != "GET")):
                raise ValueError("The release contains an unreviewed SharePoint request")


def prepare_solution(members, expected, validation):
    """Select the exact saved definitions and stage each workflow in draft."""
    solution, custom, roots, workflows, refs, paths = _solution_layout(members, validation._safe_xml)
    if not expected or not expected.keys() <= workflows.keys():
        raise ValueError("Target workflow identities were not found in the native solution")
    selected = {name: members[name] for name in PACKAGE_METADATA}
    used_refs = set()
    for uid, restored in expected.items():
        path = paths[uid]
        native = validation.loads(members[path])["properties"]
        if project(native) != restored:
            raise ValueError("The tracked workflow and bindings differ from the native export")
        _verify_operations(native["definition"])
        selected[path] = members[path]
        used_refs.update(ref["connection"]["connectionReferenceLogicalName"]
                         for ref in native["connectionReferences"].values())
        node = workflows[uid]
        node.find("StateCode").text = "0"
        node.find("StatusCode").text = "1"
    if not used_refs <= refs.keys():
        raise ValueError("A selected workflow needs an absent solution connection reference")
    for uid in workflows.keys() - expected.keys():
        solution.find("SolutionManifest/RootComponents").remove(roots[uid])
        custom.find("Workflows").remove(workflows[uid])
    for logical in refs.keys() - used_refs:
        custom.find("connectionreferences").remove(refs[logical])
    selected["solution.xml"] = validation.ET.tostring(solution, encoding="utf-8", xml_declaration=True)
    selected["customizations.xml"] = validation.ET.tostring(custom, encoding="utf-8", xml_declaration=True)
    if validation.validate_members(selected)["status"] != "PASS":
        raise ValueError("Selected workflows fail the solution structure or binding checks")
    return selected


def _read_zip(path):
    with ZipFile(path) as archive:
        names = archive.namelist()
        if len(set(names)) != len(names) or archive.testzip() is not None:
            raise ValueError("Solution ZIP has duplicate members or failed CRC validation")
        return {name: archive.read(name) for name in names}


def _verify_packed(seed, packed, validation):
    seed_layout = _solution_layout(seed, validation._safe_xml)
    packed_layout = _solution_layout(packed, validation._safe_xml)
    _, _, roots, workflows, refs, paths = packed_layout
    if roots.keys() != seed_layout[2].keys() or refs.keys() != seed_layout[4].keys():
        raise ValueError("Packed solution changed workflow or connection-reference membership")
    if validation.validate_members(packed)["status"] != "PASS":
        raise ValueError("Packed solution failed its structure or connection-reference checks")
    for uid, node in workflows.items():
        if (node.findtext("StateCode"), node.findtext("StatusCode")) != ("0", "1"):
            raise ValueError("Packed workflow is outside the required draft state")
        if validation.loads(packed[paths[uid]]) != validation.loads(seed[seed_layout[5][uid]]):
            raise ValueError("Pack/unpack changed a workflow definition or its references")
    for logical, node in refs.items():
        if node.findtext("connectorid") != seed_layout[4][logical].findtext("connectorid"):
            raise ValueError("Pack/unpack changed a connection reference connector")


def _validation(root):
    file = root / "modules/careops-rims/scripts/powerplatform_validation.py"
    spec = importlib.util.spec_from_file_location("rims_release_validation", file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    """Build an offline, private candidate by packing a fresh native export."""
    import argparse
    import os
    import subprocess
    import sys
    from tempfile import TemporaryDirectory

    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument("--native-solution", type=Path, required=True)
    parser.add_argument("--private-targets", type=Path, required=True)
    parser.add_argument("--private-bindings", type=Path, required=True)
    parser.add_argument("--output-directory", type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    pin = tuple(map(int, (root / ".python-version").read_text().strip().split(".")))
    if sys.version_info[:3] != pin or not Path(sys.prefix).resolve().is_relative_to(root):
        raise ValueError("Use the pinned repository-local Python environment")
    private = (root / ".local").resolve()
    output = args.output_directory.resolve()
    if output == private or not output.is_relative_to(private):
        raise ValueError("Write the native package only under the ignored .local directory")
    os.umask(0o077)
    validation = _validation(root)
    manifest = validation.loads((root / "portfolio/rims/flows/solution/manifest.json").read_bytes())
    profile = manifest["deploymentCandidateProfile"]
    if (profile.get("candidateState"), profile.get("emailDelivery")) != ("Draft", "Off"):
        raise ValueError("The selected solution package must declare Draft and email delivery Off")
    targets = validation.loads(args.private_targets.read_bytes())
    rows = manifest["flows"]
    if len(rows) != 7 or targets.keys() != {row["releaseCandidate"] for row in rows}:
        raise ValueError("The private target map must cover the seven selected workflows")
    expected = {}
    for row in rows:
        raw = (root / row["source"]).read_bytes()
        if hashlib.sha256(raw).hexdigest() != row["sha256"]:
            raise ValueError("A tracked source projection differs from its manifest")
        binding = validation.loads((args.private_bindings / (row["key"] + ".private.json")).read_bytes())
        expected[UUID(targets[row["releaseCandidate"]])] = restore(validation.loads(raw), binding)
    if len(expected) != len(rows):
        raise ValueError("Private workflow identities must be unique")
    seed = prepare_solution(_read_zip(args.native_solution), expected, validation)
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    with TemporaryDirectory(dir=output) as scratch:
        work = Path(scratch)
        draft, packed = work / "seed.zip", work / "packed.zip"
        with ZipFile(draft, "x", ZIP_DEFLATED) as archive:
            for name, raw in seed.items():
                archive.writestr(name, raw)
        for operation, zipfile, folder in (
            ("unpack", draft, work / "source"),
            ("pack", packed, work / "source"),
            ("unpack", packed, work / "readback"),
        ):
            result = subprocess.run(
                ["pac", "solution", operation, "--zipfile", str(zipfile), "--folder", str(folder),
                 "--packagetype", "Unmanaged"], capture_output=True, check=False, timeout=120,
            )
            if result.returncode != 0:
                (output / "pac-failure.log").write_bytes(result.stdout + result.stderr)
                raise ValueError("PAC packaging failed. See the private pack log.")
        readback = _read_zip(packed)
        _verify_packed(seed, readback, validation)
        # Prove the final archive can be unpacked and contains the expected JSON.
        for name, raw in readback.items():
            if name.startswith("Workflows/") and validation.loads((work / "readback" / name).read_bytes()) != validation.loads(raw):
                raise ValueError("The final unpacked workflow differs from the archive")
        destination = output / "RIMS-seven-draft-candidates.zip"
        packed.rename(destination)
    print(json.dumps({"workflows": len(expected), "state": "Draft", "packReadback": "pass",
                      "sha256": hashlib.sha256(destination.read_bytes()).hexdigest()}))


if __name__ == "__main__":
    main()
