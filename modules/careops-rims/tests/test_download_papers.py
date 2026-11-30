#!/usr/bin/env python3
"""
Unit tests for Open Access full-text paper downloader.
"""

import json
import os
import socket
import ssl
import tempfile
import unittest
from unittest.mock import Mock, patch
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from download_oa_papers import (
    download_single_paper,
    extract_pdf_url_from_html,
    fetch_url,
    get_candidate_urls,
    sanitize_filename,
    update_seed_registry,
)


class TestDownloadOAPapers(unittest.TestCase):
    def test_sanitize_filename(self):
        self.assertEqual(sanitize_filename("a/b:c*d?e"), "a_b_c_d_e")
        self.assertEqual(sanitize_filename("normal-name_123"), "normal-name_123")

    def test_extract_pdf_url_from_html(self):
        # citation_pdf_url meta tag
        html1 = '<html><head><meta name="citation_pdf_url" content="https://example.org/doc.pdf"></head></html>'
        self.assertEqual(extract_pdf_url_from_html(html1, "https://example.org/page"), "https://example.org/doc.pdf")

        # relative URL
        html2 = '<html><head><meta name="citation_pdf_url" content="/content/paper.pdf"></head></html>'
        self.assertEqual(extract_pdf_url_from_html(html2, "https://example.org/articles/123"), "https://example.org/content/paper.pdf")

        # eprints tag
        html3 = '<html><head><meta name="eprints.document_url" content="https://repo.org/eprint/123.pdf"></head></html>'
        self.assertEqual(extract_pdf_url_from_html(html3, "https://repo.org/123"), "https://repo.org/eprint/123.pdf")

        # no PDF tag
        html_none = '<html><head><title>No PDF here</title></head></html>'
        self.assertIsNone(extract_pdf_url_from_html(html_none, "https://example.org"))

    def test_get_candidate_urls(self):
        item = {
            "PMCID": "PMC1234567",
            "EuropePMC_FullTextURL": "https://europepmc.org/articles/PMC1234567?pdf=render",
            "OAUrl": "https://doi.org/10.1234/custom.pdf",
        }
        candidates = get_candidate_urls(item)
        urls = [c[0] for c in candidates]
        self.assertIn("https://europepmc.org/articles/PMC1234567?pdf=render", urls)
        self.assertIn("https://www.ncbi.nlm.nih.gov/pmc/articles/PMC1234567/pdf/", urls)
        self.assertIn("https://doi.org/10.1234/custom.pdf", urls)

    @staticmethod
    def addresses(ip):
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (ip, 443))]

    def test_fetch_pins_public_dns_and_checks_redirects_and_byte_limit(self):
        redirect = Mock(status=302)
        redirect.getheader.return_value = "https://second.example.org/paper"
        response = Mock(status=200)
        response.getheader.return_value = "application/pdf"
        response.read.return_value = b"1234"
        first, second = Mock(), Mock()
        first.getresponse.return_value = redirect
        second.getresponse.return_value = response
        with patch("download_oa_papers.socket.getaddrinfo", side_effect=[self.addresses("93.184.216.34"), self.addresses("1.1.1.1")]), \
                patch("download_oa_papers._PinnedHTTPSConnection", side_effect=[first, second]) as conn:
            self.assertEqual(fetch_url("https://first.example.org/start", max_bytes=4), (200, b"1234", "application/pdf"))
        self.assertEqual([call.args[:2] for call in conn.call_args_list], [("first.example.org", "93.184.216.34"), ("second.example.org", "1.1.1.1")])
        first.close.assert_called_once()
        second.close.assert_called_once()
        response.read.assert_called_once_with(5)
        response.read.return_value = b"12345"
        with patch("download_oa_papers.socket.getaddrinfo", return_value=self.addresses("93.184.216.34")), \
                patch("download_oa_papers._PinnedHTTPSConnection", return_value=second):
            with self.assertRaisesRegex(ValueError, "byte limit"):
                fetch_url("https://example.org/paper", max_bytes=4)

    def test_fetch_refuses_private_or_ambiguous_destinations_before_connecting(self):
        invalid = ["file:///etc/passwd", "http://example.org", "https://@example.org", "https://user@example.org",
                   "https://example.org:444/", "https://127.0.0.1/", "https://example.org/#fragment"]
        with patch("download_oa_papers._PinnedHTTPSConnection") as conn:
            for url in invalid:
                with self.subTest(url=url), self.assertRaises(ValueError):
                    fetch_url(url)
            for addresses in (self.addresses("127.0.0.1"), self.addresses("93.184.216.34") + self.addresses("10.0.0.1")):
                with patch("download_oa_papers.socket.getaddrinfo", return_value=addresses), self.assertRaises(ValueError):
                    fetch_url("https://example.org/")
            mapped = [(socket.AF_INET6, socket.SOCK_STREAM, 6, "", ("::ffff:127.0.0.1", 443, 0, 0))]
            with patch("download_oa_papers.socket.getaddrinfo", return_value=mapped), self.assertRaises(ValueError):
                fetch_url("https://example.org/")
            conn.assert_not_called()

    def test_redirect_to_private_address_is_not_followed(self):
        response = Mock(status=302)
        response.getheader.return_value = "https://private.example.org/"
        connection = Mock()
        connection.getresponse.return_value = response
        with patch("download_oa_papers.socket.getaddrinfo", side_effect=[self.addresses("93.184.216.34"), self.addresses("127.0.0.1")]), \
                patch("download_oa_papers._PinnedHTTPSConnection", return_value=connection) as conn:
            with self.assertRaisesRegex(ValueError, "non-public"):
                fetch_url("https://example.org/")
            self.assertEqual(conn.call_count, 1)

    def test_redirect_limit_and_https_downgrade_fail_closed(self):
        response = Mock(status=302)
        connection = Mock()
        connection.getresponse.return_value = response
        with patch("download_oa_papers.socket.getaddrinfo", return_value=self.addresses("93.184.216.34")), \
                patch("download_oa_papers._PinnedHTTPSConnection", return_value=connection) as conn:
            response.getheader.return_value = "http://example.org/paper"
            with self.assertRaises(ValueError):
                fetch_url("https://example.org/")
            self.assertEqual(conn.call_count, 1)
            conn.reset_mock()
            response.getheader.return_value = "/again"
            with self.assertRaisesRegex(ValueError, "excessive"):
                fetch_url("https://example.org/")
            self.assertEqual(conn.call_count, 6)

    def test_pinned_connection_keeps_certificate_and_hostname_verification(self):
        from download_oa_papers import _PinnedHTTPSConnection
        connection = _PinnedHTTPSConnection("example.org", "93.184.216.34", 5)
        self.assertEqual(connection._context.verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(connection._context.check_hostname)
        raw, wrapped = Mock(), Mock()
        with patch("download_oa_papers.socket.create_connection", return_value=raw) as connect, \
                patch.object(connection._context, "wrap_socket", return_value=wrapped) as wrap:
            connection.connect()
        connect.assert_called_once_with(("93.184.216.34", 443), 5)
        wrap.assert_called_once_with(raw, server_hostname="example.org")
        self.assertIs(connection.sock, wrapped)

    def test_publication_key_cannot_escape_the_output_directory(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir); out = root / "output"; out.mkdir()
            fake_pdf = b"%PDF-1.4 " + b"X" * 1200
            with patch("download_oa_papers.fetch_url", return_value=(200, fake_pdf, "application/pdf")):
                result = download_single_paper({"CanonicalKey": "../../outside", "OAUrl": "https://example.org/paper"}, out, delay=0)
            self.assertEqual(result["PDFDownloadStatus"], "Downloaded")
            self.assertEqual(Path(result["LocalPDFPath"]).resolve().parent, out.resolve())
            self.assertFalse((root / "outside.pdf").exists())
            from download_oa_papers import _paper_filename
            self.assertNotEqual(_paper_filename("x/y"), _paper_filename("x%2Fy"))
            self.assertLess(len(_paper_filename("a" * 300)), 100)

    def test_existing_symlink_or_hardlink_is_refused_before_fetch(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir); out = root / "output"; out.mkdir()
            original = root / "original"; original.write_bytes(b"unchanged")
            target = out / "test_key.pdf"
            item = {"CanonicalKey": "test_key", "OAUrl": "https://example.org/paper"}
            for make_link in (os.symlink, os.link):
                with self.subTest(link=make_link.__name__):
                    make_link(original, target)
                    with patch("download_oa_papers.fetch_url") as fetch, self.assertRaises((OSError, ValueError)):
                        download_single_paper(item, out, force=True, delay=0)
                    fetch.assert_not_called()
                    self.assertEqual(original.read_bytes(), b"unchanged")
                    target.unlink()

    def test_changed_existing_target_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out = Path(tmpdir); target = out / "test_key.pdf"; target.write_bytes(b"old")
            def change_during_fetch(url):
                target.write_bytes(b"human edit")
                return 200, b"%PDF-1.4 " + b"X" * 1200, "application/pdf"
            with patch("download_oa_papers.fetch_url", side_effect=change_during_fetch), self.assertRaisesRegex(ValueError, "changed during"):
                download_single_paper({"CanonicalKey": "test_key", "OAUrl": "https://example.org/paper"}, out, force=True, delay=0)
            self.assertEqual(target.read_bytes(), b"human edit")

    def test_download_single_paper_success_direct(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = Path(tmpdir)
            item = {
                "CanonicalKey": "test_key_001",
                "PMCID": "PMC999999",
            }
            fake_pdf_bytes = b"%PDF-1.4 Fake PDF stream for testing " + b"X" * 2000

            with patch("download_oa_papers.fetch_url", return_value=(200, fake_pdf_bytes, "application/pdf")):
                res = download_single_paper(item, out_dir, delay=0)

            self.assertEqual(res["PDFDownloadStatus"], "Downloaded")
            self.assertEqual(res["PDFFileSize"], len(fake_pdf_bytes))
            saved_file = out_dir / "test_key_001.pdf"
            self.assertTrue(saved_file.exists())
            self.assertEqual(saved_file.read_bytes(), fake_pdf_bytes)

    def test_download_single_paper_html_discovery(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = Path(tmpdir)
            item = {
                "CanonicalKey": "test_key_discovery",
                "OAUrl": "https://publisher.com/article/100",
            }
            landing_html = b'<html><head><meta name="citation_pdf_url" content="https://publisher.com/article/100.pdf"></head></html>'
            fake_pdf_bytes = b"%PDF-1.5 Discovered PDF " + b"Z" * 1500

            def mock_fetch(url, **kwargs):
                if url == "https://publisher.com/article/100":
                    return 200, landing_html, "text/html"
                elif url == "https://publisher.com/article/100.pdf":
                    return 200, fake_pdf_bytes, "application/pdf"
                return 404, b"", ""

            with patch("download_oa_papers.fetch_url", side_effect=mock_fetch):
                res = download_single_paper(item, out_dir, delay=0)

            self.assertEqual(res["PDFDownloadStatus"], "Downloaded")
            self.assertIn("DiscoveredPDF", res.get("PDFSource", ""))
            saved_file = out_dir / "test_key_discovery.pdf"
            self.assertTrue(saved_file.exists())

    def test_download_single_paper_already_exists(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = Path(tmpdir)
            target = out_dir / "test_key_existing.pdf"
            existing_bytes = b"%PDF-1.4 Existing PDF " + b"E" * 2000
            target.write_bytes(existing_bytes)

            item = {"CanonicalKey": "test_key_existing", "PMCID": "PMC1111"}
            res = download_single_paper(item, out_dir, force=False, delay=0)

            self.assertEqual(res["PDFDownloadStatus"], "Already Exists")
            self.assertEqual(res["PDFFileSize"], len(existing_bytes))

    def test_download_single_paper_closed(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = Path(tmpdir)
            item = {"CanonicalKey": "closed_doc"}  # No links
            res = download_single_paper(item, out_dir, delay=0)
            self.assertEqual(res["PDFDownloadStatus"], "No Open Access URL Available")

    def test_update_seed_registry(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            json_file = tmp_path / "seed.json"
            csv_file = tmp_path / "seed.csv"

            initial_data = [
                {"CanonicalKey": "key_1", "Title": "Paper 1"},
                {"CanonicalKey": "key_2", "Title": "Paper 2"},
            ]
            json_file.write_text(json.dumps(initial_data), encoding="utf-8")
            csv_file.write_text("CanonicalKey,Title\nkey_1,Paper 1\nkey_2,Paper 2\n", encoding="utf-8")

            results = [
                {
                    "CanonicalKey": "key_1",
                    "PDFDownloadStatus": "Downloaded",
                    "LocalPDFPath": "data/papers/key_1.pdf",
                    "PDFDownloadedUTC": "2026-09-18T04:00:00Z",
                    "PDFFileSize": 50000,
                    "PDFSourceURL": "https://example.org/key_1.pdf",
                }
            ]

            count = update_seed_registry(json_file, csv_file, results)
            self.assertEqual(count, 1)

            with open(json_file, "r", encoding="utf-8") as f:
                saved = json.load(f)
            self.assertEqual(saved[0]["PDFDownloadStatus"], "Downloaded")
            self.assertEqual(saved[0]["LocalPDFPath"], "data/papers/key_1.pdf")
            self.assertEqual(saved[0]["PDFFileSize"], 50000)


if __name__ == "__main__":
    unittest.main()
