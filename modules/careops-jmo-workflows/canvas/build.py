"""Pack the pilot apps and the workforce intake and casework flows into the JMO solution."""

import argparse
import json
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit
from uuid import NAMESPACE_URL, UUID, uuid5
from defusedxml import ElementTree as SafeET
from xml.etree.ElementTree import Element, ElementTree, SubElement, register_namespace, tostring
from zipfile import ZipFile

from intake.casework import casework
from intake.solution import (
    CASEWORK_ID,
    LOCAL_INTAKE_ID,
    ROOT,
    digest,
    save,
    workflow,
    xml,
)

from . import case_views, intake_flow
from . import workforce as staff
from .forms import (
    BACKGROUND,
    INTAKE_COLUMNS,
    intake_screen,
    staff_screens,
    start_intake,
)

VERSION = "0.6.0.0"
STAFF_VERSION = "0.6.2.2"
BASE = ROOT / ".private/alm/v0.5.0.1/JMORecruitmentBootstrap_0_5_0_1.zip"
BASE_HASH = "fae4997977b56b45c75d78de9c98d31896e74fc3d42f9ada710c47728f231570"
DEVELOPER_VERSION = "0.12.2.2"
DEVELOPER_BASE_HASH = "a7df81c0b9af5189022edda452fb1586290b5b4e6d62b4db7f0d7270d159828d"
STAFF_APP = "jmow_pilotcaserequest"
TOOLING = Path(__file__).with_name("tooling")
NATIVE_THEMES = ROOT / ".private/alm/canvas-tooling/StockThemes.zip"
API = "/providers/microsoft.powerapps/apis/shared_sharepointonline"
SITE_VARIABLE = "jmow_CanvasPilotSite"
APPS = {
    "jmow_pilotintake": ("JMO Pilot Local Intake", "CanvasIntake", "PilotIntakes", intake_screen),
    STAFF_APP: ("JMO Pilot Staff Case Requests", "CaseRequests", "PilotRequests", staff_screens),
}
ASSETS = {
    "CanvasStarter.msapp": "3265eb4dd53e28ef2fc5bf5c1f8844c88368e89032bcd8a1235e7a61b2280ea5",
    "gallery_2.10.0.xml": "e3a0da27c48489188e97dda9334a1b7890c95c87462fd6661962d288a8800bdf",
    "button_2.2.0.xml": "0a4ca7a2f3175efe7d9f629cab6214994ac8911d423cfdb80d6e23aa34f88116",
}


def pac_run(pac, *args):
    p = subprocess.run([str(pac), *map(str, args)], capture_output=True, text=True, check=False)
    if p.returncode:
        raise RuntimeError(p.stdout[-3600:] + p.stderr[-700:])


def template_id(name):
    return str(uuid5(NAMESPACE_URL, "urn:jmo:recruitment:canvas:" + name))


def pack_formulas(properties, spaces=4):
    pad = " " * spaces
    return "".join(
        f"{pad}{key}: |-\n{pad}    =" + value.strip().replace("\n", "\n" + pad + "    ") + "\n"
        for key, value in properties.items()
    )


def write_screen(source, name, elements, prefix):
    content = f"{name} As screen:\n" + pack_formulas({"Fill": BACKGROUND})
    def render(control_name, control, indent):
        kind, properties, *children = control
        result = f"\n{' ' * indent}{control_name} As {kind}:\n" + pack_formulas(properties, spaces=indent + 4)
        if children:
            result += "".join(render(key, child, indent + 4) for key, child in children[0].items())
        return result

    for key, control in elements.items():
        content += render(name + key if key in prefix else key, control, 4)
    (source / f"Src/{name}.fx.yaml").write_text(content)


def json_member(archive, member):
    archive_names = {name.replace("\\", "/"): name for name in archive.namelist()}
    return json.loads(archive.read(archive_names[member]))


def retained_reference(path):
    """Use only connector identity and revision from the retained native app."""
    with ZipFile(path) as archive:
        sources = json_member(archive, "References/DataSources.json")["DataSources"]
        props = json_member(archive, "Properties.json")
    assert sources and all(row["ApiId"] == API for row in sources)
    (ref,) = json.loads(props["LocalConnectionReferences"]).values()
    instance = ref["connectionInstanceId"]
    assert ref["connectionRef"]["id"] == API and instance.startswith(API + "/connections/")
    assert instance.rsplit("/", 1)[1].replace("-", "").isalnum()
    rev = sources[0]["CdpRevision"]
    assert rev["BaseUrl"] == "/" and rev["RevisionNumber"] > 0
    return instance, rev


