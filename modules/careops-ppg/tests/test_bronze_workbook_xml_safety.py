"""Fictional XML declarations must fail before workbook content is interpreted.

SPDX-License-Identifier: Apache-2.0
"""
import io
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET
from xml.parsers import expat
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from ppg_workbook_xml import CheckedXmlStream, checked_xml_bytes, workbook_xml


class WorkbookXmlSafetyTests(unittest.TestCase):
    def test_dtd_and_entity_rejected_across_encodings_and_archive_streams(self):
        for encoding in ("utf-8", "utf-16", "utf-16-be", "utf-32"):
            for declaration in ('<!DOCTYPE r>', '<!DOCTYPE r [<!ENTITY x "fictional">]>'):
                raw = ('<?xml version="1.0" encoding="' + encoding + '"?>'
                       + declaration + '<r/>').encode(encoding)
                with self.subTest(encoding=encoding, declaration=declaration):
                    with self.assertRaises((ValueError, expat.ExpatError, ET.ParseError)):
                        checked_xml_bytes(raw)
                    buffer = io.BytesIO()
                    with ZipFile(buffer, "w") as archive:
                        archive.writestr("part.xml", raw)
                    with ZipFile(io.BytesIO(buffer.getvalue())) as archive:
                        with self.assertRaises((ValueError, expat.ExpatError, ET.ParseError)):
                            workbook_xml(archive, "part.xml")
                        with archive.open("part.xml") as member:
                            checked = CheckedXmlStream(member)
                            with self.assertRaises((ValueError, expat.ExpatError, ET.ParseError)):
                                while checked.read(3):
                                    pass

    def test_ordinary_workbook_bytes_remain_usable(self):
        for encoding in ("utf-8", "utf-16"):
            raw = ('<?xml version="1.0" encoding="' + encoding + '"?>'
                   '<r><cell>001</cell></r>').encode(encoding)
            self.assertEqual(checked_xml_bytes(raw).findtext("cell"), "001")
