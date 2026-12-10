#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Inspect committed Power Platform source, then score the local and Checker evidence."""

import argparse
from collections import Counter
from dataclasses import asdict, dataclass
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
from zipfile import BadZipFile, ZipFile

WEIGHTS = {"Structure": 20, "Solution Checker": 35, "Canvas and Power Fx": 15,
           "Custom connectors": 10, "Security and governance": 20}
PENALTIES = {"Critical": 100, "High": 40, "Medium": 10, "Low": 3, "Informational": 0}
BLOCKING = {"Critical", "High"}
MAX_INPUT = 32 * 1024 * 1024
GOVERNANCE = "Security and governance"
CANVAS = "Canvas and Power Fx"
CONNECTORS = "Custom connectors"
STRUCTURE = "Structure"
CHECKER = "Solution Checker"
ID_PATTERN = re.compile(r"solution-[0-9]{3}(?:_managed)?\Z")
COMMIT_PATTERN = re.compile(r"[a-f0-9]{40}\Z")
DIGEST_PATTERN = re.compile(r"[a-f0-9]{64}\Z")
VERSION_PATTERN = re.compile(r"[0-9]+(?:\.[0-9]+){3}\Z")
UUID_LITERAL = re.compile(r"\b[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\b", re.I)
URL_LITERAL = re.compile(r'https?://[^"\s]+', re.I)
COLLECT = re.compile(r"\b(?:ClearCollect|Collect)\s*\(", re.I)
DELEGATION = re.compile(r"\b(?:Distinct|GroupBy|Ungroup|ForAll|FirstN|LastN|ClearCollect|Collect)\s*\(", re.I)
QUERY = re.compile(r"\b(?:Filter|LookUp|Search|Sort|SortByColumns)\s*\(", re.I)
QUOTED = re.compile(r'"(?:[^"]|"")*"')
PLACEHOLDER = re.compile(r"^(?:__[A-Za-z0-9_-]+__|\$\{[^}]+\}|@.*|\{\{[^}]+\}\})$")
SOLUTION_DOCUMENT_NAMES = {"readme", "license", "notice"}


@dataclass(frozen=True)
class Finding:
    check: str
    severity: str
    rule: str
    file: str
    detail: str


def add(findings, check, severity, rule, file, detail):
    # Report relative locations and fixed descriptions. Never echo formula or binding values.
    findings.append(Finding(check, severity, rule, str(file), detail))


def load_json(path):
    return json.loads(read_small(path))


def read_small(path):
    if path.stat().st_size > MAX_INPUT:
        raise ValueError("Structured input exceeds the inspection limit")
    return path.read_bytes()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def xml(raw):
    from defusedxml.ElementTree import fromstring

    return fromstring(raw, forbid_dtd=True, forbid_entities=True, forbid_external=True)


def objects(value):
    if isinstance(value, dict):
        yield value
        for item in value.values():
            yield from objects(item)
    elif isinstance(value, list):
        for item in value:
            yield from objects(item)


def tracked_files(root):
    listing = subprocess.check_output(["git", "-C", str(root), "ls-files", "-z"])
    paths = set()
    for item in listing.split(b"\0"):
        if not item:
            continue
        path = Path(os.fsdecode(item))
        ignored = {".local", ".private", "private", "fixtures", "examples", "test", "tests", "node_modules"}
        if set(part.casefold() for part in path.parts) & ignored:
            continue
        paths.add(path)
    return sorted(paths)


def tracked_input(root, path):
    source = root / path
    if not source.is_file() or source.resolve() != root.resolve() / path:
        raise ValueError("Tracked input is missing or is a symlink")
    return source


def solution_metadata(raw):
    root = xml(raw)
    manifest = root.find("./SolutionManifest")
    if manifest is None:
        raise ValueError("SolutionManifest missing")
    name = (manifest.findtext("UniqueName") or "").strip()
    version = (manifest.findtext("Version") or "").strip()
    mode = (manifest.findtext("Managed") or "").strip()
    components_section = manifest.find("./RootComponents")
    if components_section is None:
        raise ValueError("RootComponents missing")
    components = sorted(tuple(sorted(item.attrib.items())) for item in components_section.findall("RootComponent"))
    dependencies = manifest.findall("./MissingDependencies/MissingDependency")
    if not name or not version or mode not in {"0", "1", "2"}:
        raise ValueError("Incomplete solution identity or package type")
    return name, version, mode, components, len(dependencies)


def run_pac(args, log):
    with log.open("wb") as output:
        result = subprocess.run(args, stdout=output, stderr=subprocess.STDOUT, timeout=180, check=False)
    if result.returncode:
        raise ValueError("PAC returned a nonzero status; see the corresponding PAC log")


def component_paths(folder):
    components = {}
    for file in folder.rglob("*"):
        if not file.is_file() or (file.parent == folder and file.stem.casefold() in SOLUTION_DOCUMENT_NAMES):
            continue
        relative = file.relative_to(folder).as_posix().casefold()
        # PAC drops this optional file when the source declares no relationships.
        if relative == "other/relationships.xml":
            data = xml(read_small(file))
            if data.tag == "EntityRelationships" and not data.attrib and not len(data) and not (data.text or "").strip():
                continue
        if relative in components or file.is_symlink():
            raise ValueError("Duplicate or symlinked component path")
        components[relative] = file
    return components


def tree_components(folder):
    return set(component_paths(folder))


def solution_manifest_shape(shape):
    # The existing solution_metadata check treats the root list as unordered.
    # Absence and an attribute-free empty MissingDependencies both declare zero.
    if shape[0] != "ImportExportXml":
        raise ValueError("Unexpected solution XML root")
    children = []
    for child in shape[4]:
        if child[0] == "SolutionManifest":
            fields = []
            for field in child[4]:
                if field[0] == "RootComponents":
                    field = (*field[:4], tuple(sorted(field[4], key=repr)))
                if field == ("MissingDependencies", (), None, None, ()):
                    continue
                fields.append(field)
            child = (*child[:4], tuple(fields))
        children.append(child)
    return (*shape[:4], tuple(children))


def xml_difference(left, right, path=""):
    # Structural location only: never expose changed text or attribute values.
    if left[0] != right[0]:
        return path + " (child tag/order)"
    path += "/" + left[0]
    for index, label in ((1, "attributes"), (2, "text"), (3, "tail")):
        if left[index] != right[index]:
            return path + " (" + label + ")"
    for a, b in zip(left[4], right[4]):
        if a != b:
            return xml_difference(a, b, path)
    return path + " (child count)"


