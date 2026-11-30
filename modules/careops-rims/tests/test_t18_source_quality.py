import base64
import json
import unittest
from pathlib import Path

from scripts.build_t18_paginated import NS, build
from scripts.deploy_report_definition import fingerprint, parts
from scripts.prepare_publication_comparison import (
    APPENDIX_PERIOD, DATACITE_COUNT, PAIRS, STATISTICS, comparison_name, prepare_paginated, prepare_report,
)
from scripts.prepare_t18_source_quality import (
    CITATIONS_PAGE, COVERAGE_MEASURES, MODEL_PART, PAGE, prepare,
    prepare_coverage_model, prepare_coverage_report, replace_parts,
)
from scripts.prepare_t18_indicator_model import DISPOSITIONS
from scripts.xml_security import fromstring as secure_xml_fromstring


def fixture():
    files = {
        PAGE + 'page.json': {'displayName': 'Publication Sources & Quality'},
        PAGE + 'visuals/reconciliation-register/visual.json': {
            'position': {'y': 552, 'height': 352}, 'name': 'reconciliation-register',
            'visual': {'visualType': 'tableEx', 'query': {'preserve': ['CanonicalKey', 'source links']}}},
        'definition/pages/ReportSection3/visuals/heading/visual.json': {'$schema': 'https://example.test/synthetic-schema'},
        'definition.pbir': {'binding': 'fictional retained target'},
    }
    return {'definition': {'parts': [{'path': p, 'payloadType': 'InlineBase64',
                'payload': base64.b64encode(json.dumps(d).encode()).decode()} for p, d in files.items()]}}


