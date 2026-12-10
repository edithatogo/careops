"""Inspect, propose, prepare and verify an ApplicationRef backfill for an Excel named table."""

import argparse
import csv
import json
import os
import re
import secrets
from collections import Counter
from dataclasses import dataclass
from email import policy
from email.parser import BytesParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from posixpath import dirname, join, normpath
from tempfile import NamedTemporaryFile
from defusedxml import ElementTree as SafeET
from xml.etree.ElementTree import Element, ElementTree, SubElement, register_namespace, tostring
from zipfile import BadZipFile, ZipFile

from .fixture import DOC, SHEET, TABLE_NAME
from .flow import APPLICANT_NAMES, FIELDS

X = f"{{{SHEET}}}"
REF, UNIT, MARKER = FIELDS
REFERENCE = re.compile(r"[A-Za-z][A-Za-z0-9-]{0,119}")


def column(number):
    result = ""
    while number:
        number, remainder = divmod(number - 1, 26)
        result = chr(65 + remainder) + result
    return result


def coordinates(address):
    match = re.fullmatch(r"([A-Z]+)([1-9][0-9]*)", address)
    if match is None:
        raise ValueError("Unsupported Excel cell reference")
    index = 0
    for letter in match[1]:
        index = index * 26 + ord(letter) - 64
    return int(match[2]), index


def bounds(extent):
    first, _, last = extent.partition(":")
    return (*coordinates(first), *coordinates(last or first))


def relationships(archive, part):
    folder, name = part.rsplit("/", 1)
    rels = f"{folder}/_rels/{name}.rels"
    if rels not in archive.namelist():
        return {}
    return {
        rel.get("Id"): (
            rel.get("Type").rsplit("/", 1)[-1],
            normpath(join(dirname(part), rel.get("Target"))).lstrip("/"),
        )
        for rel in SafeET.fromstring(archive.read(rels))
        if rel.get("TargetMode") != "External"
    }


def find_table(archive, name):
    workbook = "xl/workbook.xml"
    workbook_rels = relationships(archive, workbook)
    matches = []
    for sheet in SafeET.fromstring(archive.read(workbook)).findall(f"{X}sheets/{X}sheet"):
        kind, sheet_path = workbook_rels[sheet.get(f"{{{DOC}}}id")]
        if kind != "worksheet":
            continue
        tables = [
            SafeET.fromstring(archive.read(part))
            for kind, part in relationships(archive, sheet_path).values()
            if kind == "table"
        ]
        matches.extend(
            (sheet.get("name"), sheet_path, table, tables)
            for table in tables
            if table.get("displayName") == name
        )
    if len(matches) != 1:
        raise ValueError("Expected exactly one named worksheet table")
    return matches[0]


def string_value(node):
    if node is None:
        return ""
    return "".join(text.text or "" for text in node.iter(f"{X}t"))


def cell_value(cell, strings):
    formula = cell.find(f"{X}f")
    if formula is not None:
        return ("formula", formula.text, tuple(sorted(formula.attrib.items())))
    kind = cell.get("t", "n")
    raw = cell.findtext(f"{X}v", "")
    if kind == "s":
        return strings[int(raw)]
    if kind == "inlineStr":
        return string_value(cell.find(f"{X}is"))
    if kind == "str" or raw == "":
        return raw
    return (kind, raw)


@dataclass(frozen=True)
class Table:
    sha256: str
    name: str
    sheet: str
    extent: str
    headers: tuple
    rows: tuple
    append_blocked: bool

    @property
    def key_column(self):
        _, left, _, right = bounds(self.extent)
        return left + self.headers.index(REF) if REF in self.headers else right + 1

    @property
    def key_range(self):
        top, _, bottom, _ = bounds(self.extent)
        letter = column(self.key_column)
        return f"{letter}{top}:{letter}{bottom}"


