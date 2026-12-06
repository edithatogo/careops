"""Tenant-free typed snapshot preparation for standard SharePoint file writes.

No Power Platform connection, manifest publication, recipient send or file write.
Native solution-aware flow must stage, read back and commit separately.
"""
from __future__ import annotations
import hashlib
import json
from datetime import date, datetime
import math
import re

TYPES = {"string", "integer", "number", "boolean", "object", "array"}
DECIMAL_PATTERN = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?\Z")


def _check_typed_string(value, spec):
    logical = spec.get("x-rims-logical-type")
    if logical == "decimal" and not DECIMAL_PATTERN.fullmatch(value):
        raise ValueError("invalid exact-decimal text")
    fmt = spec.get("format")
    try:
        if fmt == "date":
            if date.fromisoformat(value).isoformat() != value:
                raise ValueError("noncanonical date")
        elif fmt == "date-time":
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if parsed.tzinfo is None or parsed.utcoffset() is None:
                raise ValueError("timestamp timezone required")
    except ValueError as exc:
        raise ValueError("typed date/time value invalid") from exc



def _hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def build(source_id, run_id, rows, fields, *, captured_utc, source_revision, complete):
    if not complete:
        raise ValueError("incomplete source cannot become a committed snapshot")
    if not all(isinstance(x, str) and x for x in (source_id, run_id, captured_utc, source_revision)):
        raise ValueError("missing identity or capture time")
    _check_typed_string(captured_utc, {"format": "date-time"})
    if not isinstance(rows, list) or not all(isinstance(x, dict) for x in rows):
        raise ValueError("rows must be objects")
    if not isinstance(fields, list) or not fields:
        raise ValueError("field contract required")
    properties = {}
    for field in fields:
        if not isinstance(field, dict) or not isinstance(field.get("name"), str):
            raise ValueError("invalid field definition")
        name, kind = field["name"], field.get("type")
        if not name or name in properties or kind not in TYPES:
            raise ValueError("duplicate or invalid typed field")
        spec = {"type": [kind, "null"] if field.get("nullable") else kind}
        fmt = field.get("format")
        logical = field.get("logical_type")
        if fmt is not None:
            if kind != "string" or fmt not in ("date", "date-time"):
                raise ValueError("unsupported format/type pair")
            spec["format"] = fmt
        if logical is not None:
            if kind != "string" or logical != "decimal" or fmt is not None:
                raise ValueError("exact-decimal requires a string field")
            spec["x-rims-logical-type"] = "decimal"
            spec["pattern"] = DECIMAL_PATTERN.pattern
        properties[name] = spec
    required = {field["name"] for field in fields if not field.get("nullable")}
    for row in rows:
        if not required.issubset(row):
            raise ValueError("required source field absent")
        if not set(row).issubset(properties):
            raise ValueError("unmapped source field: preserve source in Bronze instead")
        for name, value in row.items():
            spec = properties[name]
            choices = spec["type"] if isinstance(spec["type"], list) else [spec["type"]]
            if value is None:
                if "null" not in choices:
                    raise ValueError("unexpected null")
                continue
            test = {"string": lambda: isinstance(value, str),
                    "integer": lambda: type(value) is int,
                    "number": lambda: type(value) in (int, float),
                    "boolean": lambda: type(value) is bool,
                    "object": lambda: isinstance(value, dict),
                    "array": lambda: isinstance(value, list)}
            if not any(test[c]() for c in choices if c != "null"):
                raise ValueError("field datatype mismatch")
            if isinstance(value, float) and not math.isfinite(value):
                raise ValueError("non-finite numeric value")
            if isinstance(value, str):
                _check_typed_string(value, spec)
    schema = {"$schema": "https://json-schema.org/draft/2020-12/schema",
              "type": "array", "items": {"type": "object", "properties": properties,
              "required": sorted(required), "additionalProperties": False},
              "x-note": "Timestamps and exact-decimal numbers must use typed string conventions."}
    data = {"schema": "careops-rims.snapshot/1", "source_id": source_id,
            "run_id": run_id, "captured_utc": captured_utc,
            "source_revision": source_revision, "rows": rows}
    manifest = {"schema": "careops-rims.snapshot-manifest/1",
                "source_id": source_id, "run_id": run_id,
                "status": "staged", "count": len(rows),
                "rows_sha256": _hash(data), "schema_sha256": _hash(schema),
                "native_committed": False}
    return {"rows": data, "json_schema": schema, "manifest": manifest}


