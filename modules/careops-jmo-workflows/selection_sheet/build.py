"""Build and round-trip a standalone inactive Power Platform solution using PAC."""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from defusedxml import ElementTree as SafeET
from xml.etree.ElementTree import Element, ElementTree, SubElement, register_namespace, tostring
from zipfile import ZipFile

from workflow_support import (
    bracket,
    digest,
    elements,
    identifier,
    localized,
    node,
    save_json,
)
from workflow_support import save_xml as save

from .fixture import fictional_rows, sample_config, workbook
from .flow import EXCEL, SP, create_only_definition, version_checked_definition

SOLUTION = "JMOSelectionSheetPilot"
VERSION = "1.0.0.19"
PROFILES = {"create-only": VERSION, "version-checked": "1.0.0.20", "create-only-recovery": "1.0.0.21"}
TITLE = "JMO selection sheet follow-up"
VARIABLE = "jmow_SelectionSheetPilot"
FLOW_ID = identifier(SOLUTION, TITLE)
WF_FILENAME = f"JMOSelectionSheetPilot-{FLOW_ID.upper()}.json"
ZIP_NAME = f"{SOLUTION}_{VERSION.replace('.', '_')}.zip"
VARIABLE_FILE = f"environmentvariabledefinitions/{VARIABLE}/environmentvariabledefinition.xml"
REFERENCES = {EXCEL: "jmow_selectionsheet_excel", SP: "jmow_selectionsheet_sharepoint"}


def flow_payload(profile="create-only"):
    definition = version_checked_definition() if profile == "version-checked" else create_only_definition()
    return {
        "schemaVersion": "1.0.0.0",
        "properties": {
            "displayName": TITLE,
            "connectionReferences": {
                alias: {
                    "runtimeSource": "embedded",
                    "connection": {"connectionReferenceLogicalName": logical},
                    "api": {"name": alias},
                }
                for alias, logical in REFERENCES.items()
            },
            "definition": definition,
        },
    }


def source(folder, profile="create-only"):
    version = PROFILES[profile]
    manifest = Element(
        "ImportExportXml",
        version="9.1.0.643",
        SolutionPackageVersion="9.1",
        languagecode="1033",
        generatedBy="CrmLive",
    )
    solution = node(manifest, "SolutionManifest")
    node(solution, "UniqueName", SOLUTION)
    localized(solution, "JMO selection sheet pilot")
    localized(
        solution,
        "Apply version-checked workbook changes to the selection sheet List."
        if profile == "version-checked"
        else "Create new follow-up cases and report changes for manual review.",
        "Descriptions",
        "Description",
    )
    elements(solution, {"Version": version, "Managed": 0})
    publisher = node(solution, "Publisher")
    node(publisher, "UniqueName", "JMO_Workflows")
    localized(publisher, "JMO Workflows")
    localized(publisher, "JMO Workflows", "Descriptions", "Description")
    elements(publisher, {"CustomizationPrefix": "jmow", "CustomizationOptionValuePrefix": 10933})
    roots = node(solution, "RootComponents")
    node(roots, "RootComponent", type="29", id=bracket(FLOW_ID), behavior="0")
    for logical in REFERENCES.values():
        node(roots, "RootComponent", type="10039", schemaName=logical, behavior="0")
    node(roots, "RootComponent", type="380", schemaName=VARIABLE, behavior="0")
    node(solution, "MissingDependencies")
    save(folder / "Other/Solution.xml", manifest)

    custom = Element("ImportExportXml")
    for part in (
        "Entities",
        "Roles",
        "Workflows",
        "FieldSecurityProfiles",
        "Templates",
        "EntityMaps",
        "EntityRelationships",
        "OrganizationSettings",
        "optionsets",
        "CustomControls",
        "SolutionPluginAssemblies",
        "EntityDataProviders",
    ):
        node(custom, part)
    refs = node(custom, "connectionreferences")
    for alias, logical in REFERENCES.items():
        ref = node(refs, "connectionreference", connectionreferencelogicalname=logical)
        elements(
            ref,
            {
                "connectionreferencedisplayname": "JMO selection sheet "
                + ("Excel" if alias == EXCEL else "SharePoint"),
                "connectorid": "/providers/Microsoft.PowerApps/apis/" + alias,
                "iscustomizable": 1,
                "statecode": 0,
                "statuscode": 1,
            },
        )
    save(folder / "Other/Customizations.xml", custom)

    env = Element("environmentvariabledefinition", schemaname=VARIABLE)
    node(
        node(env, "displayname", default="Selection sheet pilot"),
        "label",
        description="Selection sheet pilot",
        languagecode="1033",
    )
    elements(
        env,
        {
            "introducedversion": version,
            "iscustomizable": 1,
            "isrequired": 0,
            "secretstore": 0,
            "type": 100000000,
        },
    )
    # Dataverse imports the first node in this component file as the definition.
    save(folder / VARIABLE_FILE, env, xml_declaration=False)
    meta = Element("Workflow", WorkflowId=bracket(FLOW_ID), Name=TITLE)
    elements(
        meta,
        {
            "JsonFileName": "/Workflows/" + WF_FILENAME,
            "Type": 1,
            "Subprocess": 0,
            "Category": 5,
            "Mode": 0,
            "Scope": 4,
            "OnDemand": 0,
            "TriggerOnCreate": 0,
            "TriggerOnDelete": 0,
            "AsyncAutodelete": 0,
            "SyncWorkflowLogOnFailure": 0,
            "StateCode": 0,
            "StatusCode": 1,
            "RunAs": 1,
            "IsTransacted": 1,
            "IntroducedVersion": version,
            "IsCustomizable": 1,
            "IsCustomProcessingStepAllowedForOtherPublishers": 1,
            "PrimaryEntity": "none",
        },
    )
    localized(meta, TITLE)
    save(folder / "Workflows" / (WF_FILENAME + ".data.xml"), meta)
    save_json(folder / "Workflows" / WF_FILENAME, flow_payload(profile))


