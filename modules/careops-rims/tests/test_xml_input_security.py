"""Real parser entrypoints reject fictional entities without external I/O."""
import io
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

from scripts.xml_security import fromstring, parse, iterparse
from scripts.collect_pubmed import parse_records
from scripts.import_dora import parse_feed
from scripts.prepare_publication_registry_bootstrap import field_xml
from scripts.grantconnect_hf_archive import prepare as prepare_grantconnect


class XmlInputSecurityTests(unittest.TestCase):
    def test_entities_are_refused_across_encodings_and_consumer_entrypoints(self):
        for encoding in ("utf-8", "utf-16", "utf-16-be"):
            raw = ('<?xml version="1.0" encoding="' + encoding + '"?>'
                   '<!DOCTYPE r [<!ENTITY x "fictional">]><r>&x;</r>').encode(encoding)
            for consumer in (fromstring, parse_records, parse_feed):
                with self.subTest(encoding=encoding, consumer=consumer.__name__):
                    with self.assertRaisesRegex(ValueError, "entities and external"):
                        consumer(raw)
            with self.assertRaisesRegex(ValueError, "entities and external"):
                field_xml({"SchemaXml": raw})
            with self.assertRaisesRegex(ValueError, "entities and external"):
                parse(io.BytesIO(raw))
            with self.assertRaisesRegex(ValueError, "entities and external"):
                list(iterparse(io.BytesIO(raw)))

    def test_public_doctype_never_loads_external_resource(self):
        raw = b'<!DOCTYPE PubmedArticleSet PUBLIC "-//Fictional//DTD PubMed//EN" "https://invalid.example/unavailable.dtd"><PubmedArticleSet/>'
        self.assertEqual(fromstring(raw).tag, "PubmedArticleSet")
        self.assertEqual(parse_records(raw), [])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "source.xml"
            path.write_bytes(raw)
            self.assertEqual(parse(path).getroot().tag, "PubmedArticleSet")
            self.assertEqual(list(iterparse(path))[0][1].tag, "PubmedArticleSet")

    def test_grantconnect_refuses_encoded_doctype_and_bytes_like_inputs_are_snapshotted(self):
        for encoding in ('utf-8', 'utf-16', 'utf-16-be'):
            body = '<rss><channel><item><guid>fictional</guid><title>Fictional grant</title><link>https://www.grants.gov.au/fictional</link></item></channel></rss>'
            raw = ('<!DOCTYPE rss>' + body).encode(encoding)
            with self.subTest(encoding=encoding), self.assertRaisesRegex(ValueError, 'declarations refused|entities and external'):
                prepare_grantconnect(raw, '2026-11-19T00:00:00Z', 'https://example.org/rights')
        for raw in (bytearray(b'<root/>'), memoryview(b'<root/>')):
            self.assertEqual(fromstring(raw).tag, 'root')

    def test_malformed_xml_retains_parse_error_contract(self):
        for raw in (b"<broken>", b'<?xml version="1.0" encoding="fictional-unknown"?><root/>'):
            with self.subTest(raw=raw), self.assertRaises(ET.ParseError):
                fromstring(raw)
