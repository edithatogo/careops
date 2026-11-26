"""Exercise the pinned native rule engines on disposable PBIP projects."""

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from uuid import NAMESPACE_DNS, uuid5

ROOT = Path(__file__).resolve().parents[1]
REPORT_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition"
ALT = {"expr": {"Literal": {"Value": "'Net sales by month'"}}}


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


def fixture(root, name="Workforce"):
    report = root / f"{name}.Report"
    model = root / f"{name}.SemanticModel"
    for folder, kind in ((report, "Report"), (model, "SemanticModel")):
        write_json(folder / ".platform", {
            "metadata": {"type": kind, "displayName": name},
            "config": {"version": "2.0", "logicalId": str(uuid5(NAMESPACE_DNS, folder.name))},
        })
    write_json(root / f"{name}.pbip", {"version": "1.0", "artifacts": [{"report": {"path": report.name}}]})
    write_json(report / "definition.pbir", {"version": "4.0", "datasetReference": {"byPath": {"path": "../" + model.name}}})
    write_json(model / "definition.pbism", {"version": "4.0", "settings": {}})
    theme = "fluent2-corporate.json"
    versions = {"visual": "2.7.0", "report": "3.3.0", "page": "2.1.0"}
    write_json(report / "definition/report.json", {
        "$schema": f"{REPORT_SCHEMA}/report/3.3.0/schema.json",
        "themeCollection": {
            "baseTheme": {"name": "CY24SU06", "type": "SharedResources", "reportVersionAtImport": versions},
            "customTheme": {"name": "CorporateTheme", "type": "RegisteredResources", "reportVersionAtImport": versions},
        },
        "resourcePackages": [{"name": "RegisteredResources", "type": "RegisteredResources", "items": [
            {"name": "CorporateTheme", "path": theme, "type": "CustomTheme"},
        ]}],
    })
    write_json(report / "StaticResources/RegisteredResources" / theme, {"name": "Fictional test theme"})
    write_json(report / "definition/version.json", {"version": "2.0.0"})
    write_json(report / "definition/pages/pages.json", {"pageOrder": ["overview"], "activePageName": "overview"})
    page = report / "definition/pages/overview"
    write_json(page / "page.json", {"name": "overview", "displayName": "Overview", "width": 1280, "height": 720,
                                    "displayOption": "FitToPage", "$schema": f"{REPORT_SCHEMA}/page/2.1.0/schema.json"})
    visual = {"name": "sales", "$schema": f"{REPORT_SCHEMA}/visualContainer/2.7.0/schema.json",
              "position": {"x": 0, "y": 0, "width": 200, "height": 60, "tabOrder": 0},
              "visual": {"visualType": "cardVisual", "visualContainerObjects": {
                  "general": [{"properties": {"altText": ALT}}]}}}
    path = page / "visuals/sales/visual.json"
    write_json(path, visual)
    definition = model / "definition"
    (definition / "tables").mkdir(parents=True)
    (definition / "database.tmdl").write_text("database Fixture\n\tcompatibilityLevel: 1604\n", encoding="utf-8")
    (definition / "model.tmdl").write_text("model Model\n\tculture: en-US\n\tdiscourageImplicitMeasures\n\nref table Ledger\n", encoding="utf-8")
    (definition / "tables/Ledger.tmdl").write_text(
        "table Ledger\n\t/// Total sales in cents.\n\tmeasure Sales = SUM(Ledger[Cents])\n"
        "\t\tformatString: 0\n\n\tcolumn Cents\n\t\tdataType: int64\n\t\tsummarizeBy: none\n"
        "\t\tsourceColumn: Cents\n\n\tpartition Ledger = m\n\t\tmode: import\n"
        '\t\tsource = #table(type table [Cents=Int64.Type], {{100}})\n', encoding="utf-8")
    return report, model, path, visual


