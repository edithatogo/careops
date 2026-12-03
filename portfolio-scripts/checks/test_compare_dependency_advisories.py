"""Local policy comparison tests using the qualified requests -> urllib3 case."""

import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "compare_dependency_advisories.py"
SPEC = importlib.util.spec_from_file_location("compare_dependency_advisories", SCRIPT)
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


def snapshot(sha, urllib3_version="1.26.4"):
    resolved = {}
    for name, version in (("requests", "2.25.1"), ("urllib3", urllib3_version)):
        purl = f"pkg:pypi/{name}@{version}"
        resolved[purl] = {"package_url": purl}
    return {
        "version": 0,
        "sha": sha * 40,
        "manifests": {"requirements.lock": {"resolved": resolved}},
    }


def report(urllib3_version="1.26.4", vulns=None):
    return {
        "dependencies": [
            {"name": "requests", "version": "2.25.1", "vulns": []},
            {"name": "urllib3", "version": urllib3_version, "vulns": vulns or []},
        ],
        "fixes": [],
    }


def advisory(identifier="PYSEC-2021-108", aliases=None, severity="moderate"):
    return {
        "schemaVersion": 1,
        "source": {
            "name": "OSV",
            "version": "qualified-fixture-2026-11-03",
            "sha256": "f" * 64,
        },
        "bindings": {},
        "advisories": [] if identifier is None else [
            {
                "id": identifier,
                "aliases": aliases if aliases is not None else ["CVE-2021-33503", "GHSA-q2q7-5pp4-w6pg"],
                "severity": severity,
            }
        ],
    }


def bound_receipt(base_snapshot, head_snapshot, base_report, head_report, receipt):
    values = {
        "baseSnapshot": base_snapshot,
        "headSnapshot": head_snapshot,
        "baseAudit": base_report,
        "headAudit": head_report,
    }
    hashes = {
        name: hashlib.sha256(json.dumps(value).encode("utf-8")).hexdigest()
        for name, value in values.items()
    }
    receipt["bindings"] = {
        "baseSnapshotSha256": hashes["baseSnapshot"],
        "headSnapshotSha256": hashes["headSnapshot"],
        "baseAuditSha256": hashes["baseAudit"],
        "headAuditSha256": hashes["headAudit"],
    }
    return receipt, hashes


def compare(base_snapshot, head_snapshot, base_report, head_report, receipt):
    receipt, hashes = bound_receipt(
        base_snapshot, head_snapshot, base_report, head_report, receipt
    )
    return module.compare(
        base_snapshot,
        head_snapshot,
        base_report,
        head_report,
        receipt,
        input_sha256=hashes,
    )


