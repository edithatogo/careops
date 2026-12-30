from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import stat
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = MODULE_DIR.parents[1]
PP_DIR = MODULE_DIR / "powerplatform"
SOLUTION_DIR = PP_DIR / "solutions" / "CHHHSRIMSPlatform"
SEGMENTATION_PATH = PP_DIR / "segmentation.yaml"
SETTINGS_DIR = PP_DIR / "config"
GATE_SCRIPT = PP_DIR / "scripts" / "alm_gate.py"

_spec = importlib.util.spec_from_file_location("rims_alm_gate", GATE_SCRIPT)
assert _spec and _spec.loader
alm_gate = importlib.util.module_from_spec(_spec)
sys.modules["rims_alm_gate"] = alm_gate
_spec.loader.exec_module(alm_gate)


class TestPowerPlatformAlmGate(unittest.TestCase):
    def test_validate_tracked_solution_passes(self) -> None:
        errors = alm_gate.validate_unpacked_solution(
            SOLUTION_DIR,
            SEGMENTATION_PATH,
            SETTINGS_DIR,
        )
        self.assertEqual(errors, [])

    def test_validate_rejects_prohibited_entity_component(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            sol = Path(tmp) / "sol"
            shutil.copytree(SOLUTION_DIR, sol)
            sol_xml = sol / "Other" / "Solution.xml"
            text = sol_xml.read_text(encoding="utf-8")
            text = text.replace(
                "</RootComponents>",
                '  <RootComponent type="1" schemaName="rims_item" behavior="0" />\n    </RootComponents>',
            )
            sol_xml.write_text(text, encoding="utf-8")
            errors = alm_gate.validate_unpacked_solution(sol, SEGMENTATION_PATH)
            self.assertTrue(any("prohibited Plane 1 component type 1" in e for e in errors), errors)

    def test_validate_rejects_live_tenant_url_and_secret(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            sol = Path(tmp) / "sol"
            shutil.copytree(SOLUTION_DIR, sol)
            ev_xml = (
                sol
                / "environmentvariabledefinitions"
                / "rims_SharePointSiteUrl"
                / "environmentvariabledefinition.xml"
            )
            text = ev_xml.read_text(encoding="utf-8")
            text = text.replace(
                "</environmentvariabledefinition>",
                "  <defaultvalue>https://contoso-live.sharepoint.com/sites/rims</defaultvalue>\n"
                "</environmentvariabledefinition>",
            )
            ev_xml.write_text(text, encoding="utf-8")
            errors = alm_gate.validate_unpacked_solution(sol, SEGMENTATION_PATH)
            self.assertTrue(any("SharePoint URL" in e for e in errors), errors)
        # Test secret pattern detection in memory without writing secret-like text to disk.
        inline_errors = alm_gate._scan_text_for_leaks("inline", "api" + "_key=" + "x" * 16)
        self.assertTrue(any("secret" in e.lower() for e in inline_errors), inline_errors)

    def test_validate_rejects_non_synthetic_guid_in_settings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            settings = Path(tmp) / "config"
            settings.mkdir()
            (settings / "deploymentSettings.bad.json").write_text(
                json.dumps(
                    {
                        "EnvironmentVariables": [],
                        "ConnectionReferences": [
                            {
                                "LogicalName": "rims_sharedsharepointonline",
                                "ConnectionId": "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee",
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            errors = alm_gate.validate_unpacked_solution(SOLUTION_DIR, SEGMENTATION_PATH, settings)
            self.assertTrue(any("non-synthetic GUID" in e for e in errors), errors)

    def test_pack_deterministic_zip_sha256_parity(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_a = Path(tmp) / "pack_a"
            out_b = Path(tmp) / "pack_b"
            zip_a = alm_gate.pack_deterministic(SOLUTION_DIR, out_a)
            zip_b = alm_gate.pack_deterministic(SOLUTION_DIR, out_b)

            hash_a = hashlib.sha256(zip_a.read_bytes()).hexdigest()
            hash_b = hashlib.sha256(zip_b.read_bytes()).hexdigest()
            self.assertEqual(hash_a, hash_b)

            sums_a = (out_a / "SHA256SUMS.txt").read_text(encoding="utf-8").strip()
            self.assertEqual(sums_a, f"{hash_a}  CHHHSRIMSPlatform.zip")

            with zipfile.ZipFile(zip_a, "r") as zf:
                for info in zf.infolist():
                    self.assertEqual(info.date_time, (2026, 1, 1, 0, 0, 0))

    def test_bind_private_pbip_rejects_output_inside_repo_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp) / "bind.json"
            cfg.write_text(
                json.dumps({"sharepoint_site_url": "https://example.sharepoint.com/sites/bound"}),
                encoding="utf-8",
            )
            inside_dir = MODULE_DIR / ".tmp-illegal-bind-out"
            with self.assertRaises(ValueError):
                alm_gate.bind_private_pbip(cfg, inside_dir, repo_root=REPO_ROOT)

    def test_bind_private_pbip_rejects_inline_base64_and_allows_hex(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pbip_src = Path(tmp) / "powerbi"
            sm_def = pbip_src / "Model.SemanticModel" / "definition"
            sm_def.mkdir(parents=True)
            (sm_def / "model.tmdl").write_text(
                'model Model\n'
                '\tannotation PBI_QueryOrder = ["pNCBIEmail", "GrantsRegistry"]\n'
                'expression pNCBIEmail = "" meta [IsParameterQuery=true]\n'
                'expression HexChunk =\n'
                '\tBinary.FromText("0102", BinaryEncoding.Hex)\n'
                '\tlineageTag: 00000000-0000-4000-8000-000000000010\n',
                encoding="utf-8",
            )
            cfg = Path(tmp) / "bind.json"
            cfg.write_text(
                json.dumps({"sharepoint_site_url": "https://example.sharepoint.com/sites/bound"}),
                encoding="utf-8",
            )
            out_ok = Path(tmp) / "out_ok"
            receipt_path = alm_gate.bind_private_pbip(cfg, out_ok, pbip_dir=pbip_src, repo_root=REPO_ROOT)
            self.assertTrue(receipt_path.is_file())

            (sm_def / "bad.tmdl").write_text(
                'expression Bad = Binary.FromText("AAAA", BinaryEncoding.Base64)\n',
                encoding="utf-8",
            )
            out_bad = Path(tmp) / "out_bad"
            with self.assertRaises(ValueError) as ctx:
                alm_gate.bind_private_pbip(cfg, out_bad, pbip_dir=pbip_src, repo_root=REPO_ROOT)
            self.assertIn("base64", str(ctx.exception).lower())

    def test_bind_private_pbip_normalizes_tmdl_and_writes_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp) / "bind.json"
            site_url = "https://example.sharepoint.com/sites/rims-private"
            cfg.write_text(json.dumps({"sharepoint_site_url": site_url}), encoding="utf-8")

            out_dir = Path(tmp) / "bound_pbip"
            receipt_path = alm_gate.bind_private_pbip(cfg, out_dir, repo_root=REPO_ROOT)

            mode = stat.S_IMODE(out_dir.stat().st_mode)
            self.assertEqual(mode, 0o700)

            model_tmdl = (
                out_dir
                / "powerbi"
                / "CHHHS Research Publications.SemanticModel"
                / "definition"
                / "model.tmdl"
            ).read_text(encoding="utf-8")
            self.assertIn(f'expression pSharePointSiteUrl = "{site_url}"', model_tmdl)
            self.assertIn('"pSharePointSiteUrl"', model_tmdl)
            self.assertIn("expression GrantsRegistrySource =", model_tmdl)
            self.assertNotIn("expression GrantsRegistry =", model_tmdl)
            self.assertIn("SiteUrl = pSharePointSiteUrl,", model_tmdl)
            self.assertIn("\t\tlet", model_tmdl)

            grants_tmdl = (
                out_dir
                / "powerbi"
                / "CHHHS Research Publications.SemanticModel"
                / "definition"
                / "tables"
                / "GrantsRegistry.tmdl"
            ).read_text(encoding="utf-8")
            self.assertIn("\t/// Canonical opportunity registry projection.", grants_tmdl)
            self.assertNotIn('\tdescription: "Canonical opportunity registry projection.', grants_tmdl)
            self.assertIn("\t\t\tGrantsRegistrySource", grants_tmdl)

            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            self.assertEqual(receipt["parameter"], "pSharePointSiteUrl")
            self.assertEqual(
                receipt["bound_site_url_sha256"],
                hashlib.sha256(site_url.encode("utf-8")).hexdigest(),
            )
            self.assertGreater(len(receipt["files"]), 5)
            for rel, expected_sha in receipt["files"].items():
                actual_sha = hashlib.sha256((out_dir / rel).read_bytes()).hexdigest()
                self.assertEqual(actual_sha, expected_sha, rel)


if __name__ == "__main__":
    unittest.main()