def compare_component_contents(root, stage, unpack):
    left, right = component_paths(stage), component_paths(unpack)
    if left.keys() != right.keys():
        raise ValueError("PAC round trip changed the component file inventory")
    # Reuse Costing's qualified comparison, not a second XML normalizer.
    helper = tracked_input(root, Path("modules/careops-costing/powerplatform/scripts/compare_solution_packages.py"))
    xml_shape = runpy.run_path(str(helper)).get("xml_shape")
    if not callable(xml_shape):
        raise ValueError("Qualified XML comparator unavailable")

    def payload(name, path):
        if name.endswith(".xml"):
            shape = xml_shape(read_small(path))
            return solution_manifest_shape(shape) if name == "other/solution.xml" else shape
        if name.endswith(".json"):
            return json.dumps(load_json(path), sort_keys=True, allow_nan=False)
        return read_small(path)

    for name in sorted(left):
        before, after = payload(name, left[name]), payload(name, right[name])
        if before != after:
            detail = ": " + xml_difference(before, after) if name == "other/solution.xml" else ""
            raise ValueError("PAC round trip changed component content: " + name + detail)


def validate_solution_roots(roots, profiles):
    if (not isinstance(profiles, dict) or not profiles
            or len(roots) != len(profiles) or set(profiles) != {folder.as_posix() for folder in roots}
            or any(not isinstance(profile, dict) or set(profile) != {"mode", "scaffold"}
                   or profile["mode"] not in ("0", "1", "2")
                   or type(profile["scaffold"]) is not bool for profile in profiles.values())):
        raise ValueError("Tracked solution roots differ from reviewed ALM profiles")


def expected_package_ids(number, mode, require_managed):
    prefix = f"solution-{number:03d}"
    if mode == "2":
        return [prefix + "_managed"] if require_managed else [prefix, prefix + "_managed"]
    return [] if require_managed and mode == "0" else [prefix]


def pack_solution(root, folder, paths, output, number, pac, require_managed, findings, profile):
    stage = output / "source" / str(number)
    for path in paths:
        if not path.is_relative_to(folder):
            continue
        destination = stage / path.relative_to(folder)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(tracked_input(root, path), destination)
    # The Improvement source stores flow metadata in the solution and materializes
    # its two WDL definitions with the existing offline packer.
    improvement = Path("modules/careops-improvement/platform/solution/src")
    if folder == improvement:
        builder = root / "modules/careops-improvement/tools/build_flows.py"
        run_pac([sys.executable, "-B", str(builder), "--solution-workflows", str(stage / "Workflows")],
                output / "logs" / f"{number}-improvement.log")

    original = solution_metadata(read_small(stage / "Other/Solution.xml"))
    xml(read_small(stage / "Other/Customizations.xml"))
    name, version, mode, components, missing = original
    if mode != profile["mode"] or bool(components) == profile["scaffold"]:
        raise ValueError("Solution package mode or scaffold classification changed")
    if len(components) != len(set(components)):
        raise ValueError("Duplicate solution root components")
    if missing:
        add(findings, STRUCTURE, "High", "solution-dependencies", folder,
            f"Export declares {missing} missing dependencies.")
    if require_managed and mode == "0":
        add(findings, STRUCTURE, "High", "unmanaged-release", folder,
            "A managed release was requested, and only an unmanaged source edition is present.")
    if profile["scaffold"]:
        add(findings, STRUCTURE, "Informational", "empty-solution", folder,
            "Reviewed empty scaffold; not a deployable solution.")

    package_type = {"0": "Unmanaged", "1": "Managed", "2": "Both"}[mode]
    out_zip = output / "roundtrip-packages" / f"solution-{number:03d}.zip"
    unpack = output / "unpacked" / str(number)
    run_pac([pac, "solution", "pack", "--folder", str(stage), "--zipfile", str(out_zip),
             "--packagetype", package_type], output / "logs" / f"{number}-pack.log")
    variants = [(out_zip, "0"), (out_zip.with_stem(out_zip.stem + "_managed"), "1")] if mode == "2" else [(out_zip, mode)]
    for archive, expected in variants:
        with ZipFile(archive) as zipped:
            entry, = (entry for entry in zipped.infolist() if entry.filename.casefold() == "solution.xml")
            if entry.file_size > MAX_INPUT:
                raise ValueError("Packed manifest exceeds the inspection limit")
            actual = solution_metadata(zipped.read(entry))
        if actual != (name, version, expected, components, missing):
            raise ValueError("Packed solution mode, components or dependencies changed")
    run_pac([pac, "solution", "unpack", "--folder", str(unpack), "--zipfile", str(out_zip),
             "--packagetype", package_type], output / "logs" / f"{number}-unpack.log")
    if solution_metadata(read_small(unpack / "Other/Solution.xml")) != original:
        raise ValueError("Round-trip solution manifest changed")
    xml(read_small(unpack / "Other/Customizations.xml"))
    compare_component_contents(root, stage, unpack)
    eligible = [(archive, expected) for archive, expected in variants if not require_managed or expected == "1"]
    for archive, _ in eligible:
        shutil.copyfile(archive, output / "packs" / archive.name)
    return [{"id": archive.stem, "solution": name, "source": folder.as_posix(),
             "type": "Managed" if expected == "1" else "Unmanaged", "version": version,
             "componentCount": len(components), "scaffold": profile["scaffold"]}
            for archive, expected in eligible], unpack


def verify_release_digest(archive, expected):
    if not DIGEST_PATTERN.fullmatch(expected) or archive.is_symlink() or not archive.is_file():
        raise ValueError("Invalid package digest evidence")
    with archive.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError("Package digest mismatch")


def package_release_receipt(root, archive, package, source_commit, created_epoch, sbom_path):
    """Inventory the actual already-built ZIP; no export, repack or publication."""
    helper = tracked_input(root, Path("portfolio-scripts/artifact_sbom.py"))
    build = runpy.run_path(str(helper)).get("build")
    if not callable(build):
        raise ValueError("Qualified artifact inventory unavailable")
    document = build(archive, package["id"], source_commit, created_epoch)
    with ZipFile(archive) as zipped:
        entry, = (entry for entry in zipped.infolist() if entry.filename.casefold() == "solution.xml")
        if entry.file_size > MAX_INPUT:
            raise ValueError("Packed manifest exceeds the inspection limit")
        name, version, mode, components, missing = solution_metadata(zipped.read(entry))
    if (archive.stem != package["id"] or name != package["solution"] or version != package["version"]
            or not VERSION_PATTERN.fullmatch(version)
            or mode != {"Managed": "1", "Unmanaged": "0"}.get(package["type"])
            or len(components) != package["componentCount"] or bool(components) == package["scaffold"]
            or missing):
        raise ValueError("Package identity or component metadata mismatch")
    try:
        sbom_package, = document["packages"]
        checksum, = sbom_package["checksums"]
        digest = checksum["checksumValue"]
        files = document["files"]
        if (checksum["algorithm"] != "SHA256" or not isinstance(digest, str)
                or not isinstance(files, list) or not files):
            raise ValueError("Invalid artifact inventory")
    except (KeyError, IndexError, TypeError, ValueError) as error:
        raise ValueError("Incomplete artifact inventory evidence") from error
    verify_release_digest(archive, digest)
    write_json(sbom_path, document)
    with sbom_path.open("rb") as stream:
        sbom_digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return {"sourceCommit": source_commit, "createdEpoch": created_epoch,
            "sha256": digest, "sbomSha256": sbom_digest, "fileCount": len(document["files"])}