class CompareDependencyAdvisories(unittest.TestCase):
    def test_transitive_urllib3_advisory_aliases_compare_across_version_upgrade(self):
        base_finding = {
            "id": "CVE-2021-33503",
            "aliases": ["PYSEC-2021-108", "GHSA-q2q7-5pp4-w6pg"],
        }
        head_finding = {
            "id": "PYSEC-2021-108",
            "aliases": ["CVE-2021-33503", "GHSA-q2q7-5pp4-w6pg"],
        }
        result = compare(
            snapshot("a"),
            snapshot("b", "1.26.5"),
            report(vulns=[base_finding]),
            report("1.26.5", [head_finding]),
            advisory(),
        )
        self.assertTrue(result["passed"])
        self.assertEqual(result["introduced"], [])
        self.assertEqual(result["preExisting"][0]["advisory"], "PYSEC-2021-108")

    def test_introduced_moderate_advisory_fails_and_is_reported(self):
        finding = {"id": "PYSEC-2021-108", "aliases": ["CVE-2021-33503"]}
        result = compare(
            snapshot("a"), snapshot("b"), report(), report(vulns=[finding]), advisory()
        )
        self.assertFalse(result["passed"])
        self.assertEqual(result["blocking"][0]["severity"], "moderate")
        self.assertEqual(result["introduced"], result["blocking"])

    def test_introduced_high_and_critical_advisories_fail(self):
        finding = {"id": "PYSEC-2021-108", "aliases": ["CVE-2021-33503"]}
        for severity in ("high", "critical"):
            with self.subTest(severity=severity):
                result = compare(
                    snapshot("a"),
                    snapshot("b"),
                    report(),
                    report(vulns=[finding]),
                    advisory(severity=severity),
                )
                self.assertFalse(result["passed"])

    def test_unknown_severity_fails_even_for_pre_existing_finding(self):
        finding = {"id": "PYSEC-2021-108", "aliases": ["CVE-2021-33503"]}
        result = compare(
            snapshot("a"),
            snapshot("b"),
            report(vulns=[finding]),
            report(vulns=[finding]),
            advisory(severity="unknown"),
        )
        self.assertFalse(result["passed"])
        self.assertEqual(result["blocking"][0]["severity"], "unknown")
        self.assertEqual(result["preExisting"], result["blocking"])

    def test_low_introduced_advisory_is_informational(self):
        finding = {"id": "PYSEC-2021-108", "aliases": ["CVE-2021-33503"]}
        result = compare(
            snapshot("a"),
            snapshot("b"),
            report(),
            report(vulns=[finding]),
            advisory(severity="low"),
        )
        self.assertTrue(result["passed"])
        self.assertEqual(result["informational"][0]["severity"], "low")

    def test_missing_packages_and_malformed_advisory_contract_fail_closed(self):
        base = snapshot("a")
        head = snapshot("b")
        incomplete = report()
        incomplete["dependencies"].pop()
        for changed in (
            (base, head, incomplete, report(), advisory()),
            (base, head, report(), report(), {"schemaVersion": 2, "advisories": []}),
            (base, head, report(), report(), advisory(severity="severe")),
        ):
            with self.subTest(receipt=changed[-1]), self.assertRaises(ValueError):
                compare(*changed)

    def test_unmapped_or_ambiguous_advisory_identity_fails_closed(self):
        finding = {"id": "PYSEC-2021-108", "aliases": ["CVE-2021-33503"]}
        with self.assertRaisesRegex(ValueError, "identifier missing from severity receipt"):
            unknown_receipt = advisory("PYSEC-OTHER", aliases=[])
            compare(snapshot("a"), snapshot("b"), report(), report(vulns=[finding]), unknown_receipt)
        duplicate_aliases = advisory()
        duplicate_aliases["advisories"].append({"id": "OTHER", "aliases": ["CVE-2021-33503"], "severity": "high"})
        with self.assertRaisesRegex(ValueError, "Duplicate advisory alias"):
            compare(snapshot("a"), snapshot("b"), report(), report(vulns=[finding]), duplicate_aliases)
        conflicting = advisory()
        conflicting["advisories"].append(
            {"id": "OTHER", "aliases": ["GHSA-other"], "severity": "high"}
        )
        conflicting_finding = {
            "id": "PYSEC-2021-108",
            "aliases": ["CVE-2021-33503", "GHSA-other"],
        }
        with self.assertRaisesRegex(ValueError, "Conflicting canonical"):
            compare(snapshot("a"), snapshot("b"), report(), report(vulns=[conflicting_finding]), conflicting)

    def test_empty_advisory_catalog_is_valid_for_clean_reports(self):
        result = compare(
            snapshot("a"), snapshot("b"), report(), report(), advisory(identifier=None)
        )
        self.assertTrue(result["passed"])
        self.assertEqual(result["introduced"], [])
        self.assertEqual(result["advisoryDatabase"]["version"], "qualified-fixture-2026-11-03")

    def test_tampered_inventory_or_audit_binding_fails_closed(self):
        base, head, before, after = snapshot("a"), snapshot("b"), report(), report()
        receipt, hashes = bound_receipt(base, head, before, after, advisory())
        receipt["bindings"]["headAuditSha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "does not bind these exact"):
            module.compare(
                base,
                head,
                before,
                after,
                receipt,
                input_sha256=hashes,
            )

    def test_cli_malformed_scanner_json_fails_without_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            base_snapshot = root / "base-snapshot.json"
            head_snapshot = root / "head-snapshot.json"
            base_audit = root / "base-audit.json"
            head_audit = root / "head-audit.json"
            receipt = root / "advisories.json"
            output = root / "comparison.json"
            base_snapshot.write_text(json.dumps(snapshot("a")), encoding="utf-8")
            head_snapshot.write_text(json.dumps(snapshot("b")), encoding="utf-8")
            base_audit.write_text(json.dumps(report()), encoding="utf-8")
            head_audit.write_text("{malformed", encoding="utf-8")
            receipt.write_text(json.dumps(advisory()), encoding="utf-8")
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--base-snapshot", str(base_snapshot),
                    "--head-snapshot", str(head_snapshot),
                    "--base-audit", str(base_audit),
                    "--head-audit", str(head_audit),
                    "--advisories", str(receipt),
                    "--output", str(output),
                ],
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 2)
            self.assertFalse(output.exists())

    def test_cli_writes_successful_bound_comparison(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            documents = {
                "baseSnapshot": snapshot("a"),
                "headSnapshot": snapshot("b"),
                "baseAudit": report(),
                "headAudit": report(),
            }
            receipt, _ = bound_receipt(
                documents["baseSnapshot"],
                documents["headSnapshot"],
                documents["baseAudit"],
                documents["headAudit"],
                advisory(identifier=None),
            )
            paths = {}
            for name, document in documents.items():
                path = root / f"{name}.json"
                path.write_text(json.dumps(document), encoding="utf-8")
                paths[name] = path
            receipt_path = root / "advisories.json"
            receipt_path.write_text(json.dumps(receipt), encoding="utf-8")
            output = root / "comparison.json"
            command = [
                sys.executable,
                str(SCRIPT),
                "--base-snapshot", str(paths["baseSnapshot"]),
                "--head-snapshot", str(paths["headSnapshot"]),
                "--base-audit", str(paths["baseAudit"]),
                "--head-audit", str(paths["headAudit"]),
                "--advisories", str(receipt_path),
                "--output", str(output),
            ]
            result = subprocess.run(command, capture_output=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr.decode())
            value = json.loads(output.read_text(encoding="utf-8"))
            self.assertTrue(value["passed"])
            self.assertEqual(value["advisoryDatabase"]["version"], "qualified-fixture-2026-11-03")


if __name__ == "__main__":
    unittest.main()