def read_table(data, name=TABLE_NAME):
    """Read the table and adjacent range without saving or recalculating the workbook."""
    with ZipFile(BytesIO(data)) as archive:
        sheet, sheet_path, table, tables = find_table(archive, name)
        if table.get("headerRowCount", "1") != "1" or table.get("totalsRowCount", "0") != "0":
            raise ValueError("Backfill needs a single header row and no totals row")
        extent = table.get("ref")
        top, left, bottom, right = bounds(extent)
        headers = tuple(cell.get("name") for cell in table.findall(f"{X}tableColumns/{X}tableColumn"))
        required = {UNIT, MARKER, *APPLICANT_NAMES}
        if (
            len(headers) != right - left + 1
            or len(set(headers)) != len(headers)
            or not required <= set(headers)
        ):
            raise ValueError("Table headers do not match the recruitment workbook")
        strings = []
        if "xl/sharedStrings.xml" in archive.namelist():
            strings = [string_value(si) for si in SafeET.fromstring(archive.read("xl/sharedStrings.xml"))]
        source = SafeET.fromstring(archive.read(sheet_path))
        values = {}
        for cell in source.findall(f"{X}sheetData/{X}row/{X}c"):
            row, col = coordinates(cell.get("r"))
            if top <= row <= bottom and left <= col <= right + 1:
                values[row, col] = cell_value(cell, strings)
        if REF in headers and values.get((top, left + headers.index(REF))) != REF:
            raise ValueError("ApplicationRef must be part of the named table")
        rows = tuple(
            tuple(values.get((row, col), "") for col in range(left, right + 1))
            for row in range(top + 1, bottom + 1)
        )
        append_blocked = (
            right == 16384
            or source.find(f"{X}sheetProtection") is not None
            or any(values.get((row, right + 1)) for row in range(top, bottom + 1))
        )
        ranges = [merge.get("ref") for merge in source.findall(f"{X}mergeCells/{X}mergeCell")] + [
            other.get("ref") for other in tables if other is not table
        ]
        for kind, part in relationships(archive, sheet_path).values():
            if kind in ("comments", "threadedComment"):
                ranges.extend(
                    note.get("ref") for note in SafeET.fromstring(archive.read(part)).iter() if note.get("ref")
                )
        for area in ranges:
            start, first, end, last = bounds(area)
            append_blocked |= first <= right + 1 <= last and start <= bottom and end >= top
    return Table(sha256(data).hexdigest(), name, sheet, extent, headers, rows, append_blocked)


def text(value):
    return value.strip() if isinstance(value, str) else ""


def inspect(source):
    names = [source.headers.index(name) for name in APPLICANT_NAMES]
    names_by_row = [tuple(text(row[index]).casefold() for index in names) for row in source.rows]
    named = [row for name, row in zip(names_by_row, source.rows, strict=True) if any(name)]
    units = [text(row[source.headers.index(UNIT)]).lower() for row in named]
    markers = Counter(text(row[source.headers.index(MARKER)]).lower() for row in named)
    return {
        "sourceSha256": source.sha256,
        "table": source.name,
        "worksheet": source.sheet,
        "tableRef": source.extent,
        "keyRange": source.key_range,
        "existingKeyColumn": REF in source.headers,
        "readyForColumn": REF in source.headers or not source.append_blocked,
        "tableRows": len(source.rows),
        "namedRows": len(named),
        "repeatedNameGroups": sum(count > 1 for name, count in Counter(names_by_row).items() if any(name)),
        "namedRowsMissingUnit": units.count(""),
        "distinctUnits": len(set(units) - {""}),
        "markers": {
            "complete": markers["complete"],
            "blank": markers[""],
            "other": len(named) - markers["complete"] - markers[""],
        },
    }


REVIEW_CONTEXT = ("sourceSha256", "table", "worksheetRow", "sameNameGroup", "unitPresent", "marker")
REVIEW_FIELDS = (*REVIEW_CONTEXT, "disposition", "existingApplicationRef")


