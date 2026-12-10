"""Compare an exported Dataverse solution with the locally rehearsed release by component identity."""

import argparse
import hashlib
import json
from pathlib import Path
from uuid import UUID
from defusedxml import ElementTree as SafeET
from xml.etree.ElementTree import Element, ElementTree, SubElement, register_namespace, tostring
from zipfile import ZipFile

from .solution import save


def inventory(path):
    with ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise ValueError("Solution ZIP failed its CRC check")
        solution = SafeET.fromstring(archive.read("solution.xml")).find("SolutionManifest")
        custom = SafeET.fromstring(archive.read("customizations.xml"))
        workflows = {}
        for item in custom.findall(".//Workflow"):
            identifier = str(UUID(item.attrib["WorkflowId"].strip("{}")))
            if identifier in workflows or (item.findtext("StateCode"), item.findtext("StatusCode")) != (
                "0",
                "1",
            ):
                raise ValueError(f"Inactive workflow identity check failed for {identifier}")
            name = item.findtext("JsonFileName").lstrip("/")
            data = json.loads(archive.read(name))["properties"]
            serialised = json.dumps(data["definition"], sort_keys=True, separators=(",", ":")).encode()
            workflows[identifier] = {
                "title": item.attrib["Name"],
                "definitionSha256": hashlib.sha256(serialised).hexdigest(),
                "references": {
                    alias: ref["connection"]["connectionReferenceLogicalName"]
                    for alias, ref in data["connectionReferences"].items()
                },
            }
        refs = {
            r.attrib["connectionreferencelogicalname"]: r.findtext("connectorid")
            for r in custom.findall(".//connectionreference")
        }
        variables = {}
        for name in archive.namelist():
            if name.endswith("/environmentvariabledefinition.xml"):
                element = SafeET.fromstring(archive.read(name))
                variables[element.attrib["schemaname"]] = (
                    element.findtext("type"),
                    element.findtext("defaultvalue") or "",
                )
            if "environmentvariablevalue" in name.lower():
                raise ValueError("A target-specific environment value was included")
        return {
            "name": solution.findtext("UniqueName"),
            "version": solution.findtext("Version"),
            "managed": solution.findtext("Managed") == "1",
            "workflows": workflows,
            "references": refs,
            "variables": variables,
        }


def verify(reference, exported, managed):
    expected, actual = inventory(reference), inventory(exported)
    if actual["managed"] != managed:
        raise ValueError(f"Unexpected Managed flag on {exported}")
    for name in ("name", "version", "workflows", "references", "variables"):
        if expected[name] != actual[name]:
            raise ValueError(f"Export differs from the rehearsed release in {name}")
    if (
        actual["name"] != "JMORecruitmentBootstrap"
        or len(actual["workflows"]) != 11
        or len(actual["references"]) != 2
    ):
        raise ValueError("Unexpected JMO release scope")
    return {
        "localPackageSha256": hashlib.sha256(reference.read_bytes()).hexdigest(),
        "nativePackageSha256": hashlib.sha256(exported.read_bytes()).hexdigest(),
        **actual,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("local", type=Path)
    parser.add_argument("export", type=Path)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("--managed", action="store_true")
    args = parser.parse_args()
    result = verify(args.local, args.export, args.managed)
    if args.receipt.exists():
        raise FileExistsError(args.receipt)
    save(args.receipt, result)
