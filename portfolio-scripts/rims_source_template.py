"""Reversible, non-deployable source projection; private bindings never enter Git.

SPDX-License-Identifier: Apache-2.0
This module performs no network, deployment, activation or send operation.
"""
from __future__ import annotations

import copy
import hashlib
import json
import re

SCHEMA = "careops-rims.private-binding-source/1"
TOKEN = re.compile(r"\{\{private\.([a-z][a-z0-9_-]*)\}\}")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def transform(value, substitute):
    """Preserve all object keys, unknown properties, arrays and scalar types."""
    if isinstance(value, dict):
        return {key: transform(item, substitute) for key, item in value.items()}
    if isinstance(value, list):
        return [transform(item, substitute) for item in value]
    return substitute(value) if isinstance(value, str) else value


def project(properties):
    # Control-plane metadata, callback URLs, creator and environment are private.
    result = {key: copy.deepcopy(properties[key])
              for key in ("definition", "connectionReferences")}
    if not all(isinstance(value, dict) for value in result.values()):
        raise ValueError("Definition and exact connection references required")
    if any(not isinstance(result["definition"].get(key), dict)
           for key in ("actions", "triggers")):
        raise ValueError("A complete parsed definition is required")
    return result


def export(properties, bindings, *, whole_values=False):
    """Replace reviewed spans or complete string values with private bindings.

    Detection/rights review remains the caller's responsibility. No inferred
    anonymisation or permission to upload follows from successful substitution.
    """
    original = project(properties)
    if TOKEN.search(json.dumps(original)):
        raise ValueError("Source collides with the reserved binding syntax")
    if not isinstance(bindings, dict) or not bindings:
        raise ValueError("Explicit private literal bindings required")
    if (any(not re.fullmatch(r"[a-z][a-z0-9_-]*", key) for key in bindings)
            or any(not isinstance(value, str) or not value for value in bindings.values())
            or len(set(bindings.values())) != len(bindings)):
        raise ValueError("Unique named nonempty private literals required")
    inverse = {value: key for key, value in bindings.items()}
    counts = dict.fromkeys(bindings, 0)
    pattern = None if whole_values else re.compile("|".join(
        re.escape(value) for value in sorted(inverse, key=len, reverse=True)
    ))

    def token(key):
        counts[key] += 1
        return "{{private." + key + "}}"

    def substitute(text):
        if pattern is None:
            key = inverse.get(text)
            return text if key is None else token(key)
        return pattern.sub(lambda match: token(inverse[match[0]]), text)

    source = {"schema": SCHEMA, "sourceOnly": True, "deployable": False,
              "emailDelivery": "Off", "properties": transform(original, substitute),
              "bindings": [{"key": key, "occurrences": count}
                           for key, count in counts.items() if count]}
    source["properties"]["state"] = "Stopped"
    private = {"schema": SCHEMA, "source_sha256": digest(original),
               "template_sha256": digest(source),
               "bindings": {key: bindings[key] for key, count in counts.items() if count}}
    if restore(source, private) != original:
        raise ValueError("Exact private inverse comparison failed")
    return source, private


def restore(source, private):
    """Offline comparison only: never return a deployable control-plane payload."""
    if (source.get("schema") != SCHEMA or private.get("schema") != SCHEMA
            or source.get("sourceOnly") is not True or source.get("deployable") is not False
            or source.get("emailDelivery") != "Off"
            or source.get("properties", {}).get("state") != "Stopped"
            or digest(source) != private.get("template_sha256")):
        raise ValueError("Unchanged non-deployable source and exact private map required")
    counts = dict.fromkeys(private["bindings"], 0)

    def substitute(text):
        def replace(match):
            key = match[1]
            if key not in counts:
                raise ValueError("Missing exact private binding")
            counts[key] += 1
            return private["bindings"][key]
        return TOKEN.sub(replace, text)

    result = transform(project(source["properties"]), substitute)
    if ([{"key": key, "occurrences": count} for key, count in counts.items()]
            != source["bindings"] or digest(result) != private.get("source_sha256")):
        raise ValueError("Private binding counts or restored source digest differ")
    return result