def declared_localized_text(node, field):
    element = node.find(field)
    if element is None:
        return None
    labels = {}
    for label in element.findall("label"):
        language = label.get("languagecode")
        description = label.get("description")
        if (not language or not language.isdecimal() or description is None
                or language in labels):
            raise ValueError("Invalid localized settings declaration")
        labels[language] = description
    return {"Default": element.get("default", ""), "ByLcid": labels}


def declared_variable_metadata(node):
    # Source metadata is not a deployment binding. Default values remain empty.
    if (node.findtext("defaultvalue") or ""):
        raise ValueError("Environment-variable source contains a nonempty default")
    kind = node.findtext("type")
    required = node.findtext("isrequired")
    if kind is not None and not kind.isdecimal():
        raise ValueError("Invalid variable type declaration")
    if required not in (None, "0", "1"):
        raise ValueError("Invalid variable required declaration")
    return {"Name": declared_localized_text(node, "displayname"),
            "Description": declared_localized_text(node, "description"),
            "TypeId": int(kind) if kind is not None else None,
            "IsRequired": required == "1" if required is not None else None}


def settings_expectations(archive):
    """Read declared logical identities from the actual qualified archive."""
    variables, references = {}, {}
    with ZipFile(archive) as zipped:
        for entry in zipped.infolist():
            name = entry.filename.removeprefix("./").casefold()
            if not (name == "customizations.xml" or
                    (name.endswith(".xml") and name.startswith(("environmentvariabledefinitions/", "connectionreferences/")))):
                continue
            if entry.file_size > MAX_INPUT:
                raise ValueError("Settings declaration exceeds inspection limit")
            document = xml(zipped.read(entry))
            for tag, attribute, target in (
                    ("environmentvariabledefinition", "schemaname", variables),
                    ("connectionreference", "connectionreferencelogicalname", references)):
                for node in document.iter(tag):
                    identity = node.get(attribute)
                    if not identity or not re.fullmatch(r"[A-Za-z0-9_]+", identity):
                        raise ValueError("Invalid settings declaration identity")
                    key = identity.casefold()
                    value = ((node.findtext("connectorid") or "").strip() if tag == "connectionreference"
                             else declared_variable_metadata(node))
                    if tag == "connectionreference" and not re.fullmatch(
                            r"/providers/Microsoft\.PowerApps/apis/[A-Za-z0-9_]+", value, re.I):
                        raise ValueError("Unsupported connector declaration")
                    if key in target and target[key] != value:
                        raise ValueError("Conflicting settings declarations")
                    target[key] = value
    return variables, references


def unique_json_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate settings property")
        result[key] = value
    return result


def validate_neutral_settings(raw, expected):
    settings = json.loads(raw, object_pairs_hook=unique_json_object)
    required = {"EnvironmentVariables", "ConnectionReferences"}
    if (not isinstance(settings, dict) or not required.issubset(settings)
            or set(settings) - required - {"CopilotAgents"}
            or settings.get("CopilotAgents", []) != []):
        raise ValueError("Unsupported deployment settings schema")
    variables, references = expected
    for group, identity, binding, declared, fields in (
            ("EnvironmentVariables", "SchemaName", "Value", variables, {"SchemaName", "Value"}),
            ("ConnectionReferences", "LogicalName", "ConnectionId", references,
             {"LogicalName", "ConnectionId", "ConnectorId"})):
        items = settings[group]
        if not isinstance(items, list):
            raise ValueError("Invalid deployment settings collection")
        seen = set()
        for item in items:
            if not isinstance(item, dict):
                raise ValueError(group + " setting is not an object")
            optional = ({"DefaultValue", "Name", "Description", "TypeId", "IsRequired"}
                        if group == "EnvironmentVariables" else set())
            if not fields.issubset(item) or set(item) - fields - optional:
                missing = ",".join(sorted(fields - set(item))) or "none"
                extra = len(set(item) - fields - optional)
                raise ValueError(f"{group} setting fields differ: missing={missing}; extra_count={extra}")
            if not isinstance(item[identity], str) or not item[identity]:
                raise ValueError(group + " identity is missing or has an unsupported type")
            if item[binding] not in (None, ""):
                raise ValueError(group + " binding is not empty or has an unsupported type")
            key = item[identity].casefold()
            if key in seen or key not in declared:
                raise ValueError("Duplicate or undeclared deployment setting")
            if group == "ConnectionReferences" and item["ConnectorId"] != declared[key]:
                raise ValueError("Connector declaration mismatch")
            if group == "EnvironmentVariables":
                if item.get("DefaultValue") not in (None, ""):
                    raise ValueError("EnvironmentVariables default is not empty")
                metadata = declared[key]
                for field in ("Name", "Description", "TypeId", "IsRequired"):
                    if field not in item:
                        continue
                    expected_value = metadata.get(field) if isinstance(metadata, dict) else None
                    actual_value = item[field]
                    if (type(actual_value) is not type(expected_value) or actual_value != expected_value):
                        raise ValueError("EnvironmentVariables declared metadata mismatch: " + field)
            seen.add(key)
        if seen != set(declared):
            raise ValueError("Missing declared deployment settings")
    return {"environmentVariables": len(variables), "connectionReferences": len(references)}


def generate_package_settings(pac, archive, destination, log):
    expected = settings_expectations(archive)
    if destination.exists() or destination.is_symlink():
        raise ValueError("Preserve existing settings evidence")
    with tempfile.TemporaryDirectory(prefix="neutral-settings-", dir=destination.parent) as temporary:
        candidate = Path(temporary) / "settings.json"
        run_pac([pac, "solution", "create-settings", "--solution-zip", str(archive),
                 "--settings-file", str(candidate)], log)
        if candidate.is_symlink() or not candidate.is_file():
            raise ValueError("Generated settings file unavailable")
        raw = read_small(candidate)
        counts = validate_neutral_settings(raw, expected)
        with destination.open("xb") as stream:
            stream.write(raw)
    return {"status": "qualified", "sha256": hashlib.sha256(raw).hexdigest(), **counts}


