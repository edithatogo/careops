"""Publish the discovered PBIR/TMDL items, verify their bindings, and refresh each published model."""

import argparse
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

from pbi_project import ROOT, discover, guid
from pbi_service import power_bi, required
from run_dax_tests import load_suite

STAGES = ("dev", "uat", "prod")
KINDS = ["SemanticModel", "Report"]
TOKEN = re.compile(r"__PBI_[A-Z0-9_]+__")


def model_tokens(model):
    return {token for file in (model.path / "definition").rglob("*.tmdl")
            for token in TOKEN.findall(file.read_text(encoding="utf-8-sig"))}


def parameter_plan(project, mapping, environment):
    """Resolve only the source tokens this release uses. Source-independent models need no data-source variables."""
    fields = {}
    for entry in mapping["find_replace"]:
        token = entry["find_value"]
        if (not TOKEN.fullmatch(token) or token in fields or entry.get("item_type") != "SemanticModel"
                or set(entry["replace_value"]) != set(STAGES)):
            raise ValueError(f"Invalid source token or incomplete environment mapping for {token}")
        fields[token] = entry
    used = set().union(*(model_tokens(model) for model in project.models))
    if unknown := used - fields.keys():
        raise ValueError("Missing parameter mappings for " + ", ".join(sorted(unknown)))
    active = []
    for token in sorted(used):
        entry = fields[token]
        value = entry["replace_value"][environment]
        if value != "$workspace.$id":
            if not re.fullmatch(r"\$ENV:[A-Z][A-Z0-9_]*", value):
                raise ValueError(f"Invalid environment reference for {token}")
            variable = value.removeprefix("$ENV:")
            binding = required(variable)
            if variable == "LAKEHOUSE_ID":
                guid(binding)
            if variable == "WORKFORCE_SOURCE_SITE":
                site = urlsplit(binding)
                if (site.scheme != "https" or not (site.hostname or "").endswith(".sharepoint.com")
                        or site.username is not None or site.password is not None or site.query or site.fragment):
                    raise ValueError("WORKFORCE_SOURCE_SITE must identify the approved SharePoint site")
            if variable == "WORKFORCE_SOURCE_FOLDER" and not re.fullmatch(r"[\w -]+", binding):
                raise ValueError("WORKFORCE_SOURCE_FOLDER must name a folder in the Documents library")
            if any(ord(ch) < 32 or ch in {'"', '\\'} for ch in binding) or TOKEN.search(binding):
                raise ValueError(f"{variable} cannot be inserted as a TMDL string literal")
        active.append(entry)
    return {"find_replace": active}


def publish(project, source, environment, service, mapping_path):
    import yaml
    from fabric_cicd import FabricWorkspace, append_feature_flag, publish_all_items

    mapping = yaml.safe_load(mapping_path.read_text(encoding="utf-8"))
    active = parameter_plan(project, mapping, environment)
    with tempfile.TemporaryDirectory(prefix="pbip-parameters-") as temp:
        # fabric-cicd validates $ENV references in the selected stage, including otherwise unused rules.
        params = Path(temp) / "parameter.yml"
        params.write_text(yaml.safe_dump(active, sort_keys=False), encoding="utf-8")
        append_feature_flag("enable_environment_variable_replacement")
        append_feature_flag("disable_workspace_folder_publish")
        workspace = FabricWorkspace(repository_directory=str(source.resolve()), workspace_id=service.workspace,
                                    environment=environment, item_type_in_scope=KINDS, token_credential=service.credential,
                                    parameter_file_path=str(params), skip_parameterization=not active["find_replace"])
        publish_all_items(workspace)
        # Read the IDs assigned by this publish. A workspace-wide name search could select an unrelated item.
        return {item.path: guid(workspace.repository_items[item.kind][item.name].guid)
                for item in project.models + project.reports}


def configured_connections(service, project):
    connection_id = os.environ.get("WORKFORCE_SHAREPOINT_CONNECTION_ID", "").strip()
    if not connection_id:
        return {}
    models = [model for model in project.models if "__PBI_SHAREPOINT_SITE__" in model_tokens(model)]
    if not models:
        return {}
    binding = service.sharepoint_connection(connection_id, required("WORKFORCE_SOURCE_SITE"))
    return {model.path: binding for model in models}


def verify_and_refresh(service, project, ids, connections=None):
    for model in project.models:
        actual = service.item("datasets", ids[model.path])
        if guid(actual["id"]) != ids[model.path] or actual["name"] != model.name:
            raise RuntimeError(f"Published model identity mismatch for {model.name}")
    for report in project.reports:
        actual = service.item("reports", ids[report.path])
        target = project.bindings[report.path]
        if (guid(actual["id"]) != ids[report.path] or actual["name"] != report.name
                or guid(actual["datasetId"]) != ids[target.path]):
            raise RuntimeError(f"Published report binding mismatch for {report.name}")
    for path, binding in (connections or {}).items():
        service.bind_connection(ids[path], binding)
    models = {}
    for model in project.models:
        print(f"Refreshing {model.name}", flush=True)
        dataset = ids[model.path]
        models[model.name] = {"id": dataset, "refresh_id": service.refresh(dataset), "status": "Completed"}
    return models


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--environment", required=True, choices=STAGES)
    parser.add_argument("--src", type=Path, default=ROOT / "src")
    parser.add_argument("--manifest", type=Path, required=True, help="Runner-local completed refresh receipt")
    args = parser.parse_args()
    from azure.core.exceptions import AzureError
    from fabric_cicd._common._exceptions import BaseCustomError
    from requests.exceptions import RequestException
    from yaml import YAMLError

    revision = required("GITHUB_SHA")
    project = discover(args.src)
    load_suite(ROOT / "tests/dax-tests.json", [model.name for model in project.models])
    with power_bi() as service:
        service.check_targets("datasets", project.models)
        service.check_targets("reports", project.reports)
        connections = configured_connections(service, project)
        try:
            ids = publish(project, args.src, args.environment, service, ROOT / "parameter.yml")
        except (BaseCustomError, AzureError, RequestException, YAMLError) as error:
            raise RuntimeError(f"Fabric publish failed ({type(error).__name__}). Inspect the last reported item.") from None
        models = verify_and_refresh(service, project, ids, connections)
        receipt = {"workspace": service.workspace, "environment": args.environment, "revision": revision, "models": models}
    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=args.manifest.parent, delete=False) as stream:
        json.dump(receipt, stream)
    os.replace(stream.name, args.manifest)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, ImportError, KeyError, RuntimeError) as error:
        sys.exit(f"Deployment failed: {error}")
