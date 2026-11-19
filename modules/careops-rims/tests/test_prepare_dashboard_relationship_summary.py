"""Safety contracts for an additive report consumer; no native fixtures needed."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from prepare_dashboard_relationship_summary import prepare, qualified_links, text_literal
from scripts.dashboard_reader_source import digest
from tests.test_dashboard_reader_helpers import files, model_fixture, sha, source_fixture


class RelationshipSummaryBoundaryTests(unittest.TestCase):
    def test_rejects_non_sharepoint_or_credential_links_before_copy(self):
        for url in ['https://example.com/view.aspx',
                    'https://' + 'user:secret@' + 'example.sharepoint.com/view.aspx',
                    'http://tenant.sharepoint.com/view.aspx']:
            with self.subTest(url=url), tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp)
                with self.assertRaises(ValueError):
                    qualified_links(dict.fromkeys(['publications','candidate_links','confirmed_links'], url),
                                    ['tenant.sharepoint.com'])
                self.assertFalse((root/'output').exists())

    def test_duplicate_page_and_changed_preimage_are_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); source=source_fixture(root/'source'); raw=model_fixture()
            order=source/'definition/pages/pages.json'; doc=json.loads(order.read_text())
            doc['pageOrder'].append('ResearchRelationships'); order.write_text(json.dumps(doc))
            with self.assertRaises(ValueError):
                prepare(source, root/'output', expected_sha=digest(files(source)),
                        model_definition=raw, expected_model_sha=sha(raw))
            self.assertFalse((root/'output').exists())
            with self.assertRaises(ValueError):
                prepare(source, root/'output', expected_sha='0'*64,
                        model_definition=raw, expected_model_sha=sha(raw))
            self.assertFalse((root/'output').exists())

    def test_report_string_literal_escapes_quotes(self):
        self.assertEqual(text_literal("reader's scope"), {'expr': {'Literal': {'Value': "'reader''s scope'"}}})


if __name__ == '__main__':
    unittest.main()
