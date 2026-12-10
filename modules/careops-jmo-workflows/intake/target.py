"""Render deployment settings and the independently provisioned SharePoint binding row."""

import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit
from uuid import UUID

from .contracts import LIST_FIELDS, PROFILE

INTAKE_RESOURCES = (
    *(key for key in LIST_FIELDS if key != "RecruitmentResources"),
    "CampaignLibrary",
    "SourceBindings",
)
EXTRA_RESOURCES = ("RecruitmentResources", "RecruitmentDocuments")
RESOURCES = (*INTAKE_RESOURCES, *EXTRA_RESOURCES)


def settings_for(target, template):
    import fastjsonschema

    profile = target["profile"]
    fastjsonschema.validate(PROFILE, profile, use_default=False)
    site = target["site"]
    parts = urlsplit(site)
    if (
        parts.scheme != "https"
        or not parts.hostname
        or parts.username
        or parts.password
        or parts.query
        or parts.fragment
    ):
        raise ValueError("Use an HTTPS SharePoint site URL without user info, a query or a fragment")
    resources = target["resources"]
    extended = any(v["SchemaName"] == "jmow_RecruitmentResources" for v in template["EnvironmentVariables"])
    required = RESOURCES if extended else INTAKE_RESOURCES
    if set(resources) != set(required) or len(set(resources.values())) != len(required):
        raise ValueError("Supply a distinct list or library GUID for every resource")
    if any(str(UUID(v)) != v for v in resources.values()):
        raise ValueError("Use canonical lowercase GUIDs")
    if len(set(profile["questions"].values())) != len(profile["questions"]):
        raise ValueError("Question IDs must be distinct")
    encoded = json.dumps(profile, ensure_ascii=False, separators=(",", ":"))
    if len(encoded.encode("utf-16-le")) // 2 > 2000:
        raise ValueError("The intake profile exceeds the environment variable limit")
    values = {"Site": site, "IntakeProfile": encoded, "FormId": profile["formId"], **resources}
    env = [{"SchemaName": "jmow_" + key, "Value": val} for key, val in sorted(values.items())]
    if {e["SchemaName"] for e in template["EnvironmentVariables"]} != {e["SchemaName"] for e in env}:
        raise ValueError("The binding inputs do not match the solution deployment template")
    snapshot = {"profile": profile, "Site": site, **{k: resources[k] for k in INTAKE_RESOURCES}}
    row = {
        "Title": profile["namespace"],
        "IntakeKey": profile["namespace"],
        "SourceFormId": profile["formId"],
        "ReferencePrefix": profile["referencePrefix"],
        "SourceSnapshot": json.dumps(snapshot, ensure_ascii=False, separators=(",", ":")),
    }
    if extended:
        row.update({key + "Id": resources[key] for key in EXTRA_RESOURCES})
    return {**template, "EnvironmentVariables": env}, row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("template", type=Path)
    parser.add_argument("target", type=Path)
    parser.add_argument("output", type=Path, help="New private directory for the generated files")
    args = parser.parse_args()
    result, row = settings_for(json.loads(args.target.read_bytes()), json.loads(args.template.read_bytes()))
    args.output.mkdir(mode=0o700)
    for name, data in [("deployment-settings.json", result), ("source-binding-row.json", row)]:
        (args.output / name).write_text(json.dumps(data, indent=2) + "\n")
