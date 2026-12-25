# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Generate an unbound, stopped development solution from closed source constants."""
import argparse
import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5
from xml.etree import ElementTree as ET

SOLUTION = "CareOpsClinicalRegistries"
VERSION = "0.1.0.0"
API = "shared_sharepointonline"
CONNECTOR = "/providers/Microsoft.PowerApps/apis/" + API
REFERENCE = "corx_registry_sharepoint"
SCHEMA = "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#"
SITE = "RegistrySiteUrl"
# Every read needs both an exact item number and an independently expected key.
CHECKS = {
    "Participation": (("Participation", "ParticipationKey"),),
    "Review": (("Request", "RequestKey"), ("History", "ReviewEventKey"),
               ("Participation", "ParticipationID")),
    "ResearchLink": (("ResearchLink", "LinkKey"), ("Participation", "ParticipationKey")),
}
SLOTS = (SITE, "ParticipationListId", "RequestListId", "HistoryListId", "ResearchLinkListId")
SECURE = {"secureData": {"properties": ["inputs", "outputs"]}}


def schema_name(slot):
    return "corx_" + slot


def parameter(slot):
    return f"{slot} ({schema_name(slot)})"


def workflow_id(name):
    return str(uuid5(NAMESPACE_URL, f"https://github.com/edithatogo/careops/{SOLUTION}/{name}"))


def body(table, column):
    return f"body('Read_{table}')?['{column}']"


def matches(left, right):
    # Base64 makes key comparison case sensitive even in a case-folding runtime.
    a, b = (f"string(coalesce({v}, ''))" for v in (left, right))
    return f"and(not(empty(trim({a}))), equals(base64({a}), base64({b})))"


def stop(code):
    return {"type": "Terminate", "inputs": {"runStatus": "Failed", "runError": {
        "code": code, "message": "Registry check could not confirm the supplied references."}},
        "runAfter": {}}


def flow(name):
    properties, tests, preflight, reads = {}, [], [], {}
    params = {"$authentication": {"type": "SecureObject", "defaultValue": {}},
              "$connections": {"type": "Object", "defaultValue": {}}}
    after = {}
    for table, key in CHECKS[name]:
        slot = table + "ListId"
        for field in (SITE, slot):
            params[parameter(field)] = {"type": "String", "metadata": {"schemaName": schema_name(field)}}
        item = table + "ItemId"
        properties[item] = {"type": "integer", "minimum": 1, "maximum": 2147483647, "title": item}
        properties[key] = {"type": "string", "minLength": 1, "maxLength": 255, "title": key}
        number = f"triggerBody()?['{item}']"
        preflight.extend([f"greater({number}, 0)", f"lessOrEquals({number}, 2147483647)",
                          f"not(empty(trim(triggerBody()?['{key}'])))"])
        action = "Read_" + table
        reads[action] = {"type": "OpenApiConnection", "runAfter": after, "runtimeConfiguration": SECURE,
                         "inputs": {"host": {"apiId": CONNECTOR, "connectionName": API, "operationId": "GetItem"},
                                    "parameters": {"dataset": f"@parameters('{parameter(SITE)}')",
                                                   "table": f"@parameters('{parameter(slot)}')", "id": "@" + number},
                                    "retryPolicy": {"type": "None"}}}
        after = {action: ["Succeeded"]}
        tests.extend([f"equals({body(table, 'ID')}, {number})",
                      matches(body(table, key), f"triggerBody()?['{key}']")])
    if name == "Participation":
        for key in ("RegistrySourceID", "ExpectedVersion"):
            properties[key] = {"type": "string", "minLength": 1, "maxLength": 255, "title": key}
        tests.extend([matches(body("Participation", "RegistrySourceID"), "triggerBody()?['RegistrySourceID']"),
                      matches(body("Participation", "@odata.etag"), "triggerBody()?['ExpectedVersion']")])
    elif name == "Review":
        tests.append(matches(body("Request", "RequestKey"), body("History", "RequestKey")))
        tests.extend(matches(body("Participation", key), body("History", key))
                     for key in ("ParticipationID", "RegistrySourceID", "FacilityCode"))
        tests.append("equals(base64(string(coalesce(body('Read_Participation')?['ServiceCode'], ''))), "
                     "base64(string(coalesce(body('Read_History')?['ServiceCode'], ''))))")
    elif name == "ResearchLink":
        tests.append(matches(body("ResearchLink", "RegistrySourceID"), body("Participation", "RegistrySourceID")))
        tests.append(matches(body("ResearchLink", "RecordState") + "?['Value']", "'source_reviewed'"))
        tests.append(matches(body("ResearchLink", "RIMSKey"), "triggerBody()?['RIMSKey']"))
        properties["RIMSKey"] = {"type": "string", "minLength": 1, "maxLength": 255, "title": "RIMSKey"}
    reads["Check_references"] = {
        "type": "If", "runAfter": after, "expression": "@and(" + ", ".join(tests) + ")",
        "actions": {"Matched": {"type": "Compose", "inputs": "References matched", "runAfter": {}}},
        "else": {"actions": {"Mismatch": stop("ReferenceMismatch")}}}
    trigger = {"type": "Request", "kind": "Button", "inputs": {"schema": {
        "type": "object", "additionalProperties": False, "properties": properties, "required": list(properties)}},
        "runtimeConfiguration": {"secureData": {"properties": ["outputs"]}}}
    definition = {"$schema": SCHEMA, "contentVersion": "1.0.0.0", "parameters": params,
                  "triggers": {"manual": trigger}, "outputs": {},
                  "actions": {"Validate": {"type": "If", "runAfter": {},
                                           "expression": "@and(" + ", ".join(preflight) + ")",
                                           "actions": reads, "else": {"actions": {"Invalid": stop("InvalidInput")}}}}}
    reference = {"runtimeSource": "embedded", "api": {"name": API},
                 "connection": {"connectionReferenceLogicalName": REFERENCE}}
    return {"schemaVersion": "1.0.0.0", "properties": {"definition": definition, "templateName": None,
                                                     "connectionReferences": {API: reference}}}


