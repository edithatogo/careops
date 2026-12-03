"""Indicator revisions must preserve native definitions and fail closed on drift."""
import base64
import copy
import json
import unittest
from pathlib import Path

from scripts.deploy_report_definition import fingerprint, parts
from scripts.prepare_crossref_registered_reader import CROSSREF_COVERAGE_EXPRESSION
from scripts.prepare_publication_outcome_measures import COMPLETE_MONTH_PUBLICATIONS
from scripts.prepare_t18_indicator_model import (
    DICTIONARY_PAYLOAD,
    PATH,
    PUBLICATION_INDICATORS,
    PUBLICATION_PATH,
    dictionary_rows,
    prepare,
    reconcile_publication_outcomes,
)
from scripts.prepare_t18_source_quality import replace_parts


class IndicatorTests(unittest.TestCase):
    def setUp(self):
        self.contract = json.loads((Path(__file__).resolve().parents[1] / 'contracts/t18-outcome-indicators.json').read_text())
        texts = {'definition/model.tmdl': 'model Model\n\nref table Publication\n'}
        for metric in self.contract['metrics']:
            if metric.get('measure'):
                path = 'definition/tables/' + metric['source_table'] + '.tmdl'
                texts.setdefault(path, "table '" + metric['source_table'] + "'\n")
                texts[path] += "\tmeasure '" + metric['measure'] + "' = 1\n"
        self.before = {'definition': {'parts': [{'path': p, 'payloadType': 'InlineBase64',
                        'payload': base64.b64encode(v.encode()).decode()} for p, v in texts.items()]}}

    def test_only_dictionary_and_model_reference_change(self):
        before = copy.deepcopy(self.before)
        result = prepare(before, self.contract, expected_sha256=fingerprint(before))
        self.assertEqual(before, self.before)
        a, b = parts(before), parts(result)
        self.assertEqual(set(b) - set(a), {PATH})
        for path in a:
            if path != 'definition/model.tmdl':
                self.assertEqual(a[path], b[path])

    def test_missing_evidence_has_reason_no_invented_owner_target_or_metric(self):
        rows = dictionary_rows(self.contract)
        missing = [r for r in rows if r['Readiness'] == 'evidence-dependent']
        self.assertTrue(missing)
        self.assertTrue(all(r['UnavailableReason'] for r in missing))
        self.assertTrue(all(not r['MeasureName'] for r in missing))
        changed = copy.deepcopy(self.contract)
        changed['metrics'][0]['target'] = 100
        with self.assertRaisesRegex(ValueError, 'Authority-bound'):
            dictionary_rows(changed)

    def test_rejects_duplicate_identity_missing_measure_and_preimage_drift(self):
        changed = copy.deepcopy(self.contract)
        changed['metrics'].append(copy.deepcopy(changed['metrics'][0]))
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            dictionary_rows(changed)
        changed = copy.deepcopy(self.contract)
        changed['metrics'][0]['measure'] = 'Unavailable legacy alias'
        with self.assertRaisesRegex(ValueError, 'Existing measure missing'):
            prepare(self.before, changed, expected_sha256=fingerprint(self.before))
        with self.assertRaisesRegex(ValueError, 'preimage drift'):
            prepare(self.before, self.contract, expected_sha256='0' * 64)

    def test_reconcile_updates_publication_cohorts_and_dictionary_rows(self):
        original_contract = copy.deepcopy(self.contract)
        for metric in original_contract['metrics']:
            if metric['id'] in PUBLICATION_INDICATORS:
                metric['version'] = 'before'
        before = prepare(self.before, original_contract, expected_sha256=fingerprint(self.before))
        initial = parts(before)
        citation = next(metric for metric in self.contract['metrics'] if metric['id'] == 'K03')
        references = ''.join(f"\tmeasure '{name}' = 1\n" for name in citation['source_lineage']['related_measures'])
        before = replace_parts(before, {
            PATH: initial[PATH] + references.encode(),
            PUBLICATION_PATH: initial[PUBLICATION_PATH] + b"\tmeasure 'Crossref count coverage' = 1\n",
        })
        after = reconcile_publication_outcomes(before, self.contract, expected_sha256=fingerprint(before))
        old, new = parts(before), parts(after)
        self.assertEqual({path for path in old if old[path] != new[path]}, {PATH, PUBLICATION_PATH})
        self.assertEqual(old.keys(), new.keys())
        for expression in (COMPLETE_MONTH_PUBLICATIONS, CROSSREF_COVERAGE_EXPRESSION):
            self.assertIn(' '.join(line.strip() for line in expression.splitlines()), new[PUBLICATION_PATH].decode())

        def rows(definition):
            match = DICTIONARY_PAYLOAD.search(definition[PATH].decode())
            return {row['IndicatorID']: row for row in json.loads(base64.b64decode(match[1]))}

        prior, current = rows(old), rows(new)
        self.assertEqual({key for key in prior if prior[key] != current[key]}, PUBLICATION_INDICATORS)
        self.assertEqual(current['K03']['Readiness'], 'reported-as-paired-comparisons')
        self.assertEqual(json.loads(current['K03']['SourceLineage']), citation['source_lineage'])

        citation['source_lineage']['related_measures'].append('Missing citation outcome')
        with self.assertRaisesRegex(ValueError, 'Existing measure missing'):
            reconcile_publication_outcomes(before, self.contract, expected_sha256=fingerprint(before))

if __name__ == '__main__':
    unittest.main()
