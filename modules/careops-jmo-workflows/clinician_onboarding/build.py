"""Package and verify an inactive, unbound clinician onboarding solution locally."""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from defusedxml import ElementTree as SafeET
from xml.etree.ElementTree import Element, ElementTree, SubElement, register_namespace, tostring
from zipfile import ZipFile

from dataverse.solution import bracket, elements, identifier, localized, node, save
from intake.solution import digest
from intake.solution import save as save_json
from workflow_support import SP

from .contracts import BINDING, CHECKS, SCHEMA
from .flow import definition

SOLUTION = "JMOClinicianOnboarding"
TITLE = "JMO clinician onboarding checks"
VERSION = "1.0.0.4"
ZIP_NAME = f"{SOLUTION}_{VERSION.replace('.', '_')}.zip"
REFERENCE = "jmow_clinicianonboarding_sharepoint"
ENV_COMPONENT = f"environmentvariabledefinitions/{BINDING}/environmentvariabledefinition.xml"
FLOW_IDS = {kind: identifier(SOLUTION, kind) for kind in CHECKS}
FLOW_FILES = {kind: f"{SOLUTION}-{kind}-{flow_id.upper()}.json" for kind, flow_id in FLOW_IDS.items()}


def payload(kind):
    return {
        "schemaVersion": "1.0.0.0",
        "properties": {
            "displayName": CHECKS[kind]["title"],
            "connectionReferences": {
                SP: {
                    "runtimeSource": "embedded",
                    "connection": {"connectionReferenceLogicalName": REFERENCE},
                    "api": {"name": SP},
                }
            },
            "definition": definition(kind),
        },
    }


def solution_manifest(folder):
    manifest = Element(
        "ImportExportXml",
        version="9.1.0.643",
        SolutionPackageVersion="9.1",
        languagecode="1033",
        generatedBy="CrmLive",
    )
    solution = node(manifest, "SolutionManifest")
    node(solution, "UniqueName", SOLUTION)
    localized(solution, TITLE)
    localized(
        solution, "Ahpra and Google review receipts for JMO onboarding.", "Descriptions", "Description"
    )
    elements(solution, {"Version": VERSION, "Managed": 0})
    publisher = node(solution, "Publisher")
    node(publisher, "UniqueName", "JMO_Workflows")
    localized(publisher, "JMO Workflows")
    localized(publisher, "JMO Workflows", "Descriptions", "Description")
    elements(publisher, {"CustomizationPrefix": "jmow", "CustomizationOptionValuePrefix": 10933})
    roots = node(solution, "RootComponents")
    for flow_id in FLOW_IDS.values():
        node(roots, "RootComponent", type="29", id=bracket(flow_id), behavior="0")
    node(roots, "RootComponent", type="10039", schemaName=REFERENCE, behavior="0")
    node(roots, "RootComponent", type="380", schemaName=BINDING, behavior="0")
    node(solution, "MissingDependencies")
    save(folder / "Other/Solution.xml", manifest)


def solution_bindings(folder):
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
    reference = node(
        node(custom, "connectionreferences"),
        "connectionreference",
        connectionreferencelogicalname=REFERENCE,
    )
    elements(
        reference,
        {
            "connectionreferencedisplayname": "JMO clinician onboarding SharePoint",
            "connectorid": "/providers/Microsoft.PowerApps/apis/" + SP,
            "iscustomizable": 1,
            "statecode": 0,
            "statuscode": 1,
        },
    )
    save(folder / "Other/Customizations.xml", custom)
    environment = Element("environmentvariabledefinition", schemaname=BINDING)
    node(node(environment, "displayname", default=TITLE), "label", description=TITLE, languagecode="1033")
    elements(
        environment,
        {
            "introducedversion": VERSION,
            "iscustomizable": 1,
            "isrequired": 0,
            "secretstore": 0,
            "type": 100000000,
        },
    )
    save(folder / ENV_COMPONENT, environment, xml_declaration=False)


def source(folder):
    solution_manifest(folder)
    solution_bindings(folder)
    for kind, file in FLOW_FILES.items():
        name = CHECKS[kind]["title"]
        metadata = Element("Workflow", WorkflowId=bracket(FLOW_IDS[kind]), Name=name)
        elements(
            metadata,
            {
                "JsonFileName": "/Workflows/" + file,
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
                "IntroducedVersion": VERSION,
                "IsCustomizable": 1,
                "IsCustomProcessingStepAllowedForOtherPublishers": 1,
                "PrimaryEntity": "none",
            },
        )
        localized(metadata, name)
        save(folder / "Workflows" / (file + ".data.xml"), metadata)
        save_json(folder / "Workflows" / file, payload(kind))