def review_rows(source):
    """Locate named worksheet rows without copying names or personnel data."""
    names = [source.headers.index(name) for name in APPLICANT_NAMES]
    identities = [tuple(text(row[i]).casefold() for i in names) for row in source.rows]
    counts = Counter(identities)
    groups = {}
    top = bounds(source.extent)[0]
    unit = source.headers.index(UNIT)
    marker = source.headers.index(MARKER)
    for offset, (name, row) in enumerate(zip(identities, source.rows, strict=True), start=1):
        if not any(name):
            continue
        group = ""
        if counts[name] > 1:
            group = groups.setdefault(name, f"G{len(groups) + 1:03d}")
        cell = row[marker]
        mark = "blank" if cell == "" or (isinstance(cell, str) and not cell.strip()) else (
            "complete" if text(cell).casefold() == "complete" else "other"
        )
        yield dict(zip(REVIEW_FIELDS, (source.sha256, source.name, str(top + offset), group,
                                      "yes" if text(row[unit]) else "no", mark, "", ""), strict=True))


def selected_review(source, rows, prefix):
    """Check a completed sheet against the frozen source and select confirmed rows only."""
    expected = {r["worksheetRow"]: r for r in review_rows(source)}
    seen, selected = set(), []
    for row in rows:
        number = row.get("worksheetRow")
        if set(row) != set(REVIEW_FIELDS) or number not in expected or number in seen:
            raise ValueError("The review sheet has a missing, duplicate or unexpected worksheet row or column")
        if any(row[k] != expected[number][k] for k in REVIEW_CONTEXT):
            raise ValueError(f"The frozen worksheet context changed at row {number}")
        seen.add(number)
        disposition = text(row["disposition"]).casefold()
        if disposition not in ("", "confirm", "hold", "exclude"):
            raise ValueError(f"Unknown disposition at worksheet row {number}")
        key = text(row["existingApplicationRef"])
        if disposition != "confirm" and key:
            raise ValueError(f"Only a confirmed worksheet row may carry a proposed reference (row {number})")
        if disposition == "confirm":
            item = {"worksheetRow": int(number)}
            if key:
                item["applicationRef"] = key
            selected.append(item)
    if seen != set(expected):
        raise ValueError("The review sheet is missing rows from the frozen source")
    return dict(sourceSha256=source.sha256, table=source.name, refPrefix=prefix,
                applicationRowsConfirmed=True, applications=selected)


def prepare(source, decision):
    """Return the full key column for one explicitly approved workbook edition."""
    if not isinstance(decision, dict) or (decision.get("sourceSha256"), decision.get("table")) != (
        source.sha256,
        source.name,
    ):
        raise ValueError("Approval does not match the exact workbook edition and named table")
    prefix, assignments = decision.get("refPrefix"), decision.get("assignments")
    unit = decision.get("unit", "")
    if not isinstance(prefix, str) or re.fullmatch(r"[A-Z][A-Z0-9-]{0,19}", prefix) is None:
        raise ValueError("Use the configured reference prefix, starting with a letter")
    if "unit" in decision and (not isinstance(unit, str) or not unit.strip()):
        raise ValueError("Supply an existing unit value for a filtered backfill")
    unit = unit.strip().lower()
    if not isinstance(assignments, list) or not assignments:
        raise ValueError("Supply explicit application reference assignments")
    if REF not in source.headers and source.append_blocked:
        raise ValueError("The adjacent worksheet column is unavailable for a values-only backfill")

    top = bounds(source.extent)[0]
    keys = (
        [row[source.headers.index(REF)] for row in source.rows]
        if REF in source.headers
        else [""] * len(source.rows)
    )
    for key in keys:
        if key and (not isinstance(key, str) or REFERENCE.fullmatch(key) is None):
            raise ValueError("Existing application references must be literal text identifiers")
    names = [source.headers.index(name) for name in APPLICANT_NAMES]
    unit_col = source.headers.index(UNIT)
    selected_rows = set()
    for item in assignments:
        if not isinstance(item, dict):
            raise TypeError("Each assignment needs a worksheet row and application reference")
        sheet_row = item.get("worksheetRow")
        if (
            type(sheet_row) is not int
            or not 1 <= sheet_row - top <= len(keys)
            or sheet_row in selected_rows
        ):
            raise ValueError("Each approved worksheet row must occur once within the named table")
        selected_rows.add(sheet_row)
        position = sheet_row - top - 1
        row = source.rows[position]
        if not any(text(row[index]) for index in names):
            raise ValueError(f"Worksheet row {sheet_row} needs a named applicant")
        if unit and text(row[unit_col]).lower() != unit:
            raise ValueError(f"Worksheet row {sheet_row} is outside the configured unit")
        key = text(item.get("applicationRef")).upper()
        if REFERENCE.fullmatch(key) is None or not key.startswith(prefix) or len(key) == len(prefix):
            raise ValueError(
                f"Worksheet row {sheet_row} has no valid application reference for the configured prefix"
            )
        if keys[position] and keys[position].upper() != key:
            raise ValueError(f"Worksheet row {sheet_row} already has a different application reference")
        keys[position] = keys[position] or key
    populated = [key.upper() for key in keys if key]
    if len(set(populated)) != len(populated):
        raise ValueError("Application references must be unique across the named table")
    return tuple(keys)


