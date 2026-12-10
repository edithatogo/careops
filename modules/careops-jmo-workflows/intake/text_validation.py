"""Run the recruitment text constraints outside connector-backed Parse JSON."""

from string import ascii_uppercase, digits

from clinician_onboarding import validation as text

from .contracts import PROFILE, TOKEN

LOWER_KEY = text.LOWER_ALNUM + "/-"
HEX = digits + "abcdef"
RESPONSE_ID = "^[1-9][0-9]{0,9}$"

# Match the source schemas exactly. A new pattern must supply its own WDL check.
FORMATS = {
    TOKEN["pattern"]: text.token,
    PROFILE["properties"]["namespace"]["pattern"]: text.guid,
    PROFILE["properties"]["referencePrefix"]["pattern"]: lambda value: text.reference(
        value, ascii_uppercase, ascii_uppercase + digits, 2, 10
    ),
    "^[A-Z][A-Za-z0-9-]{1,119}$": lambda value: text.reference(
        value, ascii_uppercase, text.ALNUM + "-", 2, 120
    ),
    "^[a-z0-9][a-z0-9/-]{1,239}$": lambda value: text.reference(value, text.LOWER_ALNUM, LOWER_KEY, 2, 240),
    "^[a-z0-9][a-z0-9/-]{1,159}$": lambda value: text.reference(value, text.LOWER_ALNUM, LOWER_KEY, 2, 160),
    "^[a-z0-9._+-]{1,100}@[a-z0-9.-]{1,100}$": text.email,
    "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$": text.utc,
    "^[a-f0-9]{64}$": lambda value: f"and(equals(length({value}),64),{text.only_chars(value, HEX)})",
    r"\S": lambda value: f"not(empty(trim({value})))",
    RESPONSE_ID: lambda value: text.reference(f"string({value})", "123456789", digits, 1, 10),
}


def record_formats(value, schema):
    """Check present patterned fields of a parsed record. Check array items in their own loops."""
    fields = {}

    def collect(node, path=(), nullable=False):
        variants = node.get("anyOf", ())
        nullable = nullable or any(variant.get("type") == "null" for variant in variants)
        if "pattern" in node:
            constraint = (node["pattern"], nullable)
            if fields.setdefault(path, constraint) != constraint:
                raise ValueError(f"Conflicting text constraints for {path}")
        for key, field in node.get("properties", {}).items():
            collect(field, (*path, key))
        for variant in variants:
            collect(variant, path, nullable)

    collect(schema)
    checks = []
    for path, (pattern, nullable) in fields.items():
        *parents, key = path
        parent = value + "".join(f"?['{part}']" for part in parents)
        field = f"{parent}?['{key}']"
        test = FORMATS[pattern](f"coalesce({field},'')")
        if nullable:
            # Compare the JSON representation so an empty string cannot pass as null.
            wrapped = f"string(addProperty(json('{{}}'),'value',{field}))"
            test = f"""or(equals({wrapped},string(json('{{"value":null}}'))),{test})"""
        checks.append(f"if(contains(coalesce({parent},json('{{}}')),'{key}'),{test},true)")
    if not checks:
        raise ValueError("The record has no text constraints")
    return checks[0] if len(checks) == 1 else text.all_of(*checks)