class SourceQualityTests(unittest.TestCase):
    def test_publication_comparison_keeps_the_original_pages_and_filters_candidate_links(self):
        baseline = fixture()
        before = replace_parts(baseline, {
            PAGE + "page.json": json.dumps({
                "displayName": "Publication Sources & Quality", "height": 920, "width": 1400,
            }).encode(),
            CITATIONS_PAGE + "page.json": json.dumps({
                "displayName": "Citation source observations", "height": 1000, "width": 1400,
            }).encode(),
        })
        old_files = parts(before)
        new_files = parts(prepare_report(before, expected_sha256=fingerprint(before)))
        self.assertEqual(
            {p for p in old_files if old_files[p] != new_files[p]},
            {PAGE + "page.json", CITATIONS_PAGE + "page.json"},
        )
        previous_bottom = 0
        for index, (left, right) in enumerate(PAIRS):
            chart = json.loads(new_files[
                CITATIONS_PAGE + f"visuals/publication-citation-comparison-{index}/visual.json"
            ])
            position = chart["position"]
            self.assertGreaterEqual(position["height"], 200)
            self.assertGreater(position["y"], previous_bottom)
            previous_bottom = position["y"] + position["height"]
            roles = chart["visual"]["query"]["queryState"]["Values"]["projections"]
            self.assertEqual([r["field"]["Measure"]["Property"] for r in roles],
                             [comparison_name(left, right, name) for name in STATISTICS])
        self.assertGreater(json.loads(new_files[CITATIONS_PAGE + "page.json"])["height"], previous_bottom)
        exact = json.loads(new_files[PAGE + "visuals/publication-datacite-references/visual.json"])
        filters = exact["filterConfig"]["filters"]
        self.assertEqual(filters[0]["field"]["Measure"]["Property"], DATACITE_COUNT)
        condition = filters[0]["filter"]["Where"][0]["Condition"]["Comparison"]
        self.assertEqual(condition["ComparisonKind"], 1)
        self.assertEqual(condition["Right"]["Literal"]["Value"], "0L")

    def test_paginated_definition_rejects_doctype(self):
        before = replace_parts(fixture(), {"fixture.rdl": b"<!DOCTYPE Report><Report/>"})
        with self.assertRaisesRegex(ValueError, "XML entities and external references"):
            prepare_paginated(before, expected_sha256=fingerprint(before), model_revision="1" * 64)

    def test_paginated_appendix_directs_k03_to_the_paired_comparisons(self):
        contract_path = Path(__file__).resolve().parents[1] / "contracts/t18-outcome-indicators.json"
        contract = json.loads(contract_path.read_bytes())
        before = replace_parts(fixture(), {"fixture.rdl": build(contract)})
        after = parts(prepare_paginated(before, expected_sha256=fingerprint(before), model_revision="1" * 64))
        root = secure_xml_fromstring(after["fixture.rdl"], forbid_dtd=True)
        namespaces = {"r": NS}
        value = root.findtext(".//r:Textbox[@Name='MetricValue']//r:Value", namespaces=namespaces)
        command = root.findtext(".//r:DataSet[@Name='Indicators']/r:Query/r:CommandText", namespaces=namespaces)
        self.assertIn('Fields!MetricID.Value = "K03"', value)
        self.assertIn("See paired citation comparisons on page 1", value)
        self.assertIn('IIF(IsNothing(Fields!Value.Value), "Unavailable"', value)
        self.assertIn(f'""Period"", ""{APPENDIX_PERIOD}""', command)

    def test_preserves_detail_query_binding_and_unrelated_parts(self):
        before = fixture()
        result = prepare(before, expected_sha256=fingerprint(before))
        a, b = parts(before), parts(result)
        for path in a:
            if path != PAGE + 'visuals/reconciliation-register/visual.json':
                self.assertEqual(a[path], b[path])
        path = PAGE + 'visuals/reconciliation-register/visual.json'
        old, new = json.loads(a[path]), json.loads(b[path])
        self.assertEqual(old['visual'], new['visual'])
        self.assertEqual(new['position']['y'] + new['position']['height'], 904)

    def test_every_known_and_unrecognised_disposition_has_a_measure_binding(self):
        before = fixture()
        result = parts(prepare(before, expected_sha256=fingerprint(before)))
        doc = json.loads(result[PAGE + 'visuals/t18-provider-dispositions/visual.json'])
        self.assertEqual(doc['visual']['visualType'], 'tableEx')
        projections = doc['visual']['query']['queryState']['Values']['projections']
        self.assertEqual(len(projections), len(DISPOSITIONS) + 1)
        self.assertEqual(doc['position']['y'] + doc['position']['height'] + 16, 712)
        self.assertEqual([p['displayName'] for p in projections[1:]],
                         [name.capitalize() for name in DISPOSITIONS])

    def test_refuses_layout_or_preimage_drift(self):
        before = fixture()
        with self.assertRaisesRegex(ValueError, 'preimage drift'):
            prepare(before, expected_sha256='0' * 64)
        after = prepare(before, expected_sha256=fingerprint(before))
        with self.assertRaisesRegex(ValueError, 'already exists'):
            prepare(after, expected_sha256=fingerprint(after))

    def test_coverage_preserves_core_measures_and_adds_snapshot_and_citation_views(self):
        original = b"table 'T18 Indicator Definition'\n\tmeasure Example = 1\n\n\tcolumn Label\n"
        model = replace_parts(fixture(), {MODEL_PART: original})
        model_before = parts(model)
        changed = parts(prepare_coverage_model(model, expected_sha256=fingerprint(model)))
        self.assertEqual({p for p in changed if changed[p] != model_before[p]}, {MODEL_PART})
        self.assertTrue(changed[MODEL_PART].startswith(b"table 'T18 Indicator Definition'\n\tmeasure Example = 1\n"))
        self.assertTrue(changed[MODEL_PART].endswith(b'\n\tcolumn Label\n'))
        for name in COVERAGE_MEASURES:
            self.assertIn(f"measure '{name}' =".encode(), changed[MODEL_PART])

        base = fixture()
        base = prepare(base, expected_sha256=fingerprint(base))
        citation_query = {'visualType': 'tableEx', 'query': {'preserve': ['RegisterCrossrefCitationCount']}}
        extra = {CITATIONS_PAGE + 'page.json': {'displayName': 'Crossref observations', 'height': 720, 'width': 1200}}
        for name in ('crossref-heading', 'crossref-scope', 'crossref-coverage', 'crossref-records'):
            extra[CITATIONS_PAGE + 'visuals/' + name + '/visual.json'] = {
                'position': {'width': 1152}, 'visual': citation_query,
            }
        before = replace_parts(base, {p: json.dumps(value).encode() for p, value in extra.items()})
        updated = parts(prepare_coverage_report(before, expected_sha256=fingerprint(before)))
        self.assertEqual(updated['definition.pbir'], parts(before)['definition.pbir'])
        old_records = json.loads(updated[CITATIONS_PAGE + 'visuals/crossref-records/visual.json'])
        self.assertEqual(old_records['visual'], citation_query)
        evidence = json.loads(updated[CITATIONS_PAGE + 'visuals/opencitations-records/visual.json'])
        evidence_columns = evidence['visual']['query']['queryState']['Values']['projections']
        self.assertIn('OpenCitationsObservations.BindingStatus', {p['queryRef'] for p in evidence_columns})
        doc = json.loads(updated[PAGE + 'visuals/t18-provider-dispositions/visual.json'])
        projections = doc['visual']['query']['queryState']['Values']['projections']
        self.assertEqual(projections[-1]['displayName'], 'Outside snapshot')


if __name__ == '__main__':
    unittest.main()