def propose(source, review):
    """Generate keys only for application rows explicitly reviewed in this edition."""
    if not isinstance(review, dict) or (review.get("sourceSha256"), review.get("table")) != (
        source.sha256,
        source.name,
    ):
        raise ValueError("Review does not match the exact workbook edition and named table")
    prefix, applications = review.get("refPrefix"), review.get("applications")
    if not isinstance(prefix, str) or re.fullmatch(r"[A-Z][A-Z0-9-]{0,19}", prefix) is None:
        raise ValueError("Use the configured reference prefix, starting with a letter")
    if (
        review.get("applicationRowsConfirmed") is not True
        or not isinstance(applications, list)
        or not applications
    ):
        raise ValueError("Confirm one reviewed row per application before generating references")

    top = bounds(source.extent)[0]
    existing = [row[source.headers.index(REF)] for row in source.rows] if REF in source.headers else []
    occupied = {key.upper() for key in existing if isinstance(key, str) and key}
    occupied.update(
        text(item.get("applicationRef")).upper() for item in applications if isinstance(item, dict)
    )
    assignments, selected = [], set()
    for item in applications:
        if not isinstance(item, dict):
            raise TypeError("Each reviewed application needs a worksheet row")
        row = item.get("worksheetRow")
        if type(row) is not int or not 1 <= row - top <= len(source.rows) or row in selected:
            raise ValueError("Each reviewed worksheet row must occur once within the named table")
        selected.add(row)
        if "applicationRef" in item:
            key = item["applicationRef"]
        elif existing and existing[row - top - 1]:
            key = existing[row - top - 1]
        else:
            for _ in range(10):
                key = prefix + secrets.token_hex(16).upper()
                if key not in occupied:
                    occupied.add(key)
                    break
            else:
                raise ValueError("Could not generate a unique application reference")
        assignments.append({"worksheetRow": row, "applicationRef": key})

    decision = {key: review[key] for key in ("sourceSha256", "table", "refPrefix")}
    if "unit" in review:
        decision["unit"] = review["unit"]
    decision["assignments"] = assignments
    prepare(source, decision)
    return decision


def verify(original, edited, decision):
    keys = prepare(original, decision)
    if edited.name != original.name or edited.sheet != original.sheet or REF not in edited.headers:
        raise ValueError("Edited workbook must contain ApplicationRef in the original named table")
    expected_headers = original.headers if REF in original.headers else (*original.headers, REF)
    top, left, bottom, _ = bounds(original.extent)
    if edited.headers != expected_headers or bounds(edited.extent) != (
        top,
        left,
        bottom,
        left + len(expected_headers) - 1,
    ):
        raise ValueError("Unexpected change in the table boundaries or columns")
    key_index = edited.headers.index(REF)
    if tuple(row[key_index] for row in edited.rows) != keys:
        raise ValueError("Saved application references differ from the approved backfill")
    original_values = tuple(
        tuple(value for header, value in zip(original.headers, row, strict=True) if header != REF)
        for row in original.rows
    )
    if tuple(row[:key_index] + row[key_index + 1 :] for row in edited.rows) != original_values:
        raise ValueError("Worksheet rows were reordered or other table cells changed during the backfill")
    return {
        "edition": edited.sha256,
        "tableRef": edited.extent,
        "verifiedReferences": sum(bool(key) for key in keys),
        "blankReferences": keys.count(""),
    }