def columns_for(resource, data, workforce=False):
    fields = data["fields"]
    read_only = resource in staff.READ_SOURCES
    if read_only:
        _, requested = staff.READ_SOURCES[resource]
    elif resource == "CanvasIntake":
        requested = set(INTAKE_COLUMNS)
    else:
        requested = {
            "Title", "ActionCode", "RequestReason", "ExpectedSequence", "TaskKey", "ReviewKey",
            "RelatedKey", "CampaignKey", "OtherCaseRef", "NewRevision", "EvidenceEdition",
            "EvidenceRef", "EvidenceHash", "Service", "Term", "Recommendation",
        }
        if workforce:
            requested.add("ScreeningPayload")
    if resource == "CanvasIntakeReceipts":
        key = fields.get("IntakeKey", {})
        if key.get("TypeAsString") != "Text" or any(
            key.get(flag) is not True for flag in ("Indexed", "Required", "EnforceUniqueValues")
        ):
            raise ValueError("CanvasIntakeReceipts.IntakeKey requires indexed, unique, required text")
        for name, kind in intake_flow.RECEIPT_COLUMNS.items():
            if fields.get(name, {}).get("TypeAsString") != kind:
                raise ValueError(f"{resource}.{name} requires {kind}")
        snapshot = fields["SourceSnapshot"]
        if any(snapshot.get(flag) is not expected for flag, expected in intake_flow.RECEIPT_SNAPSHOT_OPTIONS.items()):
            raise ValueError("CanvasIntakeReceipts.SourceSnapshot requires writable plain text without append mode")
    missing = requested - set(fields)
    if missing:
        raise ValueError(f"{resource} missing required source columns: {sorted(missing)}")
    if workforce:
        for key in case_views.INDEXED.get(resource, ()):
            if fields[key]["TypeAsString"] != "Text" or not fields[key]["Indexed"]:
                raise ValueError(f"{resource}.{key} requires an indexed single-line text column")
        if resource == "Applications":
            for key, kind in (case_views.ASSIGNMENT_COLUMNS | case_views.SYSTEM_CASE_COLUMNS).items():
                if fields[key]["TypeAsString"] != kind:
                    raise ValueError(f"{resource}.{key} requires {kind}")

    cols = {
        "ID": {
            "title": "ID", "type": "integer", "format": "int64", "x-ms-permission": "read-only",
            "x-ms-keyType": "primary", "x-ms-keyOrder": 1, "x-ms-capabilities": {"filterFunctions": ["eq"]},
        }
    }
    for name in sorted(requested):
        kind = fields[name]["TypeAsString"]
        props = {"title": name, "x-ms-permission": "read-only" if read_only else "read-write"}
        if kind == "Number":
            props.update(type="number", format="double")
        elif kind == "DateTime":
            props.update(type="string", format="date-time")
        elif kind in {"Text", "Note"}:
            props.update(type="string")
            if kind == "Text":
                props.update(maxLength=255)
                props["x-ms-capabilities"] = {"filterFunctions": ["eq", "startswith"]}
        else:
            raise ValueError("Unsupported field " + name)
        cols[name] = props
    return cols, [name for name in sorted(requested) if fields[name]["Required"]]


def table_variable(resource):
    return f"jmow_Canvas{resource}List"


