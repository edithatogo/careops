"""Assemble the portable CareOps Workforce solution using three qualified private PAC packages."""

import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from defusedxml import ElementTree as SafeET
from xml.etree.ElementTree import Element, ElementTree, SubElement, canonicalize, register_namespace, tostring
from zipfile import ZipFile

TITLE = "CareOps Workforce"
SOLUTION = "JMORecruitmentBootstrap"
VERSION = "0.13.0.0"
REVIEWED_VERSION = "0.13.0.1"
CASEWORK_FILE = "Workflows/JMOcasehandoffsanddecisions-C65B7C46-C572-54D7-B0A8-92615F79CD9E.json"
CASEWORK_ACTIONS_SHA256 = "6e5695422b4222380f8364774e7ee8fadb34f637e3994179d9770b83239a7944"
INPUTS = {
    SOLUTION: "8f7bfe35f057bd7ca1fa5e84636c655c372aed76ff23ed3b27d563e7500566b7",
    "JMOSelectionSheetPilot": "093f94e97ed9df924d616d0c8509a4d74f9c1ce6f64c220ef3fbd17be6569063",
    "JMOClinicianOnboarding": "0d498d7a034a238f27cefc4daffd14254c41a4513db37ca50806b09fcb376c78",
}
AGGREGATES = {"solution.xml", "customizations.xml", "[Content_Types].xml"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def root_key(element):
    return element.attrib["type"], (element.get("schemaName") or element.attrib["id"]).casefold()


def append_unique(target, additions, key):
    keys = {key(item) for item in target}
    for item in additions:
        identity = key(item)
        if identity in keys:
            raise ValueError(f"Conflicting component {identity}")
        target.append(item)
        keys.add(identity)


def revised_casework(original, actions):
    document = json.loads(original)
    document["properties"]["definition"]["actions"] = actions
    return (json.dumps(document, ensure_ascii=False, indent=2) + "\n").encode()


def merge_sources(base, extras, actions):
    manifest = SafeET.parse(base / "Other/Solution.xml")
    custom = SafeET.parse(base / "Other/Customizations.xml")
    solution = manifest.find("SolutionManifest")
    solution.find("Version").text = REVIEWED_VERSION if actions else VERSION
    if actions:
        workflow = base / CASEWORK_FILE
        workflow.write_bytes(revised_casework(workflow.read_bytes(), actions))
    solution.find("LocalizedNames/LocalizedName[@languagecode='1033']").set("description", TITLE)
    solution.find("Descriptions/Description[@languagecode='1033']").set(
        "description", "Workforce recruitment, selection-sheet receipts and clinician screening."
    )
    for extra in extras:
        part = SafeET.parse(extra / "Other/Solution.xml").find("SolutionManifest")
        if part.findtext("Publisher/UniqueName") != solution.findtext("Publisher/UniqueName"):
            raise ValueError("Publisher differs from the retained component owner")
        append_unique(solution.find("RootComponents"), part.find("RootComponents"), root_key)
        refs = SafeET.parse(extra / "Other/Customizations.xml").find("connectionreferences")
        append_unique(custom.find("connectionreferences"), refs, lambda r: r.attrib["connectionreferencelogicalname"].casefold())
        for folder in ("Workflows", "environmentvariabledefinitions"):
            for item in (extra / folder).rglob("*"):
                if item.is_file():
                    dest = base / item.relative_to(extra)
                    if dest.exists():
                        raise ValueError(f"Conflicting component file {item.relative_to(extra)}")
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(item, dest)
    manifest.write(base / "Other/Solution.xml", encoding="utf-8", xml_declaration=True)
    custom.write(base / "Other/Customizations.xml", encoding="utf-8", xml_declaration=True)


def xml_signature(element):
    return canonicalize(tostring(element), strip_text=True)


def verify(inputs, archive, readback, settings, actions=None):
    version = REVIEWED_VERSION if actions else VERSION
    roots, payloads, metadata = {}, {}, {}
    with ZipFile(archive) as packed:
        assert packed.testzip() is None
        for filename in inputs:
            with ZipFile(filename) as part:
                manifest = SafeET.fromstring(part.read("solution.xml")).find("SolutionManifest")
                for root in manifest.find("RootComponents"):
                    key = root_key(root)
                    assert key not in roots, key
                    roots[key] = dict(root.attrib)
                for member in set(part.namelist()) - AGGREGATES:
                    assert member not in payloads, member
                    content = part.read(member)
                    if actions and member == CASEWORK_FILE:
                        content = revised_casework(content, actions)
                    payloads[member] = sha(content)
                doc = SafeET.fromstring(part.read("customizations.xml"))
                for tag in ("Workflows", "connectionreferences"):
                    section = doc.find(tag)
                    for item in section:
                        key = (tag, tuple(sorted(item.attrib.items())))
                        assert key not in metadata, key
                        metadata[key] = xml_signature(item)
                    section.clear()
                if filename == inputs[0]:
                    base_custom = xml_signature(doc)
                    publisher = xml_signature(manifest.find("Publisher"))
        assert {m: sha(packed.read(m)) for m in set(packed.namelist()) - AGGREGATES} == payloads
        manifest = SafeET.fromstring(packed.read("solution.xml")).find("SolutionManifest")
        assert (manifest.findtext("UniqueName"), manifest.findtext("Version"), manifest.findtext("Managed")) == (SOLUTION, version, "0")
        assert manifest.find("LocalizedNames/LocalizedName[@languagecode='1033']").get("description") == TITLE
        assert xml_signature(manifest.find("Publisher")) == publisher
        packed_roots = manifest.find("RootComponents")
        assert len(packed_roots) == len(roots) and {root_key(e): e.attrib for e in packed_roots} == roots
        doc = SafeET.fromstring(packed.read("customizations.xml"))
        flows = doc.find("Workflows")
        assert len(flows) == 15 and all((e.findtext("StateCode"), e.findtext("StatusCode")) == ("0", "1") for e in flows)
        for flow in flows:
            member = flow.findtext("JsonFileName").lstrip("/")
            assert json.loads(packed.read(member)) == json.loads((readback / member).read_bytes())
        refs = {e.attrib["connectionreferencelogicalname"] for e in doc.find("connectionreferences")}
        for tag in ("Workflows", "connectionreferences"):
            section = doc.find(tag)
            for item in section:
                assert metadata.pop((tag, tuple(sorted(item.attrib.items())))) == xml_signature(item)
            section.clear()
        assert not metadata and xml_signature(doc) == base_custom
        envs = {p.split("/")[1] for p in payloads if p.endswith("/environmentvariabledefinition.xml")}
        deployed = json.loads(settings.read_bytes())
        assert {e["SchemaName"] for e in deployed["EnvironmentVariables"]} == envs
        assert {e["LogicalName"] for e in deployed["ConnectionReferences"]} == refs
        assert not any(e.get("Value") for e in deployed["EnvironmentVariables"])
        assert not any(e.get("ConnectionId") for e in deployed["ConnectionReferences"])
    return {"displayName": TITLE, "uniqueName": SOLUTION, "version": version, "packageType": "Unmanaged",
            "inputs": INPUTS, "packageSha256": sha(archive.read_bytes()), "inactiveFlows": 15,
            "rootComponents": len(roots), "portableApps": {m: v for m, v in payloads.items() if m.endswith(".msapp")},
            "environmentVariables": len(envs), "connectionReferences": len(refs), "assignedBindings": 0, "tenantImport": False}


def build(inputs, out, pac, casework_actions=None):
    if not __debug__:
        raise RuntimeError("Release verification requires Python assertions enabled")
    actions = None
    if casework_actions is not None:
        raw = casework_actions.read_bytes()
        if sha(raw) != CASEWORK_ACTIONS_SHA256:
            raise ValueError("The supplied casework actions differ from the qualified edition")
        actions = json.loads(raw)
    version = REVIEWED_VERSION if actions else VERSION
    if not __debug__:
        raise RuntimeError("Package readback requires Python assertions")
    if [sha(p.read_bytes()) for p in inputs] != list(INPUTS.values()):
        raise ValueError("Select the three qualified portable input packages in release order")
    out.mkdir(parents=True, exist_ok=False)
    with TemporaryDirectory(dir=out) as work:
        tmp = Path(work)
        folders = [tmp / unique for unique in INPUTS]
        def run(*arguments):
            subprocess.run([pac, "solution", *arguments], check=True)
        for filename, folder in zip(inputs, folders, strict=True):
            run("unpack", "--zipfile", filename, "--folder", folder, "--packagetype", "Unmanaged")
        merge_sources(folders[0], folders[1:], actions)
        package = tmp / f"{SOLUTION}_{version.replace('.', '_')}.zip"
        settings = tmp / "deployment-settings.template.json"
        run("pack", "--folder", folders[0], "--zipfile", package, "--packagetype", "Unmanaged")
        run("unpack", "--zipfile", package, "--folder", tmp / "readback", "--packagetype", "Unmanaged")
        run("create-settings", "--solution-zip", package, "--settings-file", settings)
        receipt = verify(inputs, package, tmp / "readback", settings, actions)
        if actions:
            receipt["revisedFlow"] = {"member": CASEWORK_FILE, "actionsSha256": CASEWORK_ACTIONS_SHA256}
        package.rename(out / package.name)
        settings.rename(out / settings.name)
        (out / "package-readback.json").write_text(json.dumps(receipt, indent=2) + "\n")
    return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("recruitment", "selection", "screening", "out", "pac"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--casework-actions", type=Path, help="Qualified review-version actions for edition 0.13.0.1")
    args = parser.parse_args()
    result = build([args.recruitment, args.selection, args.screening], args.out.resolve(), args.pac, args.casework_actions)
    print(json.dumps(result, indent=2))
