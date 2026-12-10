"""Build a new, inactive JMORecruitmentBootstrap edition from the frozen private baseline."""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from uuid import NAMESPACE_URL, UUID, uuid5
from defusedxml import ElementTree as SafeET
from xml.etree.ElementTree import Element, ElementTree, SubElement, indent, register_namespace, tostring
from zipfile import ZipFile

from workflow_support import digest
from workflow_support import save_json as save

from . import campaign, casework, flows, recruitment
from .contracts import KEY_FIELD, LIST_FIELDS, UNIQUE_FIELDS

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / ".private/alm/v0.1.0.0"
VERSION = "0.5.0.2"
ZIP_NAME = f"JMORecruitmentBootstrap_{VERSION.replace('.', '_')}.zip"
BASE_HASH = "1d5cbcb69bd705aa865b1f405aede1edbd16a4726688d4b57d1653366ac35a71"
LOCAL_INTAKE_ID = "0EB804B5-FBA4-51EA-8710-85507F0E2CBB"
CAMPAIGN_ID = uuid5(NAMESPACE_URL, "urn:jmo:recruitment:authorised-campaign-intake:1")
CASEWORK_ID = uuid5(NAMESPACE_URL, "urn:jmo:recruitment:case-handoffs:1")
register_namespace("xsi", "http://www.w3.org/2001/XMLSchema-instance")


def xml(path, element, *, declaration=True):
    indent(element)
    ElementTree(element).write(path, encoding="utf-8", xml_declaration=declaration)


def workflow(src, baseline, meta, pos, identifier, title, definition):
    trigger, actions, settings = definition
    flow = json.loads(json.dumps(baseline))
    data = flow["properties"]
    data.pop("templateName", None)
    data["displayName"] = title
    if pos != 8:
        del data["connectionReferences"][flows.FORMS]
    wdl = data["definition"]
    wdl["parameters"].update(
        {
            f"{k} (jmow_{k})": {
                "type": "String",
                "defaultValue": "",
                "metadata": {"schemaName": "jmow_" + k},
            }
            for k in settings
        }
    )
    wdl.update(actions=actions, triggers={"When_received": trigger})
    file = f"JMOFlow{pos:02d}-{str(identifier).upper()}.json"
    save(src / "Workflows" / file, flow)
    meta = SafeET.fromstring(meta)
    meta.set("WorkflowId", "{" + str(identifier) + "}")
    meta.set("Name", title)
    meta.find("JsonFileName").text = "/Workflows/" + file
    meta.find("LocalizedNames/LocalizedName").set("description", title)
    if pos == 10:
        meta.find("IntroducedVersion").text = "0.2.0.0"
    if pos == 11:
        meta.find("IntroducedVersion").text = "0.4.0.0"
    xml(src / "Workflows" / (file + ".data.xml"), meta)
    return set(settings)