def attach_sources(src, binding, sources, logical, retained, runtime, workforce):
    site = binding["site"]
    instance, rev = retained
    identifier = template_id(logical + "/sharepoint")
    connector = {"id": API, "displayName": "SharePoint", "iconUri": runtime["connectorIcon"]}
    dataset = {
        "datasetOverride": {"name": site, "environmentVariableName": SITE_VARIABLE},
        "dataSources": {},
    }
    (src / "DataSources").mkdir()
    definitions = src / "pkgs/TableDefinitions"
    definitions.mkdir()
    ids = set()
    for resource, alias in sources.items():
        target = binding["lists"][resource]
        assert target["site"] == site and target["key"] == resource
        metadata = target["metadata"]
        table = metadata["Id"]
        assert str(UUID(table)) == table and table not in ids
        ids.add(table)
        assert metadata["HasUniqueRoleAssignments"] and metadata["EnableVersioning"]
        assert len(target["acl"]) == 1
        if resource in {"CanvasIntake", "ScreeningReceipts"}:
            assert target["fields"]["IntakeKey"]["EnforceUniqueValues"]
        if resource == "CaseRequests":
            assert metadata["ReadSecurity"] == 2 and metadata["WriteSecurity"] == 2
        if resource == "Applications":
            assert target["fields"]["CaseReference"]["Indexed"]
        writable = resource not in staff.READ_SOURCES
        columns, required = columns_for(resource, target, workforce)
        dataset["dataSources"][alias] = {
            "tableName": table, "tableNameOverride": {"environmentVariableName": table_variable(resource)},
        }
        save(src / f"DataSources/{alias}.json", [{
            "ApiId": API, "DatasetName": site, "EncodeDataset": True, "IsSampleData": False,
            "IsWritable": writable, "CdpRevision": rev,
            "ConnectedDataSourceInfoNameMapping": {name: name for name in columns},
            "Name": alias, "Type": "ConnectedDataSourceInfo",
        }])
        schema = {
            "name": table, "title": metadata["Title"], "x-ms-permission": "read-write" if writable else "read-only",
            "x-ms-capabilities": {
                "isOnlyServerPagable": True, "serverPagingOptions": ["top", "skiptoken"], "odataVersion": 3,
                "filterFunctionSupport": ["and", "or", "eq", "startswith"],
                "filterRestrictions": {"filterable": True}, "sortRestrictions": {"sortable": True},
            },
            "schema": {"type": "array", "items": {"type": "object", "required": required, "properties": columns}},
            "referencedEntities": {},
        }
        save(definitions / f"{alias}.json", {
            "EntityName": alias, "TableName": table, "DataEntityMetadataJson": {table: json.dumps(schema)},
        })
    datasets = {site + "_" + SITE_VARIABLE: dataset}
    (src / "Entropy").mkdir(exist_ok=True)
    save(src / "Entropy/Entropy.json", {"LocalConnectionIDReferences": {identifier: json.dumps(instance)}})
    common = {"dataSources": list(sources.values()), "dependencies": {}, "dependents": []}
    save(src / "Connections/Connections.json", {
        identifier: {"id": identifier, "connectionRef": connector, "datasets": datasets, **common},
    })
    return {identifier: {
        **connector, **common, "dependencies": [], "apiTier": "Standard", "dataSets": datasets, "parameterHints": {},
        "parameterHintsV2": {}, "isOnPremiseConnection": False, "bypassConsent": False,
        "actions": ["providers/PowerPlatform.Governance/Operations/Read"],
    }}


def private_view(binding, name):
    value = binding.get(name, "")
    if value:
        parsed = urlsplit(value)
        site = urlsplit(binding["site"])
        assert parsed.scheme == site.scheme == "https" and parsed.netloc == site.netloc
        assert parsed.path.startswith(site.path.rstrip("/") + "/") and parsed.path.endswith(".aspx")
        assert not parsed.query and not parsed.fragment and ".." not in unquote(parsed.path)
    return value


