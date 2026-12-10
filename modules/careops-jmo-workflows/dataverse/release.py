"""Build and verify cumulative JMO solution candidates with the Power Platform CLI."""

import argparse
import json
import os
import platform
import subprocess
import tempfile
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from defusedxml import ElementTree as SafeET
from xml.etree.ElementTree import Element, ElementTree, SubElement, register_namespace, tostring
from zipfile import ZipFile

from .schema import (
    APP,
    COMMANDS,
    CURRENT_RELEASE,
    FEATURES,
    FIELD_PROFILES,
    RESOURCE,
    ROLE_PHASE,
    STAFF_READ,
    logical,
    secured_fields,
    selected,
    stage,
)
from .solution import (
    PLUGIN,
    PUBLISHER,
    SOLUTION,
    build_source,
    identifier,
    registered_steps,
)

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / ".local/dataverse-tools"
PRIVATE = ROOT / ".private/alm/dataverse"
BASELINE = ROOT / ".private/alm/v0.6.0.0/JMORecruitmentBootstrap_0_6_0_0_native_unmanaged.zip"
KEY = PRIVATE / "keys/jmo.snk"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def run(*args, log=None, env=None):
    result = subprocess.run(
        args, check=False, cwd=ROOT, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
    )
    if log is not None:
        log.write_text(result.stdout, encoding="utf-8")
    if result.returncode:
        raise RuntimeError(result.stdout)
    return result.stdout.strip()


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def verify_steps(customizations, roots, identity, version):
    source = registered_steps(version)
    expected = {path.stem: SafeET.parse(path).getroot() for path in source}
    steps = customizations.findall("SdkMessageProcessingSteps/SdkMessageProcessingStep")
    root_ids = [item.get("id") for item in roots if item.get("type") == "92"]
    require(
        len(steps) == len(root_ids) == len(expected) and set(root_ids) == set(expected),
        "Update step inventory changed",
    )
    if stage(version) >= stage("0.12.0.1"):
        require(
            {step.findtext("PrimaryEntity") for step in steps} == {logical(table) for table in COMMANDS},
            "CLI submission must bind exactly the three draft tables",
        )
    handler = {
        "SdkMessageId": "20bebb1b-ea3e-db11-86a7-000a3a5473e8",
        "PluginTypeName": f"{PLUGIN}, {identity}",
        "PluginTypeId": identifier("plugin-type", PLUGIN),
        "Stage": "20",
        "Mode": "0",
        "SupportedDeployment": "0",
        "FilteringAttributes": logical("submit"),
        "ImpersonatingUserIdName": "",
    }
    observed = set()
    for step in steps:
        step_id = step.get("SdkMessageProcessingStepId")
        require(
            step_id in expected and step_id not in observed, "Unexpected or repeated update step identity"
        )
        observed.add(step_id)
        require(
            step.get("Name") == expected[step_id].get("Name")
            and step.findtext("PrimaryEntity") == expected[step_id].findtext("PrimaryEntity")
            and all(step.findtext(field) == value for field, value in handler.items())
            and step.find("ImpersonatingUserId") is None,
            f"Unexpected command binding or execution identity for {step_id}",
        )
    return len(steps)


