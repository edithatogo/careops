"""Build a local, source-hash-verified indicator metadata handoff.

This prepares AC-18 metadata only. It never creates SharePoint records or
invented catalogue bindings, and it deliberately excludes publisher definition
prose.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
class _IndicatorSetMembersParser(HTMLParser):
    """Read member identities only from METEOR's indicator-set relation field."""

    @dataclass
    class Relation:
        member_id: str
        linked_ids: list[str] = field(default_factory=list)

    def __init__(self) -> None:
        super().__init__()
        self.field_count = 0
        self.in_member_field = False
        self.member_relations: list[_IndicatorSetMembersParser.Relation] = []
        self.active_relation: _IndicatorSetMembersParser.Relation | None = None
        self.relation_div_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if (tag.lower() == "td"
                and attributes.get("id") == "content-indicators-linked-to-this-indicator-set-value"):
            self.field_count += 1
            self.in_member_field = True
        elif tag.lower() == "div" and self.in_member_field:
            member_id = attributes.get("data-relation-item-id")
            if isinstance(member_id, str):
                self.active_relation = self.Relation(member_id)
                self.member_relations.append(self.active_relation)
                self.relation_div_depth = 1
            elif self.active_relation is not None:
                self.relation_div_depth += 1
        elif tag.lower() == "a" and self.active_relation is not None:
            href = attributes.get("href")
            if isinstance(href, str):
                cleaned_href = href.strip()
                try:
                    parsed = urlsplit(cleaned_href)
                except ValueError:
                    if "/content/" in cleaned_href:
                        self.active_relation.linked_ids.append("")
                    return
                match = re.fullmatch(r"/content/(\d+)(?:/Print)?/?", parsed.path)
                if not match:
                    return
                if parsed.scheme or parsed.netloc:
                    try:
                        port = parsed.port
                    except ValueError:
                        self.active_relation.linked_ids.append("")
                        return
                    if (parsed.scheme.lower() != "https"
                            or (parsed.hostname or "").lower() != "meteor.aihw.gov.au"
                            or parsed.username is not None or parsed.password is not None
                            or port is not None):
                        self.active_relation.linked_ids.append("")
                        return
                elif not cleaned_href.startswith("/") or cleaned_href.startswith("//"):
                    self.active_relation.linked_ids.append("")
                    return
                if parsed.query or parsed.fragment:
                    self.active_relation.linked_ids.append("")
                    return
                self.active_relation.linked_ids.append(match.group(1))

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "div" and self.active_relation is not None:
            self.relation_div_depth -= 1
            if self.relation_div_depth == 0:
                self.active_relation = None
        if tag.lower() == "td" and self.in_member_field:
            self.in_member_field = False


class _IndicatorFieldParser(HTMLParser):
    """Extract exact values from METEOR's identified item-value cells."""

    def __init__(self) -> None:
        super().__init__()
        self.values: dict[str, list[list[str]]] = {}
        self.active: list[str] | None = None
        self.cell_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        element_id = attributes.get("id", "")
        if tag.lower() == "td":
            if self.active is not None:
                self.cell_depth += 1
            elif (element_id.startswith("content-")
                    and element_id.endswith("-value")):
                field_id = element_id[8:-6]
                self.active = []
                self.cell_depth = 1
                self.values.setdefault(field_id, []).append(self.active)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "td" and self.active is not None:
            self.cell_depth -= 1
            if self.cell_depth == 0:
                self.active = None

    def handle_data(self, data: str) -> None:
        if self.active is not None:
            self.active.append(data)


_PUBLISHER_ATTRIBUTE_FIELDS = {
    "RepresentationClass": "representationclass",
    "DataType": "representation-datatype",
    "UnitOfMeasure": "unitofmeasure",
    "Format": "format",
    "IndicatorType": "indicatorType",
}
_SOURCE_PROSE_FIELDS = (
    "computation-description", "computation", "numerator", "denominator",
)