def add_app(src, scratch, pac, logical, app, binding, retained, *, workforce=False):
    title, resource, alias, screens_for = app
    sources = {resource: alias}
    if workforce:
        sources["CanvasIntake"] = "PilotIntakes"
        sources.update({name: record[0] for name, record in staff.READ_SOURCES.items()})
    unpacked = scratch / logical
    pac_run(pac, "canvas", "unpack", "--msapp", TOOLING / "CanvasStarter.msapp",
            "--sources", unpacked, "--layout", "Experimental")
    assert json.loads((unpacked / "Connections/Connections.json").read_bytes()) == {}
    runtime = json.loads((TOOLING / "runtime.json").read_bytes())
    manifest_file = unpacked / "CanvasManifest.json"
    manifest = json.loads(manifest_file.read_bytes())
    if workforce:
        screens = staff.screens(
            binding is not None,
            private_view(binding, "assignedView") if binding else "",
            private_view(binding, "evidenceView") if binding else "",
        )
    else:
        screens = screens_for(binding is not None)
    manifest["ScreenOrder"] = list(screens)
    manifest["Header"] = runtime["header"]
    for key in ("AppPreviewFlagsKey", "LastControlUniqueId"):
        manifest["Properties"].pop(key, None)
    manifest["Properties"].update(
        AppPreviewFlagsMap=runtime["featureFlags"], OriginatingVersion=runtime["header"]["DocVersion"],
        Name=logical, AppDescription=title, Id=template_id(logical), FileID=template_id(logical),
        Author="", ConnectionString="", ManualOfflineProfileId=None, ShowStatusBar=False,
        DocumentLayoutWidth=1040, DocumentLayoutHeight=752, DocumentLayoutScaleToFit=False,
        DocumentLayoutMaintainAspectRatio=False, DocumentLayoutLockOrientation=False,
    )
    manifest["PublishInfo"].update(AppName=title, BackgroundColor=BACKGROUND, IconColor="RGBA(255,255,255,1)", IconName="Edit")
    save(manifest_file, manifest)
    shutil.rmtree(unpacked / "Src/EditorState", ignore_errors=True)
    shutil.rmtree(unpacked / "Entropy", ignore_errors=True)
    (unpacked / "Src/Screen1.fx.yaml").unlink()
    with ZipFile(NATIVE_THEMES) as themes:
        (unpacked / "Src/Themes.json").write_bytes(themes.read("Themes.json"))
        (unpacked / "Other/References/DynamicTypes.json").unlink(missing_ok=True)
        (unpacked / "Other/References/ModernThemes.json").write_bytes(themes.read("References/ModernThemes.json"))
    templates_path = unpacked / "ControlTemplates.json"
    templates = json.loads(templates_path.read_bytes())
    templates["button"] = {
        **templates["label"], "Name": "button", "Id": "http://microsoft.com/appmagic/button", "Version": "2.2.0",
    }
    if workforce:
        templates["gallery"] = {**templates["label"], "Name": "gallery",
            "Id": "http://microsoft.com/appmagic/gallery", "Version": "2.10.0"}
        shutil.copyfile(TOOLING / "gallery_2.10.0.xml", unpacked / "pkgs/gallery_2.10.0.xml")
    save(templates_path, templates)
    shutil.copyfile(TOOLING / "button_2.2.0.xml", unpacked / "pkgs/button_2.2.0.xml")
    on_start = "Set(PilotBusy, false); " + (
        start_intake()
        if resource == "CanvasIntake" else 'Set(RequestSaveUncertain, false); Set(PilotStatus, "")'
    )
    if workforce:
        on_start = case_views.refresh_queue_actor(bool(binding)) + 'Set(QueueAllPrefixes, true); Set(QueueAllServices, true); Set(QueuePrefix, ""); Set(QueueService, ""); Set(ScreeningUncertain, false); ' + on_start + "; " + start_intake()
    if not binding:
        if workforce:
            on_start = staff.sample_state() + " " + on_start
        elif resource == "CanvasIntake":
            on_start = 'ClearCollect(FictionalIntakes, FirstN(Table({ID: 0, Title: "", IntakeKey: "", Contact: "", Service: "", Term: "", Supervision: ""}), 0)); ' + on_start
        else:
            on_start = "Clear(FictionalRequests); " + on_start
    (unpacked / "Src/App.fx.yaml").write_text(
        "App As appinfo:\n" + pack_formulas({"StartScreen": next(iter(screens)), "OnStart": on_start})
    )
    repeats = {name for name, n in Counter(n for controls in screens.values() for n in controls).items() if n > 1}
    for name, controls in screens.items():
        write_screen(unpacked, name, controls, repeats)
    refs = attach_sources(unpacked, binding, sources, logical, retained, runtime, workforce) if binding else {}
    canvas_dir = src / "CanvasApps"
    canvas_dir.mkdir(exist_ok=True)
    destination = canvas_dir / f"{logical}_DocumentUri.msapp"
    output_app = scratch / destination.name
    if workforce:
        discovery = scratch / "gallery-discovery.msapp"
        pac_run(pac, "canvas", "pack", "--sources", unpacked, "--msapp", discovery, "--layout", "Experimental")
        subprocess.run(["node", str(TOOLING / "gallery-state.mjs"), str(unpacked), str(discovery)], check=True)
    pac_run(pac, "canvas", "pack", "--sources", unpacked, "--msapp", output_app, "--layout", "Experimental")
    output_app.replace(destination)
    icon = canvas_dir / f"{logical}_BackgroundImageUri"
    shutil.copyfile(TOOLING / "form-icon.png", icon)
    deps = [
        {"logicalname": name, "componenttype": 380, "componenttypeplatformname": "EnvironmentVariableDefinition"}
        for name in (SITE_VARIABLE, *(table_variable(table) for table in sources))
    ] if binding else []
    attrs = {
        "Name": logical, "AppVersion": "1.0.0", "Status": "Ready", "CreatedByClientVersion": runtime["clientVersion"],
        "MinClientVersion": runtime["minimumClient"], "Tags": json.dumps({**runtime["tags"], "primaryDeviceWidth": "1040", "primaryDeviceHeight": "752"}),
        "IsCdsUpgraded": 0, "GalleryItemId": "", "BackgroundColor": BACKGROUND, "DisplayName": title,
        "Description": "JMO fictional pilot. Saved submissions await review.", "CommitMessage": "", "Publisher": "",
        "CanvasAppType": 0, "ConnectionReferences": json.dumps(refs), "AuthorizationReferences": "[]",
        "DatabaseReferences": "{}", "AppComponents": "[]", "AppComponentDependencies": "[]", "CanConsumeAppPass": 1,
        "BypassConsent": 0, "AdminControlBypassConsent": 0, "EmbeddedApp": "", "IntroducedVersion": VERSION,
        "CdsDependencies": json.dumps({"cdsdependencies": deps}), "IsCustomizable": 1, "BackgroundImageUri": f"/CanvasApps/{icon.name}",
        "DocumentUri": f"/CanvasApps/{destination.name}",
    }
    node = Element("CanvasApp")
    for key, value in attrs.items():
        SubElement(node, key).text = str(value)
    xml(canvas_dir / f"{logical}.meta.xml", node)
    return inspect_app(destination, logical, screens, repeats, sources.values() if binding else ())