def validate_release_receipt(package, source_commit):
    receipt = package.get("release")
    if (not isinstance(receipt, dict)
            or set(receipt) != {"sourceCommit", "createdEpoch", "sha256", "sbomSha256", "fileCount", "settings"}
            or receipt["sourceCommit"] != source_commit
            or type(receipt["createdEpoch"]) is not int or receipt["createdEpoch"] < 0
            or type(receipt["fileCount"]) is not int or receipt["fileCount"] < 1
            or any(not isinstance(receipt[key], str) or not DIGEST_PATTERN.fullmatch(receipt[key])
                   for key in ("sha256", "sbomSha256"))
            or not isinstance(package.get("version"), str) or not VERSION_PATTERN.fullmatch(package["version"])
            or package.get("type") not in ("Managed", "Unmanaged")
            or not isinstance(package.get("solution"), str) or not package["solution"]
            or type(package.get("componentCount")) is not int or package["componentCount"] < 0
            or type(package.get("scaffold")) is not bool
            or package["scaffold"] != (package["componentCount"] == 0)):
        raise ValueError("Incomplete or unbound package release evidence")
    settings = receipt["settings"]
    if (not isinstance(settings, dict)
            or set(settings) != {"status", "sha256", "environmentVariables", "connectionReferences"}
            or any(type(settings[key]) is not int or settings[key] < 0
                   for key in ("environmentVariables", "connectionReferences"))):
        raise ValueError("Invalid deployment settings evidence")
    if package["scaffold"]:
        if (settings["status"] != "not-applicable-scaffold" or settings["sha256"] is not None
                or settings["environmentVariables"] or settings["connectionReferences"]):
            raise ValueError("Scaffold settings evidence is not deployable")
    elif (settings["status"] != "qualified" or not isinstance(settings["sha256"], str)
          or not DIGEST_PATTERN.fullmatch(settings["sha256"])):
        raise ValueError("Qualified neutral settings evidence is required")


def flow_definition(document):
    if not isinstance(document, dict):
        return None, {}
    properties = document.get("properties", document)
    if not isinstance(properties, dict):
        return None, {}
    definition = properties.get("definition", properties)
    if isinstance(definition, dict) and isinstance(definition.get("triggers"), dict) and (
        "actions" in definition or "definition" in properties
    ):
        return definition, properties
    return None, {}


def mode_key(value):
    return re.sub(r"[^a-z0-9]", "", value.casefold()) if isinstance(value, str) else ""


def inspect_flow(document, file, findings):
    definition, properties = flow_definition(document)
    if definition is None:
        return False
    secured = {"tenant", "tenantonly", "specificusers", "tenantusers", "user", "usersinmytenant",
               "anyuserinmytenant", "specificusersinmytenant", "oauth", "oauth2", "activedirectoryoauth",
               "aad", "activedirectory"}
    for trigger in definition["triggers"].values():
        if not isinstance(trigger, dict) or mode_key(trigger.get("type")) != "request" or mode_key(trigger.get("kind")) != "http":
            continue
        inputs = trigger.get("inputs", {})
        inputs = inputs if isinstance(inputs, dict) else {}
        auth = trigger.get("authentication", inputs.get("authentication"))
        if isinstance(auth, dict):
            auth = auth.get("type")
        declared = next((item for item in (trigger.get("triggerAuthenticationType"),
                                          inputs.get("triggerAuthenticationType"), auth) if item is not None), None)
        mode = mode_key(declared)
        if mode not in secured:
            anonymous = mode in {"any", "anyone", "anonymous", "none", "unauthenticated"}
            add(findings, GOVERNANCE, "Critical" if anonymous else "High",
                "public-http-trigger" if anonymous else "unverified-http-trigger", file,
                "HTTP request trigger explicitly allows anonymous callers." if anonymous else
                "HTTP request trigger lacks a recognized tenant or user authentication mode in source.")

    references = properties.get("connectionReferences", {})
    if not isinstance(references, dict):
        add(findings, GOVERNANCE, "High", "invalid-connection-refs", file, "Connection references must be an object.")
        references = {}
    for ref in references.values():
        if not isinstance(ref, dict):
            add(findings, GOVERNANCE, "High", "invalid-connection-ref", file, "Connection reference has invalid metadata.")
            continue
        logical = ref.get("connectionReferenceLogicalName") or ref.get("logicalName")
        parameterized = isinstance(ref.get("connectionName"), str) and PLACEHOLDER.fullmatch(ref["connectionName"])
        if not logical and not parameterized and mode_key(ref.get("source")) != "invoker":
            add(findings, GOVERNANCE, "Medium", "missing-logical-reference", file, "Connector binding has no logical connection reference.")
    for node in objects({"definition": definition, "references": references}):
        for key in ("connectionId", "connectionName"):
            value = node.get(key)
            if not isinstance(value, str) or PLACEHOLDER.fullmatch(value):
                continue
            if "/connections/" in value.casefold() or UUID_LITERAL.search(value):
                add(findings, GOVERNANCE, "High", "hardcoded-connection-instance", file,
                    "Connector binding names a deployment-specific connection instance.")
        host = node.get("host")
        if isinstance(host, dict):
            for key in ("connectionReferenceName", "connectionName"):
                alias = host.get(key)
                if isinstance(alias, str) and not PLACEHOLDER.fullmatch(alias) and (
                    key == "connectionReferenceName" or alias.startswith("shared_")
                ) and alias not in references:
                    add(findings, GOVERNANCE, "Medium", "unresolved-connection-reference", file,
                        "A connector action or trigger names a reference absent from source.")
    return True


def inspect_role(raw, file, findings):
    role = xml(raw)
    for privilege in (node for node in role.iter() if node.tag.rsplit("}", 1)[-1] == "RolePrivilege"):
        scope = mode_key(privilege.get("level") or privilege.get("depth") or privilege.get("Level"))
        name = (privilege.get("name") or privilege.get("Name") or "").casefold()
        if scope not in {"global", "organization", "organisation"}:
            continue
        if name.startswith(("prvdelete", "prvassign", "prvshare", "prvactonbehalfofanotheruser")):
            add(findings, GOVERNANCE, "High", "global-sensitive-privilege", file,
                "Role grants organisation-wide delete, assign, share or delegated privileges.")
        elif name.startswith(("prvwrite", "prvcreate", "prvappend", "prvread")):
            add(findings, GOVERNANCE, "Medium", "global-data-privilege", file,
                "Role grants organisation-wide data access; check its business necessity.")


