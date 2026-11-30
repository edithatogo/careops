import unittest

from scripts.ppg_accreditation_normative_audit import (
    BBoxParser,
    CAPTURE_KEY,
    EDITION_KEY,
    EXPLANATORY_NOTES_PAGES,
    PUBLICATION_KEY,
    SOURCE_SHA256,
    bind_structural_markers,
    bidirectional_ledger_complete,
    explanatory_notes_sections,
    overview_criteria,
    page_table,
    sha,
    source_word_hash,
    structural_ledger_entries,
    validate_structural_marker_counts,
)


class NormativeAuditTests(unittest.TestCase):
    def test_bbox_parser_preserves_page_line_and_word_geometry(self):
        parser = BBoxParser()
        parser.feed(
            '<html><body><page width="595" height="842"><flow><block>'
            '<line xMin="10" yMin="20" xMax="80" yMax="30">'
            '<word xMin="10" yMin="20" xMax="30" yMax="30">1.01</word>'
            '<word xMin="35" yMin="20" xMax="80" yMax="30">Action</word>'
            '</line></block></flow></page></body></html>'
        )
        self.assertEqual(len(parser.pages), 1)
        line = parser.pages[0]["lines"][0]
        self.assertEqual([word["text"] for word in line["words"]], ["1.01", "Action"])
        self.assertEqual(line["words"][0]["xMin"], 10)
        self.assertEqual(line["lineNumber"], 1)

    def test_criterion_source_blocks_are_enumerated_without_copying_text(self):
        text = (
            "Criteria\n\nCriterion heading A\nCriterion statement A.\n\n\n"
            "Criterion heading B\nCriterion statement B.\n\n\n"
            "7 Example Standard • NSQHS Standards\n"
        )
        pages = [dict(pdfPage=8, startOffset=0, endOffset=len(text), text=text)]
        rows = overview_criteria(pages)
        self.assertEqual(len(rows), 2)
        self.assertTrue(all("segmentSha256" in row for row in rows))
        self.assertTrue(all("text" not in row for row in rows))

    def test_word_hash_is_stable_and_location_bound(self):
        first = dict(text="1.01", xMin=168.661, yMin=12.0, xMax=188.0, yMax=22.0)
        second = dict(first, xMin=169.0)
        self.assertEqual(source_word_hash([first]), source_word_hash([dict(first)]))
        self.assertNotEqual(source_word_hash([first]), source_word_hash([second]))

    def test_structural_markers_are_stable_and_capture_bound(self):
        pages = [dict(pdfPage=1, lines=[dict(text="Criteria", words=[
            dict(text="Criteria", xMin=18.0, yMin=30.0, xMax=62.0, yMax=40.0)
        ])])]
        marker = dict(kind="criteria_heading", pdfPage=1, textStartOffset=10,
                      textEndOffset=18, markerSha256=sha(b"Criteria"))
        bound = bind_structural_markers([marker], pages)[0]
        self.assertEqual(bound["sourceNodeKey"], "source-node:nsqhs-2-2021:structure:criteria_heading:p1:o10")
        self.assertEqual(bound["sourceOrder"], dict(yMin=30.0, xMin=18.0))
        self.assertEqual(bound["source"]["PublicationKey"], PUBLICATION_KEY)
        self.assertEqual(bound["source"]["EditionKey"], EDITION_KEY)
        self.assertEqual(bound["source"]["CaptureKey"], CAPTURE_KEY)
        self.assertEqual(bound["source"]["sha256"], SOURCE_SHA256)

    def test_explanatory_notes_sections_are_exact_span_hashes_without_prose(self):
        pages_text = [f"page {page}\n" for page in range(1, 93)]
        for standard, (start_page, _) in EXPLANATORY_NOTES_PAGES.items():
            pages_text[start_page - 1] = f"Explanatory notes\nnotes body {standard}\n"
        layout = "\f".join(pages_text)
        pages = page_table(layout)
        marker_rows = [dict(kind="explanatory_notes_heading", pdfPage=start_page,
                            textStartOffset=pages[start_page - 1]["startOffset"],
                            sourceOrder=dict(yMin=10.0, xMin=15.0))
                       for start_page, _ in EXPLANATORY_NOTES_PAGES.values()]
        sections = explanatory_notes_sections(pages, marker_rows, layout)
        self.assertEqual(len(sections), 8)
        self.assertEqual((sections[2]["pdfPageStart"], sections[2]["pdfPageEnd"]), (27, 29))
        self.assertEqual(sections[0]["sourceSegmentSha256"],
                         sha(layout[sections[0]["textStartOffset"]:sections[0]["textEndOffset"]].encode()))
        self.assertNotIn("text", sections[0])
        self.assertEqual(sections[0]["source"]["CaptureKey"], CAPTURE_KEY)

    def test_structural_count_contract_fails_closed_on_missing_marker(self):
        from scripts.ppg_accreditation_normative_audit import EXPECTED_STRUCTURAL_MARKER_COUNTS

        complete = [dict(kind=kind) for kind, count in EXPECTED_STRUCTURAL_MARKER_COUNTS.items()
                    for _ in range(count)]
        self.assertEqual(dict(validate_structural_marker_counts(complete)), EXPECTED_STRUCTURAL_MARKER_COUNTS)
        with self.assertRaisesRegex(ValueError, "Structural marker counts"):
            validate_structural_marker_counts(complete[:-1])

    def test_structural_entries_include_capture_provenance_and_source_order(self):
        source = dict(PublicationKey=PUBLICATION_KEY, EditionKey=EDITION_KEY,
                      CaptureKey=CAPTURE_KEY, sha256=SOURCE_SHA256,
                      locator="PDF page 1 exact marker")
        marker = dict(kind="criteria_heading", pdfPage=1, textStartOffset=20,
                      sourceNodeKey="source-node:marker-1", sourceOrder=dict(yMin=15.0, xMin=12.0),
                      source=source, markerSha256=sha(b"Criteria"))
        section = dict(standard=1, pdfPageStart=1, textStartOffset=20,
                       sourceNodeKey="source-node:notes-1", sourceOrder=dict(yMin=20.0, xMin=12.0),
                       source=source, sourceSegmentSha256=sha(b"notes"))
        rows = structural_ledger_entries([marker], [section])
        self.assertEqual([row["sourceNodeKey"] for row in rows],
                         ["source-node:marker-1", "source-node:notes-1"])
        self.assertTrue(all(row["source"]["CaptureKey"] == CAPTURE_KEY for row in rows))
        self.assertEqual(rows[1]["kind"], "explanatory_notes_section")

    def test_bidirectional_coverage_requires_all_capture_bound_nodes(self):
        from scripts.ppg_accreditation_normative_audit import EXPECTED_STRUCTURAL_MARKER_COUNTS

        source = dict(PublicationKey=PUBLICATION_KEY, EditionKey=EDITION_KEY,
                      CaptureKey=CAPTURE_KEY, sha256=SOURCE_SHA256)
        rows = [dict(sourceNodeKey=f"node-{i}", locator=f"PDF page {i + 1}", source=source)
                for i in range(607)]
        records = {"all": [dict(row) for row in rows]}
        self.assertTrue(bidirectional_ledger_complete(rows, records,
                                                       EXPECTED_STRUCTURAL_MARKER_COUNTS,
                                                       [{} for _ in range(8)], [{} for _ in range(9)],
                                                       SOURCE_SHA256, []))
        self.assertFalse(bidirectional_ledger_complete(rows[:-1], records,
                                                        EXPECTED_STRUCTURAL_MARKER_COUNTS,
                                                        [{} for _ in range(8)], [{} for _ in range(9)],
                                                        SOURCE_SHA256, []))
        records["all"][0]["source"] = dict(source, CaptureKey="wrong-capture")
        self.assertFalse(bidirectional_ledger_complete(rows, records,
                                                        EXPECTED_STRUCTURAL_MARKER_COUNTS,
                                                        [{} for _ in range(8)], [{} for _ in range(9)],
                                                        SOURCE_SHA256, []))


if __name__ == "__main__":
    unittest.main()