def inspect_app(path, logical, screens, repeats, aliases):
    """Read actual binary rules and check the source and connection boundary."""
    aliases = list(aliases)
    with ZipFile(path) as app:
        assert app.testzip() is None
        sources = json_member(app, "References/DataSources.json")["DataSources"]
        assert {row["Name"] for row in sources} == set(aliases)
        assert all(row["ApiId"] == API for row in sources)
        roots = {}
        for member in app.namelist():
            path_name = member.replace("\\", "/")
            if path_name.startswith("Controls/") and path_name[9:-5].isdigit() and path_name.endswith(".json"):
                root = json.loads(app.read(member))["TopParent"]
                roots[root["Name"]] = root
        for screen, controls in screens.items():
            live = {item["Name"]: item for item in roots[screen]["Children"]}
            for name, control in controls.items():
                ctl = live[screen + name if name in repeats else name]
                verify_control(ctl, control)
    result = {"name": logical, "sha256": digest(path.read_bytes()), "screens": list(screens),
              "connectorAlias": aliases[0] if len(aliases) == 1 else None}
    if len(aliases) > 1:
        result["connectorAliases"] = aliases
    return result


def verify_control(saved, expected):
    kind, formulas, *children = expected
    rules = {rule["Property"]: rule for rule in saved["Rules"]}
    for key in ("OnSelect", "Items", "ItemAccessibleLabel"):
        if key in formulas:
            if key == "ItemAccessibleLabel" and key not in rules:
                continue  # Stored on the native gallery template in some PAC versions.
            assert rules[key]["InvariantScript"].strip() == formulas[key].strip(), (saved["Name"], key)
    if kind == "gallery.galleryVertical":
        template, *visible = saved["Children"]
        assert template["Template"]["Name"] == "galleryTemplate" and template["IsDataControl"]
        assert template["Parent"] == saved["Name"]
        assert any(rule["Property"] == "TemplateFill" and rule["Category"] == "Design" for rule in template["Rules"])
        assert {c["Name"] for c in visible} == set(children[0])
        for child in visible:
            verify_control(child, children[0][child["Name"]])


def add_variable(src, roots, name, label, kind, parent=None):
    folder = src / "environmentvariabledefinitions" / name
    folder.mkdir()
    body = Element("environmentvariabledefinition", schemaname=name)
    SubElement(SubElement(body, "displayname", default=label), "label", description=label, languagecode="1033")
    for key, value in {
        "apiid": API, "introducedversion": VERSION, "iscustomizable": "1", "isrequired": "1",
        "parameterkey": kind, "secretstore": "0", "type": "100000004",
    }.items():
        SubElement(body, key).text = value
    if parent:
        SubElement(SubElement(body, "parentdefinitionid"), "schemaname").text = parent
    xml(folder / "environmentvariabledefinition.xml", body, declaration=False)
    SubElement(roots, "RootComponent", type="380", schemaName=name, behavior="0")