def canvas_file(path):
    name = path.name.casefold()
    return name.endswith((".pa.yaml", ".fx.yaml"))


def formula_properties(document):
    for node in objects(document):
        for prop, value in node.items():
            if isinstance(value, str) and value.lstrip().startswith("="):
                yield prop, value.lstrip()[1:]


def inspect_canvas(files, label, findings):
    import yaml

    controls = 0
    seen_app = False
    error_handler = False
    start_collects = 0
    for path in files:
        raw = read_small(path)
        try:
            document = json.loads(raw) if path.suffix.casefold() == ".json" else yaml.safe_load(raw)
        except yaml.YAMLError:
            raise ValueError("Invalid Canvas YAML") from None
        app_file = path.name.casefold() in {"app.pa.yaml", "app.fx.yaml", "app.json"}
        seen_app |= app_file
        controls += sum("Control" in node or "$Control" in node or any(
            re.search(r" As [A-Za-z_][\w.]*$", key) for key in node if isinstance(key, str)
        ) for node in objects(document))
        for prop, formula in formula_properties(document):
            unquoted = QUOTED.sub('""', formula)
            if app_file and prop == "OnError" and formula.strip():
                error_handler = True
            if app_file and prop == "OnStart":
                start_collects += len(COLLECT.findall(unquoted))
            if URL_LITERAL.search(formula) or UUID_LITERAL.search(formula):
                add(findings, CANVAS, "Medium", "hardcoded-power-fx-literal", label,
                    "A Power Fx formula contains a literal URL or GUID.")
            if QUERY.search(unquoted) and DELEGATION.search(unquoted):
                add(findings, CANVAS, "Medium", "delegation-risk", label,
                    "A formula combines a query with a locally evaluated Power Fx operation.")
    if not seen_app or not error_handler:
        add(findings, CANVAS, "Medium", "app-onerror", label, "App.OnError is absent or empty.")
    if controls > 500:
        add(findings, CANVAS, "Medium", "canvas-control-count", label, f"App has {controls} controls; limit is 500.")
    if start_collects > 5:
        add(findings, CANVAS, "Medium", "onstart-collect-count", label, f"App.OnStart has {start_collects} collection calls; limit is 5.")