def _normalized_field(parser: _IndicatorFieldParser, field_id: str) -> str:
    cells = parser.values.get(field_id, [])
    if len(cells) != 1:
        raise ValueError(f"Indicator source field must occur once: {field_id}")
    value = re.sub(r"\s+", " ", "".join(cells[0])).strip()
    if not value:
        raise ValueError(f"Indicator source field must be non-empty: {field_id}")
    return value


def _normalized_publisher_assertion(value: str) -> str:
    """Normalize whitespace only, including whitespace before punctuation."""
    return re.sub(r"\s+([,;:.])", r"\1", re.sub(r"\s+", " ", value)).strip()


def _parse_indicator_fields(raw_html: bytes) -> _IndicatorFieldParser:
    parser = _IndicatorFieldParser()
    parser.feed(raw_html.decode("utf-8-sig", errors="strict"))
    return parser


def extract_publisher_attributes(
    raw_html: bytes, parser: _IndicatorFieldParser | None = None,
) -> tuple[dict, dict]:
    """Return concise structured assertions and hash-only coverage for prose."""
    parser = parser or _parse_indicator_fields(raw_html)

    attributes = {}
    for output_name, field_id in _PUBLISHER_ATTRIBUTE_FIELDS.items():
        value = _normalized_field(parser, field_id)
        if len(value) > 120 or len(value.split()) > 16:
            raise ValueError(f"Structured publisher attribute exceeds concise bound: {field_id}")
        attributes[output_name] = {
            "value": value,
            "sourceFieldId": f"content-{field_id}-value",
            "normalizedValueSHA256": sha256(value.encode("utf-8")),
        }

    prose_coverage = {}
    for field_id in _SOURCE_PROSE_FIELDS:
        value = _normalized_field(parser, field_id)
        prose_coverage[field_id] = {
            "normalizedWordCount": len(value.split()),
            "normalizedUtf8Bytes": len(value.encode("utf-8")),
            "normalizedSHA256": sha256(value.encode("utf-8")),
            "textCopied": False,
        }
    return attributes, prose_coverage


def verify_current_set_membership(set_html: str, expected_ids: list[str]) -> int:
    parser = _IndicatorSetMembersParser()
    parser.feed(set_html)
    if parser.field_count != 1:
        raise ValueError("Current indicator set must contain exactly one member relation field")
    member_ids = [relation.member_id for relation in parser.member_relations]
    if member_ids != expected_ids:
        raise ValueError("Current indicator IDs must match the exact set-member identities in source order")
    if any(relation.linked_ids != [relation.member_id] for relation in parser.member_relations):
        raise ValueError("Each indicator set-member link must resolve to its exact relation identity")
    return len(member_ids)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_private_output(path: Path, result: dict) -> None:
    """Create a new local handoff without replacing an existing artifact."""
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def safe_capture(root: Path, relative: str) -> Path:
    rel = Path(relative)
    if rel.is_absolute() or not rel.parts or any(part in {"", ".", ".."} for part in rel.parts):
        raise ValueError("Capture path must be a safe relative path")
    path = root.joinpath(rel)
    if path.is_symlink() or not path.is_file():
        raise ValueError("Capture must be a regular file")
    resolved = path.resolve(strict=True)
    if root not in resolved.parents:
        raise ValueError("Capture resolves outside the pinned root")
    parent = path.parent
    while parent != root:
        if parent.is_symlink():
            raise ValueError("Capture path contains a symlink")
        parent = parent.parent
    return resolved


