"""Portable command safety and cohort boundaries; native PDF proof is separate."""
import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from scripts.build_t18_paginated import NS, build, query


class PaginatedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.contract = json.loads(Path('contracts/t18-outcome-indicators.json').read_text())

    def test_scalar_month_is_validated_before_entering_dax(self):
        root = ET.fromstring(build(self.contract))
        ns = {'r': NS}
        command = root.find('.//r:CommandText', ns).text
        self.assertTrue(command.startswith('=Replace('))
        self.assertIn('Code.MonthLiteral(Parameters!ReportMonth.Value)', command)
        self.assertIsNone(root.find('.//r:QueryParameters', ns))
        code = root.find('r:Code', ns).text
        self.assertIn(r'\A[0-9]{4}-(0[1-9]|1[0-2])\z', code)
        self.assertIn('Throw New System.ArgumentException', code)
        self.assertIn('Chr(34) & value & Chr(34)', code)

    def test_monthly_output_reuses_governed_measure_and_oa_keeps_register_cohort(self):
        dax = query(self.contract)
        self.assertIn('CALCULATE([Selected Month Publications]', dax)
        self.assertIn('PeriodEnd <= MAX(ReportingWindow[ReportMonthEndExclusive])', dax)
        self.assertIn('"Value", \'Publication\'[K02 OA rate among assessed]', dax)
        self.assertIn('"Value", \'Publication\'[K02 OA assessment coverage]', dax)
        self.assertIn('"UnknownCount", [K02 Unknown OA publications]', dax)
        self.assertIn('Whole retained publication register; all publication dates', dax)

    def test_bound_report_changes_only_the_model_and_revision(self):
        report = {'reportType': 'PowerBIReport', 'datasetId': '00000000-0000-4000-8000-000000000042'}
        revision = 'ab' * 32
        template = build(self.contract)
        bound = build(self.contract, source_report=report, model_revision=revision)
        self.assertEqual(bound, template.replace(b'__ACCEPTED_MODEL_ID__', report['datasetId'].encode())
                         .replace(b'__UNACCEPTED_MODEL_REVISION__', revision.encode()))
        with self.assertRaises(ValueError):
            build(self.contract, source_report=report)

    def test_source_coverage_reads_shared_model_measures_once(self):
        dax = query(self.contract)
        self.assertEqual(dax.count('Distinct works: '), 1)
        self.assertIn('[Cross-source Matches]', dax)
        for provider in ('Europe PMC', 'OpenAlex', 'Semantic Scholar'):
            self.assertIn(
                f'[T18 Source outside snapshot pairs], PublicationSourceEvidence[Source] = "{provider}"', dax
            )
        for measure in ('K02 OA assessed publications', 'T18 Crossref observed works', 'T18 OpenCitations observed works'):
            self.assertIn(f'[{measure}]', dax)
        root = ET.fromstring(build(self.contract))
        coverage = root.find(".//r:Textbox[@Name='PublicationCoverage']//r:Value", {'r': NS}).text
        self.assertIn('Fields!PublicationCoverage.Value', coverage)


if __name__ == '__main__':
    unittest.main()