def inspect_connector(document, file, findings):
    if not isinstance(document, dict) or document.get("swagger") != "2.0":
        add(findings, CONNECTORS, "High", "connector-openapi-version", file, "Power Platform custom connectors require a Swagger 2.0 definition.")
        return
    info = document.get("info") or {}
    if not isinstance(info, dict) or not all(info.get(field) for field in ("title", "description", "version")):
        add(findings, CONNECTORS, "Medium", "connector-info", file, "Supply a title, description and version.")
    host = document.get("host")
    schemes = document.get("schemes")
    if not isinstance(host, str) or not host or "/" in host or schemes != ["https"]:
        add(findings, CONNECTORS, "High", "connector-https", file, "Declare a hostname and HTTPS exclusively.")
    for item in objects(document):
        ref = item.get("$ref")
        if isinstance(ref, str) and not ref.startswith("#/"):
            add(findings, CONNECTORS, "High", "connector-external-ref", file, "Resolve external OpenAPI references before packaging.")
    paths = document.get("paths")
    if not isinstance(paths, dict) or not paths:
        add(findings, CONNECTORS, "High", "connector-paths", file, "Define at least one API path.")
        return
    ids = set()
    operations = 0
    for path, item in paths.items():
        if not path.startswith("/") or not isinstance(item, dict):
            add(findings, CONNECTORS, "High", "connector-path-shape", file, "An API path or operation is malformed.")
            continue
        for method in set(item) & {"get", "put", "post", "delete", "patch", "head", "options"}:
            operations += 1
            action = item[method]
            op_id = action.get("operationId") if isinstance(action, dict) else None
            if not isinstance(op_id, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", op_id) or op_id.casefold() in ids:
                add(findings, CONNECTORS, "High", "connector-operation-id", file, "Operation IDs must be unique and use letters, digits or underscores.")
            else:
                ids.add(op_id.casefold())
            if not isinstance(action, dict) or not action.get("responses"):
                add(findings, CONNECTORS, "High", "connector-responses", file, "An operation has no documented responses.")
                continue
            if not action.get("security", document.get("security")):
                add(findings, CONNECTORS, "Medium", "connector-anonymous-operation", file, "An operation declares no authentication requirement.")
    if not operations:
        add(findings, CONNECTORS, "High", "connector-no-operations", file, "No supported HTTP operation was found.")


def source_inspection(args):
    root = args.root.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    if not COMMIT_PATTERN.fullmatch(args.source_commit) or args.created_epoch < 0:
        raise ValueError("An exact source revision and commit timestamp are required")
    for name in ("logs", "packs", "roundtrip-packages", "release"):
        (output / name).mkdir()
    paths = tracked_files(root)
    findings = []
    packages = []
    counts = dict.fromkeys(WEIGHTS, 0)
    tracked = set(paths)
    roots = [p.parent.parent for p in paths if p.parts[-2:] == ("Other", "Solution.xml")]
    counts[STRUCTURE] = len(roots)
    profile_path = Path("portfolio/power-platform-alm.json")
    try:
        if profile_path not in tracked:
            raise ValueError("ALM inventory not tracked")
        profiles = load_json(tracked_input(root, profile_path))["offlineQualification"]
        validate_solution_roots(roots, profiles)
    except (OSError, ValueError, KeyError, TypeError):
        add(findings, STRUCTURE, "High", "solution-inventory", profile_path,
            "Reviewed ALM inventory missing, invalid or inconsistent with tracked roots.")
        roots = []
        profiles = {}
    expected_ids = {}
    unpacked = []
    for number, folder in enumerate(roots, start=1):
        profile = profiles[folder.as_posix()]
        expected_ids.update({package: folder.as_posix()
                             for package in expected_package_ids(number, profile["mode"], args.require_managed)})
        try:
            candidates, unpack = pack_solution(root, folder, paths, output, number, args.pac, args.require_managed, findings, profile)
            for item in candidates:
                item["release"] = package_release_receipt(
                    root, output / "packs" / (item["id"] + ".zip"), item,
                    args.source_commit, args.created_epoch,
                    output / "release" / (item["id"] + ".spdx.json"))
                if item["scaffold"]:
                    item["release"]["settings"] = {
                        "status": "not-applicable-scaffold", "sha256": None,
                        "environmentVariables": 0, "connectionReferences": 0}
                else:
                    item["release"]["settings"] = generate_package_settings(
                        args.pac, output / "packs" / (item["id"] + ".zip"),
                        output / "release" / (item["id"] + ".settings.json"),
                        output / "logs" / (item["id"] + "-settings.log"))
                validate_release_receipt(item, args.source_commit)
            packages.extend(candidates)
            unpacked.append((folder, unpack))
        except (OSError, ValueError, AssertionError, KeyError, ImportError, subprocess.SubprocessError, SyntaxError, BadZipFile) as error:
            add(findings, STRUCTURE, "High", "solution-round-trip", folder,
                str(error) if type(error) is ValueError else "Solution could not be parsed, packed or unpacked.")

    # The repository also contains WDL source outside the unpacked solution trees.
    # Keeping relative labels prevents duplicate findings for round-tripped files.
    sources = {path: root / path for path in paths}
    for folder, unpack in unpacked:
        for file in unpack.rglob("*"):
            if file.is_file():
                sources.setdefault(folder / file.relative_to(unpack), file)
    apps = {}
    native_apps = []
    for path, local in sorted(sources.items()):
        name = path.name.casefold()
        folders = {part.casefold() for part in path.parts[:-1]}
        connector = name.endswith(".swagger.json")
        role = name.endswith(".xml") and "roles" in folders
        flow = path.suffix.casefold() == ".json" and (name.endswith(".definition.json") or name.endswith(".flow.json") or
                  bool(folders & {"flows", "workflows"}))
        if not (connector or role or flow or canvas_file(path) or name.endswith(".msapp")):
            continue
        if connector:
            counts[CONNECTORS] += 1
        if role:
            counts[GOVERNANCE] += 1
        check = CONNECTORS if connector else GOVERNANCE if role or flow else CANVAS
        try:
            if path in tracked:
                tracked_input(root, path)
            if connector:
                inspect_connector(load_json(local), path, findings)
            elif role:
                inspect_role(read_small(local), path, findings)
            elif flow:
                counts[GOVERNANCE] += int(inspect_flow(load_json(local), path, findings))
            elif canvas_file(path):
                app = next((parent for parent in path.parents if parent.name.casefold() == "src"), path.parent)
                apps.setdefault(app, []).append(local)
            else:
                native_apps.append((path, local))
        except (OSError, ValueError, SyntaxError, RecursionError):
            add(findings, check, "High", "unreadable-source", path, "Source could not be safely parsed.")

    for number, (path, local) in enumerate(native_apps, start=1):
        counts[CANVAS] += 1
        dest = output / "canvas" / str(number)
        try:
            run_pac([args.pac, "canvas", "unpack", "--msapp", str(local), "--sources", str(dest),
                     "--layout", "SourceCode"], output / "logs" / f"canvas-{number}.log")
            files = sorted(p for p in dest.rglob("*") if p.is_file() and canvas_file(p))
            if not files:
                files = sorted(p for p in dest.rglob("*.json") if p.name.casefold() == "app.json" or "Controls" in p.parts)
            if not files:
                raise ValueError("No readable Canvas source was extracted")
            inspect_canvas(files, path, findings)
        except (OSError, ValueError, subprocess.SubprocessError, RecursionError) as error:
            add(findings, CANVAS, "High", "canvas-unpack", path,
                str(error) if type(error) is ValueError else "Canvas package could not be unpacked and inspected.")
    for app, files in sorted(apps.items()):
        counts[CANVAS] += 1
        try:
            inspect_canvas(sorted(files), app, findings)
        except (OSError, ValueError, RecursionError):
            add(findings, CANVAS, "High", "canvas-source", app, "Canvas source could not be safely parsed.")
    if len(packages) > 256:
        add(findings, STRUCTURE, "High", "too-many-checker-packages", ".", "The selected package set exceeds the GitHub job matrix limit.")
    findings = sorted(set(findings), key=lambda row: (row.check, row.file, row.rule, row.detail))
    evidence = {"counts": counts, "packages": packages, "expectedPackageSources": expected_ids,
                "sourceCommit": args.source_commit, "findings": [asdict(row) for row in findings]}
    write_json(output / "source.json", evidence)
    allowed = (complete_source_packages(evidence) and len(packages) <= 256
               and not any(row.severity in BLOCKING for row in findings))
    matrix = {"include": [{"package": item["id"], "digest": item["release"]["sha256"],
                           "sourceCommit": item["release"]["sourceCommit"]} for item in packages] if allowed else []}
    github_output({"packages-ready": json.dumps(allowed), "matrix": json.dumps(matrix, separators=(",", ":"))})
    print(f"Inspected {counts[STRUCTURE]} solution roots and prepared {len(packages)} package variants.")
    print(f"Local findings {len(findings)}; evidence {output / 'source.json'}")


def sarif_severity(result, rule):
    labels = {value.casefold(): value for value in PENALTIES}
    for record in (result, rule):
        properties = {key.casefold(): value for key, value in record.get("properties", {}).items()}
        for key in ("problem.severity", "severity", "issueseverity", "issuelevel", "level"):
            label = labels.get(str(properties.get(key, "")).casefold())
            if label:
                return label
        numeric = properties.get("security-severity")
        if numeric is not None:
            score = float(numeric)
            if not 0 <= score <= 10:
                raise ValueError("Invalid SARIF security severity")
            return "Critical" if score >= 9 else "High" if score >= 7 else "Medium" if score >= 4 else "Low"
    level = result.get("level", (rule.get("defaultConfiguration") or {}).get("level", "warning"))
    return {"error": "High", "warning": "Medium", "note": "Low", "none": "Informational",
            "critical": "Critical", "high": "High"}[level.casefold()]


def sarif_documents(folder):
    for path in sorted(folder.rglob("*")):
        if path.is_symlink() or not path.is_file():
            continue
        if path.suffix.casefold() == ".sarif":
            yield load_json(path)
        elif path.suffix.casefold() == ".zip":
            with ZipFile(path) as package:
                for entry in package.infolist():
                    if not entry.is_dir() and PurePosixPath(entry.filename).suffix.casefold() == ".sarif":
                        if entry.file_size > MAX_INPUT:
                            raise ValueError("SARIF archive member exceeds the inspection limit")
                        yield json.loads(package.read(entry))


def inspect_checker(package, sarif_root, findings):
    package_id = package["id"]
    if not ID_PATTERN.fullmatch(package_id):
        raise ValueError("Invalid package ID")
    groups = []
    issues = []
    for document in sarif_documents(sarif_root / ("frontier-checker-" + package_id)):
        if document.get("version") != "2.1.0" or not document.get("runs"):
            raise ValueError("Expected complete SARIF 2.1.0 runs")
        for run in document["runs"]:
            driver = run["tool"]["driver"]
            rules = {rule["id"]: rule for rule in driver.get("rules", [])}
            if not driver.get("name") or any(
                call.get("executionSuccessful") is False for call in run.get("invocations", [])
            ):
                raise ValueError("Checker did not complete the scan")
            for result in run.get("results", []):
                rule_id = result.get("ruleId") or "checker-finding"
                rule = rules.get(rule_id, {})
                if not rule and type(result.get("ruleIndex")) is int:
                    rule = driver.get("rules", [])[result["ruleIndex"]]
                add(issues, CHECKER, sarif_severity(result, rule), rule_id, package["source"],
                    "See the original Checker SARIF for the affected component.")
            run["automationDetails"] = {"id": f"frontier-checker/{package_id}/{len(groups)}/"}
            groups.append(run)
    findings.extend(issues)
    return groups


def github_output(values):
    if os.getenv("GITHUB_OUTPUT"):
        with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as output:
            for key, value in values.items():
                output.write(f"{key}={value}\n")


def complete_source_packages(evidence):
    packages = evidence.get("packages", [])
    expected = evidence.get("expectedPackageSources", {})
    roots = evidence.get("counts", {}).get(STRUCTURE, 0)
    actual = {item["id"]: item["source"] for item in packages}
    return (roots > 0 and bool(expected) and len(actual) == len(packages)
            and actual == expected and len(set(actual.values())) == roots)


def verify_release_bundle(root, bundle, package_id, expected_revision, stage):
    """Verify an offline handoff against a separately established source revision."""
    if stage not in ("dev", "test", "prod") or not ID_PATTERN.fullmatch(package_id):
        raise ValueError("Invalid release package or stage")
    if not COMMIT_PATTERN.fullmatch(expected_revision):
        raise ValueError("An independently established source revision is required")
    evidence = validated_source(tracked_input(bundle, Path("source.json")))
    if evidence["sourceCommit"] != expected_revision:
        raise ValueError("Release source revision mismatch")
    # Refuse incomplete source qualification, including any blocking findings.
    semantic_release_digest(evidence)
    matches = [item for item in evidence["packages"] if item["id"] == package_id]
    if len(matches) != 1:
        raise ValueError("Release package unavailable or ambiguous")
    package = matches[0]
    if package["scaffold"]:
        raise ValueError("An empty scaffold is not a deployment candidate")
    if stage != "dev" and package["type"] != "Managed":
        raise ValueError("Downstream stages require a managed package")
    receipt = package["release"]
    settings = receipt["settings"]
    archive = tracked_input(bundle, Path("packs") / (package_id + ".zip"))
    sbom = tracked_input(bundle, Path("release") / (package_id + ".spdx.json"))
    settings_file = tracked_input(bundle, Path("release") / (package_id + ".settings.json"))
    for file, digest in ((archive, receipt["sha256"]), (sbom, receipt["sbomSha256"]),
                         (settings_file, settings["sha256"])):
        verify_release_digest(file, digest)
    # Reuse the same bounded real-file inventory; compare the stored receipt with
    # an independent rebuild of its metadata, never with a second PAC package.
    with tempfile.TemporaryDirectory(prefix="release-preflight-") as temporary:
        actual = package_release_receipt(root, archive, package, expected_revision,
                                         receipt["createdEpoch"], Path(temporary) / "artifact.spdx.json")
    if actual != {key: value for key, value in receipt.items() if key != "settings"}:
        raise ValueError("Release inventory does not match actual archive")
    counts = validate_neutral_settings(read_small(settings_file), settings_expectations(archive))
    if any(counts[key] != settings[key] for key in counts):
        raise ValueError("Release settings coverage mismatch")
    return {"status": "offline-package-verified", "nativeStatus": "unverified",
            "deploymentAuthorized": False, "packageId": package_id,
            "sourceCommit": expected_revision, "stage": stage, "type": package["type"],
            "externalGates": ["owner-and-target-approval", "private-binding-validation",
                              "dependency-and-layer-readback", "backup-and-recovery-test",
                              "native-smoke-and-flow-state-tests", "delivery-approval"]}


def semantic_release_digest(evidence):
    """Compare independently qualified source semantics, not ZIP byte equality."""
    if (not complete_source_packages(evidence)
            or any(row["severity"] in BLOCKING for row in evidence["findings"])):
        raise ValueError("Candidate comparison requires complete qualified source evidence")
    packages = []
    for package in evidence["packages"]:
        validate_release_receipt(package, evidence["sourceCommit"])
        receipt = package["release"]
        settings = receipt["settings"]
        packages.append({
            **{key: package[key] for key in (
                "id", "source", "solution", "version", "type", "componentCount", "scaffold")},
            "createdEpoch": receipt["createdEpoch"], "fileCount": receipt["fileCount"],
            "settings": {key: settings[key] for key in (
                "status", "environmentVariables", "connectionReferences")},
        })
    projection = {"sourceCommit": evidence["sourceCommit"], "counts": evidence["counts"],
                  "expectedPackageSources": evidence["expectedPackageSources"],
                  "packages": sorted(packages, key=lambda item: item["id"]),
                  "findings": sorted(evidence["findings"], key=lambda item: (
                      item["check"], item["file"], item["rule"], item["severity"], item["detail"]))}
    return hashlib.sha256(json.dumps(projection, sort_keys=True, separators=(",", ":"),
                                    allow_nan=False).encode()).hexdigest()


def scorecard_report(evidence, sarif_root, source_result, checker_result, *, checker_disabled=False):
    findings = [Finding(**item) for item in evidence.get("findings", [])]
    counts = evidence.get("counts", {})
    checker_off = checker_disabled and checker_result == "skipped"
    packages = [] if checker_off else evidence.get("packages", [])
    runs = []
    scanned = 0
    for package in packages:
        try:
            complete = inspect_checker(package, sarif_root, findings)
        except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError, RecursionError, BadZipFile):
            complete = []
            add(findings, CHECKER, "High", "invalid-checker-evidence", package["source"],
                "The package's Checker report was incomplete or invalid.")
        if complete:
            scanned += 1
            runs.extend(complete)

    checks = []
    points = 0
    weights = 0
    passed = True
    for check, weight in WEIGHTS.items():
        severity = Counter(item.severity for item in findings if item.check == check)
        inspected = scanned if check == CHECKER else counts.get(check, 0)
        unavailable = (check == CHECKER and (not packages or scanned != len(packages) or checker_result == "skipped")
                       or check != CHECKER and (source_result != "success" or not counts)
                       or check == STRUCTURE and not complete_source_packages(evidence))
        failed = bool(BLOCKING.intersection(severity)) or (check == CHECKER and checker_result in {"failure", "cancelled"})
        if check == CHECKER and checker_off:
            status, earned = "Not applicable", None
        elif unavailable:
            status, earned = "Unavailable", 0
        elif failed:
            status, earned = "Fail", max(0, 100 - sum(PENALTIES[label] * number for label, number in severity.items()))
        elif not inspected and not severity and check not in {STRUCTURE, CHECKER}:
            status, earned = "Not applicable", None
        else:
            status = "Review" if any(severity.get(label) for label in ("Medium", "Low")) else "Pass"
            earned = max(0, 100 - sum(PENALTIES[label] * number for label, number in severity.items()))
        if earned is not None:
            weights += weight
            points += earned * weight
        passed &= status not in {"Unavailable", "Fail"}
        checks.append({"check": check, "status": status, "inspected": inspected,
                       "counts": {label: severity[label] for label in PENALTIES}})
    readiness = round(points / weights, 1) if weights else 0.0
    return {"score": readiness, "passed": passed, "checks": checks, "expectedPackages": len(packages),
            "scannedPackages": scanned}, findings, runs


