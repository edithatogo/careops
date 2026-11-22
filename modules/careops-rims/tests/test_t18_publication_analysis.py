"""Check one aggregate edition reaches all four existing BI definitions.

SPDX-License-Identifier: Apache-2.0
"""
import base64
import json
from pathlib import Path
import re
import unittest

from scripts.build_t18_paginated import NS
from scripts.deploy_report_definition import fingerprint, parts
from scripts.prepare_publication_analysis import (
    COLUMNS, MEASURES, PAGE, SCHEMA, TABLE_PART, prepare, reporting_rows,
)
from scripts.xml_security import fromstring

ROOT = Path(__file__).resolve().parents[1]


def definition(files):
    return {"definition": {"parts": [{"path": key, "payloadType": "InlineBase64",
                                     "payload": base64.b64encode(value).decode()}
                                    for key, value in files.items()]}}


def report():
    pages = "definition/pages/"
    json_files = {
        pages + "ReportSection3/page.json": {"$schema": "page", "name": "ReportSection3"},
        pages + "ReportSection3/visuals/heading/visual.json": {"$schema": "visual"},
        pages + "pages.json": {"pageOrder": ["ReportSection3"], "activePageName": "ReportSection3"},
        "definition.pbir": {"datasetReference": {"byConnection": {"name": "Synthetic model"}}},
    }
    return definition({key: json.dumps(doc).encode() for key, doc in json_files.items()})


def summary():
    return {
        "schema": SCHEMA, "generation": "a" * 64, "cohort": 4, "with_usable_lists": 2,
        "repeated_co_cited_pairs": 1,
        "reference_coverage": [{"source": "OpenAlex", "cohort": 4, "linked": 3, "usable": 2,
                                "empty": 1, "unresolved": 0, "unavailable": 0, "unlinked": 1,
                                "signal": "", "signal_works": None}],
        "networks": [{"source": "Combined canonical network", "internal_edges": 3,
                      "external_targets": 0, "external_citing_works": 0, "weak_components": 2,
                      "largest_component": 3, "isolates": 1, "co_cited_pairs": None,
                      "repeated_co_cited_pairs": None, "coupled_pairs": None}],
        "themes": {"dispositions": {"one_label": 2, "multi_label": 1, "unclassified": 1},
                   "theme_counts": {"Emergency": 3, "Unclassified": 1}, "review": {"retained": 1},
                   "years": [{"year": 2025, "theme": "Emergency", "cohort": 4, "works": 3}],
                   "overlaps": []},
    }


class PublicationAnalysisConsumers(unittest.TestCase):
    def setUp(self):
        self.summary = summary()
        self.inputs = {
            "model": definition({"definition/model.tmdl": b"model Model\n\nref table Publication\n",
                                 "definition/tables/Publication.tmdl": b"table Publication\n"}),
            "dashboard": report(),
            "paginated": definition({"report.rdl": (ROOT / "config/paginated/T18-outcomes.candidate.rdl").read_bytes()}),
        }
        self.pins = {name: fingerprint(value) for name, value in self.inputs.items()}
        self.bindings = json.loads((ROOT / "contracts/t18-scorecard-connections.json").read_bytes())["publication_analysis"]

    def test_consumers_use_one_value_definition_and_preserve_existing_bindings(self):
        result = prepare(self.summary, self.inputs, self.pins, self.bindings)
        model = parts(result["model"])
        table = model[TABLE_PART].decode()
        payload = re.search(r"Text.Combine\(\{(.*?)\},", table).group(1)
        rows = json.loads(base64.b64decode("".join(json.loads("[" + payload + "]"))))
        self.assertEqual(rows, reporting_rows(self.summary))
        self.assertEqual(set(rows[0]), COLUMNS.keys())
        self.assertEqual(model["definition/tables/Publication.tmdl"], b"table Publication\n")

        before, report_parts = parts(self.inputs["dashboard"]), parts(result["dashboard"])
        self.assertEqual({path for path in before if before[path] != report_parts[path]},
                         {"definition/pages/pages.json"})
        self.assertEqual(json.loads(report_parts["definition/pages/pages.json"])["pageOrder"],
                         ["ReportSection3", PAGE])
        for binding, v in zip(result["scorecard"]["metrics"], (0.5, 3, 1, 0.75), strict=True):
            identity = binding["id"]
            doc = json.loads(report_parts[f"definition/pages/{PAGE}/visuals/{identity}/visual.json"])
            measure = doc["visual"]["query"]["queryState"]["Values"]["projections"][0]["field"]["Measure"]
            self.assertEqual(measure["Property"], MEASURES[identity][0])
            category_label = doc["visual"]["objects"]["categoryLabels"][0]["properties"]["show"]
            self.assertEqual(category_label["expr"]["Literal"]["Value"], "false")
            self.assertIn(f"measure '{measure['Property']}'", table)
            self.assertEqual(binding["expected_current_value"], v)
            self.assertIsNone(binding["target"])

        rdl = fromstring(parts(result["paginated"])["report.rdl"], forbid_dtd=True)
        ns = {"r": NS}
        new_query = rdl.find("r:DataSets/r:DataSet[@Name='PublicationAnalysis']/r:Query", ns)
        self.assertEqual(new_query.findtext("r:DataSourceName", namespaces=ns), "AcceptedRIMSModel")
        command = new_query.findtext("r:CommandText", namespaces=ns)
        self.assertIn("PublicationAnalysis[Edition]", command)
        for measure, _, _, formatting in MEASURES.values():
            self.assertEqual(command.count(f'FORMAT([{measure}], "{formatting}")'), 2)
        self.assertEqual(rdl.findtext(".//r:Textbox[@Name='AnalysisHeadline']//r:Value", namespaces=ns),
                         '=First(Fields!Headline.Value, "PublicationAnalysis")')
        self.assertEqual(rdl.findtext(".//r:Textbox[@Name='PublicationAnalysisSummary']//r:Value", namespaces=ns),
                         '=First(Fields!HeadlineSummary.Value, "PublicationAnalysis")')
        self.assertEqual(len(rdl.findall("r:ReportSections/r:ReportSection", ns)), 2)
        self.assertEqual(result["scorecard"]["generation"], self.summary["generation"])

    def test_next_edition_reuses_existing_visuals_and_appendix(self):
        first = prepare(self.summary, self.inputs, self.pins, self.bindings)
        inputs = {name: first[name] for name in self.inputs}
        pins = {name: fingerprint(document) for name, document in inputs.items()}
        revised = dict(self.summary, generation="b" * 64)
        second = prepare(revised, inputs, pins, self.bindings)
        self.assertEqual(second["dashboard"], first["dashboard"])
        model = parts(second["model"])
        self.assertEqual(model["definition/model.tmdl"], parts(first["model"])["definition/model.tmdl"])
        self.assertNotEqual(model[TABLE_PART], parts(first["model"])[TABLE_PART])
        rdl = fromstring(parts(second["paginated"])["report.rdl"], forbid_dtd=True)
        ns = {"r": NS}
        self.assertEqual(len(rdl.findall("r:ReportSections/r:ReportSection", ns)), 2)
        self.assertEqual(second["scorecard"]["generation"], revised["generation"])

    def test_inconsistent_coverage_and_stale_definition_stop_preparation(self):
        self.summary["reference_coverage"][0]["unlinked"] = 3
        with self.assertRaisesRegex(ValueError, "coverage does not reconcile"):
            reporting_rows(self.summary)
        self.pins["dashboard"] = "wrong"
        with self.assertRaisesRegex(ValueError, "preimage changed"):
            prepare(summary(), self.inputs, self.pins, self.bindings)
