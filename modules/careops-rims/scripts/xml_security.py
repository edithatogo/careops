"""Entity-free XML parsing using the existing EFetch Expat preflight contract.

SPDX-License-Identifier: Apache-2.0
Ordinary public DTD declarations remain usable; no DTD/entity is fetched.
"""
from contextlib import contextmanager
import io
import xml.etree.ElementTree as ET
from xml.parsers import expat


class CheckedXmlStream:
    def __init__(self, stream, *, forbid_dtd=False):
        self.stream = stream
        self.parser = expat.ParserCreate()

        def reject(*_args):
            raise ValueError("XML entities and external references are unsupported")

        self.parser.EntityDeclHandler = reject
        self.parser.UnparsedEntityDeclHandler = reject
        self.parser.ExternalEntityRefHandler = reject
        if forbid_dtd:
            self.parser.StartDoctypeDeclHandler = reject
        self.parser.SetParamEntityParsing(expat.XML_PARAM_ENTITY_PARSING_NEVER)

    def read(self, size=-1):
        chunk = self.stream.read(size)
        try:
            self.parser.Parse(chunk, not chunk)
        except ValueError:
            raise ValueError("XML entities and external references or unsupported encodings are refused") from None
        except (expat.ExpatError, LookupError):
            raise ET.ParseError("Malformed XML input") from None
        return chunk


def fromstring(raw, *, forbid_dtd=False):
    if not isinstance(raw, (str, bytes, bytearray, memoryview)):
        raise TypeError("XML input must be text or bytes")
    raw = raw if isinstance(raw, str) else bytes(raw)
    stream = io.StringIO(raw) if isinstance(raw, str) else io.BytesIO(raw)
    checked = CheckedXmlStream(stream, forbid_dtd=forbid_dtd)
    checked.read()
    checked.read()
    return ET.fromstring(raw)


@contextmanager
def _stream(source):
    if hasattr(source, "read"):
        yield source
    else:
        with open(source, "rb") as stream:
            yield stream


def parse(source):
    with _stream(source) as stream:
        return ET.parse(CheckedXmlStream(stream))


def iterparse(source, events=None):
    with _stream(source) as stream:
        yield from ET.iterparse(CheckedXmlStream(stream), events=events)