def markdown(result):
    lines = ["## Frontier Quality Gate", "", f"**Frontier Readiness Score · {result['score']:.1f}%**",
             "", f"**Gate · {'Pass' if result['passed'] else 'Fail'}**", "",
             "| Check | Status | Inspected | Critical | High | Medium | Low | Info |",
             "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for row in result["checks"]:
        counts = " | ".join(str(row["counts"][label]) for label in PENALTIES)
        lines.append(f"| {row['check']} | {row['status']} | {row['inspected']} | {counts} |")
    checker_status = next(row["status"] for row in result["checks"] if row["check"] == CHECKER)
    coverage = "Disabled" if checker_status == "Not applicable" else f"{result['scannedPackages']}/{result['expectedPackages']} packages"
    lines.extend(["", f"Solution Checker coverage · {coverage}.", ""])
    return "\n".join(lines)


def validated_source(path):
    evidence = load_json(path)
    if (set(evidence) != {"counts", "packages", "expectedPackageSources", "sourceCommit", "findings"}
            or set(evidence["counts"]) != set(WEIGHTS)
            or not isinstance(evidence["sourceCommit"], str)
            or not COMMIT_PATTERN.fullmatch(evidence["sourceCommit"])):
        raise ValueError("Invalid local evidence")
    if any(type(number) is not int or number < 0 for number in evidence["counts"].values()):
        raise ValueError("Invalid local check counts")
    ids = [item["id"] for item in evidence["packages"]]
    expected = evidence["expectedPackageSources"]
    if (not isinstance(expected, dict) or len(ids) != len(set(ids))
            or any(not ID_PATTERN.fullmatch(package) for package in ids + list(expected))
            or any(not isinstance(source, str) or not source for source in expected.values())
            or any(not isinstance(item["source"], str) or not item["source"] for item in evidence["packages"])):
        raise ValueError("Invalid analysis package inventory")
    for package in evidence["packages"]:
        validate_release_receipt(package, evidence["sourceCommit"])
    for row in evidence["findings"]:
        finding = Finding(**row)
        if finding.severity not in PENALTIES or finding.check not in WEIGHTS or finding.check == CHECKER:
            raise ValueError("Invalid local finding")
    return evidence


def evaluate(args):
    try:
        evidence = validated_source(args.source)
    except (OSError, KeyError, AttributeError, TypeError, ValueError):
        evidence = {}
    result, findings, runs = scorecard_report(
        evidence, args.sarif_dir, args.source_result, args.checker_result,
        checker_disabled=args.checker_disabled,
    )
    args.output.mkdir(parents=True, exist_ok=False)
    write_json(args.output / "scorecard.json", result)
    write_json(args.output / "findings.json", [asdict(row) for row in findings])
    summary = markdown(result)
    (args.output / "summary.md").write_text(summary, encoding="utf-8")
    if runs:
        write_json(args.output / "solution-checker.sarif", {
            "$schema": "https://json.schemastore.org/sarif-2.1.0.json", "version": "2.1.0", "runs": runs
        })
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8") as output:
            output.write(summary)
    github_output({"passed": json.dumps(result["passed"]), "sarif": json.dumps(bool(runs))})
    print(summary)


def main():
    if sys.version_info[:3] != (3, 15, 1) or sys.prefix == sys.base_prefix:
        raise SystemExit("Use the repository-local Python 3.15.1 virtual environment.")
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    inspect = sub.add_parser("inspect", help="Pack, unpack and inspect tracked source without tenant credentials")
    inspect.add_argument("--root", type=Path, default=Path("."))
    inspect.add_argument("--output", type=Path, required=True)
    inspect.add_argument("--source-commit", required=True, help="Verified checkout revision")
    inspect.add_argument("--created-epoch", type=int, required=True, help="Commit timestamp")
    inspect.add_argument("--pac", default="pac", help="Qualified PAC CLI executable")
    inspect.add_argument("--require-managed", action="store_true", help="Require a managed release variant for each solution")
    verify = sub.add_parser("verify-release", help="Verify a private offline release handoff; never deploy")
    verify.add_argument("--root", type=Path, default=Path("."))
    verify.add_argument("--bundle", type=Path, required=True)
    verify.add_argument("--package-id", required=True)
    verify.add_argument("--expected-source-commit", required=True)
    verify.add_argument("--stage", choices=("dev", "test", "prod"), required=True)
    parity = sub.add_parser("parity", help="Digest complete offline release semantics")
    parity.add_argument("--source", type=Path, required=True)
    score = sub.add_parser("score", help="Evaluate local findings and Microsoft Checker artifacts")
    score.add_argument("--source", type=Path, required=True)
    score.add_argument("--sarif-dir", type=Path, required=True)
    score.add_argument("--output", type=Path, required=True)
    states = ("success", "failure", "cancelled", "skipped")
    score.add_argument("--source-result", choices=states, default="success")
    score.add_argument("--checker-result", choices=states, default="skipped")
    score.add_argument("--checker-disabled", action="store_true", help="Score an explicitly source-only run")
    args = parser.parse_args()
    if args.command == "inspect":
        source_inspection(args)
    elif args.command == "verify-release":
        print(json.dumps(verify_release_bundle(
            args.root.resolve(), args.bundle.resolve(), args.package_id,
            args.expected_source_commit, args.stage), sort_keys=True))
    elif args.command == "parity":
        print(semantic_release_digest(validated_source(args.source)))
    else:
        evaluate(args)


if __name__ == "__main__":
    main()