def build(ledger: dict, capture_root: Path, ledger_sha256: str) -> dict:
    if not isinstance(ledger, dict):
        raise ValueError("Source ledger must be an object")
    selection = ledger.get("selection", {})
    if (selection.get("publisher") != "Australian Commission on Safety and Quality in Health Care"
            or selection.get("title") != "Stroke Clinical Care Standard"
            or selection.get("edition") != "June 2026"):
        raise ValueError("Pinned June 2026 Stroke source ledger required")
    if ledger.get("sourceCompletenessClaim") is not False:
        raise ValueError("Do not prepare this handoff unless source completeness remains explicitly false")

    source_rows = ledger.get("sourceToPreparedNodeLedger", {}).get("currentIndicatorDefinitions")
    captures = ledger.get("captureReceipts")
    if not isinstance(source_rows, list) or len(source_rows) != 25:
        raise ValueError("Expected the reconciled 25 current indicator records")
    if not isinstance(captures, list):
        raise ValueError("Hash-bound capture receipt list required")
    receipt_index = {}
    for receipt in captures:
        if not isinstance(receipt, dict):
            raise ValueError("Capture receipt must be an object")
        path = receipt.get("path")
        if not isinstance(path, str) or path in receipt_index:
            raise ValueError("Capture receipt paths must be unique")
        receipt_index[path] = receipt

    root = capture_root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Pinned capture root must be a directory")
    seen_ids: set[str] = set()
    records = []
    for expected_order, row in enumerate(source_rows, start=1):
        if not isinstance(row, dict):
            raise ValueError("Indicator source row must be an object")
        meteor_id = row.get("meteorId")
        code = row.get("publisherCode")
        capture_path = row.get("capturePath")
        expected_hash = row.get("captureSHA256")
        expected_bytes = row.get("bytes")
        if (not isinstance(meteor_id, str) or not meteor_id.isdigit() or meteor_id in seen_ids
                or not isinstance(code, str) or not code
                or type(row.get("sourceOrder")) is not int
                or row.get("sourceOrder") != expected_order
                or row.get("nodeKind") != "IndicatorDefinition"
                or row.get("editionKey") != "meteor:stroke-ccs:2026"
                or row.get("preparedLocalNodeKey") != "meteor:" + meteor_id
                or row.get("sourceURL") != f"https://meteor.aihw.gov.au/content/{meteor_id}"
                or not isinstance(capture_path, str)
                or not re.fullmatch(r"[a-f0-9]{64}", expected_hash or "")
                or type(expected_bytes) is not int or expected_bytes <= 0):
            raise ValueError("Indicator identity, source locator, order, and capture metadata must be exact")
        seen_ids.add(meteor_id)
        receipt = receipt_index.get(capture_path)
        if (not receipt or receipt.get("sha256") != expected_hash
                or receipt.get("bytes") != expected_bytes
                or receipt.get("identityURL") != row["sourceURL"]
                or receipt.get("finalURL") != row["sourceURL"] + "/Print"
                or receipt.get("httpStatus") != 200):
            raise ValueError("Indicator capture must match its exact source-ledger receipt")
        path = safe_capture(root, capture_path)
        raw = path.read_bytes()
        if len(raw) != expected_bytes or sha256(raw) != expected_hash:
            raise ValueError("Indicator source capture bytes do not match the ledger")
        source_fields = _parse_indicator_fields(raw)
        captured_id = _normalized_field(source_fields, "itemId")
        captured_kind = _normalized_field(source_fields, "itemType")
        if captured_id != meteor_id or captured_kind != "Indicator":
            raise ValueError("Captured METEOR item identity/type differs from the ledger")
        publisher_attributes, source_prose_coverage = extract_publisher_attributes(raw, source_fields)
        short_name = _normalized_field(source_fields, "short-name")
        release_date = _normalized_field(source_fields, "release-date")
        registration_status = _normalized_field(
            source_fields, "registration-status")
        if (not isinstance(code, str) or not code or code != code.strip()
                or not re.match(r"^Indicator\s+" + re.escape(code) + r"[-:]", short_name)):
            raise ValueError("Publisher code must match the exact captured METEOR short-name prefix")
        if (not isinstance(row.get("releaseDate"), str) or not row["releaseDate"].strip()
                or release_date != row["releaseDate"]):
            raise ValueError("Publisher release date must match the exact captured source field")
        if (not isinstance(row.get("registrationStatus"), str)
                or not row["registrationStatus"].strip()
                or _normalized_publisher_assertion(registration_status)
                != _normalized_publisher_assertion(row["registrationStatus"])):
            raise ValueError("Publisher registration status must match the exact captured source field")

        indicator_key = row["preparedLocalNodeKey"]
        records.append({
            "IndicatorKey": indicator_key,
            # CaptureKey is edition-bound and catalogue-owned. A content hash
            # verifies bytes but cannot stand in for a captured-representation
            # identity, so do not mint a native version key in this handoff.
            "IndicatorVersionKey": None,
            "Title": f"METEOR indicator {meteor_id}",
            "FrameworkKey": None,
            "PublicationKey": None,
            "EditionKey": None,
            "CaptureKey": None,
            "catalogueBindingState": "held-unresolved-assigned-catalogue-identities",
            "SourceSHA256": expected_hash,
            "SourceURL": row["sourceURL"],
            "SourceLocator": f"METEOR item identifier {meteor_id}",
            "MeteorIdentifier": meteor_id,
            "PublisherCode": code,
            "IndicatorSetIdentifier": "817660",
            "QualityStatementKey": None,
            "SourceOrder": expected_order,
            "PublisherRevisionKey": None,
            "PublisherReleaseDateAssertion": release_date,
            "PublisherRegistrationStatus": registration_status,
            "PublisherAssertionEvidence": {
                "MeteorIdentifier": {
                    "value": captured_id,
                    "sourceFieldId": "content-itemId-value",
                    "normalizedSourceFieldSHA256": sha256(captured_id.encode("utf-8")),
                },
                "ItemType": {
                    "value": captured_kind,
                    "sourceFieldId": "content-itemType-value",
                    "normalizedSourceFieldSHA256": sha256(captured_kind.encode("utf-8")),
                },
                "PublisherCode": {
                    "value": code,
                    "sourceFieldId": "content-short-name-value",
                    "normalizedSourceFieldSHA256": sha256(short_name.encode("utf-8")),
                },
                "ReleaseDate": {
                    "value": release_date,
                    "sourceFieldId": "content-release-date-value",
                    "normalizedValueSHA256": sha256(release_date.encode("utf-8")),
                },
                "RegistrationStatus": {
                    "value": registration_status,
                    "sourceFieldId": "content-registration-status-value",
                    "normalizedValueSHA256": sha256(registration_status.encode("utf-8")),
                },
            },
            "RepresentationClass": publisher_attributes["RepresentationClass"]["value"],
            "DataType": publisher_attributes["DataType"]["value"],
            "UnitOfMeasure": publisher_attributes["UnitOfMeasure"]["value"],
            "Format": publisher_attributes["Format"]["value"],
            "IndicatorType": publisher_attributes["IndicatorType"]["value"],
            "PublisherAttributeEvidence": publisher_attributes,
            "SourceProseCoverage": source_prose_coverage,
            "localCapturePath": capture_path,
            "localCaptureBytes": expected_bytes,
            "localCaptureSHA256": expected_hash,
        })

    quality_rows = ledger.get("sourceToPreparedNodeLedger", {}).get("qualityStatements")
    if not isinstance(quality_rows, list) or len(quality_rows) != 8:
        raise ValueError("Expected the reconciled eight quality-statement nodes")
    statement_capture_hashes = set()
    quality_statements = []
    for expected_order, row in enumerate(quality_rows, start=1):
        if not isinstance(row, dict):
            raise ValueError("Quality-statement source row must be an object")
        expected_key = f"acsqhc:stroke-ccs-2026:quality-statement:{expected_order}"
        capture_path = row.get("capturePath")
        capture_hash = row.get("captureSHA256")
        if (row.get("preparedLocalNodeKey") != expected_key
                or row.get("nodeKind") != "QualityStatement"
                or row.get("editionKey") != "acsqhc:stroke-ccs-2026"
                or type(row.get("sourceOrder")) is not int
                or row.get("sourceOrder") != expected_order
                or row.get("publisherCode") != str(expected_order)
                or not isinstance(capture_path, str)
                or type(row.get("pdfPage")) is not int or row["pdfPage"] < 1
                or type(row.get("printedPage")) is not int or row["printedPage"] < 1
                or not isinstance(row.get("docxParagraphs"), list)
                or not row["docxParagraphs"]
                or any(type(value) is not int or value < 1 for value in row["docxParagraphs"])
                or row.get("exactCalloutMatchVerified") is not True
                or not re.fullmatch(r"[a-f0-9]{64}", capture_hash or "")):
            raise ValueError("Quality-statement source order and capture locators must be exact")
        receipt = receipt_index.get(capture_path)
        expected_pdf_url = (
            "https://www.safetyandquality.gov.au/sites/default/files/2026-06/"
            "stroke-clinical-care-standard-2026.PDF"
        )
        if (not receipt or receipt.get("sha256") != capture_hash
                or receipt.get("identityURL") != expected_pdf_url
                or receipt.get("finalURL") != expected_pdf_url
                or receipt.get("httpStatus") != 200):
            raise ValueError("Quality-statement capture must match its exact PDF receipt")
        statement_capture_hashes.add(capture_hash)
        quality_statements.append({
            "RequirementKey": expected_key,
            "RequirementNodeKind": "Quality statement",
            "FrameworkKey": None,
            "PublicationKey": None,
            "EditionKey": None,
            "CaptureKey": None,
            "catalogueBindingState": "held-unresolved-assigned-catalogue-identities",
            "PublisherCode": row["publisherCode"],
            "SourceOrder": expected_order,
            "SourceSHA256": capture_hash,
            "SourceLocator": {
                "pdfCaptureSHA256": None,
                "pdfPage": row["pdfPage"],
                "printedPage": row["printedPage"],
                "docxCaptureSHA256": None,
                "docxParagraphs": row["docxParagraphs"],
                "exactCalloutMatchVerified": True,
            },
        })
    if len(statement_capture_hashes) != 1:
        raise ValueError("All quality-statement locators must bind to the same exact PDF capture")
    statement_capture = next(
        r for r in captures
        if r.get("identityURL") == (
            "https://www.safetyandquality.gov.au/sites/default/files/2026-06/"
            "stroke-clinical-care-standard-2026.PDF"
        )
    )
    statement_path = safe_capture(root, statement_capture["path"])
    statement_bytes = statement_path.read_bytes()
    statement_hash = next(iter(statement_capture_hashes))
    if len(statement_bytes) != statement_capture.get("bytes") or sha256(statement_bytes) != statement_hash:
        raise ValueError("Quality-statement PDF bytes do not match the ledger")

    representation = ledger.get("representationDisposition20261027", {})
    capture_identities = representation.get("captureIdentities", {})
    docx_url = (
        "https://www.safetyandquality.gov.au/sites/default/files/2026-06/"
        "stroke-clinical-care-standard-2026.docx"
    )
    docx_hash = capture_identities.get("docxSHA256")
    if (representation.get("edition") != "June 2026 Stroke Clinical Care Standard"
            or representation.get("fullRepresentationEquivalenceClaimed") is not False
            or capture_identities.get("pdfSHA256") != statement_hash
            or not re.fullmatch(r"[a-f0-9]{64}", docx_hash or "")):
        raise ValueError("Exact separate PDF/DOCX representation identities required")
    docx_captures = [receipt for receipt in captures
                     if receipt.get("identityURL") == docx_url]
    if len(docx_captures) != 1:
        raise ValueError("Exact current Standard DOCX capture receipt required")
    docx_capture = docx_captures[0]
    if (docx_capture.get("finalURL") != docx_url
            or docx_capture.get("httpStatus") != 200
            or docx_capture.get("sha256") != docx_hash
            or type(docx_capture.get("bytes")) is not int
            or docx_capture["bytes"] <= 0):
        raise ValueError("DOCX representation capture receipt mismatch")
    docx_path = safe_capture(root, docx_capture.get("path", ""))
    docx_bytes = docx_path.read_bytes()
    if len(docx_bytes) != docx_capture["bytes"] or sha256(docx_bytes) != docx_hash:
        raise ValueError("Quality-statement DOCX bytes do not match the representation ledger")
    paragraph_count = ledger.get("representationAssessment", {}).get("docxParagraphCount")
    if type(paragraph_count) is not int or paragraph_count != 694:
        raise ValueError("Reconciled current DOCX paragraph denominator required")
    located_paragraphs = []
    for row in quality_rows:
        paragraphs = row["docxParagraphs"]
        if (paragraphs != sorted(set(paragraphs))
                or any(value > paragraph_count for value in paragraphs)):
            raise ValueError("Quality-statement DOCX paragraph locators must be ordered and in range")
        located_paragraphs.extend(paragraphs)
    if located_paragraphs != sorted(set(located_paragraphs)):
        raise ValueError("Quality-statement DOCX locators must be unique and source-ordered")
    for row in quality_statements:
        row["SourceLocator"]["pdfCaptureSHA256"] = statement_hash
        row["SourceLocator"]["docxCaptureSHA256"] = docx_hash

    set_source = ledger.get("meteorSetRelationshipAudit20261027", {}).get("currentSet", {})
    if (set_source.get("meteorId") != "817660" or set_source.get("memberCount") != 25
            or not re.fullmatch(r"[a-f0-9]{64}", set_source.get("captureSHA256", ""))):
        raise ValueError("Exact current METEOR set receipt required")
    set_capture = next((r for r in captures if r.get("identityURL") == set_source.get("url")), None)
    if (not set_capture or set_capture.get("sha256") != set_source["captureSHA256"]
            or set_capture.get("finalURL") != set_source["url"]
            or set_capture.get("httpStatus") != 200):
        raise ValueError("METEOR set capture receipt mismatch")
    set_path = safe_capture(root, set_capture["path"])
    set_bytes = set_path.read_bytes()
    if len(set_bytes) != set_capture.get("bytes") or sha256(set_bytes) != set_source["captureSHA256"]:
        raise ValueError("METEOR set capture bytes do not match the ledger")
    verified_set_members = verify_current_set_membership(
        set_bytes.decode("utf-8-sig"),
        [record["MeteorIdentifier"] for record in records],
    )

    return {
        "schema": "accreditation-stroke-indicator-preflight-v2",
        "indicatorDefinitionContractVersion": "accreditation-indicator-definitions-v2",
        "sourceLedgerSHA256": ledger_sha256,
        "edition": selection["edition"],
        "sourceCompletenessClaim": False,
        "currentIndicatorSet": {
            "meteorIdentifier": "817660",
            "sourceURL": set_source["url"],
            "memberCount": 25,
            "captureSHA256": set_source["captureSHA256"],
        },
        "qualityStatementCapture": {
            "pdf": {
                "captureSHA256": statement_hash,
                "bytes": len(statement_bytes),
                "localCapturePath": statement_capture["path"],
            },
            "docx": {
                "captureSHA256": docx_hash,
                "bytes": len(docx_bytes),
                "localCapturePath": docx_capture["path"],
            },
        },
        "qualityStatements": quality_statements,
        "records": records,
        "summary": {
            "expectedQualityStatements": 8,
            "byteVerifiedQualityStatements": len(quality_statements),
            "byteVerifiedQualityStatementCapture": True,
            "expectedCurrentIndicators": 25,
            "byteVerifiedIndicatorCaptures": len(records),
            "byteVerifiedSetCapture": True,
            "verifiedCurrentSetMembers": verified_set_members,
            "nativeCatalogueBindingsAvailable": 0,
            "nativeEligibleRecords": 0,
            "unresolvedItemHistory": True,
            "definitionProseCopied": False,
            "sourceProseFieldsAudited": list(_SOURCE_PROSE_FIELDS),
            "structuredAttributeFields": list(_PUBLISHER_ATTRIBUTE_FIELDS),
            "qualityStatementRelationshipsInferred": False,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, required=True)
    parser.add_argument("--capture-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    ledger_bytes = args.ledger.read_bytes()
    result = build(json.loads(ledger_bytes), args.capture_root, sha256(ledger_bytes))
    write_private_output(args.output, result)
    print(json.dumps(result["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