def render_bytes(snapshot):
    """Canonical UTF-8 output for deterministic file-backed reporting.

    This is a derived snapshot hash, NOT the raw Bronze provider byte identity.
    Actual SharePoint writing and readback are separate native operations.
    """
    return {
        "rows.json": json.dumps(
            snapshot["rows"], sort_keys=True, ensure_ascii=False,
            separators=(",", ":"), allow_nan=False,
        ).encode("utf-8"),
        "schema.json": json.dumps(
            snapshot["json_schema"], sort_keys=True, ensure_ascii=False,
            separators=(",", ":"), allow_nan=False,
        ).encode("utf-8"),
    }


def verify_byte_readback(snapshot, *, persisted_rows_bytes, persisted_schema_bytes):
    """Refuse even a semantically equal but byte-modified native readback."""
    if not isinstance(persisted_rows_bytes, bytes) or not isinstance(persisted_schema_bytes, bytes):
        raise ValueError("native readback must supply bytes")
    marker = snapshot["manifest"]
    if hashlib.sha256(persisted_rows_bytes).hexdigest() != marker["rows_sha256"]:
        raise ValueError("native rows bytes differ")
    if hashlib.sha256(persisted_schema_bytes).hexdigest() != marker["schema_sha256"]:
        raise ValueError("native schema bytes differ")
    return verify_readback(
        snapshot,
        persisted_rows=json.loads(persisted_rows_bytes),
        persisted_schema=json.loads(persisted_schema_bytes),
    )


def verify_readback(snapshot, *, persisted_rows, persisted_schema):
    marker = snapshot["manifest"]
    if _hash(persisted_rows) != marker["rows_sha256"]:
        raise ValueError("persisted rows not equal to staging source")
    if _hash(persisted_schema) != marker["schema_sha256"]:
        raise ValueError("persisted schema not equal to staging source")
    if len(persisted_rows.get("rows", [])) != marker["count"]:
        raise ValueError("row count changed")
    if persisted_rows.get("source_id") != marker["source_id"] or persisted_rows.get("run_id") != marker["run_id"]:
        raise ValueError("source identity mismatch")
    return {"readback_valid": True, "native_commit_authorised": False,
            "next_action": "qualified native completion-marker step only"}

# Reusable standard file projection; the existing typed JSON remains authoritative.
_PROJECTION_FIELDS = ("__careops_missing", "__careops_null", "__careops_escaped")
_FORMULA_PREFIXES = ("=", "+", "-", "@", "＝", "＋", "－", "＠", "'")


def _csv_text(value: str) -> tuple[str, bool]:
    # Escape formula-like strings and preserve existing apostrophes explicitly.
    # CSV consumers must use the schema and the accompanying state/escape columns;
    # spreadsheet import heuristics are not a typed restoration mechanism.
    if value.startswith(("\t", "\r", "\n")) or value.lstrip().startswith(_FORMULA_PREFIXES):
        return "'" + value, True
    return value, False


