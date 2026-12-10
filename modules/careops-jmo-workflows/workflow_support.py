"""Shared Power Automate actions and solution packaging primitives."""

import hashlib
import json
from uuid import UUID, uuid5
from defusedxml import ElementTree as SafeET
from xml.etree.ElementTree import Element, ElementTree, SubElement, indent, register_namespace, tostring

SP = "shared_sharepointonline"
NAMESPACE = UUID("871aa68a-fc57-49ca-9907-71bb3fef4ecd")
LANGUAGE = "1033"


def step(kind, after=None, **properties):
    deps = {after: ["Succeeded"]} if isinstance(after, str) else after or {}
    return {"type": kind, "runAfter": deps, **properties}


def api(operation, params, after=None, connector=SP):
    return step(
        "OpenApiConnection",
        after,
        inputs={
            "host": {
                "apiId": "/providers/Microsoft.PowerApps/apis/" + connector,
                "connectionName": connector,
                "operationId": operation,
            },
            "parameters": params,
        },
    )


def branch(expression, actions, otherwise=None, after=None):
    return step(
        "If",
        after,
        expression="@" + expression,
        actions=actions,
        **({"else": {"actions": otherwise}} if otherwise else {}),
    )


def loop(values, actions, after=None):
    return step("Foreach", after, foreach="@" + values, actions=actions, operationOptions="Sequential")


def append(variable, value, after=None):
    return step("AppendToArrayVariable", after, inputs={"name": variable, "value": value})


def stop(code):
    return step(
        "Terminate",
        inputs={
            "runStatus": "Failed",
            "runError": {"code": code, "message": "Inspect the restricted intake run and source key."},
        },
    )


def parse(value, schema, after=None):
    return step("ParseJson", after, inputs={"content": value, "schema": schema})


def compose(value, after=None):
    return step("Compose", after, inputs=value)


def identifier(*parts):
    return str(uuid5(NAMESPACE, "/".join(parts)))


def bracket(value):
    return "{" + value + "}"


def node(parent, tag, content=None, **attributes):
    child = SubElement(parent, tag, attributes)
    if content is not None:
        child.text = str(content)
    return child


def elements(parent, pairs):
    for name, value in pairs.items():
        node(parent, name, value)


def localized(parent, value, container="LocalizedNames", item="LocalizedName"):
    node(node(parent, container), item, description=value, languagecode=LANGUAGE)


def save_xml(path, root, *, xml_declaration=True):
    path.parent.mkdir(parents=True, exist_ok=True)
    indent(root)
    ElementTree(root).write(path, encoding="utf-8", xml_declaration=xml_declaration)


def save_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def digest(data):
    return hashlib.sha256(data).hexdigest()