def build(out, pac):
    if sys.version_info[:3] != (3, 15, 1):
        raise RuntimeError("Use the repo-local Python 3.15.1 interpreter.")
    out = Path(out).resolve()
    if out.exists():
        raise FileExistsError(f"Choose a new output directory to preserve {out}")
    if digest(next(BASE.glob("*.zip")).read_bytes()) != BASE_HASH:
        raise ValueError("Unexpected solution baseline")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent, prefix=".jmo-build-") as tmp:
        stage = Path(tmp) / "release"
        src = stage / "src"
        manifest = BASE / "manifest.json"
        if (
            digest(manifest.read_bytes())
            != "2f799ac1d99e9ab770557730211f5e0362ad18fa01a1f4dc87bef7e3c0b4230a"
        ):
            raise ValueError("Unexpected baseline manifest")
        sources = {
            f["path"]: f["sha256"]
            for f in json.loads(manifest.read_bytes())["files"]
            if f["path"].startswith("src/")
        }
        if sources != {
            str(p.relative_to(BASE)): digest(p.read_bytes())
            for p in (BASE / "src").rglob("*")
            if p.is_file()
        }:
            raise ValueError("Baseline source differs from the catalogued edition")
        shutil.copytree(BASE / "src", src)
        original = next((src / "Workflows").glob("JMOFlow08-*.json"))
        payload = json.loads(original.read_bytes())
        metadata = Path(str(original) + ".data.xml").read_bytes()
        forms_id = UUID(SafeET.fromstring(metadata).get("WorkflowId").strip("{}"))
        variables = workflow(
            src, payload, metadata, 8, forms_id, "JMO local application intake", flows.forms()
        )
        variables |= workflow(
            src,
            payload,
            metadata,
            10,
            CAMPAIGN_ID,
            "JMO authorised campaign handoff",
            campaign.campaign(),
        )
        variables |= workflow(
            src, payload, metadata, 11, CASEWORK_ID, "JMO case handoffs and decisions", casework.casework()
        )
        for number, title in recruitment.TITLES.items():
            source = next((src / "Workflows").glob(f"JMOFlow{number:02}-*.json"))
            original_meta = Path(str(source) + ".data.xml").read_bytes()
            identifier = UUID(SafeET.fromstring(original_meta).get("WorkflowId").strip("{}"))
            variables |= workflow(
                src, payload, original_meta, number, identifier, title, recruitment.recruitment(number)
            )
        custom_file = src / "Other/Customizations.xml"
        custom_tree = SafeET.parse(custom_file).getroot()
        references = custom_tree.find("connectionreferences")
        shared = {"jmow_flow08_sharepointonline", "jmow_flow08_microsoftforms"}
        for ref in list(references):
            if ref.get("connectionreferencelogicalname") not in shared:
                references.remove(ref)
        xml(custom_file, custom_tree)
        solution = src / "Other/Solution.xml"
        solution_tree = SafeET.parse(solution).getroot()
        sm = solution_tree.find("SolutionManifest")
        assert sm.findtext("UniqueName") == "JMORecruitmentBootstrap"
        sm.find("Version").text = VERSION
        sm.find("Descriptions/Description").set(
            "description",
            "Recruitment building blocks with repeat-safe local intake and case handoffs and evidence-bound decisions.",
        )
        roots = sm.find("RootComponents")
        for component in (CAMPAIGN_ID, CASEWORK_ID):
            SubElement(roots, "RootComponent", type="29", id="{" + str(component) + "}", behavior="0")
        for ref in sorted(shared):
            SubElement(roots, "RootComponent", type="10039", schemaName=ref, behavior="0")
        for name in sorted(variables):
            schema = "jmow_" + name
            SubElement(roots, "RootComponent", type="380", schemaName=schema, behavior="0")
            folder = src / "environmentvariabledefinitions" / schema
            folder.mkdir(parents=True)
            env = Element("environmentvariabledefinition", schemaname=schema)
            SubElement(
                SubElement(env, "displayname", default=name),
                "label",
                description=name,
                languagecode="1033",
            )
            for k, v in [
                ("introducedversion", "0.5.0.1"),
                ("iscustomizable", "1"),
                ("isrequired", "0"),
                ("secretstore", "0"),
                ("type", "100000000"),
            ]:
                SubElement(env, k).text = v
            xml(folder / "environmentvariabledefinition.xml", env, declaration=False)
        xml(solution, solution_tree)
        zipfile = stage / ZIP_NAME
        settingsfile = stage / "deployment-settings.template.json"
        unpack = Path(tmp) / "readback"
        logs = []
        for args in [
            [
                "solution",
                "pack",
                "--folder",
                str(src),
                "--zipfile",
                str(zipfile),
                "--packagetype",
                "Unmanaged",
            ],
            [
                "solution",
                "unpack",
                "--zipfile",
                str(zipfile),
                "--folder",
                str(unpack),
                "--packagetype",
                "Unmanaged",
            ],
            [
                "solution",
                "create-settings",
                "--solution-zip",
                str(zipfile),
                "--settings-file",
                str(settingsfile),
            ],
        ]:
            result = subprocess.run(
                [pac, *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=False
            )
            if result.returncode:
                raise RuntimeError(result.stdout[-3500:])
            logs.append({"operation": args[1], "exitCode": result.returncode})
        settings = json.loads(settingsfile.read_bytes())
        assert {v["SchemaName"] for v in settings["EnvironmentVariables"]} == {
            "jmow_" + k for k in variables
        }
        assert all(not v.get("Value") for v in settings["EnvironmentVariables"])
        assert {c["LogicalName"] for c in settings["ConnectionReferences"]} == shared and all(
            not c.get("ConnectionId") for c in settings["ConnectionReferences"]
        )
        off = []
        with ZipFile(zipfile) as packed, ZipFile(next(BASE.glob("*.zip"))) as old:
            assert packed.testzip() is None
            custom = SafeET.fromstring(packed.read("customizations.xml"))
            for item in custom.findall(".//Workflow"):
                if item.findtext("StateCode") == "0" and item.findtext("StatusCode") == "1":
                    off.append(item.get("WorkflowId"))
            assert len(set(off)) == 11, off
            for name in old.namelist():
                if name.startswith("Workflows/") and name.endswith(".json"):
                    assert packed.read(name) != old.read(name)
            for w in (src / "Workflows").glob("*.json"):
                assert json.loads(w.read_bytes()) == json.loads(
                    (unpack / "Workflows" / w.name).read_bytes()
                )
        save(
            stage / "sharepoint-contract.json",
            {
                "appliesTo": "Per-facility development target",
                "intakeKey": KEY_FIELD,
                "lists": {
                    key: {
                        "EnableVersioning": True,
                        "columns": {
                            "Title": "Text",
                            **(
                                {"IntakeKey": "Text", "SourceSnapshot": "Note (plain text)"}
                                if key != "CaseRequests"
                                else {}
                            ),
                            **{
                                name: (
                                    dict(KEY_FIELD, InternalName=name)
                                    if name in UNIQUE_FIELDS
                                    else "Note (plain text)"
                                    if kind == "Note"
                                    else kind
                                )
                                for name, kind in extra.items()
                            },
                        },
                    }
                    for key, extra in LIST_FIELDS.items()
                },
                "sourceBindings": {
                    "EnableVersioning": True,
                    "columns": {
                        "Title": "Text",
                        "IntakeKey": KEY_FIELD,
                        "RecruitmentResourcesId": "Text",
                        "RecruitmentDocumentsId": "Text",
                        "SourceFormId": dict(KEY_FIELD, InternalName="SourceFormId"),
                        "ReferencePrefix": dict(KEY_FIELD, InternalName="ReferencePrefix"),
                        "SourceSnapshot": "Note (plain text)",
                    },
                    "writer": "Deployment custodian only. Provision the reviewed binding row independently. Intake has read access.",
                },
                "permissions": {
                    "RecruitmentResources": "Custodian maintains versioned material, case-specific routes and independently approved placement slots. Flows read only.",
                    "RecruitmentDocuments": "Restricted versioned case library. Case folders inherit qualified workforce access. The workflow creates and verifies each case folder.",
                    "Applications": "Restricted intake and workforce. Preserve intake keys, snapshots and tombstones.",
                    "Reviews": "Restricted workforce reviewers. Protect original and pending corrections.",
                    "Batches": "Restricted batch and per-record revision receipts. Insert and read. Preserve exact source versions.",
                    "ConfirmedMatches": "Steward-owned and scoped to this facility and round. Only the steward creates confirmed pairs. The intake connection reads this list.",
                    "CampaignRecords": "Restricted workforce projection. The flow uses conditional writes to publish current campaign state. Staff retain their working notes on Applications.",
                    "Preferences": "Restricted preferences by revision. Use only rows for the published active revision of an open case.",
                    "SupervisorTasks": "Restricted intake records for the configured service. Campaign request rows apply only to the published active revision of an open case. A raw history list is not a supervisor inbox.",
                    "CampaignLibrary": "Versioned, restricted first-publication library. Only the approved publisher may release version 1.0 files.",
                    "CaseRequests": "Authenticated authors add requests and can see only their own permitted submissions. Restrict edit and deletion. Verify access directly before connected use.",
                    "CaseGrants": "Authorised administrators provision case and role assignments with expiry. The flow reads these grants.",
                    "CaseEvents": "The flow appends verified transitions. Workforce and individually qualified role readers access the evidence needed for assigned work.",
                },
            },
        )
        save(
            stage / "release.json",
            {
                "solution": "JMORecruitmentBootstrap",
                "version": VERSION,
                "packageSha256": digest(zipfile.read_bytes()),
                "baselineSha256": BASE_HASH,
                "inactiveWorkflowCount": len(off),
                "environmentVariables": sorted(variables),
                "connectionReferences": len(shared),
                "adaptedCapturedFlows": list(range(1, 10)),
                "newFlows": [10, 11],
                "unchangedCapturedFlows": [],
                "pac": logs,
                "tenantImported": False,
            },
        )
        stage.rename(out)
    return out / ZIP_NAME


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / ".private/alm" / ("v" + VERSION))
    parser.add_argument("--pac", default=shutil.which("pac") or str(Path.home() / ".dotnet/tools/pac"))
    args = parser.parse_args()
    print(build(args.output, args.pac))