def verify_package(zip_path, unpacked, assembly, identity, version, managed):
    expected = selected(version)
    with ZipFile(zip_path) as archive:
        names = archive.namelist()
        require(archive.testzip() is None and len(names) == len(set(names)), "Invalid package ZIP")
        require(
            not any(
                name.lower().startswith(
                    ("workflows/", "canvasapps/", "connectionreferences/", "environmentvariable")
                )
                for name in names
            ),
            "Legacy runtime entries present",
        )
        manifest = SafeET.fromstring(archive.read("solution.xml")).find("SolutionManifest")
        require(
            manifest.findtext("UniqueName") == SOLUTION
            and manifest.findtext("Publisher/UniqueName") == PUBLISHER,
            "Solution identity changed",
        )
        require(
            manifest.findtext("Version") == version and manifest.findtext("Managed") == str(int(managed)),
            "Incorrect solution version or mode",
        )
        customizations = SafeET.fromstring(archive.read("customizations.xml"))
        require(not list(customizations.find("Workflows")), "Packaged workflows found")
        roots = manifest.findall("RootComponents/RootComponent")
        require(
            {item.get("type") for item in roots} <= {"1", "20", "61", "62", "70", "80", "91", "92"},
            "Unexpected solution component type",
        )
        step_count = verify_steps(customizations, roots, identity, version)
        profiles = {
            item.get("name"): item
            for item in customizations.findall("FieldSecurityProfiles/FieldSecurityProfile")
        }
        require(set(profiles) == set(FIELD_PROFILES), "Evidence field profile inventory changed")
        for name, expected_access in FIELD_PROFILES.items():
            expected_permissions = {
                (logical(table), logical(field), "4", "0", "0")
                for table, fields in expected_access.items()
                for field in fields
            }
            actual = {
                tuple(
                    row.findtext(field)
                    for field in ("EntityName", "AttributeName", "CanRead", "CanUpdate", "CanCreate")
                )
                for row in profiles[name].findall("FieldPermissions/FieldPermission")
            }
            require(actual == expected_permissions, f"Incorrect field access under {name}")
        apps = customizations.findall("AppModules/AppModule")
        require(len(apps) == 1 and apps[0].findtext("UniqueName") == APP, "Incorrect app inventory")
        sections = customizations.findall("AppModuleSiteMaps/AppModuleSiteMap/SiteMap/Area/Group")
        require(
            len(sections) == 5 and all("ShowGroups" not in section.attrib for section in sections),
            "Dataverse sitemap groups must use valid navigation attributes",
        )
        role_maps = {
            role.get("id", "").strip("{}").lower() for role in apps[0].findall("AppModuleRoleMaps/Role")
        }
        require(
            role_maps
            == {
                identifier("role", role) for role in STAFF_READ if ROLE_PHASE.get(role, 0) <= stage(version)
            },
            "App role mapping changed",
        )
        roles = customizations.findall("Roles/Role")
        require(
            len(roles) == len(role_maps)
            and {role.get("id", "").strip("{}").lower() for role in roles} == role_maps,
            "Packaged roles differ from the app role mappings",
        )
        draft_create = {"prvcreate" + logical(table) for table in COMMANDS}
        receipt_count = 0
        for role in roles:
            privileges = {
                privilege.get("name").lower(): privilege.get("level")
                for privilege in role.findall("RolePrivileges/RolePrivilege")
            }
            authors_drafts = not draft_create.isdisjoint(privileges)
            receipt = {
                right: level for right, level in privileges.items() if right.endswith("jmow_receipt")
            }
            require(
                receipt == ({"prvreadjmow_receipt": "Basic"} if authors_drafts else {}),
                f"Caller receipt privileges differ from draft authority for {role.get('name')}",
            )
            receipt_count += authors_drafts
        api_parts = [name for name in names if name.startswith("customapis/") and name.endswith(".xml")]
        require(
            len(api_parts) == 6 * len(COMMANDS)
            and all(
                not archive.read(name).decode("utf-8-sig").lstrip().startswith("<?xml")
                for name in api_parts
            ),
            "Dataverse Custom API component files must contain an element without an XML declaration",
        )
        for name, api in COMMANDS.items():
            path = unpacked / "customapis" / api
            action = SafeET.parse(path / "customapi.xml").getroot()
            require(
                action.get("uniquename") == api
                and action.findtext("isfunction") == "0"
                and action.findtext("allowedcustomprocessingsteptype") == "0"
                and action.findtext("plugintypeid/plugintypeid") == identifier("plugin-type", PLUGIN),
                f"Command binding changed for {api}",
            )
            request = SafeET.parse(
                path / "customapirequestparameters/DraftId/customapirequestparameter.xml"
            ).getroot()
            require(
                request.findtext("type") == "12" and request.findtext("isoptional") == "0",
                f"Invalid {api} input",
            )
            responses = {
                child.parent.name: SafeET.parse(child).getroot().findtext("type")
                for child in path.glob("customapiresponseproperties/*/customapiresponseproperty.xml")
            }
            require(
                responses == {"Outcome": "10", "Reference": "10", "RecordId": "12", "ReceiptId": "12"},
                f"Invalid {api} output",
            )
            require(
                f"customapis/{api}/customapi.xml" in names
                and f'"{api}"' in archive.read("WebResources/jmow_commands.js").decode(),
                f"Command {name} is disconnected",
            )

        plugin_files = [
            name for name in names if name.startswith("PluginAssemblies/") and name.endswith(".dll")
        ]
        require(
            len(plugin_files) == 1
            and sha256(archive.read(plugin_files[0])).hexdigest() == digest(assembly),
            "Packaged assembly changed",
        )
        plugin = customizations.find("SolutionPluginAssemblies/PluginAssembly")
        require(
            plugin is not None
            and plugin.get("FullName") == identity
            and plugin.findtext("IsolationMode") == "2",
            "Plugin identity or isolation changed",
        )
        web_resource = customizations.find("WebResources/WebResource")
        require(
            web_resource is not None
            and web_resource.findtext("Name") == RESOURCE
            and archive.read("WebResources/jmow_commands.js")
            == (ROOT / "dataverse/commands.js").read_bytes(),
            "App web resource changed",
        )

        tables = {
            entity.findtext("Name").lower(): entity for entity in customizations.findall("Entities/Entity")
        }
        require(set(tables) == {logical(model.name) for model in expected}, "Table inventory changed")
        chart_ids = set()
        for model in expected:
            table = tables[logical(model.name)]
            metadata = table.find("EntityInfo/entity")
            fields = {
                column.findtext("LogicalName")
                for column in metadata.findall("attributes/attribute")
                if column.findtext("IsSecured") == "1"
            }
            require(
                fields == {logical(field) for field in secured_fields(model.name)},
                "Evidence field security changed",
            )
            require(
                metadata.findtext("OwnershipTypeMask") == "UserOwned"
                and metadata.findtext("IsAuditEnabled") == "1",
                f"Missing ownership or audit setting for {model.name}",
            )
            keys = metadata.findall("EntityKeys/EntityKey/EntityKeyAttributes/AttributeName")
            require(
                [key.text for key in keys] == ([logical("key")] if model.keyed else []),
                f"Incorrect alternate key for {model.name}",
            )
            require(
                table.findtext("SavedQueries/savedqueries/savedquery/savedqueryid") is not None,
                f"Missing view for {model.name}",
            )
            for condition in table.findall("SavedQueries/savedqueries/savedquery/fetchxml//condition"):
                if condition.get("operator") in {"eq", "ne", "olderthan-x-minutes"}:
                    require(
                        bool(condition.get("value")), f"Invalid FetchXML view comparison for {model.name}"
                    )
            if model.name in COMMANDS:
                handlers = table.findall("FormXml/forms/systemform/form/events/event/Handlers/Handler")
                require(
                    any(handler.get("functionName") == "JmoCommands.attach" for handler in handlers),
                    f"Missing command form handler for {model.name}",
                )
            visualizations = table.findall("Visualizations/visualization")
            if model.name == "termreport":
                require(len(visualizations) == 4, "Missing scoped term-report charts")
                grouped = set()
                for chart in visualizations:
                    description = chart.find("datadescription/datadefinition")
                    require(
                        description is not None and chart.find("presentationdescription/Chart") is not None,
                        "Dataverse chart descriptions must use embedded XML elements",
                    )
                    entity = description.find("fetchcollection/fetch/entity")
                    require(entity.get("name") == logical(model.name), "Chart target changed")
                    measure = entity.find("attribute[@aggregate='sum']")
                    grouped.add(
                        (entity.find("attribute[@groupby='true']").get("name"), measure.get("name"))
                    )
                    published = entity.find("filter/condition[@attribute='jmow_state'][@operator='eq']")
                    require(
                        published is not None and published.get("value") == "published",
                        "Chart exposed suppressed rows",
                    )
                    chart_ids.add(chart.findtext("savedqueryvisualizationid").strip("{}").lower())
                require(
                    grouped
                    == {
                        (logical(field), logical(metric))
                        for field in ("service", "term")
                        for metric in ("cohort", "signedcount")
                    },
                    f"Invalid report grouping for {model.name}",
                )
            else:
                require(not visualizations, f"Unexpected report charts for {model.name}")
        mapped_charts = {
            component.get("id").strip("{}").lower()
            for component in apps[0].findall("AppModuleComponents/AppModuleComponent[@type='59']")
        }
        require(mapped_charts == chart_ids, "App charts are missing or disconnected")

    return {
        "file": zip_path.name,
        "sha256": digest(zip_path),
        "bytes": zip_path.stat().st_size,
        "managed": managed,
        "tables": len(expected),
        "roles": len(role_maps),
        "own_receipt_read_roles": receipt_count,
        "model_driven_apps": 1,
        "custom_apis": len(COMMANDS),
        "sdk_update_steps": step_count,
        "field_security_profiles": len(profiles),
        "alternate_keys": sum(item.keyed for item in expected),
        "charts": len(chart_ids),
        "flows": 0,
        "environment_variables": 0,
        "connection_references": 0,
    }