def load_package(path):
    with ZipFile(path) as archive:
        metadata = SafeET.fromstring(archive.read("customizations.xml"))
        workflow_ids = set(FLOW_IDS.values())
        paths = {}
        for workflow in metadata.findall("./Workflows/Workflow"):
            workflow_id = workflow.attrib["WorkflowId"].strip("{}").lower()
            if workflow_id not in workflow_ids:
                continue
            name = workflow.findtext("JsonFileName", "").strip().lstrip("/")
            if workflow_id in paths or not name:
                raise ValueError(f"Invalid workflow definition reference for {workflow_id}")
            paths[workflow_id] = name
        if paths.keys() != workflow_ids:
            raise ValueError("Solution ZIP is missing an onboarding workflow")
        return {
            kind: json.loads(archive.read(paths[workflow_id]))["properties"]["definition"]
            for kind, workflow_id in FLOW_IDS.items()
        }


def verify_package(path, readback, settings_path):
    settings = json.loads(settings_path.read_bytes())
    assert [(x["SchemaName"], x.get("Value") or "") for x in settings["EnvironmentVariables"]] == [
        (BINDING, "")
    ]
    assert [(x["LogicalName"], x.get("ConnectionId") or "") for x in settings["ConnectionReferences"]] == [
        (REFERENCE, "")
    ]
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        assert archive.read(ENV_COMPONENT).startswith(b"<environmentvariabledefinition ")
        xml = SafeET.fromstring(archive.read("customizations.xml"))
        states = {
            x.get("WorkflowId"): (x.findtext("StateCode"), x.findtext("StatusCode"))
            for x in xml.findall(".//Workflow")
        }
        assert states == dict.fromkeys(map(bracket, FLOW_IDS.values()), ("0", "1"))
        manifest = SafeET.fromstring(archive.read("solution.xml")).find("SolutionManifest")
        assert (manifest.findtext("UniqueName"), manifest.findtext("Version")) == (SOLUTION, VERSION)
        components = {
            (x.get("type"), x.get("id") or x.get("schemaName"))
            for x in manifest.findall("RootComponents/RootComponent")
        }
        assert components == {
            ("10039", REFERENCE),
            ("380", BINDING),
            *(("29", bracket(key)) for key in FLOW_IDS.values()),
        }
        for kind, file in FLOW_FILES.items():
            location = "Workflows/" + file
            assert (
                json.loads(archive.read(location))
                == json.loads((readback / location).read_bytes())
                == payload(kind)
            )


def pac_output(pac, *arguments):
    result = subprocess.run([pac, *arguments], capture_output=True, text=True, check=False)
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)
    return result.stdout


def build(out, pac):
    if sys.version_info[:3] != (3, 15, 1):
        raise RuntimeError("Use the repository-local Python 3.15.1 interpreter.")
    if not __debug__:
        raise RuntimeError("Build verification requires Python assertions.")
    out = Path(out).resolve()
    if out.exists():
        raise FileExistsError(f"Choose a new output directory to preserve {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent, prefix=".onboarding-build-") as temp:
        stage = Path(temp)
        src, readback, release = stage / "src", stage / "readback", stage / "release"
        release.mkdir()
        source(src)
        archive = release / ZIP_NAME
        settings = release / "deployment-settings.template.json"
        pac_output(pac, "solution", "pack", "--folder", str(src), "--zipfile", str(archive))
        pac_output(pac, "solution", "unpack", "--zipfile", str(archive), "--folder", str(readback))
        pac_output(
            pac,
            "solution",
            "create-settings",
            "--solution-zip",
            str(archive),
            "--settings-file",
            str(settings),
        )
        verify_package(archive, readback, settings)
        for kind, wdl in load_package(archive).items():
            save_json(release / f"{kind}-flow-definition.json", wdl)
        save_json(release / "sharepoint-contract.json", SCHEMA)
        version = next(
            line[9:] for line in pac_output(pac, "help").splitlines() if line.startswith("Version: ")
        )
        save_json(
            release / "build-receipt.json",
            {
                "solution": SOLUTION,
                "version": VERSION,
                "python": sys.version.split()[0],
                "pac": version,
                "checked": [
                    "PAC pack, unpack and create-settings",
                    "ZIP CRC and exact root components",
                    "Both workflow definitions equal their source and PAC unpacked versions",
                    "Both workflow states are Draft/Off in the package",
                    "The SharePoint connection reference and environment variable are blank",
                ],
                "flowIds": FLOW_IDS,
                "artifacts": {p.name: digest(p.read_bytes()) for p in sorted(release.iterdir())},
            },
        )
        release.rename(out)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--pac", default="pac")
    args = parser.parse_args()
    print(build(args.out, args.pac))
