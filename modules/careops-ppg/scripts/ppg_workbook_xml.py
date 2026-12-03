"""Encoding-aware workbook XML declaration rejection, before interpretation.

SPDX-License-Identifier: Apache-2.0
"""
import io
import xml.etree.ElementTree as ET
from xml.parsers import expat


class CheckedXmlStream:
    """Validate each chunk before exposing it to a downstream XML parser."""
    def __init__(self, stream):
        self.stream = stream
        self.parser = expat.ParserCreate()

        def reject(*_args):
            raise ValueError("Workbook XML declarations and external entities are unsupported")

        self.parser.StartDoctypeDeclHandler = reject
        self.parser.EntityDeclHandler = reject
        self.parser.ExternalEntityRefHandler = reject
        self.parser.SetParamEntityParsing(expat.XML_PARAM_ENTITY_PARSING_NEVER)

    def read(self, size=-1):
        chunk = self.stream.read(size)
        try:
            self.parser.Parse(chunk, not chunk)
        except (expat.ExpatError, LookupError):
            raise ET.ParseError("Malformed XML input") from None
        return chunk


def checked_xml_bytes(raw):
    stream = io.StringIO(raw) if isinstance(raw, str) else io.BytesIO(raw)
    checked = CheckedXmlStream(stream)
    checked.read()
    checked.read()
    return ET.fromstring(raw)


def workbook_xml(archive, member):
    return checked_xml_bytes(archive.read(member))
