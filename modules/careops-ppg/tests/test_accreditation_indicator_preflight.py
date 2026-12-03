import hashlib
import copy
import json
import stat
import tempfile
import unittest
from pathlib import Path

from scripts.ppg_accreditation_indicator_preflight import build, write_private_output


class IndicatorPreflightTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "captures").mkdir()
        self.rows = []
        self.receipts = []
        for order in range(1, 26):
            meteor_id = str(817_897 + order)
            code = f"{order}a"
            path = f"captures/{meteor_id}.html"
            fields = {
                "itemId": meteor_id,
                "itemType": "Indicator",
                "short-name": f"Indicator {code}-Fictional source label.",
                "release-date": "11/06/2026",
                "registration-status": "Fictional publisher, Standard 10/06/2026",
                "representationclass": "Proportion",
                "representation-datatype": "Percentage",
                "unitofmeasure": "%",
                "format": "0.0",
                "indicatorType": "Process",
                "computation-description": "Fictional calculation description text.",
                "computation": "Fictional computation prose.",
                "numerator": "Fictional numerator prose.",
                "denominator": "Fictional denominator prose.",
            }
            rows_html = "".join(
                f'<tr><td id="content-{field_id}-value">{value}</td></tr>'
                for field_id, value in fields.items()
            )
            content = f'<html><table>{rows_html}</table><p>{meteor_id}</p></html>'.encode()
            (self.root / path).write_bytes(content)
            digest = hashlib.sha256(content).hexdigest()
            url = f"https://meteor.aihw.gov.au/content/{meteor_id}"
            self.rows.append({
                "preparedLocalNodeKey": f"meteor:{meteor_id}",
                "nodeKind": "IndicatorDefinition",
                "publisherCode": code,
                "sourceOrder": order,
                "editionKey": "meteor:stroke-ccs:2026",
                "meteorId": meteor_id,
                "sourceURL": url,
                "capturePath": path,
                "captureSHA256": digest,
                "bytes": len(content),
                "releaseDate": "11/06/2026",
                "registrationStatus": "Fictional publisher , Standard 10/06/2026",
            })
            self.receipts.append({
                "path": path, "identityURL": url, "finalURL": url + "/Print",
                "httpStatus": 200, "sha256": digest, "bytes": len(content),
            })
        set_path = "captures/set.html"
        set_content = (
            '<html><body><td id="content-indicators-linked-to-this-indicator-set-value">'
            + "".join(
                f'<div class="row-relation" data-relation-item-id="{row["meteorId"]}">'
                f'<a href="/content/{row["meteorId"]}">item</a></div>'
                for row in self.rows
            )
            + "</td></body></html>"
        ).encode()
        (self.root / set_path).write_bytes(set_content)
        set_digest = hashlib.sha256(set_content).hexdigest()
        self.receipts.append({
            "path": set_path,
            "identityURL": "https://meteor.aihw.gov.au/content/817660/Print",
            "finalURL": "https://meteor.aihw.gov.au/content/817660/Print",
            "httpStatus": 200, "sha256": set_digest,
            "bytes": len(set_content),
        })
        pdf_path = "captures/standard.pdf"
        pdf_content = b"captured Stroke Standard PDF"
        (self.root / pdf_path).write_bytes(pdf_content)
        pdf_digest = hashlib.sha256(pdf_content).hexdigest()
        self.receipts.append({
            "path": pdf_path,
            "identityURL": "https://www.safetyandquality.gov.au/sites/default/files/2026-06/stroke-clinical-care-standard-2026.PDF",
            "finalURL": "https://www.safetyandquality.gov.au/sites/default/files/2026-06/stroke-clinical-care-standard-2026.PDF",
            "httpStatus": 200, "sha256": pdf_digest,
            "bytes": len(pdf_content),
        })
        docx_path = "captures/standard.docx"
        docx_content = b"captured Stroke Standard DOCX"
        (self.root / docx_path).write_bytes(docx_content)
        docx_digest = hashlib.sha256(docx_content).hexdigest()
        docx_url = "https://www.safetyandquality.gov.au/sites/default/files/2026-06/stroke-clinical-care-standard-2026.docx"
        self.receipts.append({
            "label": "publication-asset", "role": "publisher-file",
            "identityURL": docx_url, "finalURL": docx_url,
            "httpStatus": 200, "sha256": docx_digest,
            "bytes": len(docx_content), "path": docx_path,
        })
        quality_rows = [{
            "preparedLocalNodeKey": f"acsqhc:stroke-ccs-2026:quality-statement:{order}",
            "nodeKind": "QualityStatement",
            "editionKey": "acsqhc:stroke-ccs-2026",
            "sourceOrder": order,
            "publisherCode": str(order),
            "captureSHA256": pdf_digest,
            "capturePath": pdf_path,
            "pdfPage": 22 + order,
            "printedPage": 18 + order,
            "docxParagraphs": [300 + 3 * order, 301 + 3 * order, 302 + 3 * order],
            "exactCalloutMatchVerified": True,
        } for order in range(1, 9)]
        self.ledger = {
            "selection": {
                "publisher": "Australian Commission on Safety and Quality in Health Care",
                "title": "Stroke Clinical Care Standard",
                "edition": "June 2026",
            },
            "sourceCompletenessClaim": False,
            "sourceToPreparedNodeLedger": {
                "currentIndicatorDefinitions": self.rows,
                "qualityStatements": quality_rows,
            },
            "captureReceipts": self.receipts,
            "meteorSetRelationshipAudit20261027": {
                "currentSet": {
                    "meteorId": "817660",
                    "url": "https://meteor.aihw.gov.au/content/817660/Print",
                    "memberCount": 25,
                    "captureSHA256": set_digest,
                }
            },
            "representationDisposition20261027": {
                "edition": "June 2026 Stroke Clinical Care Standard",
                "fullRepresentationEquivalenceClaimed": False,
                "captureIdentities": {
                    "pdfSHA256": pdf_digest,
                    "docxSHA256": docx_digest,
                },
            },
            "representationAssessment": {"docxParagraphCount": 694},
        }

    def tearDown(self):
        self.temp.cleanup()

    def test_handoff_output_is_private_and_never_overwritten(self):
        output = self.root / "handoff.json"
        write_private_output(output, {"localOnly": True})
        self.assertEqual(stat.S_IMODE(output.stat().st_mode), 0o600)
        self.assertEqual(json.loads(output.read_text()), {"localOnly": True})
        with self.assertRaises(FileExistsError):
            write_private_output(output, {"localOnly": False})
        self.assertEqual(json.loads(output.read_text()), {"localOnly": True})

    def test_builds_25_unbound_source_records_with_provenanced_attributes(self):
        result = build(self.ledger, self.root, "a" * 64)
        self.assertEqual(result["summary"]["byteVerifiedQualityStatements"], 8)
        self.assertEqual(result["summary"]["byteVerifiedIndicatorCaptures"], 25)
        self.assertEqual(result["summary"]["verifiedCurrentSetMembers"], 25)
        self.assertEqual(result["summary"]["nativeEligibleRecords"], 0)
        self.assertFalse(result["sourceCompletenessClaim"])
        self.assertIsNone(result["records"][0]["PublicationKey"])
        self.assertIsNone(result["records"][0]["IndicatorVersionKey"])
        self.assertIsNone(result["qualityStatements"][0]["CaptureKey"])
        locator = result["qualityStatements"][0]["SourceLocator"]
        self.assertEqual(
            locator["pdfCaptureSHA256"],
            result["qualityStatementCapture"]["pdf"]["captureSHA256"],
        )
        self.assertEqual(
            locator["docxCaptureSHA256"],
            result["qualityStatementCapture"]["docx"]["captureSHA256"],
        )
        self.assertNotEqual(locator["pdfCaptureSHA256"], locator["docxCaptureSHA256"])
        self.assertIsNone(result["records"][0]["QualityStatementKey"])
        record = result["records"][0]
        self.assertEqual(record["DataType"], "Percentage")
        self.assertEqual(record["PublisherRegistrationStatus"],
                         "Fictional publisher, Standard 10/06/2026")
        self.assertEqual(
            record["PublisherAssertionEvidence"]["PublisherCode"]["sourceFieldId"],
            "content-short-name-value",
        )
        self.assertEqual(
            record["PublisherAssertionEvidence"]["ReleaseDate"]["sourceFieldId"],
            "content-release-date-value",
        )
        self.assertEqual(
            record["PublisherAttributeEvidence"]["IndicatorType"]["sourceFieldId"],
            "content-indicatorType-value",
        )
        self.assertEqual(result["schema"], "accreditation-stroke-indicator-preflight-v2")
        self.assertEqual(
            set(record["SourceProseCoverage"]),
            {"computation-description", "computation", "numerator", "denominator"},
        )
        self.assertTrue(all(
            field["textCopied"] is False
            for field in record["SourceProseCoverage"].values()
        ))
        self.assertNotIn("Fictional numerator prose", str(result))

    def test_refuses_missing_or_duplicate_publisher_attributes(self):
        path = self.root / self.rows[0]["capturePath"]
        original = path.read_text()
        path.write_text(original.replace('id="content-format-value">0.0</td>', ''))
        self.rows[0]["captureSHA256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        self.rows[0]["bytes"] = path.stat().st_size
        self.receipts[0]["sha256"] = self.rows[0]["captureSHA256"]
        self.receipts[0]["bytes"] = self.rows[0]["bytes"]
        with self.assertRaisesRegex(ValueError, "source field must occur once: format"):
            build(self.ledger, self.root, "a" * 64)

        path.write_text(original.replace(
            '<tr><td id="content-format-value">0.0</td></tr>',
            '<tr><td id="content-format-value">0.0</td></tr>'
            '<tr><td id="content-format-value">0.0</td></tr>',
        ))
        self.rows[0]["captureSHA256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        self.rows[0]["bytes"] = path.stat().st_size
        self.receipts[0]["sha256"] = self.rows[0]["captureSHA256"]
        self.receipts[0]["bytes"] = self.rows[0]["bytes"]
        with self.assertRaisesRegex(ValueError, "source field must occur once: format"):
            build(self.ledger, self.root, "a" * 64)

    def test_refuses_modified_capture_bytes(self):
        path = self.root / self.rows[0]["capturePath"]
        path.write_bytes(b"changed bytes")
        with self.assertRaisesRegex(ValueError, "capture bytes do not match"):
            build(self.ledger, self.root, "a" * 64)

    def test_refuses_wrong_item_identity_or_kind_even_with_matching_receipt_hash(self):
        path = self.root / self.rows[0]["capturePath"]
        original = path.read_text()
        for field, before, after in (
                ('itemId', self.rows[0]['meteorId'], '999999'),
                ('itemType', 'Indicator', 'Indicator set')):
            path.write_text(original.replace(
                f'id="content-{field}-value">{before}</td>',
                f'id="content-{field}-value">{after}</td>'))
            self.rows[0]['captureSHA256'] = hashlib.sha256(path.read_bytes()).hexdigest()
            self.rows[0]['bytes'] = path.stat().st_size
            self.receipts[0].update(sha256=self.rows[0]['captureSHA256'],
                                    bytes=self.rows[0]['bytes'])
            with self.subTest(field=field):
                with self.assertRaisesRegex(ValueError, 'item identity/type differs'):
                    build(self.ledger, self.root, 'a' * 64)

    def test_refuses_noninteger_source_order_and_wrong_statement_codes(self):
        for collection in ('currentIndicatorDefinitions', 'qualityStatements'):
            for order in (True, 1.0):
                ledger = copy.deepcopy(self.ledger)
                ledger['sourceToPreparedNodeLedger'][collection][0]['sourceOrder'] = order
                with self.subTest(collection=collection, order=order):
                    with self.assertRaises(ValueError):
                        build(ledger, self.root, 'a' * 64)
        for code in ('', '2', ' 1', 1):
            ledger = copy.deepcopy(self.ledger)
            ledger['sourceToPreparedNodeLedger']['qualityStatements'][0]['publisherCode'] = code
            with self.subTest(code=code):
                with self.assertRaisesRegex(ValueError, 'Quality-statement source order'):
                    build(ledger, self.root, 'a' * 64)

    def test_malformed_source_rows_and_receipts_are_contract_errors(self):
        for collection in ('currentIndicatorDefinitions', 'qualityStatements'):
            ledger = copy.deepcopy(self.ledger)
            ledger['sourceToPreparedNodeLedger'][collection][0] = None
            with self.subTest(collection=collection):
                with self.assertRaisesRegex(ValueError, 'source row must be an object'):
                    build(ledger, self.root, 'a' * 64)
        self.receipts[0] = None
        with self.assertRaisesRegex(ValueError, 'receipt must be an object'):
            build(self.ledger, self.root, 'a' * 64)

    def test_quality_statement_docx_locators_require_exact_separate_capture(self):
        docx_capture = next(
            receipt for receipt in self.receipts
            if receipt.get("path") == "captures/standard.docx"
        )
        docx_capture["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "DOCX representation capture receipt mismatch"):
            build(self.ledger, self.root, "a" * 64)

        docx_capture["sha256"] = self.ledger[
            "representationDisposition20261027"]["captureIdentities"]["docxSHA256"]
        (self.root / "captures/standard.docx").write_bytes(b"changed DOCX representation")
        with self.assertRaisesRegex(ValueError, "DOCX bytes do not match"):
            build(self.ledger, self.root, "a" * 64)

    def test_source_prose_coverage_includes_nested_table_cells(self):
        row = self.rows[0]
        path = self.root / row["capturePath"]
        content = path.read_text()
        nested = (
            "Fictional numerator prose <table><tr><td>Nested numerator detail."
            "</td></tr></table> after nested content."
        )
        path.write_text(content.replace(
            "Fictional numerator prose.</td>", f"{nested}</td>", 1
        ))
        updated = path.read_bytes()
        digest = hashlib.sha256(updated).hexdigest()
        row.update(captureSHA256=digest, bytes=len(updated))
        self.receipts[0].update(sha256=digest, bytes=len(updated))

        record = build(self.ledger, self.root, "a" * 64)["records"][0]
        expected = "Fictional numerator prose Nested numerator detail. after nested content."
        coverage = record["SourceProseCoverage"]["numerator"]
        self.assertEqual(coverage["normalizedSHA256"], hashlib.sha256(
            expected.encode("utf-8")).hexdigest())
        self.assertEqual(coverage["normalizedWordCount"], len(expected.split()))

    def test_refuses_publisher_code_mismatch_with_captured_short_name(self):
        self.rows[0]["publisherCode"] = "99z"
        with self.assertRaisesRegex(ValueError, "code must match the exact captured"):
            build(self.ledger, self.root, "a" * 64)

    def test_refuses_release_date_mismatch_with_captured_field(self):
        self.rows[0]["releaseDate"] = "12/06/2026"
        with self.assertRaisesRegex(ValueError, "release date must match the exact captured"):
            build(self.ledger, self.root, "a" * 64)

    def test_refuses_registration_status_mismatch_with_captured_field(self):
        self.rows[0]["registrationStatus"] = "Different source assertion"
        with self.assertRaisesRegex(ValueError, "registration status must match the exact captured"):
            build(self.ledger, self.root, "a" * 64)

    def test_refuses_capture_path_traversal(self):
        self.rows[0]["capturePath"] = "../outside.html"
        self.receipts[0]["path"] = "../outside.html"
        with self.assertRaisesRegex(ValueError, "safe relative path"):
            build(self.ledger, self.root, "a" * 64)

    def test_refuses_unexpected_indicator_set_member(self):
        path = self.root / "captures/set.html"
        path.write_text(path.read_text().replace(
            "</td>", '<div class="row-relation" data-relation-item-id="999999">'
            '<a href="/content/999999">extra</a></div></td>'
        ))
        self._refresh_set_capture()
        with self.assertRaisesRegex(ValueError, "exact set-member identities"):
            build(self.ledger, self.root, "a" * 64)

    def test_refuses_member_link_to_different_identity(self):
        path = self.root / "captures/set.html"
        path.write_text(path.read_text().replace(
            f'/content/{self.rows[0]["meteorId"]}', "/content/999999", 1
        ))
        self._refresh_set_capture()
        with self.assertRaisesRegex(ValueError, "exact relation identity"):
            build(self.ledger, self.root, "a" * 64)

    def test_refuses_noncanonical_or_insecure_indicator_set_member_links(self):
        path = self.root / "captures/set.html"
        original = path.read_text()
        item_id = self.rows[0]["meteorId"]
        invalid_links = (
            f"http://meteor.aihw.gov.au/content/{item_id}",
            f"https://meteor.aihw.gov.au.evil.example/content/{item_id}",
            f"//meteor.aihw.gov.au/content/{item_id}",
            f"/content/{item_id}?redirect=/content/999999",
            f"/content/{item_id}#other-item",
        )
        for href in invalid_links:
            with self.subTest(href=href):
                malformed = original.replace(f"/content/{item_id}", href, 1)
                malformed = malformed.replace(
                    "</div>",
                    f'<a href="/content/{item_id}">duplicate canonical link</a></div>',
                    1,
                )
                path.write_text(malformed)
                self._refresh_set_capture()
                with self.assertRaisesRegex(ValueError, "exact relation identity"):
                    build(self.ledger, self.root, "a" * 64)

    def test_accepts_https_same_origin_indicator_set_member_link(self):
        path = self.root / "captures/set.html"
        item_id = self.rows[0]["meteorId"]
        path.write_text(path.read_text().replace(
            f"/content/{item_id}",
            f"https://meteor.aihw.gov.au/content/{item_id}", 1,
        ))
        self._refresh_set_capture()
        result = build(self.ledger, self.root, "a" * 64)
        self.assertEqual(result["summary"]["verifiedCurrentSetMembers"], 25)

    def test_refuses_duplicate_indicator_set_member(self):
        path = self.root / "captures/set.html"
        original = path.read_text()
        first_member = original[original.index("<div"):original.index("</div>") + 6]
        path.write_text(original.replace("</td>", first_member + "</td>"))
        self._refresh_set_capture()
        with self.assertRaisesRegex(ValueError, "exact set-member identities"):
            build(self.ledger, self.root, "a" * 64)

    def _refresh_set_capture(self):
        path = self.root / "captures/set.html"
        content = path.read_bytes()
        digest = hashlib.sha256(content).hexdigest()
        receipt = next(r for r in self.receipts if r["path"] == "captures/set.html")
        receipt.update(bytes=len(content), sha256=digest)
        self.ledger["meteorSetRelationshipAudit20261027"]["currentSet"]["captureSHA256"] = digest

    def test_v2_preflight_attributes_match_additive_native_contract(self):
        contract = json.loads(Path(
            "config/accreditation-indicator-definitions-v2.json").read_text())
        native_fields = {field["name"]: field for field in contract["fields"]}
        self.assertEqual(contract["schema"], "accreditation-indicator-definitions-v2")
        attribute_fields = {
            "RepresentationClass", "DataType", "UnitOfMeasure", "Format", "IndicatorType",
        }
        self.assertTrue(attribute_fields <= native_fields.keys())
        for name in attribute_fields:
            self.assertEqual(native_fields[name]["type"], "Text", name)
            self.assertFalse(native_fields[name]["required"], name)
        self.assertEqual(
            set(contract["preflightOnlyFields"]),
            {"PublisherAttributeEvidence", "PublisherAssertionEvidence", "SourceProseCoverage"},
        )
        original = json.loads(Path(
            "config/accreditation-indicator-definitions-v1.json").read_text())
        self.assertEqual(original["schema"], "accreditation-indicator-definitions-v1")


if __name__ == "__main__":
    unittest.main()