def manifest_node(node):
    return (
        node.tag, tuple(sorted(node.attrib.items())), (node.text or "").strip(),
        tuple(sorted(map(manifest_node, node))),
    )


def verify_developer_baseline(before, packed, original, current, casework_member):
    """Preserve the installed developer components outside the staff change."""
    preserved = [
        name for name in before.namelist()
        if name not in {"solution.xml", "customizations.xml", "[Content_Types].xml", casework_member}
        and not name.startswith(f"CanvasApps/{STAFF_APP}_")
    ]
    for name in preserved:
        assert packed.read(name) == before.read(name), name
    for node in original:
        if node.tag not in {"CanvasApps", "Workflows"}:
            assert manifest_node(node) == manifest_node(current.find(node.tag)), node.tag
    assert Counter(map(manifest_node, original.findall(".//Workflow"))) <= Counter(
        map(manifest_node, current.findall(".//Workflow"))
    )
    (old_intake,) = (node for node in original.findall(".//CanvasApp") if node.findtext("Name") != STAFF_APP)
    (new_intake,) = (node for node in current.findall(".//CanvasApp") if node.findtext("Name") != STAFF_APP)
    assert manifest_node(old_intake) == manifest_node(new_intake)
    old, new = (SafeET.fromstring(z.read("solution.xml")).find("SolutionManifest") for z in (before, packed))
    assert old.findtext("UniqueName") == new.findtext("UniqueName") == "JMORecruitmentBootstrap"
    assert old.findtext("Managed") == new.findtext("Managed") == "0"
    assert new.findtext("Version") == DEVELOPER_VERSION
    roots = [Counter(map(manifest_node, x.findall("RootComponents/RootComponent"))) for x in (old, new)]
    assert roots[0] <= roots[1]
    return len(preserved)


def verify_release(archive, reports, baseline, workforce=False, developer=False):
    preserved_members = None
    casework_member = None
    with ZipFile(archive) as packed, ZipFile(baseline) as before:
        assert packed.testzip() is None
        original_customs = SafeET.fromstring(before.read("customizations.xml"))
        new_customs = SafeET.fromstring(packed.read("customizations.xml"))
        def state(root):
            return {
                flow.get("WorkflowId"): (flow.findtext("StateCode"), flow.findtext("StatusCode"))
                for flow in root.findall(".//Workflow")
            }
        expected = state(original_customs)
        assert len(expected) == 11
        if workforce:
            expected["{" + intake_flow.FLOW_ID + "}"] = ("0", "1")
            (metadata,) = (
                flow for flow in new_customs.findall(".//Workflow")
                if flow.get("WorkflowId") == "{" + intake_flow.FLOW_ID + "}"
            )
            payload = json.loads(packed.read(metadata.findtext("JsonFileName").lstrip("/")))["properties"]
            trigger, actions, _ = intake_flow.intake()
            assert payload["definition"]["triggers"] == {"When_received": trigger}
            assert payload["definition"]["actions"] == actions
            assert set(payload["connectionReferences"]) == {"shared_sharepointonline"}
            (casework_node,) = (
                flow for flow in new_customs.findall(".//Workflow")
                if UUID(flow.get("WorkflowId")) == CASEWORK_ID
            )
            casework_member = casework_node.findtext("JsonFileName").lstrip("/")
            expected_casework = json.loads(before.read(casework_member))
            expected_casework["properties"]["definition"]["actions"] = casework()[1]
            assert json.loads(packed.read(casework_member)) == expected_casework
        assert state(new_customs) == expected and set(expected.values()) == {("0", "1")}
        for name in before.namelist():
            if name.startswith("Workflows/") and name != casework_member:
                assert before.read(name) == packed.read(name), name
        assert {a.findtext("Name") for a in new_customs.findall(".//CanvasApp")} == set(APPS)
        for report in reports:
            member = "CanvasApps/" + report["name"] + "_DocumentUri.msapp"
            assert digest(packed.read(member)) == report["sha256"]
        if developer:
            preserved_members = verify_developer_baseline(before, packed, original_customs, new_customs, casework_member)
    return {"inactiveFlows": len(expected), "apps": reports, "packageSha256": digest(archive.read_bytes()),
            **({"preservedDeveloperMembers": preserved_members} if developer else {})}