def build(args, version):
    final = args.output / version
    require(not final.exists(), f"Release {final} already exists. Choose a fresh output directory.")
    level = stage(version)
    args.output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output) as working:
        root = Path(working)
        release = root / "release"
        release.mkdir()
        baseline = root / "Solution.xml"
        with ZipFile(args.baseline) as archive:
            manifest = archive.read("solution.xml")
        baseline.write_bytes(manifest)
        tools_env = os.environ | {
            "DOTNET_CLI_HOME": str(TOOLS / "dotnet"),
            "NUGET_PACKAGES": str(TOOLS / "packages"),
            "DOTNET_NOLOGO": "1",
        }
        feature_arg = "-p:JmoFeatures=" + "%3B".join(FEATURES[:level])
        for project in ("Plugin", "Rehearsal"):
            options = (
                (
                    "-p:RestoreLockedMode=true",
                    f"-p:JmoSignKey={args.sign_key}",
                    f"-p:PathMap={root / project}=/_/jmo-build",
                )
                if project == "Plugin"
                else ()
            )
            run(
                args.dotnet,
                "build",
                ROOT / "dataverse" / project,
                "--configuration",
                "Release",
                "--artifacts-path",
                root / project,
                feature_arg,
                *options,
                env=tools_env,
                log=release / f"build-{project.lower()}.log",
            )
        assembly = root / "Plugin/bin/Jmo.Dataverse/release/Jmo.Dataverse.dll"
        rehearsal = root / "Rehearsal/bin/Jmo.Rehearsal/release/Jmo.Rehearsal.dll"
        identity = run(args.dotnet, rehearsal, "assembly", assembly, env=tools_env)
        require(
            identity.startswith("Jmo.Dataverse, Version=1.0.0.0,") and not identity.endswith("=null"),
            "Assembly signing identity unavailable",
        )
        run(
            "node",
            "--test",
            ROOT / "dataverse/Rehearsal/commands.test.mjs",
            log=release / "app-command.log",
        )
        reports = []
        for mode in ("Unmanaged", "Managed"):
            managed = mode == "Managed"
            key = mode.lower()
            source = root / key
            unpacked = root / f"{key}-unpacked"
            package = release / (
                SOLUTION + "_" + version.replace(".", "_") + ("_managed" if managed else "") + ".zip"
            )
            build_source(source, baseline, assembly, identity, version, managed)
            run(
                args.pac,
                "solution",
                "pack",
                "--folder",
                source,
                "--zipfile",
                package,
                "--packagetype",
                mode,
                log=release / f"pack-{key}.log",
            )
            run(
                args.pac,
                "solution",
                "unpack",
                "--zipfile",
                package,
                "--folder",
                unpacked,
                "--packagetype",
                mode,
                log=release / f"unpack-{key}.log",
            )
            reports.append(verify_package(package, unpacked, assembly, identity, version, managed))
            if managed:
                settings = release / "deployment-settings.json"
                run(
                    args.pac,
                    "solution",
                    "create-settings",
                    "--solution-zip",
                    package,
                    "--settings-file",
                    settings,
                    log=release / "create-settings.log",
                )
                configuration = json.loads(settings.read_text(encoding="utf-8-sig"))
                require(
                    configuration.get("EnvironmentVariables") == []
                    and configuration.get("ConnectionReferences") == []
                    and not any(configuration.values()),
                    "Candidate acquired connector or environment variable bindings",
                )
        result = run(args.dotnet, rehearsal, env=tools_env, log=release / "fictional-rehearsal.log")
        tests = [line[5:] for line in result.splitlines() if line.startswith("PASS ")]
        require(tests, "No fictional scenarios executed")
        source_files = (
            path
            for path in (ROOT / "dataverse").rglob("*")
            if path.is_file()
            and path.suffix in {".cs", ".csproj", ".json", ".py", ".js", ".mjs", ".xml"}
            and not set(path.relative_to(ROOT).parts) & {"obj", "bin", "__pycache__"}
        )
        write_json(
            release / "release.json",
            {
                "version": version,
                "status": "locally_verified_candidate",
                "native_import": "pending",
                "built_utc": datetime.now(UTC).isoformat(),
                "solution": SOLUTION,
                "publisher": PUBLISHER,
                "tools": {
                    "pac": run(args.pac, "help").splitlines()[1],
                    "dotnet": run(args.dotnet, "--version", env=tools_env),
                    "python": platform.python_version(),
                },
                "baseline": {"file": args.baseline.name, "sha256": digest(args.baseline)},
                "plugin": {"identity": identity, "sha256": digest(assembly), "features": FEATURES[:level]},
                "source": {str(path.relative_to(ROOT)): digest(path) for path in sorted(source_files)},
                "fictional_cases": tests,
                "fictional_rehearsal_sha256": digest(release / "fictional-rehearsal.log"),
                "deployment_settings_sha256": digest(release / "deployment-settings.json"),
                "packages": reports,
            },
        )
        release.rename(final)
    print(
        f"{version}: {len(tests)} fictional scenarios, {len(reports)} locally verified packages at {final}"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "version",
        choices=(CURRENT_RELEASE,),
        nargs="?",
        default=CURRENT_RELEASE,
        help="Cumulative candidate version. Earlier releases are retained at their source commits.",
    )
    parser.add_argument("--baseline", type=lambda path: Path(path).resolve(), default=BASELINE)
    parser.add_argument("--sign-key", type=lambda path: Path(path).resolve(), default=KEY)
    parser.add_argument("--output", type=lambda path: Path(path).resolve(), default=PRIVATE)
    parser.add_argument("--pac", type=lambda path: Path(path).resolve(), default=TOOLS / "bin/pac")
    parser.add_argument("--dotnet", default="dotnet")
    args = parser.parse_args()
    os.umask(0o077)
    require(platform.python_version() == "3.15.1", "Use the repo-local qualified Python 3.15.1")
    build(args, args.version)


if __name__ == "__main__":
    main()