def render_csv_projection(snapshot: dict) -> dict[str, bytes]:
    """Derive CSV from the exact staged typed JSON, with no native writes.

    Null, absent and empty-string values remain distinguishable. The canonical
    JSON/schema are retained alongside the spreadsheet-safe derivative. A hash
    is evidence of bytes, not permission to publish or a native commit receipt.
    """
    import csv
    import io

    marker = snapshot["manifest"]
    if marker.get("status") != "staged" or marker.get("native_committed") is not False:
        raise ValueError("Expected an uncommitted staged snapshot")
    files = render_bytes(snapshot)
    verify_byte_readback(snapshot, persisted_rows_bytes=files["rows.json"],
                         persisted_schema_bytes=files["schema.json"])
    fields = list(snapshot["json_schema"]["items"]["properties"])
    if set(fields) & set(_PROJECTION_FIELDS):
        raise ValueError("Reserved projection field")
    # Header order derives from the same canonical schema, rather than caller
    # insertion order; use sorted fields for reproducible cross-source exports.
    fields.sort()
    header = [_csv_text(name) for name in fields]
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\r\n")
    writer.writerow([value for value, _ in header] + list(_PROJECTION_FIELDS))
    for row in snapshot["rows"]["rows"]:
        cells, missing, null, escaped = [], [], [], []
        for field in fields:
            if field not in row:
                missing.append(field)
                cells.append("")
            elif row[field] is None:
                null.append(field)
                cells.append("")
            elif isinstance(row[field], str):
                value, changed = _csv_text(row[field])
                cells.append(value)
                if changed:
                    escaped.append(field)
            else:
                cells.append(json.dumps(row[field], ensure_ascii=False, sort_keys=True,
                                        separators=(",", ":"), allow_nan=False))
        writer.writerow(cells + [json.dumps(state, ensure_ascii=False, separators=(",", ":"))
                                 for state in (missing, null, escaped)])
    files["rows.csv"] = output.getvalue().encode("utf-8")
    receipt = {
        "schema": "careops.tabular-projection/1",
        "source_id": marker["source_id"],
        "run_id": marker["run_id"],
        "source_revision": snapshot["rows"]["source_revision"],
        "captured_utc": snapshot["rows"]["captured_utc"],
        "count": marker["count"],
        "fields": fields,
        "escapedHeaders": [name for name, (_, changed) in zip(fields, header) if changed],
        "files": {name: hashlib.sha256(data).hexdigest() for name, data in files.items()},
        "native_write_authorised": False,
    }
    files["projection.json"] = json.dumps(receipt, ensure_ascii=False, sort_keys=True,
                                         separators=(",", ":"), allow_nan=False).encode("utf-8")
    return files

# Bounded, optional workbook renderer for the same standard data projection.
# No new dependency in the base snapshot path; the caller selects the existing
# exact-lock workbook provider via the established workbook security guard.
def render_xlsx_projection(snapshot: dict, *, workbook_module) -> dict[str, bytes]:
    """Return CSV, JSON and literal-text XLSX with independent logical readback.

    Excel cannot represent every typed JSON value exactly (e.g. long integer
    identities). Preserve the CSV text representation and state/escape columns
    instead of silently converting numbers, dates or formulas. Typed JSON is
    authoritative. This is local preparation, never native write authority.
    """
    import csv
    import io

    if (getattr(workbook_module, "__name__", None) != "openpyxl"
            or getattr(workbook_module, "LXML", None) is not False
            or getattr(workbook_module, "DEFUSEDXML", None) is not True):
        raise ValueError("Qualified workbook provider required")
    files = render_csv_projection(snapshot)
    if len(files["rows.csv"]) > 32_000_000:
        raise ValueError("Workbook projection exceeds byte budget")
    table = list(csv.reader(io.StringIO(files["rows.csv"].decode("utf-8"))))
    width = len(table[0])
    if len(table) > 100_001 or width > 256 or len(table) * width > 1_000_000:
        raise ValueError("Workbook projection exceeds cell budget")
    for row in table:
        if len(row) != width:
            raise ValueError("Nonrectangular projection")
        for value in row:
            # Refuse instead of allowing workbook-library truncation or XML
            # character substitution. Excel's limit counts UTF-16 code units.
            if (len(value.encode("utf-16-le")) // 2 > 32767
                    or any(ord(c) < 32 and c not in "\t\r\n" or ord(c) in (0xfffe, 0xffff)
                           for c in value)):
                raise ValueError("Unsupported workbook cell representation")
    book = workbook_module.Workbook()
    try:
        sheet = book.active
        sheet.title = "Rows"
        for i, values in enumerate(table, start=1):
            for j, value in enumerate(values, start=1):
                cell = sheet.cell(row=i, column=j, value=value)
                cell.data_type = "s"
        buffer = io.BytesIO()
        book.save(buffer)
    finally:
        book.close()
    raw = buffer.getvalue()
    # Reopen only our own generated bytes through the qualified entity-safe
    # provider; refuse any changed shape, active formula or lost literal text.
    readback = workbook_module.load_workbook(io.BytesIO(raw), read_only=True,
                                             data_only=False, keep_links=False)
    try:
        if readback.sheetnames != ["Rows"]:
            raise ValueError("Unexpected workbook sheets")
        sheet = readback["Rows"]
        if sheet.max_row != len(table) or sheet.max_column != width:
            raise ValueError("Workbook readback shape mismatch")
        for cells, expected in zip(sheet.iter_rows(), table, strict=True):
            for cell, value in zip(cells, expected, strict=True):
                actual = "" if cell.value is None else cell.value
                if actual != value or (cell.value is not None and cell.data_type != "s"):
                    raise ValueError("Workbook readback value or type mismatch")
    finally:
        readback.close()
    files["rows.xlsx"] = raw
    receipt = json.loads(files["projection.json"])
    receipt["files"]["rows.xlsx"] = hashlib.sha256(raw).hexdigest()
    receipt["xlsx_logical_readback"] = True
    receipt["xlsx_cell_encoding"] = "literal-text"
    files["projection.json"] = json.dumps(receipt, ensure_ascii=False, sort_keys=True,
                                         separators=(",", ":"), allow_nan=False).encode("utf-8")
    return files

