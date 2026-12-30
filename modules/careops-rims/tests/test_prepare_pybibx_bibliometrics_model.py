"""Unit tests for the native Power BI Pro pyBibX & DAX bibliometrics builder."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import prepare_pybibx_bibliometrics_model as builder


class TestPreparePyBibXBibliometricsModel(unittest.TestCase):
    def test_end_to_end_build_and_validate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "overlay"
            summary = builder.build_overlay_package(out)
            self.assertEqual(summary["tables"], 15)
            self.assertGreaterEqual(summary["measures"], 37)
            self.assertEqual(summary["roles"], 3)
            self.assertEqual(summary["pages"], 5)
            self.assertEqual(builder.validate_generated_package(out), [])

    def test_cli_exits_zero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "cli_overlay"
            self.assertEqual(builder.main(["--output-dir", str(out)]), 0)
            self.assertTrue((out / "report" / "definition.pbir").is_file())

    def test_tables_roles_measures_and_no_web_contents(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "overlay"
            builder.build_overlay_package(out)

            sm_def = out / "semantic_model" / "definition"
            expr_text = (sm_def / "expressions.tmdl").read_text(encoding="utf-8")
            self.assertIn("pSharePointSiteUrl", expr_text)
            self.assertIn("pSnapshotFolderPath", expr_text)
            self.assertIn("https://example.sharepoint.com/sites/rims", expr_text)

            for table_name in builder.REQUIRED_TABLE_NAMES:
                t_text = (sm_def / "tables" / f"{table_name}.tmdl").read_text(encoding="utf-8")
                self.assertIn("SharePoint.Files(pSharePointSiteUrl, [ApiVersion = 15])", t_text)
                self.assertNotIn("Web.Contents", t_text)

            for role_name in ("BoardExecutiveRole", "ServiceLeadRole", "ResearcherRole"):
                self.assertTrue((sm_def / "roles" / f"{role_name}.tmdl").is_file())

            measures_text = (sm_def / "tables" / "BibliometricsMeasures.tmdl").read_text(encoding="utf-8")
            for required in (
                "h-index",
                "g-index",
                "i10-index",
                "m-quotient",
                "Mean FWCI",
                "Small Cell Safe Count",
                "Open Eligible Opportunities",
                "Closing Within 30 Days",
                "CHHHS Attributed Awards",
                "Funded Publications %",
                "Funding to Output Yield",
                "Sources Reporting Entity",
                "Unique-to-Source Outputs",
                "DoRA Repository Gap Count",
                "DoRA Coverage %",
                "Citation Consensus (Max)",
                "Citation Consensus (Median)",
                "External Collaboration %",
                "International Collaboration %",
                "Outputs Linked to Grants %",
                "Outputs Linked to Trials or Datasets",
                "Mean RCR",
                "Clinical Research %",
                "Cited by Clinical Trials/Guidelines %",
                "Mean APT (Translation Potential)",
            ):
                self.assertIn(required, measures_text)
            for new_table in (
                "FactSourcePresence",
                "FactMultiSourceCitations",
                "BridgeCoAuthorship",
                "BridgeOutputGrantTrial",
                "FactClinicalTranslation",
            ):
                self.assertIn(new_table, builder.REQUIRED_TABLE_NAMES)
            self.assertIn("IF(n > 0 && n < 5, BLANK(), n)", measures_text)

    def test_pbir_pages_visual_types_and_mobile_layouts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "overlay"
            builder.build_overlay_package(out)

            pages_dir = out / "report" / "definition" / "pages"
            expected_pages = [
                "ExecutiveBrief",
                "ResearchThemesPyBibX",
                "ResearcherProfile",
                "FundingHub",
                "MultiSourceCoverage",
            ]
            visual_types: set[str] = set()
            for page_name in expected_pages:
                page_dir = pages_dir / page_name
                self.assertTrue((page_dir / "page.json").is_file())
                mobile_data = json.loads((page_dir / "mobile.json").read_text(encoding="utf-8"))
                self.assertEqual(mobile_data["width"], 320)
                self.assertTrue(len(mobile_data["visuals"]) > 0)
                for vis_file in (page_dir / "visuals").glob("*/visual.json"):
                    vis_data = json.loads(vis_file.read_text(encoding="utf-8"))
                    self.assertIn("$schema", vis_data)
                    visual_types.add(vis_data["visual"]["visualType"])

            for required_type in (
                "scatterChart",
                "ribbonChart",
                "decompositionTree",
                "pivotTable",
                "map",
                "lineChart",
                "clusteredBarChart",
                "clusteredColumnChart",
                "tableEx",
                "card",
            ):
                self.assertIn(required_type, visual_types)

            # Verify MultiSourceCoverage page contains required native visuals
            msc_visuals = {
                p.parent.name: json.loads(p.read_text(encoding="utf-8"))
                for p in (pages_dir / "MultiSourceCoverage" / "visuals").glob("*/visual.json")
            }
            for req_vis in (
                "source_coverage_matrix",
                "dora_gap_kpi",
                "dora_missing_papers_table",
                "multi_engine_citations_col",
                "icite_translation_scatter",
                "coauthorship_scope_matrix",
                "coauthorship_ror_map",
                "output_grant_trial_table",
            ):
                self.assertIn(req_vis, msc_visuals)
            self.assertEqual(msc_visuals["multi_engine_citations_col"]["visual"]["visualType"], "clusteredColumnChart")
            self.assertEqual(msc_visuals["icite_translation_scatter"]["visual"]["visualType"], "scatterChart")

            # Verify ResearcherProfile has drillthrough on DimResearcher[ResearcherKey]
            rp_page = json.loads((pages_dir / "ResearcherProfile" / "page.json").read_text(encoding="utf-8"))
            self.assertEqual(rp_page["filterConfig"]["filters"][0]["type"], "Drillthrough")
            self.assertEqual(
                rp_page["filterConfig"]["filters"][0]["field"]["Column"]["Property"],
                "ResearcherKey",
            )

            # Verify Callon scatterChart has Play axis = Period
            scatter = json.loads(
                (pages_dir / "ResearchThemesPyBibX" / "visuals" / "callon_strategic_scatter" / "visual.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual(scatter["visual"]["playAxis"], "DimTopic.Period")

    def test_negative_web_contents_fails_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "overlay"
            builder.build_overlay_package(out)
            t_path = out / "semantic_model" / "definition" / "tables" / "DimTopic.tmdl"
            t_path.write_text(
                t_path.read_text(encoding="utf-8") + '\n// Web.Contents("https://example.invalid")\n',
                encoding="utf-8",
            )
            errors = builder.validate_generated_package(out)
            self.assertTrue(any("Web.Contents" in e for e in errors))

    def test_negative_overlapping_visuals_fails_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "overlay"
            builder.build_overlay_package(out)
            vis_path = (
                out
                / "report"
                / "definition"
                / "pages"
                / "ExecutiveBrief"
                / "visuals"
                / "kpi_citations"
                / "visual.json"
            )
            data = json.loads(vis_path.read_text(encoding="utf-8"))
            data["position"]["x"] = 20  # overlaps kpi_publications
            vis_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
            errors = builder.validate_generated_package(out)
            self.assertTrue(any("Overlapping visuals" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
