# SPDX-License-Identifier: Apache-2.0
"""Produce metadata-only hygiene findings; do not send raw scanner output to a model."""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from local_llm_runner import LocalModel

SCANNER_NAMES = {"gitleaks", "zizmor", "ruff", "standards"}


def normalized(scanner: str, raw: list[dict[str, Any]]) -> list[dict[str, str]]:
    if scanner not in SCANNER_NAMES:
        raise ValueError("Unknown scanner")
    results: list[dict[str, str]] = []
    for row in raw[:200]:
        # No raw Match, Secret, message, source excerpt or diagnostic text.
        rule = row.get("RuleID") or row.get("ident") or row.get("code") or row.get("rule")
        if not isinstance(rule, str) or not re.fullmatch(r"[A-Za-z0-9_.:/-]{1,100}", rule):
            rule = "unclassified"
        results.append({"scanner": scanner, "rule": rule})
    return results


def summarize(findings: list[dict[str, str]], statuses: dict[str, str],
              model: LocalModel | None = None) -> dict[str, Any]:
    counts: dict[str, int] = {}
    for f in findings:
        key = f["scanner"] + ":" + f["rule"]
        counts[key] = counts.get(key, 0) + 1
    ranked = sorted(counts, key=lambda k: (-counts[k], k))[:25]
    if model and ranked:
        response = model.complete("Prioritise these scanner rule identities. Never suppress a finding.",
            [{"id": k, "count": counts[k]} for k in ranked[:15]],
            {"type": "object", "additionalProperties": False, "required": ["priority"],
             "properties": {"priority": {"type": "array", "items": {"type": "string",
                                                                   "enum": ranked[:15]}}}})
        supplied = response.get("priority", [])
        if isinstance(supplied, list):
            ranked = list(dict.fromkeys([x for x in supplied if isinstance(x, str) and x in ranked] + ranked))
    return {"statuses": statuses, "findings": [{"id": k, "count": counts[k]} for k in ranked],
            "distinct_rules": len(counts), "total": len(findings)}


def scan(root: Path, gitleaks: Path) -> tuple[list[dict[str, str]], dict[str, str]]:
    findings: list[dict[str, str]] = []
    statuses: dict[str, str] = {}
    with tempfile.TemporaryDirectory() as directory:
        report = Path(directory) / "gitleaks.json"
        commands = {
            "gitleaks": [str(gitleaks), "git", ".", "--log-opts=--all", "--redact=100",
                         "--ignore-gitleaks-allow", "--gitleaks-ignore-path", ".careops-security/gitleaks-reviewed.ignore",
                         "--no-banner", "--report-format", "json", "--report-path", str(report)],
            "zizmor": ["zizmor", "--offline", "--format", "json", ".github/workflows"],
            "ruff": ["ruff", "check", "--isolated", "--select", "F401,F841", "--output-format", "json",
                     "scripts", "portfolio-scripts"],
            "standards": ["python", "portfolio-scripts/check_workflow_pins.py"],
        }
        for name, command in commands.items():
            try:
                result = subprocess.run(command, cwd=root, text=True, capture_output=True, timeout=90)
                payload = report.read_text(encoding="utf-8") if name == "gitleaks" and report.exists() else result.stdout
                rows = json.loads(payload) if name != "standards" and payload.strip() else []
                if not isinstance(rows, list) or not all(isinstance(x, dict) for x in rows):
                    raise ValueError("Unexpected scanner response")
                if result.returncode == 0:
                    statuses[name] = "findings" if rows else "passed"
                elif rows:
                    statuses[name] = "findings"
                else:
                    statuses[name] = "unverified"
                findings.extend(normalized(name, rows))
            except (OSError, ValueError, subprocess.TimeoutExpired):
                statuses[name] = "unverified"
    return findings, statuses