def add_staff_intake(src, components, version):
    (base,) = (src / "Workflows").glob(f"*-{LOCAL_INTAKE_ID}.json")
    workflow(
        src, json.loads(base.read_bytes()), Path(str(base) + ".data.xml").read_bytes(),
        12, UUID(intake_flow.FLOW_ID), intake_flow.TITLE, intake_flow.intake(),
    )
    metadata = next((src / "Workflows").glob("JMOFlow12-*.data.xml"))
    xml_root = SafeET.parse(metadata).getroot()
    xml_root.find("IntroducedVersion").text = version
    xml(metadata, xml_root)
    SubElement(components, "RootComponent", type="29", id="{" + intake_flow.FLOW_ID + "}", behavior="0")
    name = "jmow_" + intake_flow.BINDING
    folder = src / "environmentvariabledefinitions" / name
    folder.mkdir()
    definition = Element("environmentvariabledefinition", schemaname=name)
    SubElement(
        SubElement(definition, "displayname", default=intake_flow.BINDING), "label",
        description=intake_flow.BINDING, languagecode="1033",
    )
    for key, value in {
        "introducedversion": version, "iscustomizable": "1",
        "isrequired": "0", "secretstore": "0", "type": "100000000",
    }.items():
        SubElement(definition, key).text = value
    xml(folder / "environmentvariabledefinition.xml", definition, declaration=False)
    SubElement(components, "RootComponent", type="380", schemaName=name, behavior="0")


