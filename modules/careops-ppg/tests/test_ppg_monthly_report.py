"""Focused independent checks; native probes and real CSV verification supplement these."""
import importlib.util
from pathlib import Path
import unittest
import copy
import tempfile

spec = importlib.util.spec_from_file_location('verify_monthly_report', Path(__file__).parents[1] / 'scripts/verify_monthly_report.py')
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)
builder_spec = importlib.util.spec_from_file_location('monthly_builder', Path(__file__).parents[1] / 'scripts/ppg_monthly_report.py')
builder = importlib.util.module_from_spec(builder_spec)
builder_spec.loader.exec_module(builder)


def later_candidate():
    fields = {key: '' for key in report.SOURCE_FIELDS}
    fields.update(sourceDocumentId='fictional-document', sourceNextReviewMonth='2027-02', sourceRowNumber=2)
    return {'operations': [{'DocumentUID': 'fictional-uid', 'sourceRow': 2, 'fields': fields}],
            'rawRecords': [{'sourceRow': 2, 'fields': {'sourceDocumentId': 'fictional-document'},
                            'projectedFields': copy.deepcopy(fields)}], 'inputCount': 1,
            'sourceSha256': 'a' * 64, 'contractHash': 'b' * 64}


class MonthBoundaries(unittest.TestCase):
    def test_month_precision_and_year_rollover(self):
        cases = {'2026-09': 'Overdue', '2026-10': 'Due this month',
                 '2026-11': 'Due next three months', '2027-01': 'Due next three months',
                 '2027-02': 'Later'}
        for value, expected in cases.items():
            self.assertEqual(report.classify(value, '2026-10'), expected)

    def test_invalid_dates_are_visible_exceptions(self):
        for value in (None, '', '2026-1', '2026-13', '+123-01', '0000-01', '2026-10-01'):
            self.assertEqual(report.classify(value, '2026-10'), 'Date exception')

    def test_source_text_is_not_an_excel_formula(self):
        for value in ('=1+1', '+SUM(A1)', '-2+3', '@SUM(A1)', '\t@evil', '  =1+1'):
            self.assertEqual(report.safe_text(value), "'" + value)
        self.assertEqual(report.safe_text('ordinary text'), 'ordinary text')

    def test_missing_or_duplicate_records_cannot_pass(self):
        candidate = {'operations': [{'DocumentUID': 'a', 'fields': {'sourceNextReviewMonth': '2026-09'}}], 'rawRecords': [], 'inputCount': 1}
        with self.assertRaises(ValueError):
            report.verify(candidate, [])
        with self.assertRaises(ValueError):
            report.verify(candidate, [{'DocumentUID': 'a', 'Report month': '2026-10'}, {'DocumentUID': 'a', 'Report month': '2026-10'}])

    def test_all_later_is_valid_empty_report(self):
        candidate = later_candidate()
        result = report.verify(candidate, [], '2026-10')
        self.assertEqual(result['rows'], 0)
        self.assertEqual(result['laterAccounted'], 1)

    def test_empty_report_still_requires_complete_unique_candidate(self):
        for change in [lambda c: c.update(rawRecords=[]), lambda c: c.update(inputCount=2),
                       lambda c: c['rawRecords'].append(copy.deepcopy(c['rawRecords'][0])),
                       lambda c: c['operations'][0]['fields'].pop('sourceTitle'),
                       lambda c: c['rawRecords'][0]['projectedFields'].update(sourceTitle='changed'),
                       lambda c: c.update(sourceSha256='missing')]:
            candidate = later_candidate()
            change(candidate)
            with self.subTest(change=change), self.assertRaises(ValueError):
                report.verify(candidate, [], '2026-10')

    def test_duplicate_operation_identity_cannot_collapse_to_one_row(self):
        candidate = later_candidate()
        second = copy.deepcopy(candidate['operations'][0]); second['sourceRow'] = 3
        candidate['operations'].append(second)
        second_raw = copy.deepcopy(candidate['rawRecords'][0]); second_raw['sourceRow'] = 3
        candidate['rawRecords'].append(second_raw); candidate['inputCount'] = 2
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            report.verify(candidate, [], '2026-10')

    def test_invalid_report_period_is_refused(self):
        for month in ['2026-13', '0000-01', '2026-1', '2026-10-01', 'invalid']:
            with self.subTest(month=month), self.assertRaises(ValueError):
                report.verify(later_candidate(), [], month)

    def test_builder_rejects_unsafe_bindings_and_preserves_valid_schedule(self):
        binding = {'destination': {'siteUrl': 'https://example.sharepoint.com/sites/Fictional',
                                  'catalogueListId': '00000000-0000-4000-8000-000000000001'}}
        source = {'refs': {'shared_sharepointonline': {}}, 'env': 'fictional'}
        result = builder.build(binding, source)
        self.assertEqual(result['definition']['triggers']['Monthly']['recurrence']['frequency'], 'Month')
        for site in ['http://example.sharepoint.com/sites/Fictional', 'https://other.example/sites/Fictional',
                     'https://example.sharepoint.com/sites/Fictional/../Other',
                     'https://example.sharepoint.com/sites/Fictional?x=1',
                     'https://example.sharepoint.com/sites/Fictional%2fOther',
                     "https://example.sharepoint.com/sites/Fictional'", None]:
            bad = copy.deepcopy(binding); bad['destination']['siteUrl'] = site
            with self.subTest(site=site), self.assertRaises(ValueError): builder.build(bad, source)
        for identity in ['not-a-guid', '00000000000040008000000000000001', None]:
            bad = copy.deepcopy(binding); bad['destination']['catalogueListId'] = identity
            with self.subTest(identity=identity), self.assertRaises(ValueError): builder.build(bad, source)

    def test_tenant_bound_output_cannot_escape_private_root(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            (root / '.local').mkdir()
            (root / 'public').mkdir()
            (root / '.local' / 'escape').symlink_to(root / 'public', target_is_directory=True)
            self.assertEqual(builder.private_output_path('.local/request.json', root),
                             root / '.local' / 'request.json')
            for output in ['request.json', '.local/../request.json', '.local',
                           '.local/escape/request.json', root / '.local-other/request.json']:
                with self.subTest(output=output), self.assertRaises(ValueError):
                    builder.private_output_path(output, root)


if __name__ == '__main__':
    unittest.main()