class NativeRules(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.report, self.model, self.path, self.visual = fixture(Path(self.tmp.name))

    def inspector(self, expected, *messages):
        text = self.check_cli([os.environ["PBI_INSPECTOR"], "-fabricitem", str(self.report), "-rules",
                               str(ROOT / "linting/inspector-rules.json"), "-formats", "GitHub"], expected)
        for message in messages:
            self.assertIn(message, text)

    def bpa(self, expected, *messages):
        text = self.check_cli([os.environ["PBI_TABULAR_EDITOR"], str(self.model / "definition"), "-AX",
                               str(ROOT / "linting/BPARules.json"), "-G", "-E"], expected)
        for message in messages:
            self.assertIn(message, text)

    def check_cli(self, args, expected):
        process = subprocess.run(args, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 timeout=90, check=False)
        self.assertEqual(process.returncode, expected, process.stdout)
        return process.stdout

    @unittest.skipUnless(os.environ.get("PBI_INSPECTOR"), "requires the pinned PBIR Inspector CLI")
    def test_report_errors_warnings_and_exemptions(self):
        self.inspector(0)
        for index in range(1, 16):
            self.visual["name"] = f"extra{index}"
            write_json(self.path.parents[1] / self.visual["name"] / "visual.json", self.visual)
        self.inspector(0, "::warning", "Limit a page to 15")
        self.visual["annotations"] = [{"name": "decorative", "value": "true"}]
        self.visual["name"] = "sales"
        del self.visual["visual"]["visualContainerObjects"]
        write_json(self.path, self.visual)
        text = self.check_cli([os.environ["PBI_INSPECTOR"], "-fabricitem", str(self.report),
                               "-rules", str(ROOT / "linting/inspector-rules.json"), "-formats", "GitHub"], 0)
        self.assertNotIn("::warning", text)
        del self.visual["position"]["tabOrder"]
        write_json(self.path, self.visual)
        self.inspector(1, "Set an explicit numeric tab order")
        del self.visual["annotations"]
        self.visual["visual"].update(visualType="card", objects={"labels": [{"properties": {
            "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#AabBcC'"}}}}}}}]})
        self.visual["visual"]["visualContainerObjects"] = {"general": [{"properties": {
            "altText": {"expr": {"Literal": {"Value": "'  '"}}}}}]}
        write_json(self.path, self.visual)
        report_file = self.report / "definition/report.json"
        content = json.loads(report_file.read_text())
        content["themeCollection"]["customTheme"]["name"] = "unused"
        write_json(report_file, content)
        self.inspector(1, "::error", "corporate Fluent 2", "theme colors", "modern cards", "alternative text",
                       "explicit numeric tab order")
        self.visual["visual"]["visualType"] = "slicer"
        self.visual["visual"]["query"] = {"queryState": {"Values": {"projections": [{"field": {
            "Aggregation": {"Function": 0, "Expression": {"Column": {"Property": "Cents"}}}}}]}}}
        write_json(self.path, self.visual)
        self.inspector(1, "modern cards", "explicit measures")

    @unittest.skipUnless(os.environ.get("PBI_INSPECTOR"), "requires the pinned PBIR Inspector CLI")
    def test_group_dynamic_text_theme_tokens_and_page_scope(self):
        self.visual["visual"]["visualType"] = "advancedSlicerVisual"
        props = self.visual["visual"]["visualContainerObjects"]["general"][0]["properties"]
        props["altText"] = {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": "Ledger"}}, "Property": "Sales"}}}
        self.visual["visual"]["objects"] = {"labels": [{"properties": {"color": {"solid": {"color": {
            "expr": {"ThemeDataColor": {"ColorId": 1, "Percent": 0}}}}}}}]}
        write_json(self.path, self.visual)
        page = self.path.parents[2]
        group = {"name": "group", "position": dict(self.visual["position"], tabOrder=1),
                 "visualGroup": {"displayName": "Group", "groupMode": "ScaleMode",
                                 "objects": {"general": [{"properties": {"altText": ALT}}]}}}
        write_json(page / "visuals/group/visual.json", group)
        other_page = page.parent / "other"
        write_json(other_page / "page.json", dict(json.loads((page / "page.json").read_text()), name="other"))
        for index in range(15):
            name = f"other{index}"
            write_json(other_page / "visuals" / name / "visual.json", dict(self.visual, name=name))
        text = self.check_cli([os.environ["PBI_INSPECTOR"], "-fabricitem", str(self.report),
                               "-rules", str(ROOT / "linting/inspector-rules.json"), "-formats", "GitHub"], 0)
        self.assertNotIn("::warning", text)
        self.visual["visual"]["visualType"] = "shape"
        del self.visual["visual"]["visualContainerObjects"]
        self.visual["position"]["tabOrder"] = "0"
        write_json(self.path, self.visual)
        self.inspector(1, "alternative text", "explicit numeric tab order")

    @unittest.skipUnless(os.environ.get("PBI_TABULAR_EDITOR"), "requires the pinned Tabular Editor 2 CLI")
    def test_bpa_clean_and_violating_tmdl(self):
        self.bpa(0, "No objects in violation")
        definition = self.model / "definition"
        table = definition / "tables/Ledger.tmdl"
        original = table.read_text()
        table.write_text(original + '\n\t/// Check notes, comments and a column-scoped FILTER.\n'
                         '\tmeasure Notes = VAR Note = "FILTER(Ledger, EARLIER(" RETURN '
                         'COUNTROWS(FILTER(VALUES(Ledger[Cents]), Ledger[Cents] > 0)) // FILTER(Ledger, 1)\n'
                         '\t\tformatString: 0\n')
        self.bpa(0, "No objects in violation")
        table.write_text(original + '\n\t/// Test a whole table under ALL.\n'
                         '\tmeasure Wide = COUNTROWS(FILTER(ALL(Ledger), Ledger[Cents] > 0))\n\t\tformatString: 0\n')
        self.bpa(1, "Filter the required columns")
        # The currency-format rule also applies to fields with a neutral name.
        table.write_text(original + '\n\tcolumn Metric\n\t\tdataType: double\n\t\tformatString: $0.00\n'
                         '\t\tsummarizeBy: none\n\t\tsourceColumn: Metric\n')
        self.bpa(1, "Use fixed decimal")
        table.write_text(original)
        model_file = definition / "model.tmdl"
        model_file.write_text(model_file.read_text().replace("\tdiscourageImplicitMeasures\n", "") + "\nref table Lookup\n")
        (definition / "tables/Lookup.tmdl").write_text(
            "table Lookup\n\tcolumn Id\n\t\tdataType: int64\n\t\tisKey\n\t\tsummarizeBy: none\n\t\tsourceColumn: Id\n"
            "\tpartition Lookup = m\n\t\tmode: import\n\t\tsource = #table(type table [Id=Int64.Type], {{1}})\n")
        (definition / "relationships.tmdl").write_text(
            "relationship LedgerLookup\n\tfromColumn: Ledger.Cents\n\ttoColumn: Lookup.Id\n")
        table.write_text(table.read_text().replace("\tsummarizeBy: none", "\tsummarizeBy: sum") +
                         "\n\tmeasure Broken = COUNTROWS(FILTER('Ledger', Ledger[Cents] = EARLIER(Ledger[Cents])))\n"
                         "\n\tcolumn Amount\n\t\tdataType: double\n\t\tsourceColumn: Amount\n")
        self.bpa(1, "Hide keys", "explicit format", "Describe every measure", "Replace EARLIER",
                 "Filter the required columns", "Discourage implicit measures", "Disable implicit aggregation",
                 "Use fixed decimal")