def build(out, pac, target=None, connector_archive=None, *, workforce=False, developer_base=None):
    if sys.version_info[:3] != (3, 15, 1):
        raise RuntimeError("Use the repo-local Python 3.15.1.")
    if out.exists():
        raise FileExistsError(out)
    if developer_base and not (workforce and target):
        raise ValueError("The retained developer upgrade needs --workforce and an explicit private target fixture.")
    base = developer_base or BASE
    base_hash = DEVELOPER_BASE_HASH if developer_base else BASE_HASH
    assert digest(base.read_bytes()) == base_hash
    assert all(digest((TOOLING / name).read_bytes()) == sha for name, sha in ASSETS.items())
    assert digest(NATIVE_THEMES.read_bytes()) == "50af68dd112aeddcff83f088e40e4dadba28e197f2dde4c861acd20c0b464749"
    assert (target is None) == (connector_archive is None)
    binding = json.loads(target.read_bytes()) if target else None
    retained = retained_reference(connector_archive) if binding else None
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent, prefix=".jmo-canvas-") as space:
        work = Path(space)
        stage = work / "release"
        src = stage / "src"
        baseline = work / base.name
        shutil.copyfile(base, baseline)
        assert digest(baseline.read_bytes()) == base_hash
        pac_run(pac, "solution", "unpack", "--zipfile", baseline, "--folder", src, "--packagetype", "Unmanaged")
        solution_file = src / "Other/Solution.xml"
        solution = SafeET.parse(solution_file).getroot()
        manifest = solution.find("SolutionManifest")
        assert manifest.findtext("UniqueName") == "JMORecruitmentBootstrap"
        version = DEVELOPER_VERSION if developer_base else STAFF_VERSION if workforce else VERSION
        manifest.find("Version").text = version
        components = manifest.find("RootComponents")
        if not developer_base:
            for logical in APPS:
                SubElement(components, "RootComponent", type="300", schemaName=logical, behavior="0")
        if binding:
            if not developer_base:
                add_variable(src, components, SITE_VARIABLE, "JMO Canvas Pilot SharePoint Site", "dataset")
            resources = ("CanvasIntake", "CaseRequests", *staff.READ_SOURCES) if workforce else ("CanvasIntake", "CaseRequests")
            for resource in resources:
                if developer_base and resource in {"CanvasIntake", "CaseRequests"}:
                    continue
                add_variable(src, components, table_variable(resource), "JMO Canvas " + resource + " List", "table", SITE_VARIABLE)
        if workforce:
            add_staff_intake(src, components, version)
            (casework_path,) = (src / "Workflows").glob(f"*-{str(CASEWORK_ID).upper()}.json")
            casework_flow = json.loads(casework_path.read_bytes())
            casework_flow["properties"]["definition"]["actions"] = casework()[1]
            save(casework_path, casework_flow)
        xml(solution_file, solution)
        customs_file = src / "Other/Customizations.xml"
        customs = SafeET.parse(customs_file).getroot()
        if customs.find("CanvasApps") is None:
            SubElement(customs, "CanvasApps")
        xml(customs_file, customs)
        apps = [
            add_app(src, work, pac, logical, app, binding, retained,
                    workforce=workforce and logical == STAFF_APP)
            for logical, app in APPS.items() if not developer_base or logical == STAFF_APP
        ]
        archive = stage / f"JMORecruitmentBootstrap_{version.replace('.', '_')}.zip"
        pac_run(pac, "solution", "pack", "--folder", src, "--zipfile", archive, "--packagetype", "Unmanaged")
        release = verify_release(archive, apps, baseline, workforce, developer=bool(developer_base))
        template = stage / "deployment-settings.template.json"
        pac_run(pac, "solution", "create-settings", "--solution-zip", archive, "--settings-file", template)
        settings = json.loads(template.read_bytes())
        assert all(not v.get("Value") for v in settings["EnvironmentVariables"])
        assert all(not v.get("ConnectionId") for v in settings["ConnectionReferences"])
        if binding:
            values = {SITE_VARIABLE: binding["site"], **{
                table_variable(key): row["metadata"]["Id"] for key, row in binding["lists"].items()
            }}
            assert set(values) <= {v["SchemaName"] for v in settings["EnvironmentVariables"]}
            for row in settings["EnvironmentVariables"]:
                if row["SchemaName"] in values:
                    row["Value"] = values[row["SchemaName"]]
            save(stage / "pilot-developer-settings.json", settings)
        if workforce:
            save(stage / "staff-worklist-contract.json", {
                "version": "1.1", "caseList": "Applications", "exceptionList": "Reviews",
                "additionalCaseColumns": case_views.ASSIGNMENT_COLUMNS,
                "readOnlySystemCaseColumns": case_views.SYSTEM_CASE_COLUMNS,
                "age": "Whole elapsed days since the saved SharePoint Created timestamp. A missing or future timestamp displays Age unavailable.",
                "requiredTextIndexes": {name: sorted(fields) for name, fields in case_views.INDEXED.items()},
                "assignment": "Case custodian maintains lower-case staff sign-in email on the restricted application. Blank is unassigned. Assignment confers no grant. Priority and due date are optional.",
                "readAccess": "SharePoint enforces list and item permissions. Gallery membership never grants read or write access.",
                "queue": "Open assigned applications. Optional case-reference prefix and exact service. SharePoint-backed gallery pages sorted by CaseReference.",
                "exceptions": "All accessible open review rows for the selected CaseReference, ordered by ID. Closure uses the separate casework request.",
                "nativeQualification": "Read back column types and indexes, saved officer mapping, shared app and list permissions, delegation and later pages; rehearse with custodian only.",
            })
            save(stage / "staff-intake-contract.json", {
                "bindingParameter": intake_flow.PARAMETER,
                "bindingSchema": intake_flow.PROFILE,
                "stagingColumns": {name: "Text" for name in INTAKE_COLUMNS},
                "stagingVersioningRequired": True,
                "acceptance": "Verify saved author and first version. Publish receipts only after canonical readback.",
                "receiptSnapshotOptions": intake_flow.RECEIPT_SNAPSHOT_OPTIONS,
                "receiptColumns": {"IntakeKey": "Text (required, indexed, unique)", **intake_flow.RECEIPT_COLUMNS},
            })
        binding_kind = "session"
        if binding:
            host = urlsplit(binding["site"]).hostname or ""
            binding_kind = "fictional SharePoint fixture" if host.endswith(".invalid") else "private pilot"
        save(stage / "release.json", {**release, "version": version, "binding": binding_kind, "baselineSha256": base_hash})
        stage.rename(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--pac", default="pac")
    parser.add_argument("--target", type=Path)
    parser.add_argument("--retained-connector", type=Path)
    parser.add_argument("--workforce", action="store_true", help="Pack the offline staff intake candidate")
    parser.add_argument("--developer-baseline", type=Path, help="Private retained 0.12.0.4 developer export")
    args = parser.parse_args()
    build(args.output.resolve(), args.pac, args.target, args.retained_connector,
          workforce=args.workforce, developer_base=args.developer_baseline)