def build(out, pac, profile="create-only"):
    if sys.version_info[:3] != (3, 15, 1):
        raise RuntimeError("Use the repository-local Python 3.15.1 interpreter.")
    out = out.resolve()
    if out.exists():
        raise FileExistsError(f"Choose a new output directory to preserve {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        tmp = Path(tmp)
        src, unpack, release = tmp / "src", tmp / "readback", tmp / "release"
        release.mkdir()
        source(src, profile)
        version = PROFILES[profile]
        zip_path = release / f"{SOLUTION}_{version.replace('.', '_')}.zip"
        settings_path = release / "deployment-settings.template.json"
        for operation in (
            ["pack", "--folder", str(src), "--zipfile", str(zip_path), "--packagetype", "Unmanaged"],
            ["unpack", "--zipfile", str(zip_path), "--folder", str(unpack), "--packagetype", "Unmanaged"],
            ["create-settings", "--solution-zip", str(zip_path), "--settings-file", str(settings_path)],
        ):
            result = subprocess.run(
                [pac, "solution", *operation], capture_output=True, text=True, check=False
            )
            if result.returncode:
                raise RuntimeError(result.stdout + result.stderr)
        payload = flow_payload(profile)
        assert json.loads((unpack / "Workflows" / WF_FILENAME).read_bytes()) == payload
        settings = json.loads(settings_path.read_bytes())
        assert len(settings["EnvironmentVariables"]) == 1
        (variable,) = settings["EnvironmentVariables"]
        assert variable["SchemaName"] == VARIABLE and not variable.get("Value")
        assert {x["LogicalName"] for x in settings["ConnectionReferences"]} == set(REFERENCES.values())
        assert all(not x.get("ConnectionId") for x in settings["ConnectionReferences"])
        with ZipFile(zip_path) as archive:
            assert archive.testzip() is None
            assert archive.read(VARIABLE_FILE).startswith(b"<environmentvariabledefinition ")
            meta = SafeET.fromstring(archive.read("customizations.xml")).findall(".//Workflow")
            assert len(meta) == 1
            assert (
                meta[0].get("WorkflowId"),
                meta[0].findtext("StateCode"),
                meta[0].findtext("StatusCode"),
            ) == (bracket(FLOW_ID), "0", "1")
            assert json.loads(archive.read("Workflows/" + WF_FILENAME)) == payload
            manifest = SafeET.fromstring(archive.read("solution.xml")).find("SolutionManifest")
            assert manifest.findtext("UniqueName") == SOLUTION
            assert manifest.findtext("Version") == version
            assert sorted(x.get("type") for x in manifest.findall("RootComponents/RootComponent")) == [
                "10039",
                "10039",
                "29",
                "380",
            ]
        save_json(release / "flow-definition.json", payload["properties"]["definition"])
        save_json(release / "config.FICTIONAL.json", sample_config())
        (release / "Working-FICTIONAL.xlsx").write_bytes(workbook(fictional_rows()))
        for filename in (
            "README.md",
            "worklist.mjs",
            "provision_worklist.mjs",
            "workbook-marker-config.json",
        ):
            shutil.copyfile(Path(__file__).with_name(filename), release / filename)
        cli_help = subprocess.run([pac, "help"], capture_output=True, text=True, check=True).stdout
        cli_version = next(
            line.removeprefix("Version: ") for line in cli_help.splitlines() if line.startswith("Version: ")
        )
        save_json(
            release / "build-receipt.json",
            {
                "solution": SOLUTION,
                "version": version,
                "profile": profile,
                "python": sys.version.split()[0],
                "pac": cli_version,
                "checked": [
                    "PAC pack",
                    "PAC unpack",
                    "PAC create-settings",
                    "ZIP CRC",
                    "environment variable definition is the first XML node",
                    "packed and unpacked WDL equality",
                    "one draft workflow",
                    "two unbound connection references",
                    "one unbound settings variable",
                ],
                "workflowState": "Inactive in package XML",
                "nativeInstallation": "Unverified",
                "artifacts": {p.name: digest(p.read_bytes()) for p in sorted(release.iterdir())},
            },
        )
        release.rename(out)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--pac", default="pac")
    parser.add_argument("--profile", choices=PROFILES, default="create-only")
    args = parser.parse_args()
    print(build(args.out, args.pac, args.profile))
