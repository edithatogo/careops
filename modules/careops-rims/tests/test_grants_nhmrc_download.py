import io
import zipfile
import unittest
import urllib.request
from unittest.mock import patch

from defusedxml.common import DTDForbidden
from scripts.grants_nhmrc_download import _dataset_metadata, _fetch, _OfficialRedirect, _workbook_inventory


def workbook_bytes():
    strings = [
        "Title", "NHMRC outcomes", "Access rights", "Open", "Data custodian",
        "NHMRC", "Publish date (yyyy-mm-dd)", "46289", "Grant ID", "Application ID",
    ]
    shared = """<?xml version="1.0" encoding="UTF-8"?>
    <sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="10" uniqueCount="10">{}</sst>""".format(
        "".join(f"<si><t>{value}</t></si>" for value in strings)
    )
    workbook = """<?xml version="1.0" encoding="UTF-8"?>
    <workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"
      xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
      <sheets><sheet name="METADATA" sheetId="1" r:id="rId1"/>
      <sheet name="GRANTS DATA" sheetId="2" r:id="rId2"/></sheets></workbook>"""
    relationships = """<?xml version="1.0" encoding="UTF-8"?>
    <Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
      <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
      <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/>
    </Relationships>"""
    metadata = """<?xml version="1.0" encoding="UTF-8"?>
    <worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
      <dimension ref="A1:B4"/><sheetData>
      <row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1" t="s"><v>1</v></c></row>
      <row r="2"><c r="A2" t="s"><v>2</v></c><c r="B2" t="s"><v>3</v></c></row>
      <row r="3"><c r="A3" t="s"><v>4</v></c><c r="B3" t="s"><v>5</v></c></row>
      <row r="4"><c r="A4" t="s"><v>6</v></c><c r="B4" t="s"><v>7</v></c></row>
      </sheetData></worksheet>"""
    data = """<?xml version="1.0" encoding="UTF-8"?>
    <worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
      <dimension ref="A1:B2"/><sheetData>
      <row r="1"><c r="A1" t="s"><v>8</v></c><c r="B1" t="s"><v>9</v></c></row>
      <row r="2"><c r="A2"><v>G-1</v></c><c r="B2"><v>A-1</v></c></row>
      </sheetData></worksheet>"""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("xl/workbook.xml", workbook)
        archive.writestr("xl/_rels/workbook.xml.rels", relationships)
        archive.writestr("xl/sharedStrings.xml", shared)
        archive.writestr("xl/worksheets/sheet1.xml", metadata)
        archive.writestr("xl/worksheets/sheet2.xml", data)
    return buffer.getvalue()


def replace_entry(body, name, transform):
    result = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(body)) as source, zipfile.ZipFile(result, 'w') as target:
        for entry in source.infolist():
            data = source.read(entry.filename)
            target.writestr(entry.filename, transform(data) if entry.filename == name else data)
    return result.getvalue()


class NhMrcWorkbookInspectionTests(unittest.TestCase):
    def test_inventory_reads_sheet_names_bounds_and_shared_headers(self):
        inventory = _workbook_inventory(workbook_bytes())
        self.assertEqual(
            inventory,
            [
                {"sheet": "METADATA", "dimension": "A1:B4", "first_row_cells": "Title, NHMRC outcomes"},
                {"sheet": "GRANTS DATA", "dimension": "A1:B2", "first_row_cells": "Grant ID, Application ID"},
            ],
        )

    def test_metadata_is_allowlisted_and_excel_dates_are_normalized(self):
        result = _dataset_metadata(workbook_bytes())
        self.assertEqual(result["Title"], "NHMRC outcomes")
        self.assertEqual(result["Access rights"], "Open")
        self.assertEqual(result["Data custodian"], "NHMRC")
        self.assertEqual(result["Publish date (yyyy-mm-dd)"], "2026-09-24")
        self.assertNotIn("G-1", result.values())

    def test_dtd_and_unsafe_worksheet_relationships_are_rejected(self):
        malicious = replace_entry(workbook_bytes(), 'xl/workbook.xml',
            lambda value: value.replace(b'<workbook ', b'<!DOCTYPE workbook [<!ENTITY x "fictional">]><workbook ', 1))
        for reader in (_workbook_inventory, _dataset_metadata):
            with self.subTest(reader=reader.__name__), self.assertRaises(DTDForbidden):
                reader(malicious)
        traversal = replace_entry(workbook_bytes(), 'xl/_rels/workbook.xml.rels',
            lambda value: value.replace(b'worksheets/sheet1.xml', b'../outside.xml'))
        for reader in (_workbook_inventory, _dataset_metadata):
            with self.subTest(reader=reader.__name__), self.assertRaises(ValueError):
                reader(traversal)

    def test_expanded_workbook_size_is_bounded_before_xml_parsing(self):
        with patch('scripts.grants_nhmrc_download.MAX_WORKBOOK_EXPANDED_BYTES', 32):
            with self.assertRaisesRegex(ValueError, 'expanded workbook'):
                _workbook_inventory(workbook_bytes())

    def test_initial_and_redirected_hosts_are_checked_before_request(self):
        for url in ('http://www.nhmrc.gov.au/test', 'https://www.nhmrc.gov.au.evil.test/test',
                    'https://user@www.nhmrc.gov.au/test', 'https://www.nhmrc.gov.au:444/test'):
            with self.subTest(url=url), patch('scripts.grants_nhmrc_download.urllib.request.build_opener') as opener:
                with self.assertRaises(ValueError): _fetch(url, 100)
                opener.assert_not_called()
        request = urllib.request.Request('https://www.nhmrc.gov.au/start')
        handler = _OfficialRedirect('www.nhmrc.gov.au')
        with self.assertRaises(ValueError):
            handler.redirect_request(request, None, 302, 'Found', {}, 'https://evil.example/collect')
        redirected = handler.redirect_request(request, None, 302, 'Found', {}, 'https://www.nhmrc.gov.au/next')
        self.assertEqual(redirected.full_url, 'https://www.nhmrc.gov.au/next')


if __name__ == "__main__":
    unittest.main()