def xml(root):
    ET.indent(root)
    return ET.tostring(root, encoding="unicode") + "\n"


def fields(parent, **values):
    for key, value in values.items():
        ET.SubElement(parent, key).text = value


def label(parent, title):
    ET.SubElement(ET.SubElement(parent, "LocalizedNames"), "LocalizedName",
                  description=title, languagecode="1033")
    ET.SubElement(parent, "Descriptions")


def files():
    result = {}
    root = ET.Element("ImportExportXml", version="9.1.0.643", SolutionPackageVersion="9.1",
                      languagecode="1033", generatedBy="CrmLive")
    manifest = ET.SubElement(root, "SolutionManifest")
    fields(manifest, UniqueName=SOLUTION)
    label(manifest, "CareOps Clinical Registries")
    fields(manifest, Version=VERSION, Managed="0")
    publisher = ET.SubElement(manifest, "Publisher")
    fields(publisher, UniqueName="CareOpsRegistry")
    label(publisher, "CareOps Registry")
    fields(publisher, CustomizationPrefix="corx", CustomizationOptionValuePrefix="72134")
    ET.SubElement(publisher, "Addresses")
    roots = ET.SubElement(manifest, "RootComponents")
    custom = ET.Element("ImportExportXml")
    for tag in ("Entities", "Roles", "Workflows", "FieldSecurityProfiles", "Templates", "EntityMaps",
                "EntityRelationships", "OrganizationSettings", "optionsets", "CustomControls",
                "SolutionPluginAssemblies", "EntityDataProviders"):
        ET.SubElement(custom, tag)
    fields(ET.SubElement(custom, "Languages"), Language="1033")
    connection = ET.SubElement(ET.SubElement(custom, "connectionreferences"), "connectionreference",
                               connectionreferencelogicalname=REFERENCE)
    fields(connection, connectionreferencedisplayname="Registry SharePoint", connectorid=CONNECTOR,
           iscustomizable="1", promptingbehavior="0", statecode="0", statuscode="1")
    result["Other/Customizations.xml"] = xml(custom)
    for name in CHECKS:
        uid = workflow_id(name)
        title = "Registry check - " + name
        path = f"Workflows/{name}-{uid.upper()}.json"
        ET.SubElement(roots, "RootComponent", type="29", id="{" + uid + "}", behavior="0")
        workflow = ET.Element("Workflow", WorkflowId="{" + uid + "}", Name=title, Description=title)
        fields(workflow, JsonFileName="/" + path, Type="1", Subprocess="0", Category="5", Mode="0", Scope="4",
               OnDemand="0", TriggerOnCreate="0", TriggerOnDelete="0", AsyncAutodelete="0",
               SyncWorkflowLogOnFailure="0", StateCode="0", StatusCode="1", RunAs="1", IsTransacted="1",
               IntroducedVersion=VERSION, IsCustomizable="1", BusinessProcessType="0",
               IsCustomProcessingStepAllowedForOtherPublishers="0", ModernFlowType="0", PrimaryEntity="none")
        label(workflow, title)
        result[path + ".data.xml"] = xml(workflow)
        result[path] = json.dumps(flow(name), indent=2) + "\n"
    for slot in SLOTS:
        key = schema_name(slot)
        ET.SubElement(roots, "RootComponent", type="380", schemaName=key, behavior="0")
        variable = ET.Element("environmentvariabledefinition", schemaname=key)
        ET.SubElement(ET.SubElement(variable, "displayname", default=slot), "label",
                      description=slot, languagecode="1033")
        fields(variable, introducedversion=VERSION, iscustomizable="1", isrequired="1", type="100000000")
        result[f"environmentvariabledefinitions/{key}/environmentvariabledefinition.xml"] = xml(variable)
    ET.SubElement(manifest, "MissingDependencies")
    result["Other/Solution.xml"] = xml(root)
    return result


def build(destination):
    output = files()
    destination.mkdir(mode=0o700)
    for relative, content in output.items():
        path = destination / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8", newline="\n") as handle:
            handle.write(content)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="New, empty path outside source control")
    build(parser.parse_args().destination)