def read_input(path):
    data = path.read_bytes()
    if path.suffix.lower() != ".eml":
        return data
    message = BytesParser(policy=policy.default).parsebytes(data)
    workbooks = [
        part.get_payload(decode=True)
        for part in message.iter_attachments()
        if (part.get_filename() or "").lower().endswith(".xlsx")
    ]
    if len(workbooks) != 1:
        raise ValueError("The message must have exactly one .xlsx attachment")
    return workbooks[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("inspect", "review-sheet", "review-proposal", "propose", "prepare", "verify"):
        command = commands.add_parser(name)
        command.add_argument("source", type=Path)
        command.add_argument("--table", default=TABLE_NAME)
        if name == "review-sheet":
            command.add_argument("output", type=Path)
        elif name != "inspect":
            command.add_argument("decision", type=Path)
            command.add_argument("edited" if name == "verify" else "output", type=Path)
        if name == "review-proposal":
            command.add_argument("--prefix", required=True, help="Workforce-approved reference prefix")
    args = parser.parse_args()
    try:
        source = read_table(read_input(args.source), args.table)
        if args.command == "inspect":
            result = inspect(source)
        elif args.command == "review-sheet":
            with NamedTemporaryFile(mode="w", newline="", encoding="utf-8", dir=args.output.parent) as handle:
                writer = csv.DictWriter(handle, fieldnames=REVIEW_FIELDS)
                writer.writeheader()
                writer.writerows(review_rows(source))
                handle.flush()
                os.fsync(handle.fileno())
                os.link(handle.name, args.output)
            result = {**inspect(source), "reviewSheet": str(args.output)}
        else:
            if args.command == "review-proposal":
                with args.decision.open(encoding="utf-8-sig", newline="") as handle:
                    table = csv.DictReader(handle)
                    if table.fieldnames != list(REVIEW_FIELDS):
                        raise ValueError("The review sheet columns differ from the source template")
                    decision = selected_review(source, table, args.prefix)
            else:
                decision = json.loads(args.decision.read_bytes())
            if args.command == "verify":
                result = verify(source, read_table(read_input(args.edited), args.table), decision)
            elif args.command in ("propose", "review-proposal"):
                proposal = propose(source, decision)
                with NamedTemporaryFile(mode="w", encoding="utf-8", dir=args.output.parent) as handle:
                    json.dump(proposal, handle, indent=2)
                    handle.write("\n")
                    handle.flush()
                    os.fsync(handle.fileno())
                    os.link(handle.name, args.output)
                result = {
                    "mappingFile": str(args.output),
                    "reviewedApplications": len(proposal["assignments"]),
                }
            else:
                keys = prepare(source, decision)
                with NamedTemporaryFile(
                    mode="w", newline="", encoding="utf-8", dir=args.output.parent
                ) as handle:
                    writer = csv.writer(handle, quoting=csv.QUOTE_ALL)
                    writer.writerow((REF,))
                    writer.writerows((key,) for key in keys)
                    handle.flush()
                    os.fsync(handle.fileno())
                    os.link(handle.name, args.output)
                result = {
                    "sourceSha256": source.sha256,
                    "worksheet": source.sheet,
                    "pasteAsTextValuesInto": source.key_range,
                    "approvedRows": len(decision["assignments"]),
                    "columnFile": str(args.output),
                    "blankReferences": keys.count(""),
                }
        print(json.dumps(result, indent=2))
    except (ValueError, TypeError, OSError, KeyError, BadZipFile, SafeET.ParseError) as error:
        parser.exit(1, str(error) + "\n")


if __name__ == "__main__":
    main()
