"""Output revision preservation and failed-save recovery. SPDX-License-Identifier: Apache-2.0"""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts.export_monthly_docx import build_monthly_docx

class PreservationTests(unittest.TestCase):
    def test_existing_human_revision_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/'report.docx'
            out.write_bytes(b'edited revision')
            with self.assertRaises(FileExistsError):
                build_monthly_docx([], '2026-10', out)
            self.assertEqual(out.read_bytes(), b'edited revision')

    def test_failed_save_does_not_publish_partial_revision(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/'report.docx'
            with patch('docx.document.Document.save', side_effect=OSError('disk unavailable')):
                with self.assertRaises(OSError):
                    build_monthly_docx([], '2026-10', out)
            self.assertFalse(out.exists())
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_saved_heading_styles_and_body_format(self):
        import docx
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/'report.docx'
            build_monthly_docx([], '2026-10', out)
            saved = docx.Document(out)
            self.assertEqual(saved.styles['Normal'].font.name, 'Times New Roman')
            self.assertEqual(saved.styles['Normal'].paragraph_format.line_spacing, 1.5)
            headings = [p for p in saved.paragraphs if p.style.name.startswith('Heading')]
            self.assertEqual(len(headings), 4)
            for p in headings:
                self.assertEqual(p.paragraph_format.space_before.pt, 18)
            self.assertEqual(saved.styles['Heading 1'].font.size.pt, 14)
            self.assertFalse(saved.styles['Heading 3'].font.bold)
            self.assertTrue(saved.styles['Heading 3'].font.italic)

    def test_monthly_selection_refuses_duplicate_or_uncertain_keys(self):
        import csv
        from scripts.export_monthly_docx import load_publications
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp)/'source.csv'
            row = dict(CanonicalKey='pmid:123', Title='Citation', PublicationMonth='2026-10',
                       PublicationYear='2026', PublicationDatePrecision='day', ReviewStatus='Included')
            def write(rows):
                with source.open('w', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=list(row))
                    writer.writeheader()
                    writer.writerows(rows)
            write([row])
            self.assertEqual(len(load_publications(source, '2026-10', 'All')), 1)
            write([row, row])
            with self.assertRaises(ValueError):
                load_publications(source, '2026-10', 'All')
            write([{**row, 'PublicationDatePrecision': 'year'}])
            with self.assertRaises(ValueError):
                load_publications(source, '2026-10', 'All')

    def test_saved_continuous_line_numbering(self):
        import docx
        from docx.oxml.ns import qn
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/'report.docx'
            build_monthly_docx([], '2026-10', out)
            saved = docx.Document(out)
            for section in saved.sections:
                node = section._sectPr.find(qn('w:lnNumType'))
                self.assertEqual(node.get(qn('w:restart')), 'continuous')
                self.assertEqual(node.get(qn('w:countBy')), '1')

    def test_link_labels_preserve_xml_characters_and_reject_unsafe_url(self):
        import docx
        from scripts.export_monthly_docx import add_hyperlink
        from docx.oxml.ns import qn
        document = docx.Document()
        p = document.add_paragraph()
        add_hyperlink(p, 'https://doi.org/10.1/example', 'A & B <study>')
        self.assertEqual(p._p.find('.//' + qn('w:t')).text, 'A & B <study>')
        with self.assertRaises(ValueError):
            add_hyperlink(p, 'javascript:alert(1)', 'unsafe')

    def test_long_unicode_and_null_fields_roundtrip_without_truncation(self):
        import json
        import docx
        row = {'CanonicalKey':'fixture:long', 'Title':'Long café & study ' * 500,
               'Authors':'Author α; Author β ' * 300, 'PublicationYear':2026,
               'PublicationMonth':'2026-09', 'PublicationDatePrecision':'month',
               'SourceSet':'PubMed', 'AttributionEvidence':'Evidence\n' * 500,
               'CHHHSAffiliatedAuthors':None}
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/'long.docx'
            build_monthly_docx([row], '2026-09', out)
            saved = docx.Document(out)
            projection = [json.loads(p.text) for p in saved.paragraphs if p.text.startswith('{')]
            self.assertEqual(projection, [row])
            self.assertIn(row['Title'], '\n'.join(p.text for p in saved.paragraphs))
