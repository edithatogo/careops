# Copyright 2026 CareOps contributors. SPDX-License-Identifier: Apache-2.0
"""Compare this build with a local PAC unpack and blank create-settings output."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from defusedxml.ElementTree import fromstring

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build


def canonical(text):
    if "<!" in text or len(text) > 65536:
        raise ValueError("Unexpected XML declaration or size")
    document = fromstring(text, forbid_dtd=True)
    roots = document.find("./SolutionManifest/RootComponents")
    if roots is not None:
        roots[:] = sorted(roots, key=lambda node: sorted(node.attrib.items()))
    return ET.canonicalize(ET.tostring(document, encoding="unicode"), strip_text=True)


def check(unpacked, settings):
    expected = build.files()
    paths = list(unpacked.rglob("*"))
    if (unpacked.is_symlink() or any(p.is_symlink() for p in paths)
            or {p.relative_to(unpacked).as_posix() for p in paths if p.is_file()} != set(expected)):
        raise ValueError("Unexpected unpacked component inventory")
    for relative, source in expected.items():
        observed = (unpacked / relative).read_text(encoding="utf-8-sig")
        if relative.endswith(".xml"):
            observed, source = canonical(observed), canonical(source)
        if observed != source:
            raise ValueError("Component changed during round trip")
    variables = [{"SchemaName": build.schema_name(key), "Name": {"Default": key, "ByLcid": {"1033": key}},
                  "TypeId": 100000000, "IsRequired": True, "Value": ""} for key in sorted(build.SLOTS)]
    blank = {"EnvironmentVariables": variables, "ConnectionReferences": [{
        "LogicalName": build.REFERENCE, "ConnectorId": build.CONNECTOR, "ConnectionId": ""}], "CopilotAgents": []}
    # Retain duplicate properties and JSON scalar types in the comparison.
    def pairs(items):
        return sorted(items, key=lambda item: item[0])

    def normalize(text):
        return json.dumps(json.loads(text, object_pairs_hook=pairs), allow_nan=False)

    if normalize(settings.read_text(encoding="utf-8-sig")) != normalize(json.dumps(blank)):
        raise ValueError("Settings must be the complete untouched blank PAC template")


def validate_schema(path):
    from jsonschema import Draft4Validator

    data = path.read_bytes()
    if sha256(data).hexdigest() != "7795118ae8a8dcfe7bdf0b84229be08cde8bc7ebd9eeac9e6c372746c520499d":
        raise ValueError("Unrecognised Microsoft workflow schema")
    validator = Draft4Validator(json.loads(data))
    for name in build.CHECKS:
        validator.validate(build.flow(name)["properties"]["definition"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("unpacked", "settings", "schema"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    check(args.unpacked, args.settings)
    validate_schema(args.schema)
    print("PAC components, blank settings and workflow schema verified offline")