# Reuse the existing source-only flow admission report, never raw flow payloads.
_FLOW_INVENTORY_TYPES = {
    "name": "string", "sha256": "string", "nested_actions": "integer",
    "action_groups": "integer", "connectors": "array", "premium_candidates": "array",
    "unqualified_connectors": "array", "source_included_writes": "integer",
    "personal_path_candidate": "boolean", "errors": "array",
    "source_only": "boolean", "native_verified": "boolean",
}


def build_flow_inventory_snapshot(report: dict, *, expected_archive_sha256: str,
                                  run_id: str, captured_utc: str,
                                  source_revision: str, complete: bool) -> dict:
    """Stage source-level audit metadata, retaining errors without native approval.

    Caller completeness and archive digest bind the selected source inventory;
    they do not prove completeness of a tenant or authenticity of native data.
    """
    required = {"schema", "source_archive_sha256", "flows", "summary",
                "core_scope", "source_only", "native_verified"}
    if (complete is not True or not isinstance(report, dict)
            or set(report) != required
            or report["schema"] != "careops-rims.flow-admission/1"
            or report["source_only"] is not True or report["native_verified"] is not False
            or not isinstance(expected_archive_sha256, str)
            or not re.fullmatch(r"[a-f0-9]{64}", expected_archive_sha256)
            or report["source_archive_sha256"] != expected_archive_sha256):
        raise ValueError("Unqualified or incomplete flow inventory")
    rows = report["flows"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= 256:
        raise ValueError("Bounded source flow inventory required")
    names = set()
    for row in rows:
        if (not isinstance(row, dict) or set(row) != set(_FLOW_INVENTORY_TYPES)
                or not isinstance(row["name"], str)
                or not re.fullmatch(r"[A-Za-z0-9_-]{1,96}", row["name"])
                or row["name"].casefold() in names
                or not isinstance(row["sha256"], str)
                or not re.fullmatch(r"[a-f0-9]{64}", row["sha256"])
                or row["source_only"] is not True or row["native_verified"] is not False):
            raise ValueError("Invalid flow audit row")
        names.add(row["name"].casefold())
        for field in ("nested_actions", "action_groups", "source_included_writes"):
            if type(row[field]) is not int or row[field] < 0:
                raise ValueError("Invalid audit count")
        if type(row["personal_path_candidate"]) is not bool:
            raise ValueError("Invalid path audit flag")
        for field in ("connectors", "premium_candidates", "unqualified_connectors", "errors"):
            values = row[field]
            if (not isinstance(values, list) or len(values) > 1024
                    or any(not isinstance(value, str)
                           or not re.fullmatch(r"[A-Za-z0-9_-]{1,160}", value) for value in values)
                    or len(values) != len(set(values))):
                raise ValueError("Invalid or unbounded audit metadata")
    scope = report["core_scope"]
    if (not isinstance(scope, list) or len(scope) > 256
            or any(not isinstance(name, str) or name.casefold() not in names for name in scope)
            or len(scope) != len(set(scope))):
        raise ValueError("Invalid source audit scope")
    expected = {
        "flow_count": len(rows),
        "nested_actions": sum(row["nested_actions"] for row in rows),
        "included_writes": sum(row["source_included_writes"] for row in rows),
        "premium_candidate_flows": sum(bool(row["premium_candidates"]) for row in rows),
        "unqualified_flows": sum(bool(row["unqualified_connectors"]) for row in rows),
        "personal_path_candidate_flows": sum(row["personal_path_candidate"] for row in rows),
        "invalid_flows": sum(bool(row["errors"]) for row in rows),
    }
    summary = report["summary"]
    if (not isinstance(summary, dict) or set(summary) != set(expected)
            or any(type(summary[key]) is not int or summary[key] != value
                   for key, value in expected.items())):
        raise ValueError("Source audit summary does not match rows")
    fields = [{"name": key, "type": kind} for key, kind in _FLOW_INVENTORY_TYPES.items()]
    retained = json.loads(json.dumps(sorted(rows, key=lambda row: row["name"]),
                                     ensure_ascii=False, allow_nan=False))
    return build("flow-inventory:" + expected_archive_sha256, run_id, retained, fields,
                 captured_utc=captured_utc, source_revision=source_revision, complete=True)


# Export the desired SharePoint schema compiled by standard_bootstrap. This is
# not a connector, a live inventory, an operational record or a deployment.
def build_sharepoint_schema_snapshot(inventory: dict, *, expected_inventory_sha256: str,
                                     run_id: str, captured_utc: str,
                                     source_revision: str, complete: bool) -> dict:
    """Project resources, scoped columns, shared columns and content types.

    The expected digest binds the caller-selected design inventory using the
    canonical JSON hash convention of this module. It does not authenticate
    the source or establish native permission, completeness or readback.
    """
    if (complete is not True or not isinstance(inventory, dict)
            or set(inventory) != {"schemaVersion", "resources", "siteColumns", "contentTypes"}
            or type(inventory["schemaVersion"]) is not int or inventory["schemaVersion"] != 1
            or not isinstance(expected_inventory_sha256, str)
            or not re.fullmatch(r"[a-f0-9]{64}", expected_inventory_sha256)
            or _hash(inventory) != expected_inventory_sha256):
        raise ValueError("Incomplete or mismatched desired SharePoint inventory")
    if any(not isinstance(inventory[key], list) or len(inventory[key]) > 512
           for key in ("resources", "siteColumns", "contentTypes")):
        raise ValueError("Unbounded SharePoint schema inventory")
    rows = []
    keys = set()
    field_types = {"Text", "Note", "Number", "Boolean", "DateTime", "Choice", "URL"}

    def internal_name(value):
        return isinstance(value, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,31}", value) is not None

    def bounded_text(value, limit):
        return (isinstance(value, str) and bool(value.strip()) and len(value) <= limit
                and all(ord(c) >= 32 and not 0xD800 <= ord(c) <= 0xDFFF for c in value))

    def add(kind, name, *, module="", resource="", **metadata):
        identity = [kind, module.casefold(), resource.casefold(), name.casefold()]
        key = _hash(identity)
        if key in keys or len(rows) >= 4096:
            raise ValueError("Duplicate or excessive schema row")
        keys.add(key)
        rows.append({"record_key": key, "record_type": kind, "name": name,
                     "module": module, "resource": resource,
                     "source_only": True, "native_verified": False, **metadata})

    def add_field(column, kind, *, module="", resource=""):
        required = {"name", "type", "id", "required", "unique", "indexed"}
        if (not isinstance(column, dict) or not required.issubset(column)
                or set(column) - required - {"options", "default"}
                or not internal_name(column["name"])
                or column["type"] not in field_types
                or not isinstance(column["id"], str)
                or not re.fullmatch(r"[a-fA-F0-9]{8}(?:-[a-fA-F0-9]{4}){3}-[a-fA-F0-9]{12}", column["id"])
                or any(type(column[flag]) is not bool for flag in ("required", "unique", "indexed"))):
            raise ValueError("Invalid desired SharePoint column")
        data = {"field_id": column["id"], "field_type": column["type"],
                **{flag: column[flag] for flag in ("required", "unique", "indexed")}}
        if column["type"] == "Choice":
            values = column.get("options")
            if (not isinstance(values, list) or not 1 <= len(values) <= 100
                    or any(not bounded_text(v, 255) for v in values)
                    or len(values) != len(set(values))):
                raise ValueError("Invalid desired choice set")
            data["options"] = list(values)
        elif "options" in column:
            raise ValueError("Choice options on non-choice column")
        if "default" in column:
            if (not bounded_text(column["default"], 255)
                    or ("options" in data and column["default"] not in data["options"])):
                raise ValueError("Invalid desired default")
            data["default"] = column["default"]
        add(kind, column["name"], module=module, resource=resource, **data)

    for resource in inventory["resources"]:
        if (not isinstance(resource, dict)
                or set(resource) != {"module", "name", "templateType", "fields"}
                or not isinstance(resource["module"], str)
                or not re.fullmatch(r"[a-z][a-z0-9-]{0,63}", resource["module"])
                or not internal_name(resource["name"])
                or type(resource["templateType"]) is not int or resource["templateType"] not in (100, 101)
                or not isinstance(resource["fields"], list) or len(resource["fields"]) > 256):
            raise ValueError("Invalid desired SharePoint resource")
        module, name = resource["module"], resource["name"]
        add("resource", name, module=module, resource=name, template_type=resource["templateType"])
        for column in resource["fields"]:
            add_field(column, "resource-field", module=module, resource=name)
    for column in inventory["siteColumns"]:
        add_field(column, "site-column")
    shared_names = {row["name"].casefold() for row in rows if row["record_type"] == "site-column"}
    for content_type in inventory["contentTypes"]:
        if (not isinstance(content_type, dict) or set(content_type) != {"name", "id", "columns"}
                or not bounded_text(content_type["name"], 128)
                or not isinstance(content_type["id"], str)
                or not re.fullmatch(r"0x[0-9a-fA-F]{2,256}", content_type["id"])
                or not isinstance(content_type["columns"], list) or len(content_type["columns"]) > 256
                or any(not internal_name(name) or name.casefold() not in shared_names
                       for name in content_type["columns"])
                or len(content_type["columns"]) != len({name.casefold() for name in content_type["columns"]})):
            raise ValueError("Invalid desired content type")
        add("content-type", content_type["name"], content_type_id=content_type["id"],
            content_type_columns=list(content_type["columns"]))
    fields = [{"name": key, "type": kind} for key, kind in {
        "record_key": "string", "record_type": "string", "name": "string",
        "module": "string", "resource": "string", "source_only": "boolean",
        "native_verified": "boolean"}.items()]
    fields.extend({"name": key, "type": kind, "nullable": True} for key, kind in {
        "template_type": "integer", "field_id": "string", "field_type": "string",
        "required": "boolean", "unique": "boolean", "indexed": "boolean", "options": "array",
        "default": "string", "content_type_id": "string", "content_type_columns": "array"}.items())
    return build("desired-sharepoint-schema:" + expected_inventory_sha256, run_id,
                 sorted(rows, key=lambda row: row["record_key"]), fields,
                 captured_utc=captured_utc, source_revision=source_revision, complete=True)
