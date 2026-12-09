"""Minimal synthetic Office Open XML named table for the connector rehearsal."""

from io import BytesIO
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

from .flow import FIELDS

SHEET = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
DOC = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PACKAGE = "http://schemas.openxmlformats.org/package/2006/relationships"
TYPES = "http://schemas.openxmlformats.org/package/2006/content-types"
TABLE_NAME = "Table5"
UNIT = "Demonstration unit"


def sample_config():
    return {
        "mode": "Preview",
        "sourceSite": "https://example.invalid/sites/fictional-workforce",
        "sourceFile": "fictional-working-file-id",
        "sourceName": "Working-FICTIONAL.xlsx",
        "stageSite": "https://example.invalid/sites/fictional-stage",
        "snapshotFolder": "/Private/Snapshots",
        "receiptFolder": "/Private/Receipts",
        "excelLocation": "https://example.invalid/sites/fictional-stage",
        "excelDrive": "fictional-library-id",
        "table": TABLE_NAME,
        "listSite": "https://example.invalid/sites/fictional-workforce",
        "listId": "12345678-1234-4234-8234-123456789abc",
        "uniqueKeyVerifiedForListId": "12345678-1234-4234-8234-123456789abc",
        "applicationKeysConfirmed": True,
        "markerValuesConfirmed": True,
        "scope": "FictionalRound",
        "refPrefix": "DEMO-",
        "receivedValues": ["yes"],
        "outstandingValues": ["requested"],
    }


def fictional_rows():
    rows = []
    for number in range(1, 258):
        marker = ("", "yes", "requested")[number % 3]
        if number == 17:
            marker = ""
        rows.append(dict(zip(FIELDS, (f"DEMO-{number:03d}", UNIT, marker), strict=True)))
    return rows


def relationships(*links):
    root = ET.Element("Relationships", xmlns=PACKAGE)
    for number, (kind, target) in enumerate(links, 1):
        ET.SubElement(root, "Relationship", Id=f"rId{number}", Type=f"{DOC}/{kind}", Target=target)
    return root


def workbook(rows, *, headings=FIELDS, heading_row=1, first_column=1):
    """Write all values as text, including the application reference and empty marker."""
    rows = list(rows)

    def column(index):
        result = ""
        while index:
            index, remainder = divmod(index - 1, 26)
            result = chr(65 + remainder) + result
        return result

    letters = [column(first_column + index) for index in range(len(headings))]
    extent = f"{letters[0]}{heading_row}:{letters[-1]}{heading_row + len(rows)}"
    sheet = ET.Element("worksheet", {"xmlns": SHEET, "xmlns:r": DOC})
    data = ET.SubElement(sheet, "sheetData")
    for i, cells in enumerate(
        [headings, *([row.get(h, "") for h in headings] for row in rows)], heading_row
    ):
        record = ET.SubElement(data, "row", r=str(i))
        for letter, value in zip(letters, cells, strict=True):
            cell = ET.SubElement(record, "c", r=f"{letter}{i}", t="inlineStr")
            ET.SubElement(ET.SubElement(cell, "is"), "t").text = value
    ET.SubElement(ET.SubElement(sheet, "tableParts", count="1"), "tablePart", {"r:id": "rId1"})
    book = ET.Element("workbook", {"xmlns": SHEET, "xmlns:r": DOC})
    ET.SubElement(ET.SubElement(book, "sheets"), "sheet", {"name": "Pilot", "sheetId": "1", "r:id": "rId1"})
    table = ET.Element(
        "table",
        xmlns=SHEET,
        id="1",
        name=TABLE_NAME,
        displayName=TABLE_NAME,
        ref=extent,
        totalsRowShown="0",
    )
    ET.SubElement(table, "autoFilter", ref=extent)
    columns = ET.SubElement(table, "tableColumns", count=str(len(headings)))
    for pos, name in enumerate(headings, 1):
        ET.SubElement(columns, "tableColumn", id=str(pos), name=name)
    ET.SubElement(
        table,
        "tableStyleInfo",
        name="TableStyleLight9",
        showFirstColumn="0",
        showLastColumn="0",
        showRowStripes="1",
        showColumnStripes="0",
    )
    types = ET.Element("Types", xmlns=TYPES)
    ET.SubElement(
        types,
        "Default",
        Extension="rels",
        ContentType="application/vnd.openxmlformats-package.relationships+xml",
    )
    ET.SubElement(types, "Default", Extension="xml", ContentType="application/xml")
    for path, kind in (
        ("xl/workbook.xml", "sheet.main"),
        ("xl/worksheets/sheet1.xml", "worksheet"),
        ("xl/tables/table1.xml", "table"),
    ):
        ET.SubElement(
            types,
            "Override",
            PartName="/" + path,
            ContentType=f"application/vnd.openxmlformats-officedocument.spreadsheetml.{kind}+xml",
        )
    output = BytesIO()
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        for path, element in {
            "[Content_Types].xml": types,
            "_rels/.rels": relationships(("officeDocument", "xl/workbook.xml")),
            "xl/workbook.xml": book,
            "xl/_rels/workbook.xml.rels": relationships(("worksheet", "worksheets/sheet1.xml")),
            "xl/worksheets/sheet1.xml": sheet,
            "xl/worksheets/_rels/sheet1.xml.rels": relationships(("table", "../tables/table1.xml")),
            "xl/tables/table1.xml": table,
        }.items():
            archive.writestr(path, ET.tostring(element, encoding="utf-8", xml_declaration=True))
    return output.getvalue()
